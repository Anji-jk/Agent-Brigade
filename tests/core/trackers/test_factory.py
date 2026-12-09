from typing import Any

import pytest

from core.settings import Settings
from core.trackers.errors import TrackerError
from core.trackers.factory import tracker_for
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


def test_github_raises_until_built():
    with pytest.raises(TrackerError, match="GitHub tracker is not available yet"):
        tracker_for(settings(tracker="github"))
