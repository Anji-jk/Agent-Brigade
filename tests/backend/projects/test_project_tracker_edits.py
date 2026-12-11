"""Editing a project's tracker: what an edit that leaves it out keeps, and the messages it gets."""

import pytest

from backend.schemas.project import ProjectOut
from core.db import get_session
from core.db.models import Project
from tests.backend.projects.test_projects_api import add, body, give_a_run, world  # noqa: F401


def github(client, tmp_path, **changes):
    values = {"tracker": "github", "repository": "org/pay", "board_number": 4}
    return add(client, tmp_path, **{**values, **changes})


def forget_the_tracker(client, project_id):
    """Makes the row look like one made before the tracker column was added."""
    with get_session(client.app.state.engine) as session:
        session.get(Project, project_id).tracker = None


def test_an_edit_that_leaves_out_the_tracker_and_board_keeps_them(world):  # noqa: F811
    client, tmp_path = world
    made = github(client, tmp_path).json()
    sent = body(made["local_path"], name="Pay")  # no tracker, no board_number
    changed = client.put(f"/api/projects/{made['id']}", json=sent)
    assert changed.status_code == 200, changed.text
    out = changed.json()
    assert (out["tracker"], out["board_number"], out["repository"]) == ("github", 4, "org/pay")


def test_a_github_project_keeps_its_own_status_names(world):  # noqa: F811
    client, tmp_path = world
    made = github(client, tmp_path, status_todo="Todo", status_in_review="Needs review")
    assert made.status_code == 201, made.text
    out = made.json()
    assert (out["status_todo"], out["status_in_review"]) == ("Todo", "Needs review")


def test_an_edit_that_sends_the_board_as_null_clears_it(world):  # noqa: F811
    client, tmp_path = world
    made = add(client, tmp_path).json()
    sent = body(made["local_path"], tracker="jira", board_number=None)
    changed = client.put(f"/api/projects/{made['id']}", json=sent)
    assert changed.status_code == 200 and changed.json()["board_number"] is None


def test_the_tracker_of_a_project_with_no_work_can_change(world):  # noqa: F811
    client, tmp_path = world
    made = add(client, tmp_path).json()
    sent = body(made["local_path"], tracker="github", repository="org/pay", board_number=4)
    changed = client.put(f"/api/projects/{made['id']}", json=sent)
    assert changed.status_code == 200, changed.text
    assert (changed.json()["tracker"], changed.json()["jira_site_url"]) == ("github", None)


def test_the_lock_message_says_jira_for_a_row_with_no_tracker(world):  # noqa: F811
    client, tmp_path = world
    made = add(client, tmp_path).json()
    give_a_run(client, made["id"], "PAY-1")
    forget_the_tracker(client, made["id"])
    sent = body(made["local_path"], tracker="github", repository="org/pay", board_number=4)
    answer = client.put(f"/api/projects/{made['id']}", json=sent)
    assert answer.status_code == 409, answer.text
    assert "work in jira" in answer.text and "None" not in answer.text


def test_a_row_with_no_tracker_is_listed_as_jira(world):  # noqa: F811
    client, tmp_path = world
    made = add(client, tmp_path).json()
    forget_the_tracker(client, made["id"])
    listed = {p["id"]: p for p in client.get("/api/projects").json()}
    assert listed[made["id"]]["tracker"] == "jira"


def test_project_out_reads_a_missing_tracker_as_jira():
    out = ProjectOut.model_validate({**_row(), "tracker": None})
    assert out.tracker == "jira"


@pytest.mark.parametrize("tracker", ["jira", "github"])
def test_the_key_message_states_the_rule_the_key_is_held_to(world, tracker):  # noqa: F811
    client, tmp_path = world
    answer = add(
        client,
        tmp_path,
        tracker=tracker,
        tracker_key="1X",
        repository="o/p",
        board_number=(1 if tracker == "github" else None),
    )
    assert answer.status_code == 400
    assert "start with a letter" in answer.text and "10 characters" in answer.text, answer.text
    assert "underscore" in answer.text, answer.text


@pytest.mark.parametrize("key", ["A" * 10, "a_1"])
def test_keys_the_message_allows_are_accepted(world, key):  # noqa: F811
    client, tmp_path = world
    assert github(client, tmp_path, tracker_key=key).status_code == 201


def _row():
    names = [name for name in ProjectOut.model_fields if name != "browse_template"]  # not a column
    return {name: (1 if name in ("id",) else None) for name in names} | {
        "name": "P",
        "local_path": "/x",
        "base_branch": "main",
    }
