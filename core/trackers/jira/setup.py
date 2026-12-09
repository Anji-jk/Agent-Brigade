"""Is a Jira space set up for Brigade? Reads only.

The connection, the space, its Story and Sub-task work types and the five status names. A
status name Jira does not list is a warning, not a stop: some accounts cannot read the list,
and a move to a missing status fails on its own later with a clear message.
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
        known = set()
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
            SetupCheck(False, f"Cannot sign in to {client.site_url}: {exc}", SETTINGS_FIX)
        )
        return report()
    checks.append(SetupCheck(True, f"Signed in to {client.site_url} as {me.get('displayName')}"))
    if not space:
        checks.append(SetupCheck(False, "This project has no Jira key.", "Add it on Projects."))
        return report()
    try:
        project = client.project(space)
    except TrackerError as exc:
        checks.append(SetupCheck(False, str(exc), "Check the Jira key on the Projects page."))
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
        checks.append(SetupCheck(False, str(exc), SETTINGS_FIX))
    return report()
