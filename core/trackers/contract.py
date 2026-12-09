"""The tracker contract: what Brigade asks of a tracker, in its own words.

One adapter per tracker (Jira, GitHub) is bound to one project and does all of this. Text
crosses as plain text, statuses as the five meanings of core.trackers.names, and failures as
TrackerError. What a tracker keeps in its own format (Jira's ADF) stays inside its adapter,
carried through only as `BacklogItem.native` and `PreparedEdit.native`.
"""

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable

from core.db.repositories.tracker_items import BoardItem
from core.trackers.models import BacklogItem, Issue, Story


@dataclass(frozen=True)
class SetupCheck:
    """One thing the setup needs. ok: True good, False missing (blocks), None a warning."""

    ok: bool | None
    what: str
    fix: str = ""
    url: str = ""


@dataclass(frozen=True)
class SetupReport:
    tracker: str
    checks: tuple[SetupCheck, ...]

    @property
    def ready(self) -> bool:
        """Nothing is missing; warnings do not count."""
        return not any(check.ok is False for check in self.checks)


@dataclass(frozen=True)
class ItemState:
    """Where an item is now: its status name and labels."""

    status: str
    labels: tuple[str, ...]


@dataclass(frozen=True)
class WorkTypes:
    """The names the project uses for a story and a sub-task."""

    story: str
    sub_task: str


@dataclass(frozen=True)
class PreparedEdit:
    """A changed description: as text, and as the tracker keeps it."""

    text: str
    native: Any = field(compare=False, hash=False)


@runtime_checkable
class Tracker(Protocol):
    """One project's tracker. Keys are the project's own, such as SMT-12."""

    name: str

    def close(self) -> None: ...

    def browse_url(self, key: str) -> str: ...

    def check_setup(self) -> SetupReport: ...

    def work_types(self) -> WorkTypes: ...

    def read_story(self, key: str) -> Story: ...

    def read_backlog(self, limit: int = 5000) -> tuple[BacklogItem, ...]: ...

    def read_item(self, key: str) -> BacklogItem | None: ...

    def get_item(self, key: str) -> Issue | None: ...

    def list_epics(self, limit: int = 100) -> list[Issue]: ...

    def search(self, text: str, limit: int = 50) -> list[Issue]: ...

    def children(self, key: str, limit: int = 100) -> list[Issue]:
        """The items directly under `key` (an epic's stories, a story's sub-tasks), in key order."""
        ...

    def board_items(self) -> list[BoardItem]: ...

    def create_item(
        self,
        kind: str,
        summary: str,
        text: str,
        parent: str | None = None,
        labels: Sequence[str] = (),
        priority: str | None = None,
    ) -> str:
        """Create an epic, story or sub-task (`kind`) and return its key."""
        ...

    def expected_text(self, text: str) -> str:
        """`text` as the tracker will read it back once it is written."""
        ...

    def prepare_edit(
        self,
        item: BacklogItem,
        replacements: Sequence[tuple[str, str]],
        add_criteria: Sequence[str] = (),
    ) -> PreparedEdit:
        """The item's text after the edits, writing nothing. Raises EditRefused."""
        ...

    def apply_edit(self, key: str, summary: str | None, prepared: PreparedEdit | None) -> None:
        """Write a new summary and/or a prepared text; None leaves that part as it is."""
        ...

    def add_blocked_by(self, blocker: str, blocked: str) -> None: ...

    def read_state(self, key: str) -> ItemState | None: ...

    def known_statuses(self) -> set[str]:
        """Every status name the project has; empty: the list cannot be read, try each move."""
        ...

    def move(
        self, key: str, meaning: str, current: str | None = None, via: str | None = None
    ) -> None:
        """Move `key` to the status of `meaning`, through `via` (a meaning) if need be.

        `current` is the status name `key` is in now: a way through `via` that turns out closed
        puts it back there. Raises TrackerError when there is no way."""
        ...

    def add_comment(self, key: str, text: str) -> None: ...

    def edit_labels(self, key: str, add: Sequence[str], remove: Sequence[str]) -> None: ...
