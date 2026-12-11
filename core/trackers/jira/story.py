"""Read one Jira story for planning: the story, its epic and every sub-task. Reads only.

Ported from Agent Lab (orchestrator/jira/story.py).

* the story: summary, description as text, status, labels, priority, links
* its epic (the story's parent): key and summary
* each sub-task, in the order the story lists them: the same fields, the acceptance criteria
  taken from its description, and the sibling sub-tasks it "is blocked by"

Acceptance criteria are the lines under an "Acceptance criteria" label in the description (the
Publisher writes them that way), up to the next known label such as Dependencies or Notes. A
sub-task without them is still read; the checks before planning decide what that means.

Dependencies come from Jira's issue links: a "Blocks" link read as "is blocked by". Text such as
"Dependencies: <name>" stays in the description for the planner.
"""

from dataclasses import replace
from typing import Any

from core.trackers.criteria import acceptance_criteria
from core.trackers.jira.adf import adf_to_text
from core.trackers.jira.client import JiraClient
from core.trackers.keys import StoryError, check_story_key
from core.trackers.models import Epic, Link, Story, WorkItem

ITEM_FIELDS = [
    "summary",
    "description",
    "issuetype",
    "status",
    "labels",
    "priority",
    "parent",
    "issuelinks",
]
STORY_FIELDS = [*ITEM_FIELDS, "subtasks"]
MAX_SUBTASKS = 200  # a story with more is not a story
_BLOCKS, _BLOCKED_BY = "blocks", "is blocked by"


def item_links(fields: dict[str, Any]) -> tuple[Link, ...]:
    links: list[Link] = []
    for link in fields.get("issuelinks") or []:
        if not isinstance(link, dict):
            continue
        kind = link.get("type") or {}
        for side, phrase in (
            ("inwardIssue", kind.get("inward")),
            ("outwardIssue", kind.get("outward")),
        ):
            other = link.get(side)
            if isinstance(other, dict) and other.get("key"):
                summary = (other.get("fields") or {}).get("summary") or ""
                links.append(
                    Link(
                        str(kind.get("name") or ""),
                        str(phrase or ""),
                        str(other["key"]),
                        str(summary),
                    )
                )
    return tuple(links)


def _item(data: dict[str, Any], client: JiraClient, done_name: str | None = None) -> WorkItem:
    fields = data.get("fields") or {}
    key = str(data.get("key") or "")
    status = fields.get("status") or {}
    description = adf_to_text(fields.get("description")).strip()
    return WorkItem(
        key=key,
        type=str((fields.get("issuetype") or {}).get("name") or ""),
        summary=str(fields.get("summary") or "").strip(),
        description=description,
        status=str(status.get("name") or ""),
        done=str((status.get("statusCategory") or {}).get("key") or "") == "done"
        or _named(status.get("name"), done_name),
        labels=tuple(str(x) for x in fields.get("labels") or []),
        priority=(fields.get("priority") or {}).get("name"),
        url=client.browse_url(key),
        links=item_links(fields),
        acceptance_criteria=acceptance_criteria(description),
    )


def _named(status: object, done_name: str | None) -> bool:
    """The status carries the project's Done name (a Done status can sit in another category)."""
    return bool(done_name) and str(status or "").strip().lower() == str(done_name).strip().lower()


def _blocked_by(item: WorkItem, siblings: set[str]) -> tuple[str, ...]:
    """Sibling sub-tasks this one "is blocked by" (the inward side of a Blocks link)."""
    keys = (
        link.key
        for link in item.links
        if link.kind.lower() == _BLOCKS
        and link.phrase.lower() == _BLOCKED_BY
        and link.key in siblings
        and link.key != item.key
    )
    return tuple(dict.fromkeys(keys))


def _refuse_non_story(key: str, fields: dict[str, Any]) -> None:
    kind = fields.get("issuetype") or {}
    if kind.get("subtask") or kind.get("hierarchyLevel") == -1:
        parent = (fields.get("parent") or {}).get("key")
        where = f"; plan its story {parent} instead." if parent else "; plan its story instead."
        raise StoryError(f"{key} is a sub-task{where}")
    if (kind.get("hierarchyLevel") or 0) >= 1 or str(kind.get("name") or "").lower() == "epic":
        raise StoryError(f"{key} is an epic; plan one of its stories.")


def read_story(
    client: JiraClient, key: str, space: str | None = None, done_name: str | None = None
) -> Story:
    """The story, its epic and its sub-tasks. `done_name` is the project's Done status name."""
    key = check_story_key(key, space)
    data = client.issue_raw(key, STORY_FIELDS)
    if data is None:
        raise StoryError(f"{key} was not found in Jira, or this account cannot see it.")
    fields = data.get("fields") or {}
    _refuse_non_story(key, fields)
    story = _item(data, client, done_name)

    parent = fields.get("parent") or {}
    epic = None
    if parent.get("key"):
        epic = Epic(str(parent["key"]), str((parent.get("fields") or {}).get("summary") or ""))

    listed = [
        str(sub["key"])
        for sub in fields.get("subtasks") or []
        if isinstance(sub, dict) and sub.get("key")
    ]
    found: dict[str, WorkItem] = {}
    if listed:
        jql = f"parent = {key} ORDER BY key ASC"
        for raw in client.search_raw(jql, ITEM_FIELDS, MAX_SUBTASKS):
            item = _item(raw, client, done_name)
            found[item.key] = item
    order = listed + sorted(found.keys() - set(listed))
    siblings = set(order)
    subtasks = tuple(
        replace(found[sub], blocked_by=_blocked_by(found[sub], siblings))
        for sub in order
        if sub in found
    )
    return Story(story, epic, subtasks)
