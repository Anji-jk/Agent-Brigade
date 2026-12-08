"""The Orchestrator's lists with two projects: one project at a time, or all of them."""

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from core.db import get_session
from core.db.models import Project, StoryRun, SubTask, TrackerItem
from tests.backend.test_app import make_settings
from tests.doubles.projects import add_project
from tests.pipeline.workspace.repo import make_repo


def built_run(session, project_id, story_key, run_id):
    for key, kind in ((story_key, "story"), (story_key + "1", "sub-task")):
        session.add(TrackerItem(key=key, project_id=project_id, type=kind, summary=key))
    session.flush()
    run = StoryRun(project_id=project_id, story_key=story_key, run_id=run_id, status="approved")
    session.add(run)
    session.flush()
    session.add(
        SubTask(story_run_id=run.id, project_id=project_id, key=story_key + "1", status="done")
    )


@pytest.fixture
def world(tmp_path):
    folder_a, folder_b = make_repo(tmp_path / "A"), make_repo(tmp_path / "B")
    app = create_app(make_settings(tmp_path, repository="", project_path=folder_a))
    with TestClient(app) as client:
        with get_session(app.state.engine) as session:
            a = session.query(Project).one().id
            b = add_project(session, "B", folder_b, "BB").id
            built_run(session, a, "SMT-61", "SMT-61-20260101-aaaa")
            built_run(session, b, "BB-2", "BB-2-20260101-bbbb")
        yield client, a, b, folder_b


def test_the_overview_of_one_project_counts_only_its_runs(world):
    client, a, b, _ = world
    for project in (a, b):
        body = client.get(f"/api/orchestrator/overview?project={project}").json()
        assert body["runs"]["total"] == 1 and body["tasks"]["planned"] == 1
    assert client.get("/api/orchestrator/overview?project=all").json()["runs"]["total"] == 2
    page = client.get(f"/api/orchestrator/overview/runs?project={b}").json()
    (row,) = page["items"]  # the id lets the page switch to a row's project before opening it
    assert (row["story_key"], row["project"], row["project_id"]) == ("BB-2", "B", b)


def test_all_projects_survives_a_missing_folder(world, tmp_path):
    client, _, _, folder_b = world
    folder_b.rename(tmp_path / "gone")
    answer = client.get("/api/orchestrator/overview/runs?project=all")
    assert answer.status_code == 200, answer.text
    rows = {row["project"]: row for row in answer.json()["items"]}
    assert set(rows) == {"A", "B"}
    assert (rows["B"]["state"], rows["B"]["planned_from"]) == ("stopped", "database")
    assert client.get("/api/orchestrator/overview?project=all").status_code == 200


def test_the_story_list_is_the_chosen_projects(world):
    client, _, b, _ = world
    answer = client.get(f"/api/orchestrator/stories?project={b}")
    assert answer.status_code == 200, answer.text
    assert [line["key"] for line in answer.json()] == ["BB-2"]


@pytest.mark.parametrize("path", ["overview", "overview/runs", "stories"])
def test_with_two_projects_one_has_to_be_chosen(world, path):
    client, *_ = world
    answer = client.get(f"/api/orchestrator/{path}")
    assert answer.status_code == 400 and "Choose a project" in answer.text
    assert client.get(f"/api/orchestrator/{path}?project=99").status_code == 404
    assert client.get(f"/api/orchestrator/{path}?project=junk").status_code in (400, 422)
