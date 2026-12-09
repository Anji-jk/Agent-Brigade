"""One GitHub issue as Brigade's items: a backlog item, an issue, a work item, a board row.

The text is the issue body with plain line ends and without Brigade's hidden lines (the marker
and the priority, see body.py). Acceptance criteria are the
`### Acceptance criteria` checklist of the body, read without its boxes, so `- [ ] it shows`
reads `- it shows` as a Jira description's criteria do. An issue's status is the Status of its
card on the board (by the issue's `id`); it is done when it is closed or in the Done column.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from core.db.repositories.tracker_items import BoardItem
from core.trackers.criteria import acceptance_criteria
from core.trackers.github.body import visible
from core.trackers.github.keys import make_key
from core.trackers.github.kinds import kind_of_issue, type_name
from core.trackers.models import BacklogItem, Issue, WorkItem
from core.trackers.names import DONE, TODO, StatusNames

_BOX = re.compile(r"^(\s*[-*+]\s+)\[[ xX]\]\s+", re.MULTILINE)


def body_text(issue: Mapping[str, Any]) -> str:
    """The issue body as text: no hidden lines, plain line ends, no space around it."""
    return visible(str(issue.get("body") or ""))


def checklist_criteria(text: str) -> str | None:
    """The acceptance criteria of a body, with the checklist boxes left out."""
    found = acceptance_criteria(text)
    return _BOX.sub(r"\1", found) if found else None


def labels_of(issue: Mapping[str, Any]) -> tuple[str, ...]:
    """The names of the issue's labels, in GitHub's order."""
    names = (label.get("name") for label in issue.get("labels") or [] if isinstance(label, dict))
    return tuple(str(name) for name in names if name)


@dataclass(frozen=True)
class Items:
    """Issues of one read as items of the project `code`; `statuses` by issue `id`."""

    code: str
    names: StatusNames
    statuses: Mapping[int, str]

    def key(self, number: int | None) -> str | None:
        return make_key(self.code, number) if number is not None else None

    def status(self, issue: Mapping[str, Any]) -> str | None:
        return self.statuses.get(issue.get("id"))  # type: ignore[arg-type]

    def category(self, issue: Mapping[str, Any]) -> str:
        """new | indeterminate | done, as Jira's status categories."""
        meaning = self.names.meaning_of(self.status(issue))
        if issue.get("state") == "closed" or meaning == DONE:
            return "done"
        return "new" if meaning in (None, TODO) else "indeterminate"

    def backlog_item(self, issue: Mapping[str, Any], parent: int | None) -> BacklogItem:
        body = issue.get("body")
        return BacklogItem(
            key=str(self.key(issue["number"])),
            kind=kind_of_issue(dict(issue)),
            summary=str(issue.get("title") or "").strip(),
            status=self.status(issue) or "",
            status_category=self.category(issue),
            parent=self.key(parent),
            labels=labels_of(issue),
            text=body_text(issue),
            native=body if body else None,
        )

    def issue(self, issue: Mapping[str, Any], parent: int | None) -> Issue:
        return Issue(
            key=str(self.key(issue["number"])),
            kind=kind_of_issue(dict(issue)),
            summary=str(issue.get("title") or "").strip(),
            description=body_text(issue),
            status=self.status(issue),
            parent_key=self.key(parent),
            labels=labels_of(issue),
        )

    def work_item(self, issue: Mapping[str, Any]) -> WorkItem:
        text = body_text(issue)
        return WorkItem(
            key=str(self.key(issue["number"])),
            type=type_name(dict(issue)) or "",
            summary=str(issue.get("title") or "").strip(),
            description=text,
            status=self.status(issue) or "",
            done=self.category(issue) == "done",
            labels=labels_of(issue),
            priority=None,
            url=str(issue.get("html_url") or ""),
            acceptance_criteria=checklist_criteria(text),
        )

    def board_item(self, issue: Mapping[str, Any], parent: int | None) -> BoardItem:
        return BoardItem(
            str(self.key(issue["number"])),
            kind_of_issue(dict(issue)),
            str(issue.get("title") or "").strip(),
            self.status(issue),
            self.key(parent),
        )
