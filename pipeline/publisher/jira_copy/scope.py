"""Large projects: which part of Jira the Publisher reads once it has picked Epics.

Every Epic is listed, with a shortened description, so the agent can pick. Under a picked Epic
the Epic, its Stories and their Sub-tasks are given whole. Stories without an Epic are not
read: a production project is expected to have none.
"""

from collections.abc import Collection
from dataclasses import replace

from core.trackers.jira.adf import text_to_adf
from core.trackers.models import BacklogItem

PREVIEW_CHARS = 500  # of an Epic's description in the list; picked Epics are sent whole


def readable_keys(items: tuple[BacklogItem, ...], read: Collection[str]) -> frozenset[str]:
    """The keys sent whole: the picked Epics, their Stories and those Stories' Sub-tasks."""
    epics = {i.key for i in items if i.kind == "epic" and i.key in read}
    stories = {i.key for i in items if i.kind == "story" and i.parent in epics}
    subtasks = {i.key for i in items if i.kind == "sub-task" and i.parent in stories}
    return frozenset(epics | stories | subtasks)


def _preview(epic: BacklogItem) -> BacklogItem:
    text = epic.description
    if len(text) <= PREVIEW_CHARS:
        return epic
    shortened = f"{text[:PREVIEW_CHARS].rstrip()} … (shortened)"
    return replace(epic, text=shortened, native=text_to_adf(shortened))


def visible(items: tuple[BacklogItem, ...], read: Collection[str]) -> tuple[BacklogItem, ...]:
    """Every Epic (shortened unless picked) and everything under the picked ones."""
    whole = readable_keys(items, read)
    return tuple(
        item if item.key in whole else _preview(item)
        for item in items
        if item.key in whole or item.kind == "epic"
    )


def header(read: Collection[str]) -> str:
    """What the first copy of a large project says it holds."""
    picked = ", ".join(sorted(read)) or "none yet"
    return (
        "LARGE PROJECT: Jira does not fit in one copy. Below is every Epic, with a shortened "
        "description unless you were sent it whole. Stories and Sub-tasks are shown only under "
        f"the Epics sent whole: {picked}."
    )
