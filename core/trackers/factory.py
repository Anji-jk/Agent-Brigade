"""Builds the tracker a project's settings name. The only place that tests `settings.tracker`."""

import re
from collections.abc import Callable

from core.settings import Settings
from core.trackers.contract import Tracker
from core.trackers.errors import TrackerError
from core.trackers.github.adapter import GitHubTracker
from core.trackers.github.clients.issues import IssuesClient
from core.trackers.github.clients.projects import ProjectClient
from core.trackers.github.clients.transport import PROJECT_TOKEN_VARIABLE
from core.trackers.jira.adapter import JiraTracker
from core.trackers.jira.client import JiraClient
from core.trackers.names import StatusNames

TrackerFactory = Callable[[Settings], Tracker]
ISSUE_TOKEN_VARIABLE = "BRIGADE_GITHUB_TOKEN"
OWNER_REPO = re.compile(r"[^/\s]+/[^/\s]+")


def tracker_for(settings: Settings) -> Tracker:
    """The tracker for `settings`; raises TrackerError when its site or credentials are missing."""
    if settings.tracker == "github":
        return github_tracker(settings)
    return JiraTracker(
        JiraClient.from_settings(settings),
        settings.jira_project_key,
        StatusNames.from_settings(settings),
    )


def browse_template(settings: Settings) -> str:
    """The address of an item's page, with `{key}` (SMT-12) or `{number}` (12) to fill in, as the
    tracker's `browse_url` gives it; "" when the settings do not tell. Reads no network."""
    if settings.tracker == "github":
        repository = settings.repository.strip().strip("/")
        if "/" not in repository:
            return ""
        return f"https://github.com/{repository}/issues/{{number}}"
    site = settings.jira_site_url.strip().rstrip("/")
    return f"{site}/browse/{{key}}" if site else ""


def github_tracker(settings: Settings) -> GitHubTracker:
    """The GitHub adapter; the board's token falls back to the issue token when it is unset."""
    repository = settings.repository.strip().strip("/")
    issue_token = settings.github_token.get_secret_value()
    project_token = settings.github_project_token.get_secret_value()
    missing = [
        what
        for what, value in (
            ("the repository (OWNER/REPO)", OWNER_REPO.fullmatch(repository) is not None),
            ("the key code", bool(settings.tracker_key)),
            ("the Project number", (settings.github_project_number or 0) >= 1),
            (ISSUE_TOKEN_VARIABLE + " in .env", bool(issue_token)),
        )
        if not value
    ]
    if missing:
        raise TrackerError(
            "This GitHub project is missing "
            + ", ".join(missing)
            + ". Set them on the Projects page (the token in .env)."
        )
    try:
        project = ProjectClient(
            repository.split("/")[0],
            int(settings.github_project_number or 0),
            token=project_token or issue_token,
            token_variable=PROJECT_TOKEN_VARIABLE if project_token else ISSUE_TOKEN_VARIABLE,
        )
        issues = IssuesClient(repository, issue_token)
    except ValueError as exc:  # a value the clients refuse: told as a tracker problem
        raise TrackerError(f"{exc} Fix it on the Projects page.") from None
    return GitHubTracker(issues, project, settings.tracker_key, StatusNames.from_settings(settings))
