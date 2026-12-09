"""The writes of the fake GitHub (tests/doubles/github.py), answered as GitHub's REST API does.

* `POST /repos/{o}/{r}/issues {title, body, type, labels}`: a new issue (201), numbered after
  the highest; 422 for a type the owner does not have or a label that is not text.
* `PATCH /repos/{o}/{r}/issues/{n}`: changes its title, body or state; answers the issue.
* `POST /repos/{o}/{r}/issues/{n}/sub_issues {sub_issue_id}`: by the child's `id`, not its
  number; 422 when there is no such issue or it already has a parent; answers the parent.
* `POST /users/{owner}/projectsV2/{number}/items {type, id}`: a card for the issue `id`; 422
  when the issue is already on the board.

The status, label, comment and dependency writes are in github_changes.py.

`fail_once` makes the next matching request fail, to stand for a crash between two writes.
"""

from tests.doubles.github_changes import FakeGitHubChanges, refuse

__all__ = ["FakeGitHubWrites", "refuse"]


class FakeGitHubWrites(FakeGitHubChanges):
    """Mixed into FakeGitHub, which keeps `issues`, `parents`, `cards` and `add`."""

    def _start_writes(self, type_names) -> None:
        self._start_changes()
        self.types = set(type_names)  # the issue types the owner has
        self.failures: list[tuple[str, str, int]] = []
        self.card_on_create = False  # True: a board rule adds every new issue to the board
        self.sleeps: list[float] = []  # the waits the adapter asked for, never slept

    def fail_once(self, method: str, ending: str, status: int = 500) -> None:
        """The next `method` request whose path ends with `ending` fails with `status`."""
        self.failures.append((method, ending, status))

    def _failure(self, method: str, path: str) -> int | None:
        for failure in self.failures:
            if failure[0] == method and path.endswith(failure[1]):
                self.failures.remove(failure)
                return failure[2]
        return None

    def _number_of_id(self, issue_id) -> int | None:
        return next((n for n, issue in self.issues.items() if issue["id"] == issue_id), None)

    def _write(self, url: str, method: str, path: str, issues: str, board: str, payload):
        if method == "POST" and path == issues:
            return self._create(url, payload)
        if path.startswith(issues + "/"):
            parts = path[len(issues) + 1 :].split("/")
            number = int(parts[0]) if parts[0].isdigit() else 0
            if number not in self.issues:
                return None
            if method == "PATCH" and len(parts) == 1:
                return self._patch(number, payload)
            if method == "POST" and parts[1:] == ["sub_issues"]:
                return self._link(url, number, payload)
        if method == "POST" and path == board + "/items":
            return self._add_card(url, payload)
        return self._change(url, method, path, issues, board, payload)

    def _create(self, url: str, payload: dict):
        type_name = payload.get("type")
        if type_name is not None and type_name.lower() not in {t.lower() for t in self.types}:
            raise refuse(url, 422)
        labels = payload.get("labels") or []
        if not all(isinstance(label, str) for label in labels):
            raise refuse(url, 422)
        number = max(self.issues, default=0) + 1
        self.add(
            number,
            None,
            payload["title"],
            body=payload.get("body") or "",
            labels=labels,
            status="To Do" if self.card_on_create else None,
            type_name=type_name,
        )
        return self._view(number)

    def _patch(self, number: int, payload: dict):
        issue = self.issues[number]
        for field in ("title", "body", "state"):
            if field in payload:
                issue[field] = payload[field]
        return self._view(number)

    def _link(self, url: str, parent: int, payload: dict):
        child = self._number_of_id(payload.get("sub_issue_id"))
        if child is None or child in self.parents:
            raise refuse(url, 422)
        self.parents[child] = parent
        return self._view(parent)

    def _add_card(self, url: str, payload: dict):
        number = self._number_of_id(payload.get("id"))
        if number is None or number in self.cards:
            raise refuse(url, 422)
        self.cards[number] = None
        return {"id": 5000 + number, "content_type": "Issue", "content": {"id": 1000 + number}}
