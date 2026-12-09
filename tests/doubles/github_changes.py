"""The status, label, comment and dependency writes of the fake GitHub, as GitHub's REST API
answers them (tests/doubles/github.py routes to them through github_writes.py).

* `PATCH /users/{owner}/projectsV2/{number}/items/{item_id} {fields: [{id, value}]}`: sets the
  card's Status to the option whose `id` is `value`; 422 for another field or an option the
  field does not have; 404 for a card that is not there. Answers the card.
* `POST /repos/{o}/{r}/issues/{n}/labels {labels}`: adds them, creating a label the repository
  does not have yet (as GitHub does for someone with push access); answers the issue's labels.
* `DELETE /repos/{o}/{r}/issues/{n}/labels/{name}`: 404 when the issue does not have it;
  answers the labels left.
* `POST /repos/{o}/{r}/issues/{n}/comments {body}`: 201 with the comment; 422 when empty.
* `POST /repos/{o}/{r}/issues/{n}/dependencies/blocked_by {issue_id}`: by the blocker's `id`;
  422 for no such issue, the issue itself, or a dependency it already has. Answers the issue.
  The read, `GET .../dependencies/blocked_by`, is in github.py.
"""

import urllib.error
import urllib.parse

STATUS_FIELD = 11  # the id of the board's Status field


def refuse(url: str, status: int):
    return urllib.error.HTTPError(url, status, "Refused", {}, None)


class FakeGitHubChanges:
    """Mixed into FakeGitHub, which keeps `issues`, `cards`, `statuses` and `_view`."""

    def _start_changes(self) -> None:
        self.comments: list[tuple[int, str]] = []  # (issue number, text), in order
        self.blocked: dict[int, list[int]] = {}  # issue number -> the numbers blocking it
        self.labels_created: list[str] = []  # labels the add-labels call created

    def _change(self, url: str, method: str, path: str, issues: str, board: str, payload):
        if method == "PATCH" and path.startswith(board + "/items/"):
            return self._set_status(url, path.rsplit("/", 1)[1], payload)
        if not path.startswith(issues + "/"):
            return None
        parts = path[len(issues) + 1 :].split("/")
        number = int(parts[0]) if parts[0].isdigit() else 0
        rest = parts[1:]
        if number not in self.issues:
            return None
        if method == "POST" and rest == ["labels"]:
            return self._add_labels(url, number, payload)
        if method == "DELETE" and len(rest) == 2 and rest[0] == "labels":
            return self._remove_label(number, urllib.parse.unquote(rest[1]))
        if method == "POST" and rest == ["comments"]:
            return self._comment(url, number, payload)
        if method == "POST" and rest == ["dependencies", "blocked_by"]:
            return self._block(url, number, payload)
        return None

    def _set_status(self, url: str, item: str, payload: dict):
        number = int(item) - 5000 if item.isdigit() else 0
        if number not in self.cards:
            return None
        for change in payload.get("fields") or []:
            options = {f"o{i}": name for i, name in enumerate(self.statuses)}
            known = self.status_field and change.get("id") == STATUS_FIELD
            if not known or change.get("value") not in options:
                raise refuse(url, 422)
            self.cards[number] = options[change["value"]]
        return self._card(number, True)

    def _labels_of(self, number: int) -> list[dict]:
        return list(self.issues[number]["labels"])

    def _add_labels(self, url: str, number: int, payload: dict):
        names = payload.get("labels") or []
        if not names or not all(isinstance(name, str) and name.strip() for name in names):
            raise refuse(url, 422)
        have = {label["name"].lower() for label in self.issues[number]["labels"]}
        for name in names:
            if name.lower() not in have:
                self.issues[number]["labels"].append({"name": name})
                self.labels_created.append(name)
                have.add(name.lower())
        return self._labels_of(number)

    def _remove_label(self, number: int, name: str):
        labels = self.issues[number]["labels"]
        kept = [label for label in labels if label["name"].lower() != name.lower()]
        if len(kept) == len(labels):
            return None
        self.issues[number]["labels"] = kept
        return self._labels_of(number)

    def _comment(self, url: str, number: int, payload: dict):
        text = payload.get("body")
        if not isinstance(text, str) or not text.strip():
            raise refuse(url, 422)
        self.comments.append((number, text))
        return {"id": len(self.comments), "body": text}

    def _block(self, url: str, number: int, payload: dict):
        blocker = self._number_of_id(payload.get("issue_id"))
        already = self.blocked.setdefault(number, [])
        if blocker is None or blocker == number or blocker in already:
            raise refuse(url, 422)
        already.append(blocker)
        return self._view(number)
