from datetime import UTC, datetime

import pytest
from sqlalchemy import select

from core.db import get_session, init_db, make_engine
from core.db.models import Project, TrackerItem
from core.db.repositories.tracker_items import BoardItem
from core.trackers.sync import SyncError, sync_board

NOW = datetime(2026, 11, 12, 6, 0, tzinfo=UTC)
ITEMS = [
    BoardItem("SMT-2", "epic", "Profile"),
    BoardItem("SMT-10", "story", "Export", "To Do", "SMT-2"),
    BoardItem("SMT-11", "sub-task", "Formatter", "To Do", "SMT-10"),
]


@pytest.fixture
def engine(tmp_path):
    engine = init_db(make_engine(tmp_path / "brigade.db"))
    yield engine
    engine.dispose()


@pytest.fixture
def project_id(engine):
    with get_session(engine) as s:
        project = Project(name="Skill Matrix", local_path="C:/sm", base_branch="main")
        s.add(project)
        s.flush()
        return project.id


def test_sync_writes_the_board_and_counts_kinds(engine, project_id):
    with get_session(engine) as s:
        result = sync_board(s, project_id, ITEMS, "SMT", now=lambda: NOW)
    assert (result.epics, result.stories, result.subtasks) == (1, 1, 1)
    assert result.synced_at == datetime(2026, 11, 12, 6, 0)
    assert result.describe() == (
        "Synced SMT: 1 epics, 1 stories, 1 sub-tasks (3 added, 0 updated, 0 unchanged, 0 removed)."
    )
    with get_session(engine) as s:
        assert set(s.scalars(select(TrackerItem.key))) == {"SMT-2", "SMT-10", "SMT-11"}


def test_syncing_again_replaces_the_board(engine, project_id):
    with get_session(engine) as s:
        sync_board(s, project_id, ITEMS, "SMT")
    with get_session(engine) as s:
        result = sync_board(s, project_id, ITEMS[:1], "SMT")
    assert result.counts.removed == 2
    with get_session(engine) as s:
        assert set(s.scalars(select(TrackerItem.key))) == {"SMT-2"}


def test_an_empty_space_is_refused_and_nothing_is_written(engine, project_id):
    with pytest.raises(SyncError, match="no space to sync"):
        with get_session(engine) as s:
            sync_board(s, project_id, ITEMS, "")
    with get_session(engine) as s:
        assert list(s.scalars(select(TrackerItem))) == []
