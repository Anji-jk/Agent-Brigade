"""A GitHub item's labels, comments and "blocked by" dependencies.

Endpoints, as GitHub's REST reference gives them:

* `POST /repos/{owner}/{repo}/issues/{n}/labels {labels}`: adds labels and keeps the others;
  GitHub creates a label the repository does not have yet.
* `DELETE /repos/{owner}/{repo}/issues/{n}/labels/{name}`: takes one off; 404 when it is not on.
* `POST /repos/{owner}/{repo}/issues/{n}/comments {body}`: one new comment.
* `POST /repos/{owner}/{repo}/issues/{n}/dependencies/blocked_by {issue_id}`: #n is blocked by
  the issue with that `id` (not its number); 201, or 422 when GitHub refuses it.
* `GET /repos/{owner}/{repo}/issues/{n}/dependencies/blocked_by`: what #n is blocked by (reads.py).

See https://docs.github.com/en/rest/issues/issue-dependencies and
https://docs.github.com/en/rest/issues/labels.
"""

from collections.abc import Sequence
from typing import Any

from core.trackers.errors import TrackerError
from core.trackers.github import reads
from core.trackers.github.changes.writes import Writes
from core.trackers.github.clients.transport import GitHubError
from core.trackers.github.items import labels_of


class Links:
    """Labels, comments and dependencies of one repository's issues; `writes` spaces each."""

    def __init__(self, writes: Writes) -> None:
        self.writes, self.issues = writes, writes.issues

    def _issue(self, number: int, doing: str) -> dict[str, Any]:
        issue = reads.find_issue(self.issues, number)
        if issue is None:
            raise TrackerError(
                f"Issue #{number} was not found in {self.issues.repository}, so Brigade could "
                f"not {doing}."
            )
        return issue

    def edit_labels(self, number: int, add: Sequence[str], remove: Sequence[str]) -> None:
        """Add the labels the issue lacks and take off those it has; names match without case."""
        have = labels_of(self._issue(number, "change its labels"))
        has = {label.lower() for label in have}
        new = [label for label in dict.fromkeys(str(x).strip() for x in add) if label]
        new = [label for label in new if label.lower() not in has]
        if new:
            self.writes.write(
                lambda: self.issues.add_issue_labels(number, new), f"label issue #{number}"
            )
        going = {str(label).strip().lower() for label in remove}
        for label in (label for label in have if label.lower() in going):
            try:
                self.writes.write(
                    lambda name=label: self.issues.remove_issue_label(number, name),
                    f"take a label off issue #{number}",
                )
            except GitHubError as exc:
                if exc.status != 404:  # 404: someone took it off meanwhile
                    raise

    def add_comment(self, number: int, text: str) -> None:
        """Post `text` as a new comment, once per call."""
        self.writes.write(
            lambda: self.issues.add_issue_comment(number, text), f"comment on issue #{number}"
        )

    def add_blocked_by(self, blocker: int, blocked: int) -> None:
        """Mark #blocked as blocked by #blocker, unless it is already."""
        if blocker == blocked:
            raise TrackerError(f"Issue #{blocked} cannot be blocked by itself.")
        blocker_id = self._issue(blocker, f"mark #{blocked} as blocked by it")["id"]
        self._issue(blocked, f"mark it as blocked by #{blocker}")
        found = self.writes.call(
            lambda: reads.blocked_by(self.issues, blocked), f"read what #{blocked} is blocked by"
        )
        if blocker in found:
            return
        refused = (
            f"GitHub refused to mark #{blocked} as blocked by #{blocker} in "
            f"{self.issues.repository} (HTTP 422) and did not say why. Check that issue "
            f"dependencies can be used in this repository, and that #{blocker} is not itself "
            f"blocked by #{blocked}."
        )
        self.writes.write(
            lambda: self.issues.add_blocked_by(blocked, blocker_id),
            f"mark #{blocked} as blocked by #{blocker}",
            hints={422: refused},
        )
