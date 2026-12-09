"""Read a repository's issues through GitHub's REST API: one, all, parents, sub-issues.

GitHub's Issues endpoints also return pull requests (with a `pull_request` key); they are
never items and are left out everywhere here. Endpoints, as GitHub's REST reference gives them:

* `GET /repos/{owner}/{repo}/issues?state=all&per_page=100&page=N`: every issue, newest first.
* `GET /repos/{owner}/{repo}/issues/{n}`: one issue; 404 when there is none.
* `GET /repos/{owner}/{repo}/issues/{n}/parent`: the parent of a sub-issue; 404 when it has none.
  Only asked when an issue does not carry `parent_issue_url`, which every issue in GitHub's
  issue schema has (null without a parent).
* `GET /repos/{owner}/{repo}/issues/{n}/sub_issues?per_page=100`: the sub-issues of an issue, in
  GitHub's order. A parent holds at most 100, so more than that is refused, not cut short.
* `GET /repos/{owner}/{repo}/issues/{n}/dependencies/blocked_by?per_page=100`: the issues #n is
  blocked by (GitHub's issue dependencies).
"""

from typing import Any

from core.trackers.errors import TrackerError
from core.trackers.github.clients.issues import IssuesClient
from core.trackers.github.clients.transport import API, GitHubError

MAX_ISSUES = 5000
MAX_SUB_ISSUES = 100
PAGE = 100


def is_pull_request(issue: Any) -> bool:
    return not isinstance(issue, dict) or "pull_request" in issue


def _absent(read):
    """What `read` gives, or None when GitHub answers 404."""
    try:
        return read()
    except GitHubError as exc:
        if exc.status == 404:
            return None
        raise


def find_issue(client: IssuesClient, number: int) -> dict[str, Any] | None:
    """Issue `number`, or None when there is none or it is a pull request."""
    issue = _absent(lambda: client.read(f"issues/{number}"))
    return None if issue is None or is_pull_request(issue) else issue


def _same_repository(client: IssuesClient, url: str | None, tail: str = "") -> str | None:
    """The rest of `url` after this repository's API address and `tail`, else None."""
    prefix = f"{API}/repos/{client.repository}{tail}".lower()
    if not url or not url.lower().startswith(prefix):
        return None
    return url[len(prefix) :]


def parent_number(client: IssuesClient, issue: dict[str, Any]) -> int | None:
    """The number of the issue's parent in this repository, or None.

    A parent in another repository has no key in this project, so it counts as none.
    """
    if "parent_issue_url" in issue:
        rest = _same_repository(client, issue.get("parent_issue_url"), "/issues/")
        return int(rest) if rest and rest.isdigit() else None
    parent = _absent(lambda: client.read(f"issues/{issue['number']}/parent"))
    if not isinstance(parent, dict) or not isinstance(parent.get("number"), int):
        return None
    repository = parent.get("repository_url")
    if repository is not None and _same_repository(client, repository) != "":
        return None
    return parent["number"]


def all_issues(client: IssuesClient, limit: int = MAX_ISSUES) -> list[dict[str, Any]]:
    """Every issue of the repository, open and closed, in number order.

    All or nothing: a repository with more than `limit` issues raises instead of giving the
    first ones, since items past the limit would look deleted to a sync.
    """
    found: list[dict[str, Any]] = []
    page = 1
    while True:
        items = client.read(f"issues?state=all&per_page={PAGE}&page={page}")
        if not isinstance(items, list):
            raise GitHubError("Unexpected response when listing Issues.")
        found += [item for item in items if not is_pull_request(item)]
        if len(found) > limit:
            raise TrackerError(
                f"Repository {client.repository} has more than {limit} issues. Brigade reads "
                "all of them or none, so nothing was read."
            )
        if len(items) < PAGE:
            return sorted(found, key=lambda issue: issue["number"])
        page += 1


def sub_issues(client: IssuesClient, number: int) -> list[dict[str, Any]]:
    """The sub-issues of issue `number`, in GitHub's order; raises over 100."""
    found = client.list_sub_issues(number, max_pages=MAX_SUB_ISSUES // PAGE + 1)
    if len(found) > MAX_SUB_ISSUES:
        raise TrackerError(
            f"Issue #{number} has more than {MAX_SUB_ISSUES} sub-issues, more than GitHub "
            "allows one parent; split it before Brigade reads it."
        )
    return [item for item in found if not is_pull_request(item)]


def blocked_by(client: IssuesClient, number: int) -> list[int]:
    """The numbers of the issues of this repository that issue `number` is blocked by, in
    GitHub's order. A blocker in another repository has no key here, so it is left out."""
    return [
        item["number"]
        for item in client.list_blocked_by(number)
        if not is_pull_request(item)
        and isinstance(item.get("number"), int)
        and _same_repository(client, item.get("repository_url")) == ""
    ]
