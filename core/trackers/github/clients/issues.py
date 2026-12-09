"""Minimal GitHub Issues client using Python's standard library."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from core.trackers.github.clients.issue_writes import IssueWrites
from core.trackers.github.clients.transport import GitHubError, Opener


class IssuesClient(IssueWrites):
    """Read GitHub Issues and their metadata; the writes are in issue_writes.py."""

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

    def repository_info(self) -> dict[str, Any]:
        """The repository itself, with the signed-in account's `permissions` on it."""
        found = self._get("")
        if not isinstance(found, dict):
            raise GitHubError("Unexpected response when reading the repository.")
        return found

    def read(self, path: str) -> Any:
        """The JSON GitHub answers for a GET of `path`, under the repository."""
        return self._get(path)

    def _get(self, path: str) -> Any:
        """Perform a read-only GitHub API request."""
        url = self.base_url + (f"/{path.lstrip('/')}" if path else "")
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

    def list_blocked_by(self, number: int, max_pages: int = 10) -> list[dict[str, Any]]:
        """The Issues that Issue ``number`` is blocked by (its "blocked by" dependencies)."""
        found: list[dict[str, Any]] = []
        for page in range(1, max_pages + 1):
            items = self._get(f"issues/{number}/dependencies/blocked_by?per_page=100&page={page}")
            if not isinstance(items, list):
                raise GitHubError("Unexpected response when listing blocked-by dependencies.")
            found += [i for i in items if isinstance(i, dict)]
            if len(items) < 100:
                break
        return found
