"""The errors and the requests a GitHub Project client shares: reading, paging and writing.

GitHub added REST endpoints for Projects in September 2025, so the board needs
no GraphQL and no new library: the same standard-library requests as the
Issues client.

Which token: a project owned by a user account (``users/<owner>/projectsV2``)
cannot be used with a fine-grained token; GitHub's reference says so for every
user-project endpoint. A classic token with the ``project`` scope is needed for
the board, so the board takes its own token: a fine-grained token can then stay
limited to a repository's Issues while a classic token with only the ``project``
scope handles the board. Tokens never appear in errors.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from core.trackers.errors import TrackerError

PROJECT_TOKEN_VARIABLE = "BRIGADE_GITHUB_PROJECT_TOKEN"
API = "https://api.github.com"
API_VERSION = "2022-11-28"
MAX_PAGES = 20

Opener = Callable[..., Any]  # urllib.request.urlopen, or a fake in tests


REFUSED = {
    401: "GitHub refused the token (HTTP 401)",
    403: "GitHub refused it to this token (HTTP 403)",
    404: "GitHub found nothing there, or the token cannot see it (HTTP 404)",
}


class GitHubError(TrackerError):
    """A request to GitHub failed. The message is safe to show: it never holds a token."""

    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status

    def reason(self) -> str:
        """Why the request failed, by its HTTP status alone."""
        if self.status is None:
            return "GitHub could not be reached"
        return REFUSED.get(self.status, f"GitHub answered HTTP {self.status}")


class ProjectError(GitHubError):
    """GitHub refused a request about the board; ``code`` is its HTTP status."""

    def __init__(self, message: str, code: int | None = None) -> None:
        super().__init__(message, code)
        self.code = code


@dataclass(frozen=True, slots=True)
class Response:
    body: Any
    scopes: frozenset[str] | None  # a classic token's scopes; None for other tokens
    next_url: str | None = None  # the next page, from the Link header


def next_link(header: str | None) -> str | None:
    """The rel="next" address of a Link header; GitHub pages project lists this way."""
    for part in (header or "").split(","):
        if 'rel="next"' in part and "<" in part and ">" in part:
            return part[part.index("<") + 1 : part.index(">")]
    return None


class ProjectTransport:
    """One user-owned project: ``https://github.com/users/<owner>/projects/<number>``."""

    def __init__(
        self,
        owner: str,
        number: int,
        token: str | None = None,
        token_variable: str = PROJECT_TOKEN_VARIABLE,
        timeout: float = 15.0,
        opener: Opener | None = None,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        if not owner or "/" in owner:
            raise ValueError("The project owner is a GitHub user name, such as Anji-jk.")
        if number < 1:
            raise ValueError("The project number is the number in its address, such as 2.")
        self.owner, self.number = owner, number
        self.token, self.token_variable = token, token_variable
        self.timeout = timeout
        self._open = opener or urllib.request.urlopen
        self._sleep = sleep
        self.base = f"{API}/users/{urllib.parse.quote(owner)}/projectsV2/{number}"

    def _get(self, path: str = "") -> Response:
        return self._get_url(self.base + path)

    def _get_url(self, url: str, version: str = API_VERSION) -> Response:
        if not url.startswith(API + "/"):  # a Link header never sends the token elsewhere
            raise GitHubError("GitHub sent a next page outside api.github.com; not followed.")
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "agent-brigade",
            "X-GitHub-Api-Version": version,
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        request = urllib.request.Request(url, headers=headers, method="GET")
        try:
            with self._open(request, timeout=self.timeout) as response:
                headers_in = response.headers
                raw = headers_in.get("X-OAuth-Scopes") if headers_in else None
                link = headers_in.get("Link") if headers_in else None
                body = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raise ProjectError(self._explain(exc.code), exc.code) from None
        except (urllib.error.URLError, TimeoutError) as exc:
            raise GitHubError(f"Could not reach GitHub: {type(exc).__name__}.") from None
        except json.JSONDecodeError:
            raise GitHubError("GitHub returned something that is not JSON.") from None
        scopes = (
            frozenset(s.strip() for s in raw.split(",") if s.strip()) if raw is not None else None
        )
        return Response(body, scopes, next_link(link))

    def _pages(self, path: str) -> list[dict[str, Any]]:
        """Every entry of a list, following GitHub's next-page links."""
        found: list[dict[str, Any]] = []
        response = self._get(path)
        for _ in range(MAX_PAGES):
            if not isinstance(response.body, list):
                raise GitHubError("GitHub's answer for a project list was not a list.")
            found += [entry for entry in response.body if isinstance(entry, dict)]
            if not response.next_url:
                return found
            response = self._get_url(response.next_url)
        return found

    def _explain(self, code: int) -> str:
        where = f"project {self.number} of {self.owner}"
        if code in (401, 403, 404) and not self.token:
            return (
                f"GitHub returned HTTP {code} for {where}: no token is set. Set "
                f"{PROJECT_TOKEN_VARIABLE} to a classic token with the 'project' scope."
            )
        if code in (401, 403, 404):
            return (
                f"GitHub returned HTTP {code} for {where} with the token in "
                f"{self.token_variable}. A user's project needs a classic token with the "
                "'project' scope; fine-grained tokens do not work for it. Check the "
                "owner and the number too: GitHub answers 404 for a project it will not show."
            )
        return f"GitHub returned HTTP {code} for {where}."

    def _send(self, method: str, path: str, payload: dict[str, Any]) -> Any:
        """A write to the board Needs the classic token's 'project' scope."""
        if not self.token:
            raise GitHubError(self._explain(401))
        request = urllib.request.Request(
            self.base + path,
            data=json.dumps(payload).encode("utf-8"),
            method=method,
            headers={
                "Accept": "application/vnd.github+json",
                "Content-Type": "application/json",
                "User-Agent": "agent-brigade",
                "X-GitHub-Api-Version": "2022-11-28",
                "Authorization": f"Bearer {self.token}",
            },
        )
        try:
            with self._open(request, timeout=self.timeout) as response:
                raw = response.read()
        except urllib.error.HTTPError as exc:
            raise ProjectError(self._explain(exc.code), exc.code) from None
        except (urllib.error.URLError, TimeoutError) as exc:
            raise GitHubError(f"Could not reach GitHub: {type(exc).__name__}.") from None
        try:
            return json.loads(raw.decode("utf-8")) if raw else None
        except json.JSONDecodeError:
            raise GitHubError("GitHub returned something that is not JSON.") from None
