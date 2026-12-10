"""Confirm: publish the checked plan to Jira, then read everything back. No database here.

    python -m pipeline.publisher.plan.publish --session <session id>              (dry run)
    python -m pipeline.publisher.plan.publish --session <session id> --epic SMT-7 --yes

Only a plan that passed the guard is published, and only exactly that plan. Jira is read again
first: if it is no longer what the plan was made from, nothing is written (stale.py). The
writes and what they report are in writer.py. Saving the result as a publish record and telling
the agent on its next turn are the backend service's job; `created_note` gives the text.

The command creates new Stories only. Changing existing work needs what Brigade's database
knows about planned work, so that goes through the page.
"""

import argparse
import sys
from dataclasses import replace
from typing import Any

from core.project_settings import ProjectError, command_settings
from core.settings import get_settings
from core.trackers.errors import TrackerError
from core.trackers.jira.backlog import read_backlog
from core.trackers.jira.client import JiraClient
from core.trackers.jira.names import StatusNames
from pipeline.publisher.jira_copy.states import NO_FACTS, Facts
from pipeline.publisher.jira_copy.view import view_of
from pipeline.publisher.plan.guard import Plan, check_against_jira, parse_plan
from pipeline.publisher.plan.result import (
    NOTE_END,
    NOTE_START,
    Created,
    PublishResult,
    created_note,
)
from pipeline.publisher.plan.stale import basis_of, out_of_date
from pipeline.publisher.plan.writer import Writer, verify

__all__ = [
    "NOTE_END",
    "NOTE_START",
    "Created",
    "PublishResult",
    "created_note",
    "publish",
    "work_types",
]


def work_types(client: JiraClient, space: str) -> tuple[str, str]:
    """The names this space uses for Story and Sub-task (sites differ: 'Subtask', 'Sub-task')."""
    types = client.project(space).get("issueTypes") or []
    story = next((t["name"] for t in types if t.get("name") == "Story"), None)
    subtask = next(
        (t["name"] for t in types if t.get("hierarchyLevel") == -1 or t.get("subtask") is True),
        None,
    )
    if not story or not subtask:
        raise TrackerError(f"Space {space} has no Story or no Sub-task work type.")
    return story, subtask


def _refused(why: str) -> PublishResult:
    return PublishResult(error=f"Nothing was published. {why}")


def publish(
    plan: Plan,
    client: JiraClient,
    space: str,
    basis: dict[str, Any] | None,
    facts: Facts = NO_FACTS,
    asked: frozenset[str] = frozenset(),
    names: StatusNames | None = None,
) -> PublishResult:
    """`basis`: stale.basis_of at the time of the proposal. `facts` and `asked` are today's.
    `names` are the space's status names: with them, a Story in review or done that gets new
    Sub-tasks moves to In Progress."""
    if not plan.has_changes:
        return _refused("The plan has nothing to publish.")
    if plan.questions:
        return _refused("The plan has open questions.")
    try:
        view = view_of(read_backlog(client, space), facts)
        reason = out_of_date(basis, view)
        if reason:
            return _refused(f"{reason} Ask the Publisher again to plan from what Jira has now.")
        problems = check_against_jira(plan, view, space, asked)
        if problems:
            return _refused(" ".join(problems))
        writer = Writer(client, space, work_types(client, space), names)
    except TrackerError as exc:
        return _refused(str(exc))
    writer.queue(plan, view)
    writer.run()
    writer.result.mismatches = verify(client, writer)
    return writer.result


def _with_epic(plan: Plan, epic: str) -> Plan:
    return replace(plan, stories=tuple(replace(s, epic=epic) for s in plan.stories))


def _show(plan: Plan) -> None:
    for story in plan.stories:
        print(f"Story under {story.epic}: {story.summary}")
        for subtask in story.subtasks:
            print(f"  Sub-task: {subtask.summary}")


def _last_plan(session: str) -> Plan | None:
    from pipeline.publisher.agent.transcript import read_chat  # only the command needs it

    bubbles = read_chat(session)
    raw = next((b.plan for b in reversed(bubbles or []) if b.plan), None)
    if raw is None:
        print("No plan found in that chat.", file=sys.stderr)
        return None
    parsed = parse_plan(raw)
    if parsed.plan is None or parsed.problems:
        print("The plan does not pass the guard:", *parsed.problems, sep="\n- ", file=sys.stderr)
        return None
    if parsed.plan.updates or parsed.plan.questions or not parsed.plan.stories:
        print("This command creates new Stories only; use the page.", file=sys.stderr)
        return None
    return parsed.plan


def _create(plan: Plan) -> int:
    key = plan.stories[0].epic if plan.stories else plan.updates[0].story
    settings = command_settings(get_settings(), issue_key=key)
    client = JiraClient.from_settings(settings)
    try:
        space = settings.jira_project_key
        basis = basis_of(plan, view_of(read_backlog(client, space), Facts()))
        result = publish(plan, client, space, basis)
    finally:
        client.close()
    print()
    for item in result.created:
        print(f"Created {item.kind} {item.key} under {item.parent}: {client.browse_url(item.key)}")
    if result.error:
        print(f"Error: {result.error}", file=sys.stderr)
    for problem in result.mismatches:
        print(f"Check: {problem}", file=sys.stderr)
    if result.ok:
        print(f"All {len(result.created)} items read back from Jira as planned.")
    return 0 if result.ok else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m pipeline.publisher.plan.publish")
    parser.add_argument("--session", required=True, help="the chat's Claude session id")
    parser.add_argument("--epic", help="create under this Epic instead (for a test run)")
    parser.add_argument("--yes", action="store_true", help="really create; without it, dry run")
    args = parser.parse_args(argv)

    plan = _last_plan(args.session)
    if plan is None:
        return 1
    if args.epic:
        plan = _with_epic(plan, args.epic.upper())
    _show(plan)
    if not args.yes:
        print("\nDry run: nothing created. Add --yes to create these in Jira.")
        return 0
    try:
        return _create(plan)
    except (ProjectError, TrackerError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
