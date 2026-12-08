"""Publisher chats: a proposal, a new message, confirming it and the chats listed."""

from sqlalchemy import select

from core.db import get_session
from core.db.models import ChatSession, PublishRecord
from pipeline.publisher.jira_copy.snapshot import strip_copy
from pipeline.publisher.plan.publish import NOTE_START
from pipeline.runner.agent_types import AgentError
from tests.backend.publishing.publisher_setup import proposal, start
from tests.doubles.jira import SITE


def test_a_new_chat_gets_an_id_and_a_checked_proposal(world):
    client, claude, _ = world
    claude.say(proposal())
    body = start(client)

    assert body["chat_id"] == 1 and body["display_id"] == "PUB-000001"
    assert "```plan" not in body["reply"] and body["counts"] == {"stories": 1, "subtasks": 2}
    assert body["plan"]["stories"][0]["epic"] == "SMT-2" and body["proposal_id"] == 1
    assert claude.requests[0].resume is False


def test_a_proposal_is_kept_under_the_project_of_its_chat(world):
    client, claude, _ = world
    claude.say(proposal())
    start(client)
    with get_session(client.app.state.publisher._engine) as session:
        record = session.scalars(select(PublishRecord)).one()
        assert record.project_id == session.get(ChatSession, record.chat_session_id).project_id


def test_a_plain_answer_has_no_proposal(world):
    client, claude, _ = world
    claude.say("Which epic should this go under?")
    body = start(client)
    assert body["plan"] is None and body["proposal_id"] is None and body["problems"] == []


def test_a_new_message_resumes_the_chat_and_withdraws_the_proposal(world):
    client, claude, _ = world
    claude.say(proposal(), "Sure, what should change?")
    chat = start(client)["chat_id"]
    body = client.post(f"/api/publisher/sessions/{chat}/messages", data={"text": "Wait"}).json()

    assert claude.requests[1].resume is True
    assert claude.requests[1].session_id == claude.requests[0].session_id
    assert body["proposal_id"] is None
    assert client.get(f"/api/publisher/sessions/{chat}").json()["proposal"] is None
    assert client.post(f"/api/publisher/sessions/{chat}/confirm").status_code == 409


def test_confirm_creates_the_proposal_once(world):
    client, claude, jira = world
    claude.say(proposal())
    chat = start(client)["chat_id"]

    body = client.post(f"/api/publisher/sessions/{chat}/confirm").json()
    assert body["ok"] is True and body["error"] is None
    assert [(c["kind"], c["key"], c["parent"]) for c in body["created"]] == [
        ("story", "SMT-100", "SMT-2"),
        ("sub-task", "SMT-101", "SMT-100"),
        ("sub-task", "SMT-102", "SMT-100"),
    ]
    assert body["created"][0]["url"] == f"{SITE}/browse/SMT-100"
    again = client.post(f"/api/publisher/sessions/{chat}/confirm")
    assert again.status_code == 409 and jira.creates == 3


def test_the_agent_is_told_once_what_confirm_created(world):
    client, claude, _ = world
    claude.say(proposal(), "Noted, SMT-100 exists now.", "Anything else?")
    chat = start(client)["chat_id"]
    client.post(f"/api/publisher/sessions/{chat}/confirm")
    client.post(f"/api/publisher/sessions/{chat}/messages", data={"text": "Now the docs"})
    client.post(f"/api/publisher/sessions/{chat}/messages", data={"text": "Thanks"})

    told = strip_copy(claude.requests[1].prompt)
    assert told.startswith(NOTE_START) and told.endswith("Now the docs")
    assert "- story SMT-100 under SMT-2: Certificate expiry reminder" in told
    assert "- sub-task SMT-102 under SMT-100: Documentation: Docs" in told
    assert strip_copy(claude.requests[2].prompt) == "Thanks"  # already told


def test_open_chat_shows_what_the_user_saw_and_what_was_created(world):
    client, claude, _ = world
    claude.say(proposal(), "Noted.")
    chat = start(client)["chat_id"]
    client.post(f"/api/publisher/sessions/{chat}/confirm")
    client.post(f"/api/publisher/sessions/{chat}/messages", data={"text": "Now the docs"})

    body = client.get(f"/api/publisher/sessions/{chat}").json()
    assert body["display_id"] == "PUB-000001" and body["transcript_available"] is True
    assert [(b["role"], b["text"][:12]) for b in body["bubbles"]] == [
        ("user", "Remind peopl"),
        ("publisher", "Story: Certi"),
        ("user", "Now the docs"),  # the note for the agent is hidden
        ("publisher", "Noted."),
    ]
    assert body["bubbles"][1]["plan"]["stories"][0]["summary"] == "Certificate expiry reminder"
    assert body["records"][0]["created_keys"] == ["SMT-100", "SMT-101", "SMT-102"]


def test_previous_chats_are_listed_newest_first_and_survive_a_deleted_transcript(world):
    client, claude, _ = world
    claude.say(proposal(), "Which epic?")
    first = start(client, "First requirement")["chat_id"]
    client.post(f"/api/publisher/sessions/{first}/confirm")
    start(client, "Second   requirement\nwith two lines")

    chats = client.get("/api/publisher/sessions").json()
    assert [c["display_id"] for c in chats] == ["PUB-000002", "PUB-000001"]
    assert chats[0]["created_at"].endswith("Z")  # UTC, so the page shows local time correctly
    assert chats[0]["title"] == "Second requirement with two lines"
    assert chats[1]["created_keys"] == ["SMT-100", "SMT-101", "SMT-102"]

    claude.transcript(claude.requests[0]).unlink()  # Claude Code removed it after 30 days
    chats = client.get("/api/publisher/sessions").json()
    assert chats[1]["title"] is None and chats[1]["created_keys"] == [
        "SMT-100",
        "SMT-101",
        "SMT-102",
    ]
    opened = client.get(f"/api/publisher/sessions/{first}").json()
    assert opened["transcript_available"] is False and opened["bubbles"] == []
    assert opened["records"][0]["created_keys"] == ["SMT-100", "SMT-101", "SMT-102"]


def test_a_confirm_that_creates_nothing_withdraws_the_proposal(world):
    client, claude, jira = world
    claude.say(proposal())
    chat = start(client)["chat_id"]
    jira.add("SMT-9", "story", "Certificate expiry reminder", "SMT-2")  # created meanwhile

    body = client.post(f"/api/publisher/sessions/{chat}/confirm").json()
    assert body["ok"] is False and body["created"] == [] and body["record_id"] is None
    assert "Jira changed since this plan (added: SMT-9)" in body["error"]
    assert client.get(f"/api/publisher/sessions/{chat}").json()["records"] == []


def test_a_failed_start_leaves_no_chat(world):
    client, claude, _ = world
    claude.say(AgentError("Claude Code is not logged in"))
    response = client.post("/api/publisher/sessions", data={"text": "Hello"})
    assert response.status_code == 502 and "not logged in" in response.json()["detail"]
    assert client.get("/api/publisher/sessions").json() == []


def test_unknown_chats_and_empty_messages_are_refused(world):
    client, _, _ = world
    assert client.get("/api/publisher/sessions/42").status_code == 404
    assert client.post("/api/publisher/sessions/42/messages", data={"text": "x"}).status_code == 404
    empty = client.post("/api/publisher/sessions", data={"text": ""})
    assert empty.status_code == 400 and "empty" in empty.json()["detail"]


def test_a_chat_that_is_busy_refuses_a_second_message(world):
    client, claude, _ = world
    claude.say("Hi")
    chat = start(client)["chat_id"]
    with client.app.state.publisher._lock(chat):
        response = client.post(f"/api/publisher/sessions/{chat}/messages", data={"text": "x"})
    assert response.status_code == 409 and "still answering" in response.json()["detail"]
