"""An older database can hold two rows for one folder (.env was renamed between starts)."""

from fastapi.testclient import TestClient

from backend.main import create_app
from core.db import get_session
from tests.backend.projects.test_projects_api import body
from tests.backend.test_app import make_settings
from tests.doubles.projects import add_project
from tests.pipeline.workspace.repo import make_repo


def test_such_a_project_can_be_saved_but_no_new_one_may_join(tmp_path):
    repo = make_repo(tmp_path / "sm", "development")
    settings = make_settings(tmp_path, project_path=repo, jira_project_key="SM")
    with TestClient(create_app(settings)) as client:
        (current,) = client.get("/api/projects").json()
        with get_session(client.app.state.engine) as session:
            add_project(session, "Old name", repo, None)
        saved = client.put(
            f"/api/projects/{current['id']}",
            json=body(repo, name="Renamed", tracker_key="SM", base_branch="development"),
        )
        assert saved.status_code == 200, saved.text
        new = client.post("/api/projects", json=body(repo, base_branch="development"))
        assert new.status_code == 409 and "already belongs" in new.text
