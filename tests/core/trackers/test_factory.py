import urllib.error
import urllib.request
from typing import Any

import pytest

from core.settings import Settings
from core.trackers.errors import TrackerError
from core.trackers.factory import browse_template, tracker_for
from core.trackers.github.adapter import GitHubTracker
from core.trackers.jira.adapter import JiraTracker
from core.trackers.names import StatusNames


def settings(**overrides: Any) -> Settings:
    values: dict[str, Any] = {
        "_env_file": None,
        "tracker": "jira",
        "jira_site_url": "https://x.atlassian.net",
        "jira_email": "a@b.com",
        "jira_api_token": "t",
        "jira_project_key": "SMT",
        "jira_status_in_review": "Needs review",
    }
    values.update(overrides)
    return Settings(**values)


def test_jira_settings_give_a_jira_tracker():
    tracker = tracker_for(settings())
    try:
        assert isinstance(tracker, JiraTracker)
        assert tracker.space == "SMT"
        assert tracker.client.site_url == "https://x.atlassian.net"
        assert tracker.names == StatusNames.from_settings(settings())
        assert tracker.names.in_review == "Needs review"
    finally:
        tracker.close()


def test_missing_jira_site_raises_tracker_error_naming_the_projects_page():
    with pytest.raises(TrackerError, match="Projects page"):
        tracker_for(settings(jira_site_url=""))


GITHUB = {
    "tracker": "github",
    "repository": "owner/app",
    "tracker_key": "SMT",
    "github_project_number": 3,
    "github_token": "ghp_issuetoken",
}


def test_github_settings_give_a_github_tracker():
    tracker = tracker_for(settings(**GITHUB, github_project_token="ghp_boardtoken"))
    assert isinstance(tracker, GitHubTracker)
    assert (tracker.code, tracker.issues.repository) == ("SMT", "owner/app")
    assert (tracker.project.owner, tracker.project.number) == ("owner", 3)
    assert tracker.names == StatusNames.from_settings(settings())
    assert tracker.project.token_variable == "BRIGADE_GITHUB_PROJECT_TOKEN"


def test_github_requests_carry_the_real_tokens(monkeypatch):
    seen = []

    def refuse(request, timeout=None):
        seen.append(request.get_header("Authorization"))
        raise urllib.error.URLError("no network in tests")

    monkeypatch.setattr(urllib.request, "urlopen", refuse)
    tracker = tracker_for(settings(**GITHUB, github_project_token="ghp_boardtoken"))
    for call in (lambda: tracker.issues.get_issue(1), tracker.project.project):
        with pytest.raises(TrackerError):
            call()
    assert seen == ["Bearer ghp_issuetoken", "Bearer ghp_boardtoken"]


def test_the_board_falls_back_to_the_issue_token():
    tracker = tracker_for(settings(**GITHUB))
    assert tracker.project.token == "ghp_issuetoken"
    assert tracker.project.token_variable == "BRIGADE_GITHUB_TOKEN"


@pytest.mark.parametrize(
    ("missing", "named"),
    [
        ({"repository": ""}, "repository"),
        ({"tracker_key": ""}, "key"),
        ({"github_project_number": None}, "Project number"),
        ({"github_token": ""}, "BRIGADE_GITHUB_TOKEN"),
    ],
)
def test_missing_github_settings_are_named(missing, named):
    with pytest.raises(TrackerError, match=named) as info:
        tracker_for(settings(**{**GITHUB, **missing}))
    assert "ghp_issuetoken" not in str(info.value)


@pytest.mark.parametrize(
    ("overrides", "template"),
    [
        ({}, "https://x.atlassian.net/browse/{key}"),
        ({"jira_site_url": "https://x.atlassian.net/"}, "https://x.atlassian.net/browse/{key}"),
        ({"jira_site_url": ""}, ""),
        (GITHUB, "https://github.com/owner/app/issues/{number}"),
        ({**GITHUB, "repository": " /owner/app/ "}, "https://github.com/owner/app/issues/{number}"),
        ({**GITHUB, "repository": "app"}, ""),
    ],
)
def test_the_browse_template_is_the_address_of_an_item(overrides, template):
    assert browse_template(settings(**overrides)) == template


def test_the_template_gives_the_address_the_tracker_gives():
    for values in ({}, GITHUB):
        own = settings(**values)
        tracker = tracker_for(own)
        number = "12"
        filled = browse_template(own).replace("{key}", "SMT-12").replace("{number}", number)
        assert filled == tracker.browse_url("SMT-12")
        tracker.close()


@pytest.mark.parametrize(
    "bad",
    [{"github_project_number": -1}, {"github_project_number": 0}, {"repository": "a/b/c"}],
)
def test_github_settings_the_clients_refuse_raise_tracker_error(bad):
    with pytest.raises(TrackerError, match="Projects page"):
        tracker_for(settings(**{**GITHUB, **bad}))


def test_any_value_a_github_client_refuses_is_a_tracker_error(monkeypatch):
    def refuse(*_args, **_kwargs):
        raise ValueError("Repository must be in OWNER/REPO format.")

    monkeypatch.setattr("core.trackers.factory.IssuesClient", refuse)
    with pytest.raises(TrackerError, match="OWNER/REPO format. Fix it on the Projects page"):
        tracker_for(settings(**GITHUB))
