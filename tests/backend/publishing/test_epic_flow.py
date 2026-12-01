"""Matched-Epic reading through the API: the Epics read are shown, kept and published."""

import pytest

from tests.backend.publishing.publisher_setup import start
from tests.backend.publishing.test_update_flow import change, existing, send
from tests.pipeline.publisher.agent.test_chat_epics import pick

LEARNING = {"key": "SMT-2", "summary": "Employee Profile", "reason": "SMT-2 is about this"}


@pytest.fixture
def large(world):
    client, claude, jira = world
    existing(jira)
    client.app.state.publisher._settings.publisher_jira_read = "matched_epics"
    return client, claude, jira


def test_the_epics_read_are_shown_with_the_plan_and_after_reopening(large):
    client, claude, _ = large
    claude.say(pick("SMT-2"), change())

    body = start(client)

    assert body["problems"] == [] and body["plan"]["scope"] == [LEARNING]
    chat = body["chat_id"]
    opened = client.get(f"/api/publisher/sessions/{chat}").json()
    assert opened["proposal"]["scope"] == [LEARNING]
    assert [b["plan"]["scope"] for b in opened["bubbles"] if b["plan"]] == [[LEARNING]]
    assert [b["role"] for b in opened["bubbles"]] == ["user", "publisher"]

    done = client.post(f"/api/publisher/sessions/{chat}/confirm").json()
    assert done["ok"] is True, done


def test_a_later_message_keeps_the_epics_already_read(large):
    client, claude, _ = large
    claude.say(pick("SMT-2"), "Noted.", change())
    chat = start(client)["chat_id"]

    body = send(client, chat, "Go on")

    assert "No changes since the last copy." in claude.requests[2].prompt
    assert body["plan"]["scope"] == [LEARNING]
