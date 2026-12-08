"""Planning with two projects: the dropdown's id picks the board, the story key the project."""

import pytest
from fastapi.testclient import TestClient

from core.db import get_session
from tests.backend.story_planning.test_planning_api import make_world
from tests.doubles.projects import add_project
from tests.pipeline.planning.ready.test_readiness import ready_project


@pytest.fixture
def world(tmp_path):
    app, _, _, jira, _ = make_world(tmp_path)
    (tmp_path / "b").mkdir()
    folder = ready_project(tmp_path / "b")
    jira.add("BB-1", "epic", "Payslips").add("BB-2", "story", "Send", parent="BB-1")
    jira.add("BB-3", "sub-task", "Mail it", parent="BB-2", description="Acceptance Criteria\n- ok")
    with TestClient(app) as client:
        with get_session(app.state.engine) as session:
            other = add_project(session, "Payroll", folder, "BB").id
        yield client, other, folder, jira


def spaces_read(jira):
    return {
        body["jql"].split('project = "')[1].split('"')[0]
        for _, _, body in jira.requests
        if body and 'project = "' in body.get("jql", "")
    }


def test_sync_and_tree_are_of_the_chosen_project(world):
    client, other, _, jira = world
    jira.requests.clear()
    assert client.post(f"/api/tracker/sync?project={other}").status_code == 200
    assert spaces_read(jira) == {"BB"}
    tree = client.get(f"/api/tracker/tree?project={other}").json()
    assert tree["space"] == "BB" and [e["key"] for e in tree["epics"]] == ["BB-1"]


def test_with_two_projects_a_board_needs_a_choice(world):
    client, *_ = world
    answer = client.get("/api/tracker/tree")
    assert answer.status_code == 400 and "Choose a project" in answer.text
    assert client.get("/api/tracker/tree?project=99").status_code == 404


def test_a_story_key_picks_its_project(world):
    client, other, folder, _ = world
    client.post(f"/api/tracker/sync?project={other}")
    checks = client.post("/api/stories/BB-2/checks")
    assert checks.status_code == 200, checks.text
    assert checks.json()["folder"] == str(folder)
    assert client.get("/api/stories/BB-2/runs").json() == []


def test_a_key_of_no_project_is_not_found(world):
    client, *_ = world
    assert client.post("/api/stories/ZZ-1/checks").status_code == 404
