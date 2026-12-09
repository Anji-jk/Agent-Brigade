"""GET /projects/{id}/setup-check: the tracker's setup report, as the Projects page shows it."""

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from core.trackers.factory import tracker_for
from core.trackers.names import StatusNames
from tests.backend.projects.test_projects_api import body
from tests.backend.test_app import make_settings
from tests.doubles.github import FakeGitHub
from tests.pipeline.workspace.repo import make_repo


def start(tmp_path, factory, **settings):
    env = make_repo(tmp_path / "sm", "development")
    config = make_settings(
        tmp_path, project_path=env, jira_project_key="SM", worktree_root=tmp_path / "wt", **settings
    )
    return TestClient(create_app(config, tracker_factory=factory))


def add_github(client, tmp_path) -> int:
    sent = body(make_repo(tmp_path / "pay"), tracker="github", repository="org/pay", board_number=4)
    made = client.post("/api/projects", json=sent)
    assert made.status_code == 201, made.text
    return made.json()["id"]


def on(fake: FakeGitHub):
    """A tracker factory: the GitHub adapter over `fake`, with the project's status names."""
    return lambda settings: fake.tracker(names=StatusNames.from_settings(settings))


@pytest.fixture
def board():
    return (
        FakeGitHub()
        .add(1, "epic", "Accounts")
        .add(2, "story", "Sign in", parent=1)
        .add(3, "sub-task", "Form", parent=2)
    )


def test_setup_check_endpoint_returns_checks(tmp_path, board):
    with start(tmp_path, on(board)) as client:
        project_id = add_github(client, tmp_path)
        answer = client.get(f"/api/projects/{project_id}/setup-check")
    assert answer.status_code == 200, answer.text
    out = answer.json()
    assert (out["tracker"], out["ready"]) == ("github", True)
    assert out["checks"] and all(set(c) == {"ok", "what", "fix", "url"} for c in out["checks"])
    assert all(method == "GET" for method, _ in board.requests)


def test_a_report_that_is_not_ready_says_what_to_fix(tmp_path, board):
    board.statuses = ["To Do", "Done"]
    with start(tmp_path, on(board)) as client:
        out = client.get(f"/api/projects/{add_github(client, tmp_path)}/setup-check").json()
    assert out["ready"] is False
    (status,) = [c for c in out["checks"] if c["ok"] is False]
    assert "In Progress, In Review, Error" in status["fix"]


def test_an_unknown_project_is_not_found(tmp_path, board):
    with start(tmp_path, on(board)) as client:
        answer = client.get("/api/projects/999/setup-check")
    assert answer.status_code == 404
    assert "999" in answer.json()["detail"]


def test_a_tracker_that_cannot_be_built_is_one_failing_check(tmp_path):
    with start(tmp_path, tracker_for, github_token="") as client:
        answer = client.get(f"/api/projects/{add_github(client, tmp_path)}/setup-check")
    assert answer.status_code == 200, answer.text
    out = answer.json()
    assert (out["tracker"], out["ready"]) == ("github", False)
    (only,) = out["checks"]
    assert only["ok"] is False and "BRIGADE_GITHUB_TOKEN" in only["what"]
    assert only["fix"]
