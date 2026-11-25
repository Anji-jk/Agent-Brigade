"""The Jira error, and turning a failed HTTP reply into one."""

import httpx

from core.trackers.errors import TrackerError

MAX_WAIT_SECONDS = 10.0


class JiraError(TrackerError):
    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status


def wait_seconds(response: httpx.Response, attempt: int) -> float:
    try:
        wait = float(response.headers.get("Retry-After", ""))
    except ValueError:
        wait = 2.0**attempt
    return max(0.0, min(wait, MAX_WAIT_SECONDS))


def http_error(method: str, path: str, response: httpx.Response) -> JiraError:
    status = response.status_code
    detail = " ".join(response.text.split())[:300]
    hint = {
        401: " Check JIRA_EMAIL and JIRA_API_TOKEN in .env.",
        403: " This account has no permission for that.",
    }.get(status, "")
    path = path.split("?")[0]
    return JiraError(f"Jira {method} {path} failed with {status}: {detail}{hint}", status)
