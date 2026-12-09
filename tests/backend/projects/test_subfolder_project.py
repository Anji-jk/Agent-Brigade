"""BRIGADE_PROJECT_PATH may name a folder inside a repository: that project stays editable."""

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from tests.backend.projects.test_projects_api import body, give_a_run
from tests.backend.test_app import make_settings
from tests.pipeline.workspace.repo import make_repo


@pytest.fixture
def world(tmp_path):
    repo = make_repo(tmp_path / "sm", "development")
    (repo / "app").mkdir()
    settings = make_settings(tmp_path, project_path=repo / "app", jira_project_key="SM")
    with TestClient(create_app(settings)) as client:
        (first,) = client.get("/api/projects").json()
        give_a_run(client, first["id"], "SM-1")
        yield client, first, repo


def test_it_can_be_saved_with_the_folder_as_shown(world):
    client, first, _ = world
    answer = client.put(
        f"/api/projects/{first['id']}",
        json=body(first["local_path"], name="Renamed", tracker_key="SM", base_branch="development"),
    )
    assert answer.status_code == 200, answer.text
    assert answer.json()["name"] == "Renamed"


def test_no_other_project_may_take_its_repository(world):
    client, _, repo = world
    answer = client.post("/api/projects", json=body(repo, base_branch="development"))
    assert answer.status_code == 409 and "already belongs" in answer.text
