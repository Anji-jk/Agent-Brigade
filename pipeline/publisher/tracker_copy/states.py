"""Which Sub-tasks an outdated instruction may be rewritten in.

unstarted: nobody has planned or started it, so the Publisher may propose new text.
protected: planned or started and not Done, so the Publisher must ask the user first.
done: never edited; a change becomes a new Sub-task.

The tracker alone says done. "Planned or started" also uses what Brigade knows from its database and
plan files; those facts come from the caller, because nothing here reads a database.
"""

from collections.abc import Iterable
from dataclasses import dataclass

from core.trackers.models import BacklogItem

UNSTARTED, PROTECTED, DONE = "unstarted", "protected", "done"


@dataclass(frozen=True)
class Facts:
    planned: frozenset[str] = frozenset()  # Sub-tasks in a waiting or approved plan, or run
    protected_stories: frozenset[str] = frozenset()  # being planned, or a plan is unreadable
    busy_stories: frozenset[str] = frozenset()  # being planned or built: do not change


NO_FACTS = Facts()  # the tracker alone: nothing known to be planned or built


def _state(item: BacklogItem, facts: Facts) -> str:
    if item.status_category == "done":
        return DONE
    if item.status_category != "new":
        return PROTECTED
    if item.key in facts.planned or item.parent in facts.protected_stories:
        return PROTECTED
    return UNSTARTED


def states(items: Iterable[BacklogItem], facts: Facts) -> dict[str, str]:
    """The state of every Sub-task, by key."""
    return {item.key: _state(item, facts) for item in items if item.kind == "sub-task"}


def busy_stories(items: Iterable[BacklogItem], facts: Facts) -> frozenset[str]:
    return frozenset(i.key for i in items if i.kind == "story" and i.key in facts.busy_stories)
