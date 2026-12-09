"""Every Epic, Story and Sub-task of a space, with its whole description. Reads only.

The Publisher plans from this, so it is all or nothing: a description is never cut, and a space
with more items than the limit raises instead of returning the first ones.
"""

from typing import Any

from core.trackers.errors import TrackerError
from core.trackers.jira.adf import adf_to_text
from core.trackers.jira.client import JiraClient
from core.trackers.jira.jql import quote_jql
from core.trackers.jira.story import ITEM_FIELDS, item_links
from core.trackers.models import BacklogItem, kind_of

MAX_ITEMS = 5000


class BacklogTooLarge(TrackerError):
    """The space has more work items than Brigade reads for the Publisher."""


def backlog_item(raw: dict[str, Any]) -> BacklogItem:
    """One work item from Jira's JSON (read with ITEM_FIELDS)."""
    fields = raw.get("fields") or {}
    status = fields.get("status") or {}
    adf = fields.get("description")
    return BacklogItem(
        key=str(raw["key"]),
        kind=kind_of(fields.get("issuetype") or {}),
        summary=str(fields.get("summary") or "").strip(),
        status=str(status.get("name") or ""),
        status_category=str((status.get("statusCategory") or {}).get("key") or ""),
        parent=(fields.get("parent") or {}).get("key"),
        labels=tuple(str(x) for x in fields.get("labels") or []),
        links=tuple(sorted(f"{link.phrase} {link.key}" for link in item_links(fields))),
        text=adf_to_text(adf).strip(),
        native=adf,
    )


def read_backlog(client: JiraClient, space: str, limit: int = MAX_ITEMS) -> tuple[BacklogItem, ...]:
    """All work items of `space`, in key order."""
    jql = f"project = {quote_jql(space)} ORDER BY key ASC"
    found = client.search_raw(jql, ITEM_FIELDS, limit + 1)
    if len(found) > limit:
        raise BacklogTooLarge(
            f"Jira space {space} has more than {limit} work items. The Publisher reads all of "
            "them or none, so nothing was planned."
        )
    return tuple(backlog_item(raw) for raw in found)
