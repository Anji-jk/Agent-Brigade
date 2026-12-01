"""Every Epic, Story and Sub-task of a space, with its whole description. Reads only.

The Publisher plans from this, so it is all or nothing: a description is never cut, and a space
with more items than the limit raises instead of returning the first ones.
"""

from dataclasses import dataclass, field
from typing import Any

from core.trackers.errors import TrackerError
from core.trackers.jira.adf import adf_to_text
from core.trackers.jira.client import JiraClient
from core.trackers.jira.jql import quote_jql
from core.trackers.jira.story import ITEM_FIELDS, item_links
from core.trackers.models import kind_of

MAX_ITEMS = 5000


class BacklogTooLarge(TrackerError):
    """The space has more work items than Brigade reads for the Publisher."""


@dataclass(frozen=True)
class BacklogItem:
    key: str
    kind: str  # epic | story | sub-task
    summary: str
    status: str = ""
    status_category: str = ""  # Jira's: new | indeterminate | done
    parent: str | None = None
    labels: tuple[str, ...] = ()
    links: tuple[str, ...] = ()  # e.g. "is blocked by SMT-11"
    adf: dict[str, Any] | None = field(default=None, hash=False)  # the description as Jira keeps it

    @property
    def description(self) -> str:
        return adf_to_text(self.adf).strip()


def _item(raw: dict[str, Any]) -> BacklogItem:
    fields = raw.get("fields") or {}
    status = fields.get("status") or {}
    return BacklogItem(
        key=str(raw["key"]),
        kind=kind_of(fields.get("issuetype") or {}),
        summary=str(fields.get("summary") or "").strip(),
        status=str(status.get("name") or ""),
        status_category=str((status.get("statusCategory") or {}).get("key") or ""),
        parent=(fields.get("parent") or {}).get("key"),
        labels=tuple(str(x) for x in fields.get("labels") or []),
        links=tuple(sorted(f"{link.phrase} {link.key}" for link in item_links(fields))),
        adf=fields.get("description"),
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
    return tuple(_item(raw) for raw in found)
