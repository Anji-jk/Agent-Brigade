"""The GitHub Issues client. urlopen is always mocked: no network, no writes."""

import io
import json
import urllib.error

import pytest

from core.trackers.errors import TrackerError
from core.trackers.github.clients.issues import GitHubError, IssuesClient
from tests.core.trackers.github.clients.issues_setup import REPO, SECRET, capture_urlopen


@pytest.fixture
def capture(monkeypatch):
    return capture_urlopen(monkeypatch)


# --- reading ---------------------------------------------------------------------------------


def test_list_issues_excludes_pull_requests(monkeypatch):
    client = IssuesClient(REPO)
    monkeypatch.setattr(
        client,
        "_get",
        lambda path: [
            {"number": 1, "title": "Example issue"},
            {"number": 2, "title": "Example PR", "pull_request": {}},
        ],
    )

    result = client.list_issues()

    assert len(result) == 1
    assert result[0]["number"] == 1


def test_rejects_invalid_state():
    with pytest.raises(ValueError):
        IssuesClient(REPO).list_issues(state="invalid")


def test_rejects_invalid_limit():
    with pytest.raises(ValueError):
        IssuesClient(REPO).list_issues(limit=101)


def test_rejects_invalid_issue_number():
    with pytest.raises(ValueError):
        IssuesClient(REPO).get_issue(0)


def test_api_error_does_not_expose_response_body(monkeypatch):
    client = IssuesClient(REPO)

    def fail(path):
        raise GitHubError("GitHub API returned HTTP 404 for issues/999.")

    monkeypatch.setattr(client, "_get", fail)

    with pytest.raises(GitHubError, match="HTTP 404"):
        client.get_issue(999)


def test_a_repository_needs_an_owner_and_a_name():
    with pytest.raises(ValueError, match="OWNER/REPO"):
        IssuesClient("just-a-name")
    with pytest.raises(ValueError, match="No repository") as info:
        IssuesClient("")
    assert "project's repository" in str(info.value)
    assert "AGENT_LAB" not in str(info.value)


def test_the_error_is_a_tracker_error():
    assert issubclass(GitHubError, TrackerError)


def test_repository_reads_the_repository_itself(capture):
    capture["body"] = json.dumps({"full_name": REPO, "permissions": {"push": True}}).encode()
    found = IssuesClient(REPO, token=SECRET).repository_info()
    assert found["permissions"] == {"push": True}
    (request,) = capture["requests"]
    assert (request.get_method(), request.full_url) == (
        "GET",
        f"https://api.github.com/repos/{REPO}",
    )


# --- writing ---------------------------------------------------------------------------------


def test_comment_payload_and_headers(capture):
    capture["body"] = json.dumps({"id": 9, "body": "hi"}).encode()
    client = IssuesClient(REPO, token=SECRET)

    result = client.add_issue_comment(5, "Run started.")

    (request,) = capture["requests"]
    assert result == {"id": 9, "body": "hi"}
    assert request.get_method() == "POST"
    assert request.full_url == ("https://api.github.com/repos/Anji-jk/Agent-lab/issues/5/comments")
    assert json.loads(request.data) == {"body": "Run started."}
    assert request.get_header("Authorization") == f"Bearer {SECRET}"
    assert request.get_header("Content-type") == "application/json"


def test_label_payload_adds_rather_than_replaces(capture):
    capture["body"] = json.dumps([{"name": "bug"}, {"name": "agent"}]).encode()
    client = IssuesClient(REPO, token=SECRET)

    result = client.add_issue_labels(5, ["agent"])

    (request,) = capture["requests"]
    assert [label["name"] for label in result] == ["bug", "agent"]
    # POST .../labels appends; PUT (or PATCH on the issue) would replace.
    assert request.get_method() == "POST"
    assert request.full_url.endswith("/issues/5/labels")
    assert json.loads(request.data) == {"labels": ["agent"]}


def test_missing_token_fails_before_any_request(capture):
    client = IssuesClient(REPO)

    with pytest.raises(GitHubError, match="BRIGADE_GITHUB_TOKEN"):
        client.add_issue_comment(5, "hello")
    with pytest.raises(GitHubError, match="BRIGADE_GITHUB_TOKEN"):
        client.add_issue_labels(5, ["agent"])

    assert capture["requests"] == []


@pytest.mark.parametrize(
    "call",
    [
        lambda c: c.add_issue_comment(0, "x"),
        lambda c: c.add_issue_comment(5, "   "),
        lambda c: c.add_issue_labels(0, ["a"]),
        lambda c: c.add_issue_labels(5, []),
        lambda c: c.add_issue_labels(5, ["ok", "  "]),
    ],
)
def test_invalid_input_sends_nothing(capture, call):
    with pytest.raises(ValueError):
        call(IssuesClient(REPO, token=SECRET))
    assert capture["requests"] == []


def test_http_error_message_has_no_secrets_or_body(capture):
    capture["error"] = urllib.error.HTTPError(
        "https://api.github.com/x",
        403,
        f"Forbidden {SECRET}",
        {"Authorization": f"Bearer {SECRET}"},
        io.BytesIO(f"body mentions {SECRET}".encode()),
    )
    client = IssuesClient(REPO, token=SECRET)

    with pytest.raises(GitHubError) as info:
        client.add_issue_comment(5, "hello")

    assert "HTTP 403" in str(info.value)
    assert SECRET not in str(info.value)
    assert SECRET not in repr(info.value)


def test_network_error_message_has_no_secrets(capture):
    capture["error"] = urllib.error.URLError(f"cannot connect with {SECRET}")
    client = IssuesClient(REPO, token=SECRET)

    with pytest.raises(GitHubError) as info:
        client.add_issue_labels(5, ["agent"])

    assert "URLError" in str(info.value)
    assert SECRET not in str(info.value)


def test_timeout_is_reported_safely(capture):
    capture["error"] = TimeoutError(SECRET)
    with pytest.raises(GitHubError) as info:
        IssuesClient(REPO, token=SECRET).add_issue_comment(5, "hello")
    assert SECRET not in str(info.value)


def test_invalid_json_response(capture):
    capture["body"] = b"<html>not json</html>"
    with pytest.raises(GitHubError, match="invalid JSON"):
        IssuesClient(REPO, token=SECRET).add_issue_comment(5, "hello")


def test_unexpected_response_shapes(capture):
    client = IssuesClient(REPO, token=SECRET)

    capture["body"] = b"[]"
    with pytest.raises(GitHubError, match="adding comment"):
        client.add_issue_comment(5, "hello")

    capture["body"] = b"{}"
    with pytest.raises(GitHubError, match="adding labels"):
        client.add_issue_labels(5, ["agent"])


def test_closing_an_issue_sends_the_documented_request(capture):
    IssuesClient(REPO, token="t").close_issue(101)

    (close,) = capture["requests"]
    assert close.get_method() == "PATCH"
    assert close.full_url.endswith("/repos/Anji-jk/Agent-lab/issues/101")
    assert json.loads(close.data) == {"state": "closed", "state_reason": "completed"}
