"""Is a Jira space set up for Brigade? Reads only.

The connection, the space, its Story and Sub-task work types and the five status names. Only a
failed connection, space or work type is a stop. A status name Jira does not list is a warning:
a move to a missing status fails on its own later with a clear message. So is a status list Jira
refuses to give or cannot be reached for: then none of the five names can be confirmed, which
the report says. A refused request is told by its HTTP status alone, never with
Jira's reply, so no text Jira sent back reaches the report.
"""

from typing import Any

from core.trackers.contract import SetupCheck, SetupReport, WorkTypes
from core.trackers.errors import TrackerError
from core.trackers.jira.client import JiraClient
from core.trackers.jira.errors import JiraError
from core.trackers.names import StatusNames

NAME = "jira"
SETTINGS_FIX = (
    "Check the Jira site on the Projects page, and JIRA_EMAIL and JIRA_API_TOKEN in .env."
)
REFUSED = {
    401: "Jira refused the email and API token (HTTP 401).",
    403: "This account has no permission for it (HTTP 403).",
    404: "Jira found nothing there, or this account cannot see it (HTTP 404).",
}


def plain(exc: TrackerError) -> str:
    """Why a request failed, without what Jira sent back."""
    status = getattr(exc, "status", None)
    if status is None:
        return str(exc)
    return REFUSED.get(status, f"Jira answered HTTP {status}.")


def work_types_of(project: dict[str, Any], space: str) -> WorkTypes:
    """The names this space uses for Story and Sub-task (sites differ: 'Subtask', 'Sub-task')."""
    types = project.get("issueTypes") or []
    story = next((t["name"] for t in types if t.get("name") == "Story"), None)
    subtask = next(
        (t["name"] for t in types if t.get("hierarchyLevel") == -1 or t.get("subtask") is True),
        None,
    )
    if not story or not subtask:
        raise TrackerError(f"Space {space} has no Story or no Sub-task work type.")
    return WorkTypes(story, subtask)


def _status_checks(client: JiraClient, space: str, names: StatusNames) -> list[SetupCheck]:
    try:
        known = {name.lower() for name in client.status_names(space)}
    except JiraError as exc:
        if exc.status is None:
            raise
        return [
            SetupCheck(
                None,
                f"The status names of space {space} could not be read: {plain(exc)}",
                "Give this account permission to browse the space, so its statuses can be checked.",
            )
        ]
    if not known:
        return [SetupCheck(None, "The space's status names could not be listed.")]
    missing = [name for name in names.all() if name.lower() not in known]
    if not missing:
        return [SetupCheck(True, f"Statuses: {', '.join(names.all())}")]
    return [
        SetupCheck(
            None,
            f"Jira space {space} has no status named '{name}'.",
            "Name the statuses on the Projects page as the space's workflow names them.",
        )
        for name in missing
    ]


def check_setup(client: JiraClient, space: str, names: StatusNames) -> SetupReport:
    checks: list[SetupCheck] = []

    def report() -> SetupReport:
        return SetupReport(NAME, tuple(checks))

    try:
        me = client.myself()
    except TrackerError as exc:
        checks.append(
            SetupCheck(False, f"Cannot sign in to {client.site_url}: {plain(exc)}", SETTINGS_FIX)
        )
        return report()
    checks.append(SetupCheck(True, f"Signed in to {client.site_url} as {me.get('displayName')}"))
    if not space:
        checks.append(SetupCheck(False, "This project has no Jira key.", "Add it on Projects."))
        return report()
    try:
        project = client.project(space)
    except TrackerError as exc:
        checks.append(
            SetupCheck(
                False,
                f"Jira space {space} cannot be read: {plain(exc)}",
                "Check the Jira key on the Projects page.",
            )
        )
        return report()
    checks.append(SetupCheck(True, f"Space {space} can be read"))
    try:
        types = work_types_of(project, space)
    except TrackerError as exc:
        checks.append(SetupCheck(False, str(exc), "Add the work type in the space's settings."))
    else:
        checks.append(SetupCheck(True, f"Work types: {types.story}, {types.sub_task}"))
    try:
        checks += _status_checks(client, space, names)
    except TrackerError as exc:
        checks.append(SetupCheck(None, plain(exc), SETTINGS_FIX))
    return report()
