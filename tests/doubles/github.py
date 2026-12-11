"""A fake GitHub for tests: the real Issues and Project clients, answered from memory.

The fake is the opener the clients call instead of urlopen. It keeps issues (with `id`,
`number`, `type`, `body`, labels, state, a parent pointer and a pull-request marker) and the
board's cards with their Status, and answers the REST reads the GitHub adapter makes (with
each issue's "blocked by" dependencies, and the repository with the account's `permissions`).
It lists the owner's issue types (`types`, less `disabled_types`) unless `types_listed` is False.
Every answer carries the token's scopes (`scopes`) as GitHub sends a classic token's. Its
writes are in github_writes.py and github_changes.py.
"""

import copy
import json
import urllib.error
import urllib.parse

from core.trackers.github.adapter import GitHubTracker
from core.trackers.github.clients.issues import IssuesClient
from core.trackers.github.clients.projects import ProjectClient
from core.trackers.names import StatusNames
from tests.doubles.github_changes import STATUS_FIELD
from tests.doubles.github_writes import FakeGitHubWrites, refuse

OWNER, NAME, BOARD = "owner", "app", 3
REPO = f"{OWNER}/{NAME}"
API = "https://api.github.com"
TYPE_NAMES = {"epic": "Epic", "story": "Story", "sub-task": "Sub-task", "bug": "Bug"}


class FakeResponse:
    def __init__(self, body, scopes: str | None = "project") -> None:
        self._body = json.dumps(body).encode("utf-8")
        self.headers = {} if scopes is None else {"X-OAuth-Scopes": scopes}

    def read(self) -> bytes:
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc) -> bool:
        return False


class FakeGitHub(FakeGitHubWrites):
    def __init__(self) -> None:
        self.issues: dict[int, dict] = {}
        self.parents: dict[int, int] = {}  # sub-issue number -> parent number
        self.cards: dict[int, str | None] = {}  # issue number -> its Status; absent: no card
        self.statuses = ["To Do", "In Progress", "In Review", "Done", "Error"]
        self.status_field = True  # False: the board has no Status field
        self.requests: list[tuple[str, str]] = []
        self.scopes: str | None = "project"  # the token's X-OAuth-Scopes; None: fine-grained
        self.permissions: dict | None = {"admin": False, "push": True, "pull": True}
        self.types_listed = True  # False: GitHub refuses GET /user/issue-types (404)
        self.disabled_types: set[str] = set()  # types the owner has but turned off
        self._start_writes(TYPE_NAMES.values())

    def add(
        self,
        number: int,
        kind: str | None = "story",
        title: str = "S",
        parent: int | None = None,
        body: str = "",
        state: str = "open",
        labels=(),
        status: str | None = "To Do",
        type_name: str | None = None,
        pull_request: bool = False,
    ) -> "FakeGitHub":
        """An issue; `kind` None (and no `type_name`) leaves it without an issue type."""
        name = type_name or (TYPE_NAMES[kind] if kind else None)
        issue = {
            "id": 1000 + number,
            "number": number,
            "title": title,
            "body": body or None,
            "state": state,
            "labels": [{"name": label} for label in labels],
            "type": {"id": 1, "name": name} if name else None,
            "html_url": f"https://github.com/{REPO}/issues/{number}",
        }
        if pull_request:
            issue["pull_request"] = {"url": f"{API}/repos/{REPO}/pulls/{number}"}
        self.issues[number] = issue
        if parent is not None:
            self.parents[number] = parent
        if status is not None and not pull_request:
            self.cards[number] = status
        return self

    # ---------- the clients and the adapter over this fake ----------

    def issues_client(self) -> IssuesClient:
        return IssuesClient(REPO, token="t", opener=self)

    def project_client(self) -> ProjectClient:
        return ProjectClient(OWNER, BOARD, token="t", opener=self, sleep=lambda _s: None)

    def tracker(self, code: str = "SMT", names: StatusNames | None = None) -> GitHubTracker:
        """The GitHub adapter over this fake, with the board's Status names by default."""
        names = names or StatusNames(*self.statuses)
        return GitHubTracker(
            self.issues_client(), self.project_client(), code, names, sleep=self.sleeps.append
        )

    # ---------- answering requests ----------

    def __call__(self, request, timeout=None):
        method, url = request.get_method(), request.full_url
        self.requests.append((method, url))
        parts = urllib.parse.urlsplit(url)
        query = urllib.parse.parse_qs(parts.query)
        path = parts.path
        issues, board = f"/repos/{REPO}/issues", f"/users/{OWNER}/projectsV2/{BOARD}"
        failure = self._failure(method, path)
        if failure is not None:
            raise refuse(url, failure)
        if method == "GET" and path == "/user/issue-types":
            found = self._user_types()
        elif method == "GET" and path == f"/repos/{REPO}":
            found = self._repository()
        elif method == "GET" and path.startswith(issues):
            found = self._issue_read(path[len(issues) :].strip("/").split("/"), query)
        elif method == "GET" and path.startswith(board):
            found = self._board_read(path[len(board) :].strip("/"), query)
        else:
            payload = json.loads(request.data or b"null")
            found = self._write(url, method, path, issues, board, payload)
        if found is None:
            raise urllib.error.HTTPError(request.full_url, 404, "Not Found", {}, None)
        return FakeResponse(found, self.scopes)

    def _user_types(self) -> list[dict] | None:
        """`GET /user/issue-types`: every type the owner has, turned on or off."""
        if not self.types_listed:
            return None
        names = sorted(self.types)
        return [
            {"id": i, "name": n, "is_enabled": n not in self.disabled_types}
            for i, n in enumerate(names)
        ]

    def _repository(self) -> dict:
        """`GET /repos/{o}/{r}`: `permissions` are the signed-in account's on the repository."""
        found = {"full_name": REPO, "has_issues": True}
        if self.permissions is not None:
            found["permissions"] = self.permissions
        return found

    def _view(self, number: int) -> dict:
        view = copy.deepcopy(self.issues[number])
        parent = self.parents.get(number)
        view["parent_issue_url"] = f"{API}/repos/{REPO}/issues/{parent}" if parent else None
        view["repository_url"] = f"{API}/repos/{REPO}"
        return view

    def _issue_read(self, parts: list[str], query: dict):
        if parts == [""]:
            state = query.get("state", ["open"])[0]
            numbers = sorted(self.issues, reverse=True)  # GitHub lists the newest first
            numbers = [n for n in numbers if state == "all" or self.issues[n]["state"] == state]
            return self._page([self._view(n) for n in numbers], query)
        number = int(parts[0])
        if number not in self.issues:
            return None
        if len(parts) == 1:
            return self._view(number)
        if parts[1] == "parent":
            parent = self.parents.get(number)
            return self._view(parent) if parent else None
        if parts[1] == "sub_issues":
            children = [n for n, p in self.parents.items() if p == number]
            return self._page([self._view(n) for n in children], query)
        if parts[1:] == ["dependencies", "blocked_by"]:
            blockers = self.blocked.get(number, [])
            return self._page([self._view(n) for n in blockers if n in self.issues], query)
        return None

    @staticmethod
    def _page(items: list, query: dict) -> list:
        size = int(query.get("per_page", ["30"])[0])
        page = int(query.get("page", ["1"])[0])
        return items[(page - 1) * size : page * size]

    def _board_read(self, what: str, query: dict):
        if what == "":
            return {"id": 77, "number": BOARD, "title": "Board"}
        if what == "fields":
            fields = [{"id": 10, "name": "Title", "data_type": "title"}]
            if self.status_field:
                options = [{"id": f"o{i}", "name": {"raw": s}} for i, s in enumerate(self.statuses)]
                fields.append(
                    {
                        "id": STATUS_FIELD,
                        "name": "Status",
                        "data_type": "single_select",
                        "options": options,
                    }
                )
            return fields
        if what == "items":
            asked = ",".join(query.get("fields", [])).split(",")
            return [self._card(n, str(STATUS_FIELD) in asked) for n in sorted(self.cards)]
        return None

    def _card(self, number: int, with_status: bool) -> dict:
        fields = [{"id": 10, "name": "Title", "data_type": "title", "value": {"raw": "x"}}]
        status = self.cards[number]
        if with_status and status is not None:
            fields.append(
                {
                    "id": STATUS_FIELD,
                    "name": "Status",
                    "data_type": "single_select",
                    "value": {
                        "id": self._option_id(status),
                        "name": {"raw": status, "html": status},
                    },
                }
            )
        content = {"id": 1000 + number, "number": number}
        return {"id": 5000 + number, "content_type": "Issue", "content": content, "fields": fields}

    def _option_id(self, status: str) -> str:
        return f"o{self.statuses.index(status)}" if status in self.statuses else "o"
