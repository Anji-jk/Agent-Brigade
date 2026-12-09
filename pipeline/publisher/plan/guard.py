"""What the Publisher may run, and the check every proposed plan must pass before Confirm.

The agent only proposes. Its reply ends with a ```plan block (see .claude/agents/publisher.md);
this module takes that block out and checks it against the rules and against the tracker as the
agent saw it. Only a plan that passes can be confirmed, and Confirm publishes exactly that plan.
"""

import json

from core.trackers.contract import Tracker
from pipeline.publisher.cli import KEY_PATTERN
from pipeline.publisher.plan.blocks import find_plan_block, without_plan_block
from pipeline.publisher.plan.check_updates import check_update
from pipeline.publisher.plan.coverage import check_coverage, coverage, points, questions
from pipeline.publisher.plan.parse_items import DOC_PREFIX, new_story, update
from pipeline.publisher.plan.plan_model import Plan, PlanCheck, PlannedStory, PlannedSubtask
from pipeline.publisher.plan.reader import Reader, norm
from pipeline.publisher.tracker_copy.view import JiraView

__all__ = [
    "ALLOWED_COMMANDS",
    "DOC_PREFIX",
    "Plan",
    "PlanCheck",
    "PlannedStory",
    "PlannedSubtask",
    "check_against_jira",
    "check_plan",
    "find_plan_block",
    "parse_plan",
    "without_plan_block",
]

# The only Bash commands the agent may run (Claude Code permission rules; "*" = any argument).
ALLOWED_COMMANDS = (
    "python -m pipeline.publisher.cli epics",
    "python -m pipeline.publisher.cli epic --key *",
    "python -m pipeline.publisher.cli search --text *",
)
MAX_STORIES = 15


def parse_plan(raw: str) -> PlanCheck:
    """The plan JSON turned into a Plan, with every rule that does not need the tracker checked."""
    try:
        data = json.loads(raw)
    except ValueError as exc:
        return PlanCheck(None, (f"The plan block is not valid JSON: {exc}",))
    if not isinstance(data, dict) or not data.get("points"):
        return PlanCheck(None, ("The plan has no points: number the requirement's points.",))
    problems: list[str] = []
    read = Reader(problems)
    listed = read.objects(data, "stories", "The plan")
    if len(listed) > MAX_STORIES:
        return PlanCheck(None, (f"The plan has more than {MAX_STORIES} stories; split it.",))
    stories = tuple(new_story(read, story, n) for n, story in enumerate(listed, 1))
    seen: set[str] = set()
    for n, story in enumerate(stories, 1):
        if story.summary and norm(story.summary) in seen:
            problems.append(f"Story {n} '{story.summary}': appears twice in the plan.")
        seen.add(norm(story.summary))
    changes = read.objects(data, "updates", "The plan")
    plan = Plan(
        stories=stories,
        points=points(read, data),
        coverage=coverage(read, data),
        updates=tuple(update(read, item, n) for n, item in enumerate(changes, 1)),
        questions=questions(read, data),
    )
    check_coverage(plan, problems)
    return PlanCheck(plan, tuple(problems))


def _named_keys(plan: Plan) -> set[str]:
    named = {k for row in plan.coverage for k in row.items}
    named |= {row.closest for row in plan.coverage if row.closest}
    named |= {k for q in plan.questions for k in q.items}
    return named | {s.closest for s in plan.stories if s.closest}


def _new_story_problems(plan: Plan, view: JiraView, space: str) -> list[str]:
    found: list[str] = []
    items = view.by_key
    for epic in sorted({s.epic for s in plan.stories if s.epic}):
        if not KEY_PATTERN.match(epic) or not epic.startswith(f"{space}-"):
            found.append(f"{epic} is not an Epic key of space {space}.")
        elif epic not in items:
            found.append(f"Epic {epic} does not exist in space {space}.")
        elif items[epic].kind != "epic":
            found.append(f"{epic} is a {items[epic].kind}, not an Epic.")
    titles = {norm(i.summary): i for i in view.items if i.kind == "story"}
    for story in plan.stories:
        same = titles.get(norm(story.summary))
        if same:
            found.append(
                f"Story '{story.summary}' already exists under {same.parent} as {same.key}."
            )
    return found


def check_against_jira(
    plan: Plan,
    view: JiraView,
    tracker: Tracker,
    space: str,
    asked: frozenset[str] = frozenset(),
) -> list[str]:
    """Every key is real, new work is new, and each change to existing work is safe."""
    found = [
        f"{k} does not exist in the tracker." for k in sorted(_named_keys(plan) - set(view.by_key))
    ]
    found += _unread(plan, view) + _new_story_problems(plan, view, space)
    for change in plan.updates:
        found += check_update(change, view, tracker, asked)
    return found


def _unread(plan: Plan, view: JiraView) -> list[str]:
    """In a large project nothing may be named, changed or built on that was not read whole."""
    if view.readable is None:
        return []
    named = _named_keys(plan) | {s.epic for s in plan.stories}
    for change in plan.updates:
        named |= {change.story, *(e.key for e in change.subtask_edits)}
    return [
        f"{key} was not read in full: ask for its Epic with an epics block first, or leave it out."
        for key in sorted((named & set(view.by_key)) - view.readable)
    ]


def check_plan(
    raw: str,
    view: JiraView,
    tracker: Tracker,
    space: str,
    asked: frozenset[str] = frozenset(),
) -> PlanCheck:
    """The full check: shape and rules first, then the tracker (only if the shape is right).

    `tracker`: prepares (never writes) the edits a plan makes. `asked`: the Sub-task keys the
    chat asked about in an earlier reply.
    """
    parsed = parse_plan(raw)
    if parsed.plan is None or parsed.problems:
        return parsed
    found = check_against_jira(parsed.plan, view, tracker, space, asked)
    return PlanCheck(parsed.plan, tuple(found))
