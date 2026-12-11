"""The board client lists the token's account's issue types: `GET /user/issue-types`."""

import io
import json
import urllib.error
from email.message import Message

import pytest

from core.trackers.github.clients.projects import ISSUE_TYPES_VERSION, ProjectClient
from core.trackers.github.clients.transport import GitHubError

SECRET = "ghp_" + "T" * 36


class Answer:
    def __init__(self, body) -> None:
        self._body = json.dumps(body).encode()
        self.headers = {}

    def read(self) -> bytes:
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc) -> bool:
        return False


def client(answer) -> tuple[ProjectClient, list]:
    sent = []

    def opener(request, timeout=None):
        sent.append(request)
        if isinstance(answer, int):
            raise urllib.error.HTTPError(request.full_url, answer, "x", Message(), io.BytesIO())
        return Answer(answer)

    return ProjectClient("Anji-jk", 5, token=SECRET, opener=opener), sent


def test_it_asks_github_for_the_accounts_types_with_the_documented_version():
    types = [{"id": 1, "name": "Epic", "is_enabled": True}, {"id": 2}, "junk"]
    project, sent = client(types)
    assert project.user_issue_types() == [{"id": 1, "name": "Epic", "is_enabled": True}]
    (request,) = sent
    assert request.full_url == "https://api.github.com/user/issue-types"
    assert request.get_method() == "GET"
    assert request.get_header("X-github-api-version") == ISSUE_TYPES_VERSION == "2026-03-10"
    assert request.get_header("Authorization") == f"Bearer {SECRET}"


def test_the_board_reads_keep_the_older_api_version():
    project, sent = client({"id": 77})
    project.project()
    assert sent[0].get_header("X-github-api-version") == "2022-11-28"


def test_a_refusal_is_a_github_error_with_its_status_and_no_token():
    project, _ = client(403)
    with pytest.raises(GitHubError) as info:
        project.user_issue_types()
    assert info.value.status == 403
    assert "403" in info.value.reason() and SECRET not in str(info.value)


def test_an_answer_that_is_not_a_list_is_refused():
    project, _ = client({"message": "?"})
    with pytest.raises(GitHubError, match="not a list"):
        project.user_issue_types()
