"""The writes of the GitHub Issues client: comments, labels, creating, editing, sub-issues,
open or closed, and "blocked by" dependencies."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Sequence
from typing import Any

from core.trackers.github.clients.transport import GitHubError


class IssueWrites:
    """Mixed into IssuesClient, which sets `token`, `base_url` and `_urlopen`."""

    token: str | None
    base_url: str

    def _urlopen(self, request: urllib.request.Request) -> Any: ...

    def _post_json(
        self,
        path: str,
        payload: dict[str, Any] | None,
        method: str = "POST",
    ) -> Any:
        """Send an authenticated request (POST, PATCH or DELETE); a None payload sends no body."""
        if not self.token:
            raise GitHubError("BRIGADE_GITHUB_TOKEN is not set; writing to GitHub Issues needs it.")

        url = f"{self.base_url}/{path.lstrip('/')}"
        body = json.dumps(payload).encode("utf-8") if payload is not None else None
        request = urllib.request.Request(
            url,
            data=body,
            headers={
                "Accept": "application/vnd.github+json",
                "Content-Type": "application/json",
                "User-Agent": "agent-lab-orchestrator",
                "X-GitHub-Api-Version": "2022-11-28",
                "Authorization": f"Bearer {self.token}",
            },
            method=method,
        )

        try:
            with self._urlopen(request) as response:
                response_body = response.read()
                if not response_body:
                    return None
                return json.loads(response_body.decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raise GitHubError(
                f"GitHub API returned HTTP {exc.code} for {path}.", exc.code
            ) from None
        except (urllib.error.URLError, TimeoutError) as exc:
            raise GitHubError(f"GitHub API request failed: {type(exc).__name__}.") from None
        except json.JSONDecodeError:
            raise GitHubError("GitHub API returned invalid JSON.") from None

    def add_issue_comment(
        self,
        number: int,
        comment: str,
    ) -> dict[str, Any]:
        """Add a comment to an Issue."""
        if number < 1:
            raise ValueError("Issue number must be positive.")
        if not comment.strip():
            raise ValueError("Comment cannot be empty.")

        result = self._post_json(
            f"issues/{number}/comments",
            {"body": comment},
        )
        if not isinstance(result, dict):
            raise GitHubError("Unexpected response when adding comment.")
        return result

    def add_issue_labels(
        self,
        number: int,
        labels: list[str],
    ) -> list[dict[str, Any]]:
        """Add labels without replacing existing labels."""
        if number < 1:
            raise ValueError("Issue number must be positive.")
        if not labels or any(not x.strip() for x in labels):
            raise ValueError("Provide one or more non-empty labels.")

        result = self._post_json(
            f"issues/{number}/labels",
            {"labels": labels},
        )
        if not isinstance(result, list):
            raise GitHubError("Unexpected response when adding labels.")
        return result

    # --- the task Issues ---------------------------------------------------------------

    def create_issue(
        self,
        title: str,
        body: str,
        issue_type: str | None = None,
        labels: Sequence[str] = (),
    ) -> dict[str, Any]:
        """Create an Issue, of type ``issue_type`` (its name) with ``labels`` when given;
        returns it (with its ``id`` and ``number``)."""
        if not title.strip():
            raise ValueError("An Issue needs a title.")
        payload: dict[str, Any] = {"title": title, "body": body}
        if issue_type:
            payload["type"] = issue_type
        if labels:
            payload["labels"] = [str(label) for label in labels]
        result = self._post_json("issues", payload)
        if (
            not isinstance(result, dict)
            or not isinstance(result.get("id"), int)
            or not isinstance(result.get("number"), int)
        ):
            raise GitHubError("Unexpected response when creating an Issue.")
        return result

    def update_issue(self, number: int, title: str | None = None, body: str | None = None) -> None:
        """Change an Issue's title and/or body; None leaves that part as it is."""
        if number < 1:
            raise ValueError("Issue number must be positive.")
        payload: dict[str, Any] = {}
        if title is not None:
            if not title.strip():
                raise ValueError("An Issue needs a title.")
            payload["title"] = title
        if body is not None:
            payload["body"] = body
        if not payload:
            raise ValueError("Give a title or a body to change.")
        self._post_json(f"issues/{number}", payload, method="PATCH")

    def add_sub_issue(self, parent_number: int, sub_issue_id: int) -> None:
        """Make the Issue with this ``id`` (not its number) a sub-issue of the parent."""
        if parent_number < 1 or sub_issue_id < 1:
            raise ValueError("Issue numbers and ids are positive.")
        self._post_json(f"issues/{parent_number}/sub_issues", {"sub_issue_id": sub_issue_id})

    def close_issue(self, number: int) -> None:
        """Close an Issue as completed (a task that is done)."""
        if number < 1:
            raise ValueError("Issue number must be positive.")
        self._post_json(
            f"issues/{number}", {"state": "closed", "state_reason": "completed"}, method="PATCH"
        )

    def reopen_issue(self, number: int) -> None:
        """Open a closed Issue again."""
        if number < 1:
            raise ValueError("Issue number must be positive.")
        self._post_json(f"issues/{number}", {"state": "open"}, method="PATCH")

    def remove_issue_label(self, number: int, label: str) -> None:
        """Take one label off an Issue; GitHub answers 404 when the Issue does not have it."""
        if number < 1:
            raise ValueError("Issue number must be positive.")
        if not label.strip():
            raise ValueError("Give the label to remove.")
        name = urllib.parse.quote(label, safe="")
        self._post_json(f"issues/{number}/labels/{name}", None, method="DELETE")

    def add_blocked_by(self, number: int, blocker_id: int) -> None:
        """Mark Issue ``number`` as blocked by the Issue with this ``id`` (not its number)."""
        if number < 1 or blocker_id < 1:
            raise ValueError("Issue numbers and ids are positive.")
        self._post_json(f"issues/{number}/dependencies/blocked_by", {"issue_id": blocker_id})
