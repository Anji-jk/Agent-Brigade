"""One Publisher turn: ask the agent, check its plan. No database here.

    python -m pipeline.publisher.agent.chat "Employees get a reminder before a certificate expires"
    python -m pipeline.publisher.agent.chat --session <session id> "Make it one story"

A chat is one Claude session: the first message starts it, every later message continues it with
--resume. Every message goes with a copy of Jira: the whole space, or what changed since the
copy the chat already has (`memory`); a large project goes Epic by Epic (reading.py). The
reply may end with a plan block; it is checked by the guard against what the agent was sent.
Saving chats, proposals and memory, knowing what Brigade planned or is building, and
publishing after Confirm belong to the backend service.
"""

import argparse
import sys
import uuid
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path

from core.project_settings import ProjectError, command_settings
from core.settings import Settings, get_settings
from core.trackers.errors import TrackerError
from core.trackers.jira.backlog import read_backlog
from core.trackers.jira.client import JiraClient
from pipeline.publisher.agent.reading import MAX_EPIC_ROUNDS, SYSTEM_MARKER, ChatError, Reading
from pipeline.publisher.plan.blocks import find_epics_block
from pipeline.publisher.plan.guard import (
    ALLOWED_COMMANDS,
    Plan,
    PlanCheck,
    check_plan,
    find_plan_block,
    without_plan_block,
)
from pipeline.publisher.plan.stale import basis_of, before_of
from pipeline.publisher.tracker_copy.states import NO_FACTS, Facts
from pipeline.publisher.tracker_copy.view import JiraView, view_of
from pipeline.runner.agent_types import AgentError, AgentReply, AgentRequest, AgentRunner
from pipeline.runner.claude_runner import ClaudeCliRunner

REPO_ROOT = Path(__file__).resolve().parents[3]  # the Agent-Brigade folder
AGENT = "publisher"
FIX_ROUNDS = 1  # times the agent is asked to correct a plan the guard refused
MAX_MESSAGE_CHARS = 200_000


def fix_prompt(problems: tuple[str, ...]) -> str:
    listed = "\n".join(f"- {p}" for p in problems)
    return (
        f"{SYSTEM_MARKER}\n"
        "The plan block of your last proposal was checked and cannot be confirmed:\n"
        f"{listed}\n"
        "Fix these points and send the whole proposal again with a new plan block. "
        "Keep everything else as it was. If a point cannot be fixed without the user, "
        "ask the user instead."
    )


@dataclass(frozen=True)
class Turn:
    session_id: str  # Claude's session id: its transcript is <session_id>.jsonl
    reply: str  # the agent's answer without the plan block
    plan: Plan | None  # the checked plan, ready for Confirm
    problems: tuple[str, ...]  # why the plan in the reply was not accepted
    cost_usd: float | None
    sent: dict[str, str] = field(default_factory=dict)  # the chat's memory of the Jira copy
    basis: dict | None = None  # the Jira the plan was made from, for the check at Confirm
    before: dict | None = None  # the existing items the plan names, for the review
    matched: bool = False  # a large project: only the picked Epics were read
    read_epics: dict[str, str] = field(default_factory=dict)  # Epic key -> why picked
    scope: list | None = None  # the Epics read, for the review; None: all of Jira


class PublisherChat:
    def __init__(
        self,
        settings: Settings,
        runner: AgentRunner,
        client_factory: Callable[[Settings], JiraClient] = JiraClient.from_settings,
        repo_root: Path = REPO_ROOT,
        new_session_id: Callable[[], str] = lambda: str(uuid.uuid4()),
    ) -> None:
        self._settings = settings
        self._runner = runner
        self._client_factory = client_factory
        self._repo_root = repo_root
        self._new_session_id = new_session_id

    def send(
        self,
        message: str,
        session_id: str | None = None,
        *,
        facts: Facts = NO_FACTS,
        memory: Mapping[str, str] | None = None,
        asked: frozenset[str] = frozenset(),
        matched: bool = False,
        read_epics: Mapping[str, str] | None = None,
    ) -> Turn:
        """Send a message. No session id starts a new chat; a session id continues that one.

        `memory`: what the chat already has of Jira; None sends the full copy. `asked`: the
        Sub-task keys asked about in earlier replies. `matched`, `read_epics`: whether the
        chat reads Epic by Epic, and the Epics it has read."""
        message = message.strip()
        if not message:
            raise ChatError("The message is empty.")
        if len(message) > MAX_MESSAGE_CHARS:
            raise ChatError(f"The message is longer than {MAX_MESSAGE_CHARS} characters.")
        space = self._settings.jira_project_key
        if not space:
            raise ChatError("This project has no Jira key: set it on the Projects page.")

        resume = session_id is not None
        reading = Reading(
            self._read_jira(space, facts),
            self._settings.publisher_jira_max_chars,
            self._settings.publisher_jira_read,
            matched,
            read_epics or {},
            memory if resume else None,
        )
        prompt = f"{message}\n\n{reading.copy()}"
        talk = _Talk(self._ask, reading)
        reply = talk.say(prompt, session_id or self._new_session_id(), resume)
        check: PlanCheck | None = None
        block = find_plan_block(reply.text)
        if block is not None:
            check = check_plan(block, reading.checked_view(), space, asked)
            for _ in range(FIX_ROUNDS):
                if check.ok or not check.fixable:
                    break
                reply = talk.say(fix_prompt(check.problems), reply.session_id, True)
                block = find_plan_block(reply.text)
                if block is None:
                    check = PlanCheck(None, ("The corrected reply has no plan block.",))
                    break
                check = check_plan(block, reading.checked_view(), space, asked)
        if find_epics_block(reply.text) is not None and block is None:
            check = PlanCheck(None, ("The Publisher kept asking for Epics without a plan.",))

        plan = check.plan if check and check.ok else None
        view = reading.view
        return Turn(
            session_id=reply.session_id,
            reply=without_plan_block(reply.text),
            plan=plan,
            problems=check.problems if check else (),
            cost_usd=talk.cost,
            sent=dict(reading.sent or {}),
            basis=basis_of(plan, view) if plan else None,
            before=before_of(plan, view) if plan else None,
            matched=reading.matched,
            read_epics=dict(reading.read),
            scope=reading.scope(),
        )

    def _read_jira(self, space: str, facts: Facts) -> JiraView:
        """All of the space, or an error: the Publisher never plans from a part of it."""
        client = self._client_factory(self._settings)
        try:
            return view_of(read_backlog(client, space), facts)
        finally:
            client.close()

    def _ask(self, prompt: str, session_id: str, resume: bool) -> AgentReply:
        return self._runner.run(
            AgentRequest(
                agent=AGENT,
                prompt=prompt,
                cwd=self._repo_root,
                session_id=session_id,
                resume=resume,
                allowed_bash=ALLOWED_COMMANDS,
                env=self._settings.agent_env,
            )
        )


class _Talk:
    """The agent calls of one turn: sends the Epics it asks for, and adds up the cost."""

    def __init__(self, ask: Callable[[str, str, bool], AgentReply], reading: Reading) -> None:
        self._ask, self._reading = ask, reading
        self._rounds = 0
        self.cost: float | None = None

    def say(self, prompt: str, session_id: str, resume: bool) -> AgentReply:
        reply = self._call(prompt, session_id, resume)
        while self._reading.matched and find_plan_block(reply.text) is None:
            wanted = find_epics_block(reply.text)
            if wanted is None or self._rounds >= MAX_EPIC_ROUNDS:
                break
            self._rounds += 1
            reply = self._call(self._reading.answer(wanted), reply.session_id, True)
        return reply

    def _call(self, prompt: str, session_id: str, resume: bool) -> AgentReply:
        reply = self._ask(prompt, session_id, resume)
        self.cost = _add(self.cost, reply.cost_usd)
        return reply


def _add(a: float | None, b: float | None) -> float | None:
    return None if a is None and b is None else (a or 0.0) + (b or 0.0)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m pipeline.publisher.agent.chat")
    parser.add_argument("message")
    parser.add_argument("--session", help="continue the chat with this Claude session id")
    args = parser.parse_args(argv)

    try:
        chat = PublisherChat(command_settings(get_settings()), ClaudeCliRunner())
        turn = chat.send(args.message, args.session)
    except (ChatError, AgentError, TrackerError, ProjectError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Session {turn.session_id}\n")
    print(turn.reply, "\n")
    if turn.plan:
        for change in turn.plan.updates:
            print(f"Update {change.story}: {len(change.new_subtasks)} new sub-tasks")
        for story in turn.plan.stories:  # the agent no longer lists them: the page draws them
            print(f"Story under {story.epic}: {story.summary}")
            for subtask in story.subtasks:
                print(f"  Sub-task: {subtask.summary}")
        counts = turn.plan.counts()
        print(
            f"Plan checked: {counts['stories']} stories, {counts['subtasks']} sub-tasks. "
            "Ready for Confirm."
        )
    elif turn.problems:
        print("Plan not accepted:")
        print("\n".join(f"- {p}" for p in turn.problems))
    else:
        print("No plan in this reply.")
    if turn.cost_usd is not None:
        print(f"Cost: ${turn.cost_usd:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
