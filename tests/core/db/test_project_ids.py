from datetime import UTC, datetime

import pytest
from sqlalchemy import select

from core.db import get_session, init_db, make_engine
from core.db.models import (
    AgentRun,
    Attempt,
    BudgetReservation,
    ChatSession,
    Check,
    Merge,
    PublishRecord,
    StoryRun,
    SubTask,
    TrackerItem,
)
from core.db.repositories import attempt_rows, merge_rows
from tests.doubles.projects import add_project

NOW = datetime(2026, 12, 8, tzinfo=UTC)
BUILD_TABLES = (SubTask, Attempt, AgentRun, Check, Merge)


@pytest.fixture
def engine(tmp_path):
    engine = init_db(make_engine(tmp_path / "brigade.db"))
    yield engine
    engine.dispose()


def story_of_b(session, tmp_path):
    """Two projects; a run of a story of the second."""
    add_project(session, "A", tmp_path / "a", "AA")
    b = add_project(session, "B", tmp_path / "b", "BB")
    for key in ("BB-1", "BB-2"):
        session.add(TrackerItem(key=key, project_id=b.id, type="story", summary="s"))
        session.flush()
    run = StoryRun(project_id=b.id, story_key="BB-1", run_id="BB-1-x", status="approved")
    session.add(run)
    session.flush()
    return b, run


def ids(session, model):
    return set(session.scalars(select(model.project_id)))


def test_new_build_rows_carry_the_project(engine, tmp_path):
    with get_session(engine) as session:
        project, run = story_of_b(session, tmp_path)
        task = attempt_rows.sub_task_row(session, run.id, "BB-2", None, [])
        attempt = attempt_rows.start_attempt(session, task, 1, "branch", "folder", NOW)
        attempt_rows.start_agent_run(session, attempt, "builder", "m", "low", "sid", NOW)
        attempt_rows.record_checks(session, attempt, task, [("verify", True, "ok")])
        attempt_rows.record_checks_after_tests(session, attempt, [(True, "ok")])
        merge_rows.record_merge(
            session, attempt, task, kind="real", commit="abc", tests_passed=True, now=NOW
        )
        for model in BUILD_TABLES:
            assert ids(session, model) == {project.id}, model.__name__


def test_old_rows_are_filled_when_the_database_opens(engine, tmp_path):
    with get_session(engine) as session:
        project, run = story_of_b(session, tmp_path)
        chat = ChatSession(project_id=project.id, claude_session_id="s")
        task = SubTask(story_run_id=run.id, key="BB-2", status="done")
        session.add_all([chat, task])
        session.flush()
        attempt = Attempt(sub_task_id=task.id, number=1)
        session.add(attempt)
        session.flush()
        agent = AgentRun(attempt_id=attempt.id, role="builder")
        session.add(agent)
        session.flush()
        session.add_all(
            [
                Check(attempt_id=attempt.id, kind="verify", passed=True),
                Merge(attempt_id=attempt.id, kind="real"),
                PublishRecord(chat_session_id=chat.id),
                BudgetReservation(story_run_id=run.id, agent_run_id=agent.id, amount=1),
            ]
        )
        project_id = project.id
    init_db(engine)
    with get_session(engine) as session:
        for model in (*BUILD_TABLES, PublishRecord, BudgetReservation):
            assert ids(session, model) == {project_id}, model.__name__
