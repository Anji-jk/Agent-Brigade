"""Each listed project carries the address of an item's page, so the page links to its tracker."""

from tests.backend.projects.test_projects_api import add, world  # noqa: F401
from tests.backend.test_app import make_settings


def listed(client, project_id):
    return {p["id"]: p for p in client.get("/api/projects").json()}[project_id]


def test_a_github_project_links_to_its_repository_issues(world):  # noqa: F811
    client, tmp_path = world
    made = add(client, tmp_path, tracker="github", repository="org/pay", board_number=4)
    assert made.json()["browse_template"] == "https://github.com/org/pay/issues/{number}"
    template = listed(client, made.json()["id"])["browse_template"]
    assert template == "https://github.com/org/pay/issues/{number}"


def test_a_jira_project_links_to_its_own_site_or_the_shared_one(world):  # noqa: F811
    client, tmp_path = world
    shared = make_settings(tmp_path).jira_site_url
    made = add(client, tmp_path).json()
    assert listed(client, made["id"])["browse_template"] == f"{shared}/browse/{{key}}"
    edited = client.put(
        f"/api/projects/{made['id']}",
        json={
            **{k: made[k] for k in ("name", "local_path", "base_branch", "tracker_key")},
            "jira_site_url": "https://pay.atlassian.net",
        },
    )
    assert edited.status_code == 200, edited.text
    assert edited.json()["browse_template"] == "https://pay.atlassian.net/browse/{key}"
