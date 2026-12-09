from fastapi.testclient import TestClient

from core.db import get_session
from core.db.repositories.tracker_items import board
from tests.backend.story_planning.test_planning_api import make_world


def test_a_tracker_error_during_sync_leaves_the_board_as_it_was(tmp_path):
    app, _, config, jira, _ = make_world(tmp_path)
    with TestClient(app) as client:
        assert client.post("/api/tracker/sync").status_code == 200
        with get_session(app.state.engine) as session:
            before = [(row.key, row.status, row.summary) for row in board(session, 1)]
        assert before
        jira.down = True
        jira.add("SMT-61", "sub-task", "Added later", "SMT-56")
        response = client.post("/api/tracker/sync")
        with get_session(app.state.engine) as session:
            after = [(row.key, row.status, row.summary) for row in board(session, 1)]
    assert response.status_code == 502
    assert after == before
