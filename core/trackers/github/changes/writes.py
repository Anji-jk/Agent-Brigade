"""Create GitHub issues as Brigade's items and write their edits, a second apart.

Endpoints, as GitHub's REST reference gives them:

* `POST /repos/{owner}/{repo}/issues {title, body, type, labels}`: a new issue; `type` is the
  name of one of the owner's issue types. 422 when the type or a label is refused.
* `POST /repos/{owner}/{repo}/issues/{n}/sub_issues {sub_issue_id}`: makes the issue with that
  `id` (not its number) a sub-issue of #n.
* `POST /users/{owner}/projectsV2/{number}/items {type, id}`: puts the issue on the board;
  422 when it is there already, and then ProjectClient.add_issue uses the card it has.
* `PATCH /repos/{owner}/{repo}/issues/{n} {title, body}`: a new title and/or body.

Creating again finds the issue made before. Each new issue carries a marker (body.py) made from
its kind, parent and summary. Before creating, the marker is searched for in two places only: the
open sub-issues of the parent, and one page of the repository's 100 newest open issues. Closed
issues are never adopted, under a parent as at the top. An issue found is used, and only the
steps it misses (the sub-issue link, the card) are done.

The search has a limit: the page of 100 also holds pull requests (GitHub counts them in
`per_page`), so fewer than 100 issues are searched. An issue left unlinked by a crash and then
pushed out of that page by newer issues before the rerun is not found, and a second issue is made.
"""

import time
from collections.abc import Callable, Mapping, Sequence
from typing import Any, TypeVar

from core.trackers.contract import WorkTypes
from core.trackers.errors import TrackerError
from core.trackers.github import body, reads
from core.trackers.github.clients.issues import IssuesClient
from core.trackers.github.clients.projects import ProjectClient
from core.trackers.github.clients.transport import GitHubError
from core.trackers.github.keys import make_key, number_of
from core.trackers.github.kinds import TYPES_URL

WRITE_GAP = 1.0  # seconds between two writes; GitHub limits fast writes
RECENT = 100  # the newest open issues searched for an issue made before a crash
EPIC_TYPE = "Epic"
TOKEN_VARIABLE = "BRIGADE_GITHUB_TOKEN"

T = TypeVar("T")


class Spacing:
    """Runs writes at least `gap` seconds apart, waiting through `sleep`."""

    def __init__(
        self,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
        gap: float = WRITE_GAP,
    ) -> None:
        self._sleep, self._clock, self._gap = sleep, clock, gap
        self._last: float | None = None

    def __call__(self, write: Callable[[], T]) -> T:
        if self._last is not None:
            wait = self._last + self._gap - self._clock()
            if wait > 0:
                self._sleep(min(wait, self._gap))
        try:
            return write()
        finally:
            self._last = self._clock()


def type_name(kind: str, types: Callable[[], WorkTypes]) -> str:
    """The issue type for `kind`: Epic, else the names the repository's issues use."""
    if kind == "epic":
        return EPIC_TYPE
    if kind == "story":
        return types().story
    if kind == "sub-task":
        return types().sub_task
    raise ValueError(f"Unknown kind of work item: {kind!r}.")


def explained(
    exc: GitHubError,
    repository: str,
    what: str,
    issue_type: str = "",
    hints: Mapping[int, str] | None = None,
) -> GitHubError:
    """`exc` as a message that says what to check; never the token or GitHub's answer.

    `hints` gives the message for an HTTP status when the call knows better what it means."""
    status = exc.status
    if hints and status in hints:
        message = hints[status]
    elif status == 422 and issue_type:
        message = (
            f"GitHub refused to {what} (HTTP 422). Check that the issue type {issue_type} exists "
            f"for the owner of {repository} (a personal account creates it at {TYPES_URL}) and "
            "that the labels are plain names."
        )
    elif status in (401, 403):
        message = (
            f"GitHub refused to {what} in {repository} (HTTP {status}). Check that the token "
            f"in {TOKEN_VARIABLE} may read and write the repository's Issues."
        )
    elif status == 404:
        message = (
            f"GitHub found nothing when asked to {what} in {repository} (HTTP 404). Check the "
            f"repository name (OWNER/REPO) and that the token in {TOKEN_VARIABLE} can see it."
        )
    else:
        return exc
    return GitHubError(message, status)


def _with_marker(issues: Sequence[dict[str, Any]], digest: str) -> dict[str, Any] | None:
    """The first open issue of `issues` with the marker of `digest`; never a pull request."""
    found = (
        i
        for i in issues
        if not reads.is_pull_request(i)
        and i.get("state") != "closed"
        and body.has_marker(i.get("body"), digest)
    )
    return next(found, None)


class Writes:
    """The writes to one repository and its board; `spaced` runs each one."""

    def __init__(
        self, issues: IssuesClient, project: ProjectClient, code: str, spaced: Spacing
    ) -> None:
        self.issues, self.project, self.code, self.spaced = issues, project, code, spaced

    def call(
        self,
        call: Callable[[], T],
        what: str,
        issue_type: str = "",
        hints: Mapping[int, str] | None = None,
    ) -> T:
        """What `call` gives; a GitHubError it raises is explained (see `explained`)."""
        try:
            return call()
        except GitHubError as exc:
            raise explained(exc, self.issues.repository, what, issue_type, hints) from None

    def write(
        self,
        call: Callable[[], T],
        what: str,
        issue_type: str = "",
        hints: Mapping[int, str] | None = None,
    ) -> T:
        """`call` run as one spaced write, its GitHubError explained."""
        return self.spaced(lambda: self.call(call, what, issue_type, hints))

    def _siblings(self, parent: int) -> list[dict[str, Any]]:
        """The parent's sub-issues; a 404 means there is no issue #parent to put the item under."""
        missing = (
            f"GitHub has no issue #{parent} in {self.issues.repository} to put the new item under "
            f"(HTTP 404). Check that {make_key(self.code, parent)} exists and is not a pull "
            f"request; if it does, check that the token in {TOKEN_VARIABLE} can see it."
        )
        return self.call(
            lambda: reads.sub_issues(self.issues, parent), "read sub-issues", hints={404: missing}
        )

    def _recent(self) -> list[dict[str, Any]]:
        return self.call(
            lambda: self.issues.list_issues(state="open", limit=RECENT), "list the open issues"
        )

    def create(
        self,
        kind: str,
        issue_type: str,
        summary: str,
        text: str,
        parent: str | None = None,
        labels: Sequence[str] = (),
        priority: str | None = None,
    ) -> str:
        """The key of the item's issue: one found by its marker, else a new one."""
        parent_number = number_of(parent, self.code) if parent else None
        digest = body.digest(kind, parent, summary)
        siblings = self._siblings(parent_number) if parent_number is not None else []
        issue = _with_marker(siblings, digest)
        linked = issue is not None
        issue = issue or _with_marker(self._recent(), digest)
        if parent_number is not None and not linked:
            if issue is not None and reads.parent_number(self.issues, issue) == parent_number:
                linked = True
            elif len(siblings) >= reads.MAX_SUB_ISSUES:
                raise TrackerError(
                    f"Issue #{parent_number} already has {reads.MAX_SUB_ISSUES} sub-issues, as "
                    "many as GitHub allows one parent; split it before adding more."
                )
        if issue is None:
            new = body.new_body(digest, text, priority)
            labels = [str(label) for label in labels]
            issue = self.write(
                lambda: self.issues.create_issue(summary, new, issue_type, labels),
                "create the issue",
                issue_type,
            )
        if parent_number is not None and not linked:
            child, number = issue["id"], issue["number"]
            refused = (
                f"GitHub refused to make #{number} a sub-issue of #{parent_number} (HTTP 422). "
                f"Check that #{number} does not already have another parent, and that "
                f"#{parent_number} has fewer than {reads.MAX_SUB_ISSUES} sub-issues."
            )
            self.write(
                lambda: self.issues.add_sub_issue(parent_number, child),
                f"make it a sub-issue of #{parent_number}",
                hints={422: refused},
            )
        self.spaced(lambda: self.project.add_issue(issue["id"]))
        return make_key(self.code, issue["number"])

    def edit(self, key: str, summary: str | None, new_body: str | None) -> None:
        """Write a new title and/or body; nothing when both are None."""
        if summary is None and new_body is None:
            return
        number = number_of(key, self.code)
        self.write(
            lambda: self.issues.update_issue(number, title=summary, body=new_body),
            f"edit issue #{number}",
        )
