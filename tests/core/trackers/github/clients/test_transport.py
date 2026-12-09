"""What the GitHub clients share: errors, paging and the requests of a Project."""

import io
import json
import urllib.error
from email.message import Message

import pytest

from core.trackers.errors import TrackerError
from core.trackers.github.clients import transport
from core.trackers.github.clients.projects import ProjectClient
from core.trackers.github.clients.transport import (
    PROJECT_TOKEN_VARIABLE,
    GitHubError,
    ProjectError,
    Response,
    next_link,
)

SECRET = "ghp_" + "S" * 36
OWNER, NUMBER = "Anji-jk", 2
BASE = f"https://api.github.com/users/{OWNER}/projectsV2/{NUMBER}"


class Headers(dict):
    def get(self, key, default=None):
        return super().get(key, default)


class Reply:
    def __init__(self, body, link=None):
        self._body = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.headers = Headers({"Link": link} if link else {})

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class Opener:
    """Answers each request in turn: a Reply, an HTTP status, or an exception to raise."""

    def __init__(self, *answers):
        self.answers, self.requests = list(answers), []

    def __call__(self, request, timeout=None):
        self.requests.append(request)
        answer = self.answers.pop(0)
        if isinstance(answer, int):
            raise urllib.error.HTTPError(
                request.full_url, answer, "no", Message(), io.BytesIO(b"{}")
            )
        if isinstance(answer, Exception):
            raise answer
        return answer


def client(opener, token: str | None = SECRET, variable=PROJECT_TOKEN_VARIABLE):
    return ProjectClient(OWNER, NUMBER, token=token, token_variable=variable, opener=opener)


# --- the errors --------------------------------------------------------------------------------


def test_the_errors_are_tracker_errors_and_a_project_error_has_a_code():
    assert issubclass(GitHubError, TrackerError) and issubclass(ProjectError, GitHubError)
    assert ProjectError("no", 404).code == 404
    assert ProjectError("no").code is None
    assert GitHubError("no").status is None
    assert GitHubError("no", 500).status == 500


def test_the_project_token_variable_is_a_name_not_a_value():
    assert PROJECT_TOKEN_VARIABLE == "BRIGADE_GITHUB_PROJECT_TOKEN"


# --- paging ------------------------------------------------------------------------------------


def test_the_next_link_is_read_from_the_link_header():
    header = f'<{BASE}/items?page=2>; rel="next", <{BASE}/items?page=9>; rel="last"'
    assert next_link(header) == f"{BASE}/items?page=2"
    assert next_link(f'<{BASE}/items?page=1>; rel="prev"') is None
    assert next_link(None) is None and next_link("") is None


def test_every_page_of_a_list_is_followed():
    opener = Opener(
        Reply([{"id": 1}, "junk"], link=f'<{BASE}/fields?page=2>; rel="next"'),
        Reply([{"id": 2}]),
    )
    assert client(opener).fields() == [{"id": 1}, {"id": 2}]
    assert [r.full_url for r in opener.requests] == [
        BASE + "/fields?per_page=100",
        BASE + "/fields?page=2",
    ]


def test_a_next_page_outside_github_is_not_followed_and_never_gets_the_token():
    opener = Opener(Reply([{"id": 1}], link='<https://evil.example/x>; rel="next"'))
    with pytest.raises(GitHubError, match="outside api.github.com"):
        client(opener).fields()
    assert len(opener.requests) == 1


def test_paging_stops_after_the_page_limit(monkeypatch):
    monkeypatch.setattr(transport, "MAX_PAGES", 2)
    link = f'<{BASE}/fields?page=2>; rel="next"'
    # The page after the last one counted is fetched and dropped (as Agent-lab's code does).
    opener = Opener(*[Reply([{"id": n}], link=link) for n in (1, 2, 3)])
    assert client(opener).fields() == [{"id": 1}, {"id": 2}]


def test_a_list_that_is_not_a_list_is_refused():
    with pytest.raises(GitHubError, match="not a list"):
        client(Opener(Reply({"id": 1}))).fields()


def test_the_response_carries_its_body_scopes_and_next_page():
    response = Response({"a": 1}, frozenset({"project"}))
    assert response.next_url is None and response.scopes == {"project"}


# --- what the requests carry -------------------------------------------------------------------


def test_a_read_sends_the_token_in_the_authorization_header():
    opener = Opener(Reply({"id": 1}))
    client(opener).project()
    assert opener.requests[0].get_header("Authorization") == f"Bearer {SECRET}"


def test_a_read_without_a_token_sends_no_authorization_header():
    opener = Opener(Reply({"id": 1}))
    client(opener, token=None).project()
    assert opener.requests[0].get_header("Authorization") is None


def test_every_request_identifies_as_agent_brigade():
    opener = Opener(Reply({"id": 1}), Reply(b""))
    client(opener).project()
    client(opener).set_field(1, 2, "o1")
    assert [r.get_header("User-agent") for r in opener.requests] == ["agent-brigade"] * 2


def test_a_write_without_a_token_is_refused_before_any_request():
    opener = Opener()
    with pytest.raises(GitHubError, match=f"no token is set.*{PROJECT_TOKEN_VARIABLE}"):
        client(opener, token=None).set_field(1, 2, "o1")
    assert opener.requests == []


# --- failures ----------------------------------------------------------------------------------


@pytest.mark.parametrize("code", [401, 403, 404])
def test_a_refusal_explains_the_token_without_showing_it(code):
    with pytest.raises(GitHubError) as caught:
        client(Opener(code)).project()
    text = str(caught.value)
    assert SECRET not in text and SECRET not in repr(caught.value)
    assert f"HTTP {code}" in text and "classic token" in text and "fine-grained" in text
    assert PROJECT_TOKEN_VARIABLE in text  # which variable it used, by name


def test_a_refusal_names_the_variable_the_client_was_given():
    with pytest.raises(GitHubError, match="token in MY_VARIABLE"):
        client(Opener(403), variable="MY_VARIABLE").project()


def test_no_token_says_which_variable_to_set():
    with pytest.raises(GitHubError, match=f"no token is set.*{PROJECT_TOKEN_VARIABLE}"):
        client(Opener(401), token=None).project()


def test_another_status_is_reported_with_its_code_only():
    with pytest.raises(ProjectError) as caught:
        client(Opener(502)).project()
    assert caught.value.code == 502 and caught.value.status == 502
    assert str(caught.value) == f"GitHub returned HTTP 502 for project {NUMBER} of {OWNER}."


@pytest.mark.parametrize(
    "failure", [urllib.error.URLError(f"no route {SECRET}"), TimeoutError(SECRET)]
)
def test_a_network_failure_is_reported_without_its_detail(failure):
    with pytest.raises(GitHubError) as caught:
        client(Opener(failure)).project()
    assert type(failure).__name__ in str(caught.value) and SECRET not in str(caught.value)
    with pytest.raises(GitHubError) as caught:
        client(Opener(failure)).set_field(1, 2, "o1")
    assert type(failure).__name__ in str(caught.value) and SECRET not in str(caught.value)


def test_an_answer_that_is_not_json_is_reported():
    with pytest.raises(GitHubError, match="not JSON"):
        client(Opener(Reply(b"<html>"))).project()
    with pytest.raises(GitHubError, match="not JSON"):
        client(Opener(Reply(b"<html>"))).set_field(1, 2, "o1")


def test_a_write_that_answers_with_nothing_returns_nothing():
    assert client(Opener(Reply(b""))).set_field(1, 2, "o1") is None
