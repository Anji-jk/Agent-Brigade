"""Is the tracker still what the plan was made from?

Any Epic, Story or Sub-task added, removed or reworded anywhere makes the plan out of date,
because it could now duplicate or overwrite that work. Status and work state count only for
the items the plan names.
"""

from typing import Any

from pipeline.publisher.plan.plan_model import Plan
from pipeline.publisher.tracker_copy.snapshot import text_print
from pipeline.publisher.tracker_copy.states import PROTECTED
from pipeline.publisher.tracker_copy.view import JiraView


def _named(plan: Plan) -> set[str]:
    named = {k for row in plan.coverage for k in row.items}
    named |= {row.closest for row in plan.coverage if row.closest}
    named |= {k for q in plan.questions for k in q.items}
    for story in plan.stories:
        named |= {story.epic, story.closest or story.epic}
    for change in plan.updates:
        named |= {change.story, *(e.key for e in change.subtask_edits)}
    return named


def _state(view: JiraView, key: str) -> list[Any]:
    item = view.by_key[key]
    return [item.status, view.states.get(key, ""), key in view.busy]


def basis_of(plan: Plan, view: JiraView) -> dict[str, Any]:
    """What the plan was made from, small enough to keep with the proposal."""
    return {
        "text": {item.key: text_print(item) for item in view.items},
        "named": {key: _state(view, key) for key in sorted(_named(plan)) if key in view.by_key},
    }


def before_of(plan: Plan, view: JiraView) -> dict[str, Any]:
    """The existing items the plan names, as they are now, for the person who reviews it."""
    items = view.by_key
    named = {key for key in _named(plan) if key in items}
    # A Sub-task's Story comes along, so the page can show the Sub-task under it.
    named |= {items[k].parent for k in named if items[k].kind == "sub-task" and items[k].parent}
    return {
        key: {
            "kind": items[key].kind,
            "parent": items[key].parent,
            "summary": items[key].summary,
            "status": items[key].status,
            "state": view.states.get(key, ""),
            "description": items[key].description,
            "planned": any(view.states.get(c.key) == PROTECTED for c in view.children(key)),
        }
        for key in sorted(named)
        if key in items
    }


def out_of_date(basis: dict[str, Any] | None, view: JiraView) -> str | None:
    """Why the plan may no longer be published, or None."""
    if not basis:
        return "Brigade has no record of the tracker items this proposal was made from."
    before: dict[str, str] = basis.get("text") or {}
    now = {item.key: text_print(item) for item in view.items}
    reasons = []
    for label, keys in (
        ("added", set(now) - set(before)),
        ("removed", set(before) - set(now)),
        ("changed", {k for k in set(now) & set(before) if now[k] != before[k]}),
    ):
        if keys:
            reasons.append(f"{label}: {', '.join(sorted(keys))}")
    moved = [
        key
        for key, state in (basis.get("named") or {}).items()
        if key in now and _state(view, key) != state
    ]
    if moved:
        reasons.append(f"status or work state changed: {', '.join(sorted(moved))}")
    return f"The tracker changed since this plan ({'; '.join(reasons)})." if reasons else None
