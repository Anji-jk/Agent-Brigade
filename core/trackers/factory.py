"""Builds the tracker a project's settings name. The only place that tests `settings.tracker`."""

from collections.abc import Callable

from core.settings import Settings
from core.trackers.contract import Tracker
from core.trackers.errors import TrackerError
from core.trackers.jira.adapter import JiraTracker
from core.trackers.jira.client import JiraClient
from core.trackers.names import StatusNames

TrackerFactory = Callable[[Settings], Tracker]


def tracker_for(settings: Settings) -> Tracker:
    """The tracker for `settings`; raises TrackerError when its site or credentials are missing."""
    if settings.tracker == "github":
        raise TrackerError("The GitHub tracker is not available yet.")
    return JiraTracker(
        JiraClient.from_settings(settings),
        settings.jira_project_key,
        StatusNames.from_settings(settings),
    )
