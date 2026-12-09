"""The GitHub Issues client's state, label and dependency calls. urlopen is mocked."""

import json

import pytest

from core.trackers.github.clients.issues import GitHubError, IssuesClient
from tests.core.trackers.github.clients.issues_setup import REPO, SECRET, capture_urlopen


@pytest.fixture
def capture(monkeypatch):
    return capture_urlopen(monkeypatch)


def test_reopen_issue_patches_the_state_open(capture):
    IssuesClient(REPO, token=SECRET).reopen_issue(7)

    (request,) = capture["requests"]
    assert request.get_method() == "PATCH"
    assert request.full_url.endswith("/repos/Anji-jk/Agent-lab/issues/7")
    assert json.loads(request.data) == {"state": "open"}


def test_reads_and_writes_identify_as_agent_brigade(capture):
    capture["body"] = b"[]"
    IssuesClient(REPO, token=SECRET).list_issues()
    IssuesClient(REPO, token=SECRET).reopen_issue(7)

    assert [r.get_header("User-agent") for r in capture["requests"]] == ["agent-brigade"] * 2


def test_remove_issue_label_deletes_it_by_its_quoted_name_without_a_body(capture):
    capture["body"] = b"[]"
    IssuesClient(REPO, token=SECRET).remove_issue_label(7, "needs review/ui")

    (request,) = capture["requests"]
    assert request.get_method() == "DELETE"
    assert request.full_url.endswith("/issues/7/labels/needs%20review%2Fui")
    assert request.data is None
    with pytest.raises(ValueError):
        IssuesClient(REPO, token=SECRET).remove_issue_label(7, " ")


def test_add_blocked_by_sends_the_blockers_id_not_its_number(capture):
    IssuesClient(REPO, token=SECRET).add_blocked_by(8, 9001)

    (request,) = capture["requests"]
    assert request.get_method() == "POST"
    assert request.full_url.endswith("/issues/8/dependencies/blocked_by")
    assert json.loads(request.data) == {"issue_id": 9001}
    with pytest.raises(ValueError):
        IssuesClient(REPO, token=SECRET).add_blocked_by(8, 0)


def test_list_blocked_by_follows_pages_until_a_short_one(monkeypatch):
    client = IssuesClient(REPO)
    pages = {1: [{"number": n} for n in range(100)], 2: [{"number": 100}, "junk"]}
    asked = []

    def get(path):
        asked.append(path)
        return pages[int(path.rsplit("=", 1)[1])]

    monkeypatch.setattr(client, "_get", get)

    assert len(client.list_blocked_by(8)) == 101
    assert asked == [
        "issues/8/dependencies/blocked_by?per_page=100&page=1",
        "issues/8/dependencies/blocked_by?per_page=100&page=2",
    ]
    monkeypatch.setattr(client, "_get", lambda path: {})
    with pytest.raises(GitHubError, match="blocked-by"):
        client.list_blocked_by(8)
