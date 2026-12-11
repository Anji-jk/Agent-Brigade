"""The Jira adapter: the tracker contract (core/trackers/contract.py) over one Jira space.

It only calls the Jira code next to it. Jira's description format (ADF) is built and parsed
here and in those modules, never by a caller: text goes in and out as plain text, and an edit's
document travels inside `PreparedEdit.native`.
"""

from collections.abc import Sequence

from core.db.repositories.tracker_items import BoardItem
from core.trackers.contract import ItemState, PreparedEdit, SetupReport, WorkTypes
from core.trackers.errors import NO_DESCRIPTION, EditRefused, TrackerError
from core.trackers.jira import adf_edit, backlog, setup, story, sync
from core.trackers.jira.adf import adf_to_text, text_to_adf
from core.trackers.jira.client import JiraClient
from core.trackers.jira.errors import JiraError
from core.trackers.jira.jql import quote_jql
from core.trackers.jira.moves import move_to
from core.trackers.keys import STORY_KEY
from core.trackers.models import BacklogItem, Issue, Story
from core.trackers.names import StatusNames

EPIC_TYPE = "Epic"
CHILD_FIELDS = ["summary", "issuetype", "parent", "status"]


class JiraTracker:
    """One Jira space. `names` are the space's names for the five status meanings."""

    name = setup.NAME

    def __init__(self, client: JiraClient, space: str, names: StatusNames) -> None:
        self.client, self.space, self.names = client, space, names

    def close(self) -> None:
        self.client.close()

    def browse_url(self, key: str) -> str:
        return self.client.browse_url(key)

    def check_setup(self) -> SetupReport:
        return setup.check_setup(self.client, self.space, self.names)

    def work_types(self) -> WorkTypes:
        return setup.work_types_of(self.client.project(self.space), self.space)

    # ---------- reads ----------

    def read_story(self, key: str) -> Story:
        return story.read_story(self.client, key, self.space or None, self.names.done)

    def read_backlog(self, limit: int = backlog.MAX_ITEMS) -> tuple[BacklogItem, ...]:
        return backlog.read_backlog(self.client, self.space, limit)

    def read_item(self, key: str) -> BacklogItem | None:
        raw = self.client.issue_raw(key, story.ITEM_FIELDS)
        return backlog.backlog_item(raw) if raw else None

    def get_item(self, key: str) -> Issue | None:
        return self.client.issue(key)

    def list_epics(self, limit: int = 100) -> list[Issue]:
        return self.client.epics(self.space, limit)

    def search(self, text: str, limit: int = 50) -> list[Issue]:
        jql = f"project = {quote_jql(self.space)} AND text ~ {quote_jql(text)} ORDER BY key ASC"
        return self.client.search(jql, limit)

    def children(self, key: str, limit: int = 100) -> list[Issue]:
        if not STORY_KEY.fullmatch(key):
            raise TrackerError(f"{key} is not a Jira key such as SMT-9.")
        # key is checked above, so it is safe to put in the query unquoted
        jql = f"project = {quote_jql(self.space)} AND parent = {key} ORDER BY key ASC"
        return self.client.search(jql, limit, CHILD_FIELDS)

    def board_items(self) -> list[BoardItem]:
        return sync.board_items(self.client, self.space)

    def read_state(self, key: str) -> ItemState | None:
        raw = self.client.issue_raw(key, ["status", "labels"])
        if raw is None:
            return None
        fields = raw.get("fields") or {}
        status = str((fields.get("status") or {}).get("name") or "")
        return ItemState(status, tuple(str(x) for x in fields.get("labels") or []))

    def known_statuses(self) -> set[str]:
        try:
            return self.client.status_names(self.space)
        except JiraError as exc:
            if exc.status is None:
                raise  # Jira cannot be reached: not the same as a list it will not give
            return set()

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
        return self.client.create_issue(
            self.space,
            self._type_name(kind),
            summary,
            text,
            parent=parent,
            labels=list(labels),
            priority=priority,
        )

    def _type_name(self, kind: str) -> str:
        if kind == "epic":
            return EPIC_TYPE
        types = self.work_types()
        if kind == "story":
            return types.story
        if kind == "sub-task":
            return types.sub_task
        raise ValueError(f"Unknown kind of work item: {kind!r}.")

    def expected_text(self, text: str) -> str:
        return adf_to_text(text_to_adf(text)).strip()

    def prepare_edit(
        self,
        item: BacklogItem,
        replacements: Sequence[tuple[str, str]],
        add_criteria: Sequence[str] = (),
    ) -> PreparedEdit:
        if item.native is None:
            raise EditRefused(NO_DESCRIPTION)
        document = item.native
        for find, replace in replacements:
            document = adf_edit.replace_text(document, find, replace)
        if add_criteria:
            document = adf_edit.add_criteria(document, list(add_criteria))
        return PreparedEdit(adf_to_text(document).strip(), document)

    def apply_edit(self, key: str, summary: str | None, prepared: PreparedEdit | None) -> None:
        document = prepared.native if prepared is not None else None
        self.client.edit_issue(key, summary=summary, description=document)

    def add_blocked_by(self, blocker: str, blocked: str) -> None:
        self.client.add_blocks_link(blocker, blocked)

    def move(
        self, key: str, meaning: str, current: str | None = None, via: str | None = None
    ) -> None:
        through = self.names.name(via) if via else None
        move_to(self.client, key, self.names.name(meaning), via=through, current=current)

    def add_comment(self, key: str, text: str) -> None:
        self.client.add_comment(key, text)

    def edit_labels(self, key: str, add: Sequence[str], remove: Sequence[str]) -> None:
        self.client.edit_labels(key, list(add), list(remove))
