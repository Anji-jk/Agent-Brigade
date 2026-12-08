import re
from datetime import UTC, datetime
from pathlib import Path

import pytest
from sqlalchemy import text

from core.db import get_session, init_db, make_engine
from core.db.models import StoryRun, SubTask, TrackerItem
from core.db.repositories import attempt_rows
from tests.doubles.projects import add_project

NOW = datetime(2026, 12, 8, tzinfo=UTC)
ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture
def engine(tmp_path):
    engine = init_db(make_engine(tmp_path / "brigade.db"))
    yield engine
    engine.dispose()


def stored(session, query):
    return [row[0] for row in session.execute(text(query))]


def a_task(session, tmp_path):
    project = add_project(session, "A", tmp_path / "a", "AA")
    session.add(TrackerItem(key="AA-1", project_id=project.id, type="story", summary="s"))
    session.flush()
    run = StoryRun(project_id=project.id, story_key="AA-1", run_id="AA-1-x", status="approved")
    session.add(run)
    session.flush()
    task = SubTask(project_id=project.id, story_run_id=run.id, key="AA-1", status="queued")
    session.add(task)
    session.flush()
    return project, task


def test_the_database_holds_readable_ids(engine, tmp_path):
    with get_session(engine) as session:
        project, task = a_task(session, tmp_path)
        assert (project.id, task.id) == (1, 1)
        assert stored(session, "SELECT id FROM projects") == ["PRO-1"]
        assert stored(session, "SELECT id FROM sub_tasks") == ["TSK-1"]
        assert stored(session, "SELECT story_run_id FROM sub_tasks") == ["RUN-1"]
        assert stored(session, "SELECT project_id FROM tracker_items") == ["PRO-1"]
        assert session.get(SubTask, 1) is task


def test_a_deleted_number_is_not_used_again(engine, tmp_path):
    with get_session(engine) as session:
        first = add_project(session, "A", tmp_path / "a", "AA")
        session.delete(first)
        session.flush()
        assert add_project(session, "B", tmp_path / "b", "BB").id == 2


def test_the_tenth_row_comes_after_the_second(engine, tmp_path):
    with get_session(engine) as session:
        _, task = a_task(session, tmp_path)
        for _ in range(12):
            attempt = attempt_rows.start_attempt(session, task, 1, "b", "w", NOW)
        assert attempt.id == 12
        assert attempt_rows.attempt_of(session, task, 1).id == 12
        for number in range(12):
            attempt_rows.start_agent_run(session, attempt, "builder", "m", "low", str(number), NOW)
        assert [a.id for a in attempt_rows.agent_runs_of(session, 12)] == list(range(1, 13))


def test_no_query_orders_by_an_id_as_text():
    bare = re.compile(r"order_by\((?:[^()]|\([^()]*\))*?(?<!in_id_order\()\b[A-Z]\w+\.id\b")
    found = [
        str(path.relative_to(ROOT))
        for folder in ("core", "backend", "pipeline")
        for path in (ROOT / folder).rglob("*.py")
        if bare.search(path.read_text(encoding="utf-8"))
    ]
    assert found == []
