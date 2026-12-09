"""Read one GitHub story for planning: the story, its epic and every sub-task. Reads only.

The epic is the story's parent issue; the sub-tasks are its sub-issues, in GitHub's order (as
Jira's story lists its sub-tasks). A sub-task's `blocked_by` is the sibling sub-tasks it is
blocked by, from GitHub's issue dependencies, as Jira's "is blocked by" links are read.
"""

from dataclasses import replace

from core.trackers.github import reads
from core.trackers.github.clients.issues import IssuesClient
from core.trackers.github.items import Items
from core.trackers.github.keys import number_of
from core.trackers.github.kinds import kind_of_issue
from core.trackers.keys import StoryError
from core.trackers.models import Epic, Story


def _blocked_by(client: IssuesClient, items: Items, sub: dict, siblings: set[int]) -> tuple:
    """The keys of the sibling sub-tasks that `sub` is blocked by, each once."""
    numbers = (n for n in reads.blocked_by(client, sub["number"]) if n in siblings)
    return tuple(dict.fromkeys(str(items.key(n)) for n in numbers if n != sub["number"]))


def read_story(client: IssuesClient, items: Items, key: str) -> Story:
    """The story `key`, its epic and its sub-tasks; StoryError for an epic or a sub-task."""
    number = number_of(key, items.code)
    key = str(items.key(number))
    issue = reads.find_issue(client, number)
    if issue is None:
        raise StoryError(f"{key} was not found on GitHub, or this token cannot see it.")
    parent = reads.parent_number(client, issue)
    kind = kind_of_issue(issue)
    if kind == "sub-task":
        where = f"; plan its story {items.key(parent)} instead." if parent else "; plan its story."
        raise StoryError(f"{key} is a sub-task{where}")
    if kind == "epic":
        raise StoryError(f"{key} is an epic; plan one of its stories.")
    epic = None
    found = reads.find_issue(client, parent) if parent else None
    if found is not None:
        epic = Epic(str(items.key(parent)), str(found.get("title") or "").strip())
    subs = reads.sub_issues(client, number)
    for sub in subs:
        kind_of_issue(sub)  # an untyped sub-issue is refused by name, as everywhere
    siblings = {sub["number"] for sub in subs}
    subtasks = tuple(
        replace(items.work_item(sub), blocked_by=_blocked_by(client, items, sub, siblings))
        for sub in subs
    )
    return Story(items.work_item(issue), epic, subtasks)
