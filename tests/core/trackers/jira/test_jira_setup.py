"""Is a Jira space set up for Brigade: what stops it, and what only warns."""

import httpx

from core.trackers.jira.setup import check_setup
from core.trackers.names import StatusNames
from tests.core.trackers.jira_client_setup import TOKEN, make
from tests.doubles.jira import FakeJira

NAMES = StatusNames("To Do", "In Progress", "In Review", "Done", "Error")


def oks(report):
    return [check.ok for check in report.checks]


def test_a_good_space_is_ready():
    jira = FakeJira()
    report = check_setup(jira.client(), "SMT", NAMES)
    assert report.tracker == "jira"
    assert report.ready
    assert oks(report) == [True, True, True, True]


def test_unreachable_jira_stops_at_the_connection():
    jira = FakeJira()
    jira.down = True
    report = check_setup(jira.client(), "SMT", NAMES)
    assert oks(report) == [False]
    assert report.checks[0].fix
    assert not report.ready


def test_a_project_without_a_space_is_not_ready():
    report = check_setup(FakeJira().client(), "", NAMES)
    assert oks(report) == [True, False]


def test_an_unreadable_space_is_not_ready():
    def handler(request):
        if request.url.path.endswith("/myself"):
            return httpx.Response(200, json={"displayName": "A"})
        return httpx.Response(404, json={})

    report = check_setup(make(handler), "SMT", NAMES)
    assert oks(report) == [True, False]
    assert "SMT" in report.checks[1].what


def test_a_space_without_a_sub_task_type_is_not_ready():
    jira = FakeJira()
    jira.issue_types = [t for t in jira.issue_types if t["hierarchyLevel"] != -1]
    report = check_setup(jira.client(), "SMT", NAMES)
    assert oks(report) == [True, True, False, True]
    assert not report.ready


def test_a_missing_status_name_only_warns():
    jira = FakeJira()
    jira.statuses = ["To Do", "In Progress", "Done", "Error"]
    report = check_setup(jira.client(), "SMT", NAMES)
    assert oks(report) == [True, True, True, None]
    assert "In Review" in report.checks[3].what
    assert report.ready


def statuses_fail(answer):
    """A Jira that signs in and reads the space, then answers the status list with `answer`."""

    def handler(request):
        path = request.url.path
        if path.endswith("/myself"):
            return httpx.Response(200, json={"displayName": "A"})
        if path.endswith("/statuses"):
            return answer(request)
        return httpx.Response(200, json={"key": "SMT", "issueTypes": FakeJira().issue_types})

    return make(handler)


def test_a_status_list_jira_refuses_only_warns():
    report = check_setup(statuses_fail(lambda _r: httpx.Response(403, json={})), "SMT", NAMES)
    assert oks(report) == [True, True, True, None]
    assert "403" in report.checks[3].what
    assert report.checks[3].fix
    assert report.ready


def test_a_status_list_that_cannot_be_reached_only_warns():
    def unreachable(request):
        raise httpx.ConnectError("down", request=request)

    report = check_setup(statuses_fail(unreachable), "SMT", NAMES)
    assert oks(report) == [True, True, True, None]
    assert "unreachable" in report.checks[3].what and report.checks[3].fix
    assert report.ready


def test_the_jira_token_never_appears_in_any_check_text():
    def handler(request):
        if request.url.path.endswith("/myself"):
            return httpx.Response(200, json={"displayName": "A"})
        return httpx.Response(401, json={"message": TOKEN})

    report = check_setup(make(handler), "SMT", NAMES)
    assert not any(TOKEN in f"{c.what} {c.fix} {c.url}" for c in report.checks)
