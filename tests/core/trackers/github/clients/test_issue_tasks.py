"""The task Issues of the GitHub Issues client (create, sub-issues). urlopen is mocked.

Agent-lab has no tests of its own for these methods; these are new.
"""

import io
import json
import urllib.error

import pytest

from core.trackers.github.clients.issues import GitHubError, IssuesClient
from tests.core.trackers.github.clients.issues_setup import REPO, SECRET, capture_urlopen


@pytest.fixture
def capture(monkeypatch):
    return capture_urlopen(monkeypatch)


def test_create_issue_posts_title_and_body(capture):
    capture["body"] = json.dumps({"id": 9001, "number": 101}).encode()

    created = IssuesClient(REPO, token=SECRET).create_issue("double", "Do double.")

    (request,) = capture["requests"]
    assert created == {"id": 9001, "number": 101}
    assert request.get_method() == "POST"
    assert request.full_url.endswith("/repos/Anji-jk/Agent-lab/issues")
    assert json.loads(request.data) == {"title": "double", "body": "Do double."}


def test_create_issue_refuses_a_blank_title_and_an_odd_answer(capture):
    client = IssuesClient(REPO, token=SECRET)
    with pytest.raises(ValueError, match="title"):
        client.create_issue("  ", "body")
    assert capture["requests"] == []
    with pytest.raises(GitHubError, match="creating an Issue"):
        client.create_issue("double", "body")  # the answer {} has no id or number


def test_add_sub_issue_sends_the_id_not_the_number(capture):
    IssuesClient(REPO, token=SECRET).add_sub_issue(7, 9001)

    (request,) = capture["requests"]
    assert request.full_url.endswith("/issues/7/sub_issues")
    assert json.loads(request.data) == {"sub_issue_id": 9001}
    with pytest.raises(ValueError):
        IssuesClient(REPO, token=SECRET).add_sub_issue(0, 9001)


def test_list_sub_issues_follows_pages_until_a_short_one(monkeypatch):
    client = IssuesClient(REPO)
    pages = {1: [{"number": n} for n in range(100)], 2: [{"number": 100}, "junk"]}
    asked = []

    def get(path):
        asked.append(path)
        return pages[int(path.rsplit("=", 1)[1])]

    monkeypatch.setattr(client, "_get", get)

    assert len(client.list_sub_issues(7)) == 101
    assert asked == [
        "issues/7/sub_issues?per_page=100&page=1",
        "issues/7/sub_issues?per_page=100&page=2",
    ]
    monkeypatch.setattr(client, "_get", lambda path: {})
    with pytest.raises(GitHubError, match="listing sub-issues"):
        client.list_sub_issues(7)


def http_error(code):
    return urllib.error.HTTPError(
        "https://api.github.com/x", code, "x", {}, io.BytesIO(SECRET.encode())
    )


def test_a_refused_read_carries_the_http_status(capture):
    capture["error"] = http_error(404)
    with pytest.raises(GitHubError) as info:
        IssuesClient(REPO, token=SECRET).get_issue(7)
    assert info.value.status == 404
    assert SECRET not in str(info.value)


def test_a_refused_write_carries_the_http_status(capture):
    capture["error"] = http_error(422)
    with pytest.raises(GitHubError) as info:
        IssuesClient(REPO, token=SECRET).create_issue("t", "b")
    assert info.value.status == 422


def test_an_unreachable_github_has_no_status(capture):
    capture["error"] = urllib.error.URLError("down")
    with pytest.raises(GitHubError) as info:
        IssuesClient(REPO, token=SECRET).get_issue(7)
    assert info.value.status is None


def test_create_issue_sends_its_type_and_labels(capture):
    capture["body"] = json.dumps({"id": 9001, "number": 101}).encode()

    IssuesClient(REPO, token=SECRET).create_issue(
        "double", "Do double.", issue_type="Sub-task", labels=["brigade"]
    )

    (request,) = capture["requests"]
    assert json.loads(request.data) == {
        "title": "double",
        "body": "Do double.",
        "type": "Sub-task",
        "labels": ["brigade"],
    }


def test_update_issue_patches_only_what_is_given(capture):
    capture["body"] = json.dumps({"id": 9001, "number": 7}).encode()
    client = IssuesClient(REPO, token=SECRET)

    client.update_issue(7, body="New body.")
    client.update_issue(7, title="New title", body="B")

    first, second = capture["requests"]
    assert first.get_method() == "PATCH"
    assert first.full_url.endswith("/repos/Anji-jk/Agent-lab/issues/7")
    assert json.loads(first.data) == {"body": "New body."}
    assert json.loads(second.data) == {"title": "New title", "body": "B"}
    with pytest.raises(ValueError):
        client.update_issue(7)
    with pytest.raises(ValueError):
        client.update_issue(7, title="  ")
