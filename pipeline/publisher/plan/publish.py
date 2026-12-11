"""Confirm: publish the checked plan to the tracker, then read everything back. No database here.

    python -m pipeline.publisher.plan.publish --session <session id>              (dry run)
    python -m pipeline.publisher.plan.publish --session <session id> --epic SMT-7 --yes

Only a plan that passed the guard is published, and only exactly that plan. The tracker is read
again first: if it is no longer what the plan was made from, nothing is written (stale.py). The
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
from core.trackers.contract import Tracker
from core.trackers.errors import TrackerError
from core.trackers.factory import tracker_for
from core.trackers.names import StatusNames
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
from pipeline.publisher.tracker_copy.states import NO_FACTS, Facts
from pipeline.publisher.tracker_copy.view import view_of

__all__ = [
    "NOTE_END",
    "NOTE_START",
    "Created",
    "PublishResult",
    "created_note",
    "publish",
]


def _refused(why: str) -> PublishResult:
    return PublishResult(error=f"Nothing was published. {why}")


def publish(
    plan: Plan,
    tracker: Tracker,
    space: str,
    basis: dict[str, Any] | None,
    facts: Facts = NO_FACTS,
    asked: frozenset[str] = frozenset(),
    names: StatusNames | None = None,
) -> PublishResult:
    """`space`: the project's key code. `basis`: stale.basis_of at the time of the proposal.
    `facts` and `asked` are today's. `names` are the project's status names: with them, a Story
    in review or done that gets new Sub-tasks moves to In Progress."""
    if not plan.has_changes:
        return _refused("The plan has nothing to publish.")
    if plan.questions:
        return _refused("The plan has open questions.")
    try:
        view = view_of(tracker.read_backlog(), facts)
        reason = out_of_date(basis, view)
        if reason:
            return _refused(
                f"{reason} Ask the Publisher again to plan from what the tracker has now."
            )
        problems = check_against_jira(plan, view, tracker, space, asked)
        if problems:
            return _refused(" ".join(problems))
        writer = Writer(tracker, tracker.work_types(), names)
    except TrackerError as exc:
        return _refused(str(exc))
    writer.queue(plan, view)
    writer.run()
    writer.result.mismatches = verify(tracker, writer)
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
    tracker = tracker_for(settings)
    try:
        space = settings.jira_project_key
        basis = basis_of(plan, view_of(tracker.read_backlog(), Facts()))
        result = publish(plan, tracker, space, basis)
    finally:
        tracker.close()
    print()
    for item in result.created:
        print(f"Created {item.kind} {item.key} under {item.parent}: {tracker.browse_url(item.key)}")
    if result.error:
        print(f"Error: {result.error}", file=sys.stderr)
    for problem in result.mismatches:
        print(f"Check: {problem}", file=sys.stderr)
    if result.ok:
        print(f"All {len(result.created)} items read back from the tracker as planned.")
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
        print("\nDry run: nothing created. Add --yes to create these in the tracker.")
        return 0
    try:
        return _create(plan)
    except (ProjectError, TrackerError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
