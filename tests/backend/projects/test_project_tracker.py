"""A project's tracker, key code and board number: what is accepted, what is refused, and why."""

import pytest

from tests.backend.projects.test_projects_api import add, body, give_a_run, world  # noqa: F401


def github(client, tmp_path, **changes):
    values = {"tracker": "github", "repository": "org/pay", "board_number": 4}
    return add(client, tmp_path, **{**values, **changes})


def test_a_github_project_is_saved_with_its_board_number(world):  # noqa: F811
    client, tmp_path = world
    made = github(client, tmp_path)
    assert made.status_code == 201, made.text
    out = made.json()
    assert (out["tracker"], out["board_number"], out["repository"]) == ("github", 4, "org/pay")
    assert out["jira_site_url"] is None


def test_a_jira_project_says_jira_when_it_does_not_choose(world):  # noqa: F811
    client, tmp_path = world
    out = add(client, tmp_path).json()
    assert (out["tracker"], out["board_number"]) == ("jira", None)


def test_github_project_without_repository_is_refused(world):  # noqa: F811
    client, tmp_path = world
    answer = github(client, tmp_path, repository=" ")
    assert answer.status_code == 400 and "repository" in answer.text, answer.text
    assert len(client.get("/api/projects").json()) == 1


def test_github_project_without_board_number_is_refused(world):  # noqa: F811
    client, tmp_path = world
    answer = github(client, tmp_path, board_number=None)
    assert answer.status_code == 400 and "board number" in answer.text, answer.text
    assert len(client.get("/api/projects").json()) == 1


def test_jira_project_with_board_number_is_refused(world):  # noqa: F811
    client, tmp_path = world
    answer = add(client, tmp_path, board_number=4)
    assert answer.status_code == 400 and "board number" in answer.text, answer.text


@pytest.mark.parametrize(
    ("changes", "status"), [({"tracker": "trello"}, 422), ({"board_number": 0}, 422)]
)
def test_a_tracker_or_board_number_out_of_range_is_refused(world, changes, status):  # noqa: F811
    client, tmp_path = world
    assert add(client, tmp_path, **changes).status_code == status


def test_tracker_key_is_unique_across_trackers(world):  # noqa: F811
    client, tmp_path = world
    answer = github(client, tmp_path, tracker_key="SM")  # SM is the Jira project .env names
    assert answer.status_code == 409 and "already" in answer.text, answer.text


def test_an_edit_keeps_the_repository_a_github_form_does_not_send(world):  # noqa: F811
    client, tmp_path = world
    made = github(client, tmp_path).json()
    sent = body(made["local_path"], tracker="github", board_number=5, name="Pay")
    changed = client.put(f"/api/projects/{made['id']}", json=sent)
    assert changed.status_code == 200, changed.text
    assert (changed.json()["board_number"], changed.json()["repository"]) == (5, "org/pay")


def test_the_tracker_is_locked_once_there_is_a_run(world):  # noqa: F811
    client, tmp_path = world
    made = add(client, tmp_path).json()
    give_a_run(client, made["id"], "PAY-1")
    sent = body(made["local_path"], tracker="github", repository="org/pay", board_number=4)
    answer = client.put(f"/api/projects/{made['id']}", json=sent)
    assert answer.status_code == 409 and "tracker cannot change" in answer.text, answer.text


def test_the_key_stays_locked_for_a_github_project_with_a_run(world):  # noqa: F811
    client, tmp_path = world
    made = github(client, tmp_path).json()
    give_a_run(client, made["id"], "PAY-1")
    sent = body(made["local_path"], tracker="github", board_number=4, tracker_key="NEW")
    answer = client.put(f"/api/projects/{made['id']}", json=sent)
    assert answer.status_code == 409 and "key code cannot change" in answer.text, answer.text
