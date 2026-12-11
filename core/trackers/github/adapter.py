"""The GitHub adapter: the tracker contract (core/trackers/contract.py) over one repository.

Items are the repository's issues, keyed `<code>-<number>`; a story under an epic is a
sub-issue of the epic, a sub-task a sub-issue of its story; statuses are the Status column of
each issue's card on the project's board. Pull requests are never items, nor are issues
without one of Brigade's issue types: listings skip them, and asking for one by key raises.

Issue types: `work_types` takes the names from the account's own list (`GET /user/issue-types`,
asked with the board's classic token, which needs `read:user`). When that list cannot be read,
it takes them from the repository's newest issues, and falls back to Story and Sub-task.

The writes are in changes/: creating items and editing their text (writes.py, with body.py),
statuses (status.py), and labels, comments and blocked-by (links.py). The setup check, which
only reads, is in setup.py.
"""

import time
from collections.abc import Callable, Sequence

from core.db.repositories.tracker_items import BoardItem
from core.trackers.contract import ItemState, PreparedEdit, SetupReport, WorkTypes
from core.trackers.github import body, reads, setup, story
from core.trackers.github.board import card_statuses
from core.trackers.github.changes.links import Links
from core.trackers.github.changes.status import BoardStatus
from core.trackers.github.changes.writes import Spacing, Writes, type_name
from core.trackers.github.clients.issues import IssuesClient
from core.trackers.github.clients.projects import ProjectClient
from core.trackers.github.clients.transport import GitHubError
from core.trackers.github.items import Items, body_text
from core.trackers.github.keys import number_of
from core.trackers.github.kinds import (
    enabled_type_names,
    has_usable_type,
    kind_of_issue,
    work_type_names,
    work_type_names_of,
)
from core.trackers.models import BacklogItem, Issue, Story
from core.trackers.names import DONE, StatusNames

NAME = setup.NAME


class GitHubTracker:
    """One repository and its board. `names` are the board's names for the five statuses."""

    name = NAME

    def __init__(
        self,
        issues: IssuesClient,
        project: ProjectClient,
        code: str,
        names: StatusNames,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.issues, self.project, self.code, self.names = issues, project, code, names
        self._writes = Writes(issues, project, code, Spacing(sleep))
        self._status, self._links = BoardStatus(self._writes), Links(self._writes)

    def close(self) -> None:
        """Nothing to close: every request opens and closes its own connection."""

    def browse_url(self, key: str) -> str:
        number = number_of(key, self.code)
        return f"https://github.com/{self.issues.repository}/issues/{number}"

    def check_setup(self) -> SetupReport:
        return setup.check_setup(self.issues, self.project, self.names)

    def work_types(self) -> WorkTypes:
        try:
            names = work_type_names_of(enabled_type_names(self.project.user_issue_types()))
        except GitHubError:  # no `read:user` scope: the names the newest issues use
            names = work_type_names(self.issues.list_issues(state="all", limit=100))
        return WorkTypes(*names)

    # ---------- reads ----------

    def _items(self) -> Items:
        return Items(self.code, self.names, card_statuses(self.project))

    def _parent(self, issue: dict) -> int | None:
        return reads.parent_number(self.issues, issue)

    def _listed(self) -> list[dict]:
        """Every issue that is a Brigade item, in number order."""
        return [issue for issue in reads.all_issues(self.issues) if has_usable_type(issue)]

    def _issue(self, key: str) -> dict | None:
        return reads.find_issue(self.issues, number_of(key, self.code))

    def read_story(self, key: str) -> Story:
        return story.read_story(self.issues, self._items(), key)

    def read_backlog(self, limit: int = reads.MAX_ISSUES) -> tuple[BacklogItem, ...]:
        found = [issue for issue in reads.all_issues(self.issues, limit) if has_usable_type(issue)]
        items = self._items()
        return tuple(items.backlog_item(issue, self._parent(issue)) for issue in found)

    def read_item(self, key: str) -> BacklogItem | None:
        issue = self._issue(key)
        return None if issue is None else self._items().backlog_item(issue, self._parent(issue))

    def get_item(self, key: str) -> Issue | None:
        issue = self._issue(key)
        return None if issue is None else self._items().issue(issue, self._parent(issue))

    def _matching(self, keep, limit: int) -> list[Issue]:
        found = [issue for issue in self._listed() if keep(issue)][:limit]
        items = self._items()
        return [items.issue(issue, self._parent(issue)) for issue in found]

    def list_epics(self, limit: int = 100) -> list[Issue]:
        return self._matching(lambda issue: kind_of_issue(issue) == "epic", limit)

    def search(self, text: str, limit: int = 50) -> list[Issue]:
        """Issues whose title or body holds `text`, without regard to case, in key order."""
        wanted = text.strip().lower()

        def holds(issue: dict) -> bool:
            return wanted in f"{issue.get('title') or ''}\n{body_text(issue)}".lower()

        return self._matching(holds, limit)

    def children(self, key: str, limit: int = 100) -> list[Issue]:
        number = number_of(key, self.code)
        if reads.find_issue(self.issues, number) is None:
            return []
        subs = [issue for issue in reads.sub_issues(self.issues, number) if has_usable_type(issue)]
        found = sorted(subs, key=lambda issue: issue["number"])
        items = self._items()
        return [items.issue(issue, number) for issue in found[:limit]]

    def board_items(self) -> list[BoardItem]:
        found = self._listed()
        items = self._items()
        return [items.board_item(issue, self._parent(issue)) for issue in found]

    def expected_text(self, text: str) -> str:
        """GitHub keeps a body as it is written; it reads back with plain line ends, trimmed."""
        return text.replace("\r\n", "\n").strip()

    # ---------- writes ----------

    def create_item(
        self,
        kind: str,
        summary: str,
        text: str,
        parent: str | None = None,
        labels: Sequence[str] = (),
        priority: str | None = None,
    ) -> str:
        """Create the issue, or finish one made before a crash. GitHub has no priority:
        `priority` is kept in the body, hidden."""
        issue_type = type_name(kind, self.work_types)
        return self._writes.create(kind, issue_type, summary, text, parent, labels, priority)

    def prepare_edit(
        self,
        item: BacklogItem,
        replacements: Sequence[tuple[str, str]],
        add_criteria: Sequence[str] = (),
    ) -> PreparedEdit:
        """`native` is the whole new body, with Brigade's hidden lines kept."""
        text, native = body.edited(item.native, replacements, add_criteria)
        return PreparedEdit(text, native)

    def apply_edit(self, key: str, summary: str | None, prepared: PreparedEdit | None) -> None:
        self._writes.edit(key, summary, prepared.native if prepared is not None else None)

    def add_blocked_by(self, blocker: str, blocked: str) -> None:
        self._links.add_blocked_by(number_of(blocker, self.code), number_of(blocked, self.code))

    def add_comment(self, key: str, text: str) -> None:
        self._links.add_comment(number_of(key, self.code), text)

    def edit_labels(self, key: str, add: Sequence[str], remove: Sequence[str]) -> None:
        self._links.edit_labels(number_of(key, self.code), add, remove)

    # ---------- statuses ----------

    def read_state(self, key: str) -> ItemState | None:
        return self._status.state(number_of(key, self.code))

    def known_statuses(self) -> set[str]:
        """The board's Status options; raises TrackerError when the board cannot be read."""
        return self._status.known()

    def move(
        self, key: str, meaning: str, current: str | None = None, via: str | None = None
    ) -> None:
        """A board lets a card go from any column to any other, so `current` and `via` (Jira's
        way round a workflow) are not needed and are ignored. Done also closes the issue."""
        self._status.move(number_of(key, self.code), self.names.name(meaning), meaning == DONE)
