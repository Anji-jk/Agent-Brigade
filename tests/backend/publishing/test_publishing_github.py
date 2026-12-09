"""Confirm in a GitHub project: what was created links to its issue page, not a Jira site."""

from backend.services.publishing.publisher_confirm import _addresses
from tests.backend.publishing.publisher_setup import proposal, start
from tests.doubles.github import REPO, FakeGitHub


def test_confirm_links_each_created_item_to_its_github_issue(github_world):
    client, claude, github = github_world
    claude.say(proposal())
    chat = start(client)["chat_id"]
    body = client.post(f"/api/publisher/sessions/{chat}/confirm").json()
    assert body["ok"] is True, body
    assert body["created"], body
    for created in body["created"]:
        number = created["key"].rpartition("-")[2]
        assert created["url"] == f"https://github.com/{REPO}/issues/{number}", created
        assert int(number) in github.issues


def test_a_key_the_tracker_cannot_place_gets_no_address():
    tracker = FakeGitHub().tracker("SMT")
    urls = _addresses(tracker, ["SMT-4", "OTHER-5"])
    assert urls == {"SMT-4": f"https://github.com/{REPO}/issues/4"}
