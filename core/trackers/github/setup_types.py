"""Does the account have the issue types Brigade uses: Epic, Story and Sub-task (Bug is optional)?

GitHub lists a personal account's issue types at `GET /user/issue-types`, for the account that
owns the token (the account of the repository and the board). The board's token asks, because it
is the classic one: it needs the `read:user` scope. A type listed and turned on is fine; one
missing or turned off stops planning, because creating an item of that type would fail.

When the list cannot be read (the token lacks `read:user`, or GitHub refuses), the types are
looked for on the newest 100 issues instead: a type seen there exists; one not seen cannot be
confirmed and is a warning. Either way, how many of those issues have no type Brigade uses is
said too (listings skip them).
"""

from core.trackers.contract import SetupCheck
from core.trackers.github.clients.issues import IssuesClient
from core.trackers.github.clients.projects import ProjectClient
from core.trackers.github.clients.transport import GitHubError
from core.trackers.github.kinds import (
    KINDS,
    TYPES_URL,
    enabled_type_names,
    type_name,
    untyped_count,
)

ISSUE_TOKEN = "BRIGADE_GITHUB_TOKEN"
TOKENS_URL = "https://github.com/settings/tokens"
REQUIRED_TYPES = ("Epic", "Story", "Sub-task")
NEWEST = 100


def type_checks(issues: IssuesClient, project: ProjectClient) -> list[SetupCheck]:
    try:
        newest: list[dict] | None = issues.list_issues(state="all", limit=NEWEST)
        unread = None
    except GitHubError as exc:
        newest, unread = None, _issues_unread(issues.repository, exc)
    try:
        names = enabled_type_names(project.user_issue_types())
    except GitHubError as exc:
        checks = [_unlisted(project, exc)]
        if newest is not None:
            seen = {(type_name(issue) or "").strip().lower() for issue in newest}
            checks += [_seen_check(name, _has(name, seen), len(newest)) for name in REQUIRED_TYPES]
    else:
        listed = {name.lower() for name in names}
        checks = [_listed_check(name, _has(name, listed)) for name in REQUIRED_TYPES]
    return checks + [unread if newest is None else _untyped(issues.repository, newest)]


def _has(name: str, names: set[str]) -> bool:
    """`name` is among the lower-case type `names`; Subtask counts as Sub-task."""
    wanted = name.lower()
    return any(t == wanted or (KINDS.get(t) == "sub-task" == KINDS[wanted]) for t in names)


def _listed_check(name: str, listed: bool) -> SetupCheck:
    if listed:
        return SetupCheck(True, f"Issue type {name} exists")
    return SetupCheck(
        False,
        f"Issue type {name} is not among the account's turned-on issue types.",
        f"Create the issue type {name}, or turn it on, under Settings, Planning, Issue types.",
        TYPES_URL,
    )


def _unlisted(project: ProjectClient, exc: GitHubError) -> SetupCheck:
    return SetupCheck(
        None,
        f"The account's issue types could not be listed: {exc.reason()}. They were looked for "
        "on the newest issues instead.",
        f"Give the classic token in {project.token_variable} the `read:user` scope, so the "
        "issue types can be listed.",
        TOKENS_URL,
    )


def _seen_check(name: str, seen: bool, looked_at: int) -> SetupCheck:
    if seen:
        return SetupCheck(True, f"Issue type {name} is in use")
    return SetupCheck(
        None,
        f"Issue type {name} is not used by any of the newest {looked_at} issues, so whether it "
        "exists cannot be told: please confirm it does.",
        f"Make sure the issue type {name} exists; create it if it does not.",
        TYPES_URL,
    )


def _issues_unread(repository: str, exc: GitHubError) -> SetupCheck:
    return SetupCheck(
        False,
        f"The issues of {repository} could not be listed: {exc.reason()}.",
        f"Check that the token in {ISSUE_TOKEN} may read the repository's issues.",
    )


def _untyped(repository: str, newest: list[dict]) -> SetupCheck:
    untyped = untyped_count(newest)
    if not untyped:
        return SetupCheck(True, "Every issue looked at has a type Brigade uses")
    return SetupCheck(
        None,
        f"{untyped} of the newest {len(newest)} issues have no issue type Brigade uses "
        "(Epic, Story, Sub-task or Bug); Brigade skips them.",
        "Give them one of those types if Brigade should see them.",
        f"https://github.com/{repository}/issues",
    )
