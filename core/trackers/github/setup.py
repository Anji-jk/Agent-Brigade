"""Is a GitHub repository and its board set up for Brigade? Reads only: nothing is created.

Each check is fine (True), missing (False, it stops planning) or cannot be told (None):

* The repository can be read, and the issue token's account may write its issues. GitHub's
  `GET /repos/{o}/{r}` gives the signed-in account's `permissions` on the repository; it does not
  show what a fine-grained token itself may do, so that part is said, not checked.
* The issue types Epic, Story and Sub-task (Bug is optional), in setup_types.py.
* The Project can be read and its token has the `project` scope (from `X-OAuth-Scopes`, which
  GitHub sends only for a classic token).
* The board has a Status field with an option for each of the five status names.

A failed request becomes a failing check that says what to look at; it never holds a token or
GitHub's reply. One failure does not hide the checks that can still run.
"""

from core.trackers.contract import SetupCheck, SetupReport
from core.trackers.errors import TrackerError
from core.trackers.github.board import status_options
from core.trackers.github.clients.issues import IssuesClient
from core.trackers.github.clients.projects import ProjectClient
from core.trackers.github.clients.transport import PROJECT_TOKEN_VARIABLE, GitHubError
from core.trackers.github.setup_types import ISSUE_TOKEN, TOKENS_URL, type_checks
from core.trackers.names import StatusNames

NAME = "github"
FINE_GRAINED_URL = "https://github.com/settings/personal-access-tokens"
WRITE_ROLES = ("admin", "maintain", "push")  # triage cannot edit other people's issue bodies


def repository_checks(issues: IssuesClient) -> list[SetupCheck]:
    repo = issues.repository
    try:
        found = issues.repository_info()
    except GitHubError as exc:
        return [
            SetupCheck(
                False,
                f"Repository {repo} cannot be read: {exc.reason()}.",
                f"Check the repository on the Projects page, and that the token in {ISSUE_TOKEN} "
                "may read it.",
                f"https://github.com/{repo}",
            )
        ]
    return [SetupCheck(True, f"Repository {repo} can be read"), _writes(repo, found)]


def _writes(repo: str, found: object) -> SetupCheck:
    permissions = found.get("permissions") if isinstance(found, dict) else None
    fix = f"The token in {ISSUE_TOKEN} needs Issues: Read and write on {repo}."
    if not isinstance(permissions, dict):
        return SetupCheck(
            None,
            f"Whether the issue token may write issues in {repo} could not be read.",
            fix,
            FINE_GRAINED_URL,
        )
    if any(permissions.get(role) is True for role in WRITE_ROLES):
        return SetupCheck(
            True,
            f"The issue token's account may write issues in {repo} (what the token itself may "
            "do is not shown: it needs Issues: Read and write)",
        )
    what = (
        f"The issue token's account has only triage access to {repo}: triage may label and "
        "close issues but cannot edit the text of issues other people wrote, which Brigade "
        "must do (it needs write)."
        if permissions.get("triage") is True
        else f"The issue token's account may only read {repo}: it cannot write issues, "
        "labels or comments."
    )
    return SetupCheck(
        False,
        what,
        "Give the account write access to the repository, or use a token of an account "
        "that has it.",
        f"https://github.com/{repo}/settings/access",
    )


def board_checks(project: ProjectClient) -> list[SetupCheck]:
    where = f"Project {project.number} of {project.owner}"
    url = f"https://github.com/users/{project.owner}/projects/{project.number}"
    try:
        response = project.project()
    except GitHubError as exc:
        return [
            SetupCheck(
                False,
                f"{where} cannot be read: {exc.reason()}.",
                "Check the owner and the Project number on the Projects page, and that "
                f"{project.token_variable} holds a classic token with the 'project' scope "
                "(a user's Project refuses fine-grained tokens).",
                url,
            ),
            SetupCheck(
                False,
                "The board's Status field was not checked: the Project cannot be read.",
                "Fix the line above, then check again.",
                url,
            ),
        ]
    return [SetupCheck(True, f"{where} can be read"), _scope(project, response.scopes)]


def _scope(project: ProjectClient, scopes: frozenset[str] | None) -> SetupCheck:
    fix = f"Set {PROJECT_TOKEN_VARIABLE} in .env to a classic token with the 'project' scope."
    held = f"the board's token (in {project.token_variable})"
    if scopes is None:
        return SetupCheck(
            False,
            f"Fine-grained project token: {held} sends no scopes, and a fine-grained project "
            "token cannot write to a user Project; use a classic token with the `project` scope.",
            fix,
            TOKENS_URL,
        )
    if "project" in scopes:
        return SetupCheck(True, "The board's token has the `project` scope")
    return SetupCheck(
        False,
        f"The board's token lacks the `project` scope; it has: {', '.join(sorted(scopes))}.",
        fix,
        TOKENS_URL,
    )


def status_checks(project: ProjectClient, names: StatusNames) -> list[SetupCheck]:
    url = f"https://github.com/users/{project.owner}/projects/{project.number}"
    try:
        _field, options = status_options(project)
    except GitHubError as exc:
        return [
            SetupCheck(
                False,
                f"The board's Status field could not be read: {exc.reason()}.",
                f"Check that {project.token_variable} holds a classic token with the 'project' "
                "scope, and that the Project still exists.",
                url,
            )
        ]
    except TrackerError:
        return [
            SetupCheck(
                False,
                "The board has no Status field.",
                "Add a single-select field named Status with an option for each of: "
                + ", ".join(names.all())
                + ".",
                url,
            )
        ]
    have = {name.strip().lower() for name in options}
    missing = [name for name in names.all() if name.strip().lower() not in have]
    if not missing:
        return [SetupCheck(True, f"The board's Status field has {', '.join(names.all())}")]
    listed = ", ".join(missing)
    return [
        SetupCheck(
            False,
            f"The board's Status field has no option for {listed}.",
            f"Add the options {listed} to the board's Status field, or change the status names "
            "on the Projects page.",
            url,
        )
    ]


def check_setup(issues: IssuesClient, project: ProjectClient, names: StatusNames) -> SetupReport:
    checks = repository_checks(issues) + type_checks(issues, project)
    board = board_checks(project)
    checks += board
    if board[0].ok:
        checks += status_checks(project, names)
    return SetupReport(NAME, tuple(checks))
