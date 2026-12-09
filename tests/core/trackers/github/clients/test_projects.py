"""The GitHub Project (board) client. A fake opener stands in for urlopen: no network."""

import io
import json
import urllib.error
from email.message import Message

import pytest

from core.trackers.github.clients.projects import ProjectClient
from core.trackers.github.clients.transport import GitHubError, ProjectError

SECRET = "ghp_" + "S" * 36
OWNER, NUMBER = "Anji-jk", 2
BASE = f"https://api.github.com/users/{OWNER}/projectsV2/{NUMBER}"


def option(oid, name):
    return {"id": oid, "name": {"raw": name, "html": name}, "color": "GRAY"}


# The board as the user made it: Todo, In progress, Needs Review, Done.
YOUR_COLUMNS = [
    option("o1", "Todo"),
    option("o2", "In progress"),
    option("o3", "Needs Review"),
    option("o4", "Done"),
]


class Headers(dict):
    def get(self, key, default=None):
        return super().get(key, default)


class FakeResponse:
    def __init__(self, body, scopes=None):
        self._body = json.dumps(body).encode()
        self.headers = Headers({"X-OAuth-Scopes": scopes} if scopes is not None else {})

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class FakeGitHub:
    """Answers the two reads of a board, and records every request."""

    def __init__(self, columns=YOUR_COLUMNS, scopes: str | None = "project"):
        self.requests = []
        self.columns, self.scopes = columns, scopes

    def __call__(self, request, timeout=None):
        self.requests.append(request)
        if request.full_url == BASE:
            body = {"id": 77, "node_id": "PVT_x", "number": NUMBER, "title": "Agent-Lab"}
            return FakeResponse(body, self.scopes)
        if request.full_url.startswith(BASE + "/fields"):
            fields = [
                {"id": 10, "node_id": "F_title", "name": "Title", "data_type": "title"},
                {
                    "id": 11,
                    "node_id": "F_status",
                    "name": "Status",
                    "data_type": "single_select",
                    "options": self.columns,
                },
            ]
            return FakeResponse(fields, self.scopes)
        raise AssertionError(f"unexpected request {request.full_url}")


class Scripted:
    """Answers each request from a list: a body, or an HTTP status to fail with."""

    def __init__(self, *answers):
        self.answers, self.requests = list(answers), []

    def __call__(self, request, timeout=None):
        self.requests.append(request)
        answer = self.answers.pop(0)
        if isinstance(answer, int):
            raise urllib.error.HTTPError(
                request.full_url, answer, "no", Message(), io.BytesIO(b"{}")
            )
        return FakeResponse(answer)


class Captured:
    def __init__(self):
        self.requests = []

    def __call__(self, request, timeout=None):
        self.requests.append(request)

        class R:
            headers = None

            def read(self):
                return b"{}"

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

        return R()


def client(opener, token: str | None = SECRET, **kw):
    return ProjectClient(OWNER, NUMBER, token=token, opener=opener, **kw)


# --- reading the board -----------------------------------------------------------------------


def test_the_fields_of_the_board_are_read_with_its_columns():
    fields = client(FakeGitHub()).fields()
    status = next(f for f in fields if f["name"] == "Status")
    assert status["id"] == 11
    assert [o["id"] for o in status["options"]] == ["o1", "o2", "o3", "o4"]


def test_the_project_is_read_with_the_scopes_of_a_classic_token():
    response = client(FakeGitHub(scopes="project, public_repo")).project()
    assert response.body["id"] == 77
    assert response.scopes == frozenset({"project", "public_repo"})


def test_a_token_that_says_nothing_about_itself_has_no_scopes():
    assert client(FakeGitHub(scopes=None)).project().scopes is None


def test_only_reads_are_made():
    github = FakeGitHub()
    board = client(github)
    board.project()
    board.fields()
    assert [r.get_method() for r in github.requests] == ["GET", "GET"]
    assert all(r.data is None for r in github.requests)


def test_a_project_needs_an_owner_and_a_positive_number():
    with pytest.raises(ValueError, match="user name"):
        ProjectClient("", 2)
    with pytest.raises(ValueError, match="user name"):
        ProjectClient("a/b", 2)
    with pytest.raises(ValueError, match="number"):
        ProjectClient(OWNER, 0)


# --- writing to the board ----------------------------------------------------------------------


def test_moving_a_card_sends_the_documented_request():
    captured = Captured()
    ProjectClient(OWNER, 2, token="classic", opener=captured).set_field(501, 11, "o4")
    move = captured.requests[0]
    assert move.get_method() == "PATCH"
    assert move.full_url == "https://api.github.com/users/Anji-jk/projectsV2/2/items/501"
    assert json.loads(move.data) == {"fields": [{"id": 11, "value": "o4"}]}
    assert move.get_header("Authorization") == "Bearer classic"


def test_adding_an_issue_returns_the_id_of_its_card():
    scripted = Scripted({"id": 501, "content_type": "Issue"})
    assert client(scripted).add_issue(9001) == 501
    (request,) = scripted.requests
    assert request.get_method() == "POST" and request.full_url == BASE + "/items"
    assert json.loads(request.data) == {"type": "Issue", "id": 9001}


def test_adding_an_issue_accepts_an_answer_wrapped_in_value():
    assert client(Scripted({"value": {"id": 502}})).add_issue(9001) == 502


def test_adding_an_issue_refuses_an_answer_without_a_card_id():
    with pytest.raises(GitHubError, match="adding an Issue"):
        client(Scripted({"nothing": 1})).add_issue(9001)


def test_an_issue_already_on_the_board_uses_its_existing_card():
    card = {"id": 700, "content_type": "Issue", "content": {"id": 9001}}
    scripted = Scripted(422, [{"id": 1, "content_type": "PullRequest"}, card])
    assert client(scripted).add_issue(9001) == 700


def test_a_card_that_is_slow_to_appear_is_looked_up_again_after_a_pause():
    card = {"id": 700, "content_type": "Issue", "content": {"id": 9001}}
    pauses = []
    scripted = Scripted(422, [], [card])
    assert client(scripted, sleep=pauses.append).add_issue(9001) == 700
    assert pauses == [2.0]


def test_an_issue_that_is_nowhere_on_the_board_is_reported():
    scripted = Scripted(422, *([[]] * 5))
    with pytest.raises(GitHubError, match="HTTP 422.*not on the board"):
        client(scripted, sleep=lambda seconds: None).add_issue(9001)


def test_another_refusal_is_not_taken_for_an_existing_card():
    with pytest.raises(ProjectError) as caught:
        client(Scripted(403)).add_issue(9001)
    assert caught.value.code == 403
    assert SECRET not in str(caught.value) and SECRET not in repr(caught.value)


def test_issue_item_ignores_other_cards():
    cards = [
        {"id": 1, "content_type": "PullRequest", "content": {"id": 9001}},
        {"id": 2, "content_type": "Issue", "content": {"id": 5}},
        {"id": 3, "content_type": "Issue", "content": "x"},
    ]
    assert client(Scripted(cards)).issue_item(9001) is None
