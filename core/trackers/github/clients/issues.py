"""Minimal GitHub Issues client using Python's standard library."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Sequence
from typing import Any

from core.trackers.github.clients.transport import GitHubError, Opener


class IssuesClient:
    """Read GitHub Issues and their metadata."""

    def __init__(
        self,
        repository: str,
        token: str | None = None,
        timeout: float = 15.0,
        opener: Opener | None = None,
    ) -> None:
        if not repository:
            raise ValueError(
                "No repository given: set the project's repository (OWNER/REPO) on the "
                "Projects page."
            )
        if "/" not in repository:
            raise ValueError("Repository must be in OWNER/REPO format.")

        self.repository = repository
        self.token = token
        self.timeout = timeout
        self._open = opener  # None: urllib.request.urlopen, looked up at each request
        self.base_url = "https://api.github.com/repos/" + urllib.parse.quote(repository, safe="/")

    def _urlopen(self, request: urllib.request.Request) -> Any:
        return (self._open or urllib.request.urlopen)(request, timeout=self.timeout)

    def read(self, path: str) -> Any:
        """The JSON GitHub answers for a GET of `path`, under the repository."""
        return self._get(path)

    def _get(self, path: str) -> Any:
        """Perform a read-only GitHub API request."""
        url = f"{self.base_url}/{path.lstrip('/')}"
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "agent-lab-orchestrator",
            "X-GitHub-Api-Version": "2022-11-28",
        }

        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        request = urllib.request.Request(url, headers=headers, method="GET")

        try:
            with self._urlopen(request) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            # Do not include credentials or request headers in error messages.
            raise GitHubError(
                f"GitHub API returned HTTP {exc.code} for {path}.", exc.code
            ) from None
        except (urllib.error.URLError, TimeoutError) as exc:
            raise GitHubError(f"Could not reach GitHub API: {type(exc).__name__}.") from None
        except json.JSONDecodeError:
            raise GitHubError("GitHub API returned invalid JSON.") from None

    def list_issues(
        self,
        state: str = "open",
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        """List Issues, excluding pull requests."""
        if state not in {"open", "closed", "all"}:
            raise ValueError("state must be open, closed, or all.")
        if not 1 <= limit <= 100:
            raise ValueError("limit must be between 1 and 100.")

        query = urllib.parse.urlencode({"state": state, "per_page": limit})
        items = self._get(f"issues?{query}")

        if not isinstance(items, list):
            raise GitHubError("Unexpected response when listing Issues.")

        return [item for item in items if isinstance(item, dict) and "pull_request" not in item]

    def get_issue(self, number: int) -> dict[str, Any]:
        """Retrieve one Issue by number."""
        if number < 1:
            raise ValueError("Issue number must be positive.")

        item = self._get(f"issues/{number}")
        if not isinstance(item, dict) or "pull_request" in item:
            raise GitHubError(f"#{number} is not a GitHub Issue.")

        return item

    def _post_json(
        self,
        path: str,
        payload: dict[str, Any],
        method: str = "POST",
    ) -> Any:
        """Send an authenticated JSON request (POST or PATCH)."""
        if not self.token:
            raise GitHubError("BRIGADE_GITHUB_TOKEN is not set; writing to GitHub Issues needs it.")

        url = f"{self.base_url}/{path.lstrip('/')}"
        body = json.dumps(payload).encode("utf-8")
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

    def list_sub_issues(self, parent_number: int, max_pages: int = 10) -> list[dict[str, Any]]:
        """The parent's sub-issues, with their bodies."""
        found: list[dict[str, Any]] = []
        for page in range(1, max_pages + 1):
            items = self._get(f"issues/{parent_number}/sub_issues?per_page=100&page={page}")
            if not isinstance(items, list):
                raise GitHubError("Unexpected response when listing sub-issues.")
            found += [i for i in items if isinstance(i, dict)]
            if len(items) < 100:
                break
        return found

    def close_issue(self, number: int) -> None:
        """Close an Issue as completed (a task that is done)."""
        if number < 1:
            raise ValueError("Issue number must be positive.")
        self._post_json(
            f"issues/{number}", {"state": "closed", "state_reason": "completed"}, method="PATCH"
        )
