"""A GitHub project's repository and board: locked once it has work, like a Jira site."""

import pytest

from backend.services.projects.github_locks import check_github_locks, has_work
from core.db import get_session
from core.db.models import Project
from tests.backend.projects.test_projects_api import add, body, give_a_run, world  # noqa: F401


def github(client, tmp_path):
    return add(client, tmp_path, tracker="github", repository="org/pay", board_number=4).json()


def edit(client, made, **changes):
    values = {"tracker": "github", "repository": "org/pay", "board_number": 4, "name": "Pay"}
    sent = body(made["local_path"], **{**values, **changes})
    return client.put(f"/api/projects/{made['id']}", json=sent)


@pytest.mark.parametrize(
    ("changes", "words"),
    [({"repository": "org/other"}, "repository cannot change"), ({"board_number": 5}, "board")],
)
def test_a_github_project_with_work_keeps_its_repository_and_board(world, changes, words):  # noqa: F811
    client, tmp_path = world
    made = github(client, tmp_path)
    give_a_run(client, made["id"], "PAY-1")
    answer = edit(client, made, **changes)
    assert answer.status_code == 409 and words in answer.text, answer.text
    listed = {p["id"]: p for p in client.get("/api/projects").json()}[made["id"]]
    assert (listed["repository"], listed["board_number"]) == ("org/pay", 4)


@pytest.mark.parametrize("changes", [{"repository": "org/other"}, {"board_number": 5}])
def test_a_github_project_with_no_work_may_change_them(world, changes):  # noqa: F811
    client, tmp_path = world
    made = github(client, tmp_path)
    answer = edit(client, made, **changes)
    assert answer.status_code == 200, answer.text


def test_an_unchanged_repository_and_board_pass_with_work(world):  # noqa: F811
    client, tmp_path = world
    made = github(client, tmp_path)
    give_a_run(client, made["id"], "PAY-1")
    answer = edit(client, made, repository=" org/pay ")
    assert answer.status_code == 200, answer.text
    assert answer.json()["name"] == "Pay"


def test_an_edit_that_leaves_out_the_repository_passes_with_work(world):  # noqa: F811
    client, tmp_path = world
    made = github(client, tmp_path)
    give_a_run(client, made["id"], "PAY-1")
    sent = body(made["local_path"], tracker="github", board_number=4, name="Pay")
    answer = client.put(f"/api/projects/{made['id']}", json=sent)
    assert answer.status_code == 200, answer.text


def test_a_jira_project_is_not_held_to_the_github_locks(world):  # noqa: F811
    client, tmp_path = world
    made = github(client, tmp_path)
    give_a_run(client, made["id"], "PAY-1")
    with get_session(client.app.state.engine) as session:
        row = session.get(Project, made["id"])
        assert has_work(session, row)
        check_github_locks(session, row, "jira", "org/other", None)  # nothing raised
