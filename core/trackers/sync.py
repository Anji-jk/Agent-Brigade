"""Sync a board into tracker_items: the database half, the same for every tracker.

Only the board's shape is copied: key, type, parent, summary and status. Descriptions,
acceptance criteria and links are read live from the tracker when a story is checked or
planned, so a fix made there is seen without another sync.
"""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from core.db.repositories.tracker_items import BoardItem, SyncCounts, replace_board
from core.trackers.errors import TrackerError


class SyncError(TrackerError):
    """The sync was refused before anything was written."""


@dataclass(frozen=True)
class SyncResult:
    space: str
    epics: int
    stories: int
    subtasks: int
    counts: SyncCounts
    synced_at: datetime

    def describe(self) -> str:
        return (
            f"Synced {self.space}: {self.epics} epics, {self.stories} stories, "
            f"{self.subtasks} sub-tasks ({self.counts.describe()})."
        )


def sync_board(
    session: Session,
    project_id: int,
    items: list[BoardItem],
    space: str,
    now: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> SyncResult:
    """Replace the project's tracker_items with `items` in one transaction.

    The tracker is read completely before this is called, so a tracker error changes nothing.
    """
    if not space:
        raise SyncError("This project has no tracker key: no space to sync.")
    stamp = now().replace(tzinfo=None)  # the database keeps UTC without a zone
    counts = replace_board(session, project_id, items, stamp)
    kinds = [item.type for item in items]
    return SyncResult(
        space,
        kinds.count("epic"),
        kinds.count("story"),
        kinds.count("sub-task"),
        counts,
        stamp,
    )
