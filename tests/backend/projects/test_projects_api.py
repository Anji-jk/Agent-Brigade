"""Adding and editing projects: what is accepted, what is refused, and why."""

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from core.db import get_session
from core.db.models import StoryRun, TrackerItem
from tests.backend.test_app import make_settings
from tests.pipeline.workspace.repo import git, make_repo


@pytest.fixture
def world(tmp_path):
    env = make_repo(tmp_path / "sm", "development")
    settings = make_settings(
        tmp_path, project_path=env, jira_project_key="SM", worktree_root=tmp_path / "wt"
    )
    with TestClient(create_app(settings)) as client:
        yield client, tmp_path


def body(folder, **changes):
    values = {
        "name": "Payroll",
        "local_path": str(folder),
        "base_branch": "main",
        "tracker_key": "PAY",
    }
    return {**values, **changes}


def add(client, tmp_path, **changes):
    return client.post("/api/projects", json=body(make_repo(tmp_path / "pay"), **changes))


def give_a_run(client, project_id, key):
    with get_session(client.app.state.engine) as session:
        session.add(TrackerItem(key=key, project_id=project_id, type="story", summary="s"))
        session.flush()
        session.add(
            StoryRun(project_id=project_id, story_key=key, run_id=f"{key}-x", status="approved")
        )


def test_add_a_second_project(world):
    client, tmp_path = world
    made = add(client, tmp_path, tracker_key="pay", max_parallel=2, status_done="Closed")
    assert made.status_code == 201, made.text
    out = made.json()
    assert (out["tracker_key"], out["max_parallel"], out["status_done"]) == ("PAY", 2, "Closed")
    assert out["max_retries"] is None
    assert [p["name"] for p in client.get("/api/projects").json()] == [
        "Payroll",
        "Skill-Matrix-Testing",
    ]


def test_edit_keeps_the_repository_the_form_does_not_send(world):
    client, tmp_path = world
    made = add(client, tmp_path, repository="org/pay").json()
    sent = body(made["local_path"], name="Payroll 2", status_done=" ")
    changed = client.put(f"/api/projects/{made['id']}", json=sent)
    assert changed.status_code == 200, changed.text
    out = changed.json()
    assert (out["name"], out["repository"], out["status_done"]) == ("Payroll 2", "org/pay", None)


@pytest.mark.parametrize(
    ("changes", "status", "words"),
    [
        ({"local_path": "no-such-folder"}, 400, "not a folder"),
        ({"base_branch": "nope"}, 400, "nope"),
        ({"tracker_key": "1X"}, 400, "Jira key"),
        ({"docs_dir": "../x"}, 400, "inside the project"),
        ({"max_parallel": 9}, 422, "max_parallel"),
        ({"tracker_key": "SM"}, 409, "already"),
        ({"name": "Skill-Matrix-Testing"}, 409, "already"),
    ],
)
def test_what_is_refused(world, changes, status, words):
    client, tmp_path = world
    answer = add(client, tmp_path, **changes)
    assert answer.status_code == status and words in answer.text, answer.text
    assert len(client.get("/api/projects").json()) == 1


def test_a_folder_that_is_not_a_repository_is_refused(world):
    client, tmp_path = world
    (tmp_path / "plain").mkdir()
    answer = client.post("/api/projects", json=body(tmp_path / "plain"))
    assert answer.status_code == 400 and "Git repository" in answer.text


def test_two_projects_cannot_share_a_folder(world):
    client, tmp_path = world
    answer = client.post("/api/projects", json=body(tmp_path / "sm", base_branch="development"))
    assert answer.status_code == 409 and "folder" in answer.text


def test_the_key_and_folder_are_locked_once_there_is_a_run(world):
    client, tmp_path = world
    made = add(client, tmp_path).json()
    give_a_run(client, made["id"], "PAY-1")
    url = f"/api/projects/{made['id']}"
    key = client.put(url, json=body(made["local_path"], tracker_key="NEW"))
    assert key.status_code == 409 and "Jira key" in key.text
    folder = client.put(url, json=body(make_repo(tmp_path / "other")))
    assert folder.status_code == 409 and "folder" in folder.text
    assert client.put(url, json=body(made["local_path"], name="Pay")).status_code == 200


def test_an_unknown_project(world):
    client, tmp_path = world
    answer = client.put("/api/projects/99", json=body(make_repo(tmp_path / "pay")))
    assert answer.status_code == 404


def test_the_branches_of_a_folder(world):
    client, tmp_path = world
    folder = make_repo(tmp_path / "pay")
    git(folder, "branch", "development")
    git(folder, "branch", "agent/PAY-1-x")
    git(folder, "branch", "agent-attempt/PAY-1-x/PAY-2-1")
    answer = client.get("/api/projects/branches", params={"folder": str(folder)})
    assert answer.json() == {"branches": ["agent/PAY-1-x", "development", "main"]}
    bad = client.get("/api/projects/branches", params={"folder": str(tmp_path / "none")})
    assert bad.status_code == 400


def test_the_defaults_the_form_shows(world):
    client, _ = world
    out = client.get("/api/projects/defaults").json()
    assert (out["status_todo"], out["max_retries"], out["test_timeout"]) == ("To Do", 2, 1200)
    assert out["docs_dir"] == "docs" and out["jira_sync"] is True
    assert "token" not in str(out).lower()


def test_the_defaults_name_the_trackers_to_choose_from(world):
    client, _ = world
    assert client.get("/api/projects/defaults").json()["trackers"] == ["jira", "github"]


def test_create_github_project_roundtrip(world):
    client, tmp_path = world
    sent = body(
        make_repo(tmp_path / "pay"),
        tracker="github",
        repository="org/pay",
        tracker_key="PAY",
        board_number=7,
    )
    made = client.post("/api/projects", json=sent)
    assert made.status_code == 201, made.text
    listed = {p["id"]: p for p in client.get("/api/projects").json()}[made.json()["id"]]
    assert (listed["tracker"], listed["repository"], listed["tracker_key"]) == (
        "github",
        "org/pay",
        "PAY",
    )
    assert (listed["board_number"], listed["jira_site_url"]) == (7, None)
