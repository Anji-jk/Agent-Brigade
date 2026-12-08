"""The Publisher with two projects: a chat belongs to the one it was started in."""

import pytest

from core.db import get_session
from tests.backend.publishing.publisher_setup import proposal
from tests.doubles.projects import add_project
from tests.pipeline.workspace.repo import make_repo

PAYROLL_SITE = "https://pay.atlassian.net"


@pytest.fixture
def two(world, tmp_path):
    client, claude, jira = world
    jira.add("BB-1", "epic", "Payslips")
    with get_session(client.app.state.engine) as session:
        other = add_project(
            session, "Payroll", make_repo(tmp_path / "b"), "BB", jira_site_url=PAYROLL_SITE
        ).id
    return client, claude, jira, other


def start(client, project):
    answer = client.post(f"/api/publisher/sessions?project={project}", data={"text": "Add"})
    assert answer.status_code == 200, answer.text
    return answer.json()["chat_id"]


def test_a_chat_reads_the_chosen_space_and_tells_the_agent_which_project(two):
    client, claude, _, other = two
    claude.say("Which epic?")
    start(client, other)
    request = claude.requests[-1]
    assert dict(request.env) == {"BRIGADE_PROJECT_ID": str(other)}
    assert "BB-1" in request.prompt and "SMT-2" not in request.prompt


def test_each_project_lists_its_own_chats(two):
    client, claude, _, other = two
    claude.say("Which epic?")
    chat = start(client, other)
    assert client.get("/api/publisher/sessions?project=1").json() == []
    listed = client.get(f"/api/publisher/sessions?project={other}").json()
    assert [c["chat_id"] for c in listed] == [chat]
    assert client.get("/api/publisher/sessions").status_code == 400
    assert client.get(f"/api/publisher/sessions/{chat}").status_code == 200


def test_confirm_publishes_to_the_chats_own_space(two):
    client, claude, jira, other = two
    claude.say(proposal(epic="BB-1"))
    chat = start(client, other)
    body = client.post(f"/api/publisher/sessions/{chat}/confirm").json()
    assert body["ok"] is True, body
    assert all(created["key"].startswith("BB-") for created in body["created"]), body["created"]
    first = body["created"][0]
    assert first["url"] == f"{PAYROLL_SITE}/browse/{first['key']}"
