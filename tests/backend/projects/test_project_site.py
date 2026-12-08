"""A project's own Jira site: which addresses are saved, and when the site is fixed."""

import pytest

from tests.backend.projects.test_projects_api import add, body, give_a_run, world  # noqa: F401

SHARED = "https://x.atlassian.net"  # JIRA_SITE_URL in these tests
OWN = "https://pay.atlassian.net"


def edit(client, made, **changes):
    sent = body(made["local_path"], **changes)
    return client.put(f"/api/projects/{made['id']}", json=sent)


def test_a_project_keeps_its_own_site(world):  # noqa: F811
    client, tmp_path = world
    made = add(client, tmp_path, jira_site_url=f" {OWN}/ ")
    assert made.status_code == 201, made.text
    assert made.json()["jira_site_url"] == OWN
    assert client.get("/api/projects/defaults").json()["jira_site_url"] == SHARED


def test_an_empty_site_means_the_shared_one(world):  # noqa: F811
    client, tmp_path = world
    assert add(client, tmp_path, jira_site_url="  ").json()["jira_site_url"] is None


@pytest.mark.parametrize(
    "site",
    [
        "http://pay.atlassian.net",
        "pay.atlassian.net",
        "https://evil.example.com",
        "https://pay.atlassian.net.example.com",
        "https://me:secret@pay.atlassian.net",
        "https://pay.atlassian.net@evil.example.com",
        "https://pay.atlassian.net/jira/software",
        "https://pay.atlassian.net?x=1",
        "https://[pay",
    ],
)
def test_the_token_is_only_ever_sent_to_a_jira_site(world, site):  # noqa: F811
    client, tmp_path = world
    answer = add(client, tmp_path, jira_site_url=site)
    assert answer.status_code == 400, answer.text
    assert "atlassian.net" in answer.json()["detail"]


def test_the_site_cannot_change_once_the_project_has_work(world):  # noqa: F811
    client, tmp_path = world
    made = add(client, tmp_path).json()
    give_a_run(client, made["id"], "PAY-1")
    refused = edit(client, made, jira_site_url=OWN)
    assert refused.status_code == 409 and "Jira site" in refused.json()["detail"]
    # naming the shared site is the same site, so it is allowed
    assert edit(client, made, jira_site_url=SHARED).status_code == 200


def test_the_site_can_change_while_the_project_has_no_work(world):  # noqa: F811
    client, tmp_path = world
    made = add(client, tmp_path, jira_site_url="https://pya.atlassian.net").json()
    assert edit(client, made, jira_site_url=OWN).json()["jira_site_url"] == OWN
