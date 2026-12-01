"""One Publisher turn: ask the agent, check its plan. No database here.

    python -m pipeline.publisher.agent.chat "Employees get a reminder before a certificate expires"
    python -m pipeline.publisher.agent.chat --session <session id> "Make it one story"

A chat is one Claude session: the first message starts it, every later message continues it with
--resume. Every message goes with a copy of Jira: the whole space, or what changed since the
copy the chat already has (`memory`). The reply may end with a plan block; it is taken out and
checked by the guard against that same copy. Saving chats, proposals and memory, knowing what
Brigade planned or is building, and publishing after Confirm belong to the backend service.
"""

import argparse
import sys
import uuid
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path

from core.settings import Settings, get_settings
from core.trackers.errors import TrackerError
from core.trackers.jira.backlog import read_backlog
from core.trackers.jira.client import JiraClient
from pipeline.publisher.jira_copy.snapshot import render
from pipeline.publisher.jira_copy.states import NO_FACTS, Facts
from pipeline.publisher.jira_copy.view import JiraView, view_of
from pipeline.publisher.plan.guard import (
    ALLOWED_COMMANDS,
    Plan,
    PlanCheck,
    check_plan,
    find_plan_block,
    without_plan_block,
)
from pipeline.publisher.plan.stale import basis_of, before_of
from pipeline.runner.agent_types import AgentError, AgentReply, AgentRequest, AgentRunner
from pipeline.runner.claude_runner import ClaudeCliRunner

REPO_ROOT = Path(__file__).resolve().parents[3]  # the Agent-Brigade folder
AGENT = "publisher"
FIX_ROUNDS = 1  # times the agent is asked to correct a plan the guard refused
MAX_MESSAGE_CHARS = 200_000
SYSTEM_MARKER = "[Message from the Brigade system, not from the user]"  # hidden in previous chats


class ChatError(Exception):
    """The message cannot be sent (empty, too long, settings missing)."""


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
    ) -> Turn:
        """Send a message. No session id starts a new chat; a session id continues that one.

        `memory`: what the chat already has of Jira; None sends the full copy. `asked`: the
        Sub-task keys asked about in earlier replies."""
        message = message.strip()
        if not message:
            raise ChatError("The message is empty.")
        if len(message) > MAX_MESSAGE_CHARS:
            raise ChatError(f"The message is longer than {MAX_MESSAGE_CHARS} characters.")
        space = self._settings.jira_project_key
        if not space:
            raise ChatError("JIRA_PROJECT_KEY is empty in .env.")

        resume = session_id is not None
        view = self._read_jira(space, facts)
        copy, sent = self._copy(view, memory if resume else None)
        reply = self._ask(f"{message}\n\n{copy}", session_id or self._new_session_id(), resume)
        cost = reply.cost_usd
        check: PlanCheck | None = None
        block = find_plan_block(reply.text)
        if block is not None:
            check = check_plan(block, view, space, asked)
            for _ in range(FIX_ROUNDS):
                if check.ok or not check.fixable:
                    break
                reply = self._ask(fix_prompt(check.problems), reply.session_id, True)
                cost = _add(cost, reply.cost_usd)
                block = find_plan_block(reply.text)
                if block is None:
                    check = PlanCheck(None, ("The corrected reply has no plan block.",))
                    break
                check = check_plan(block, view, space, asked)

        plan = check.plan if check and check.ok else None
        return Turn(
            session_id=reply.session_id,
            reply=without_plan_block(reply.text),
            plan=plan,
            problems=check.problems if check else (),
            cost_usd=cost,
            sent=sent,
            basis=basis_of(plan, view) if plan else None,
            before=before_of(plan, view) if plan else None,
        )

    def _read_jira(self, space: str, facts: Facts) -> JiraView:
        """All of the space, or an error: the Publisher never plans from a part of it."""
        client = self._client_factory(self._settings)
        try:
            return view_of(read_backlog(client, space), facts)
        finally:
            client.close()

    def _copy(self, view: JiraView, memory: Mapping[str, str] | None) -> tuple[str, dict[str, str]]:
        full, sent = render(view.items, view.states, view.busy, None)
        limit = self._settings.publisher_jira_max_chars
        if len(full) > limit:
            raise ChatError(
                f"The copy of Jira is {len(full)} characters, over the limit of {limit} "
                "(BRIGADE_PUBLISHER_JIRA_MAX_CHARS in .env). Nothing was sent."
            )
        if memory is None:
            return full, sent
        return render(view.items, view.states, view.busy, memory)

    def _ask(self, prompt: str, session_id: str, resume: bool) -> AgentReply:
        return self._runner.run(
            AgentRequest(
                agent=AGENT,
                prompt=prompt,
                cwd=self._repo_root,
                session_id=session_id,
                resume=resume,
                allowed_bash=ALLOWED_COMMANDS,
            )
        )


def _add(a: float | None, b: float | None) -> float | None:
    return None if a is None and b is None else (a or 0.0) + (b or 0.0)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m pipeline.publisher.agent.chat")
    parser.add_argument("message")
    parser.add_argument("--session", help="continue the chat with this Claude session id")
    args = parser.parse_args(argv)

    chat = PublisherChat(get_settings(), ClaudeCliRunner())
    try:
        turn = chat.send(args.message, args.session)
    except (ChatError, AgentError, TrackerError) as exc:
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
