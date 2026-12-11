"""Read a GitHub Project (the board) through GitHub's REST API, and move cards on it.

It reads (``project``, ``fields``), adds Issues to the board (``add_issue``) and moves
cards between columns (``set_field``). The shared requests are in ``transport.py``.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from core.trackers.github.clients.transport import (
    API,
    GitHubError,
    ProjectError,
    ProjectTransport,
    Response,
)

ISSUE_TYPES_VERSION = "2026-03-10"  # the API version GitHub's reference gives for /user/issue-types

# After GitHub says an Issue is already on the board, its card may not be in the list yet
# (the board's own "add sub-issues" rule just put it there): look a few times, a moment apart.
CARD_LOOKUPS = 5
CARD_LOOKUP_WAIT_SECONDS = 2.0


class ProjectClient(ProjectTransport):
    """One user-owned project: ``https://github.com/users/<owner>/projects/<number>``."""

    def issue_item(self, issue_id: int) -> int | None:
        """The card of an Issue (by its ``id``) already on the board, or None."""
        for item in self._pages("/items?per_page=100"):
            content = item.get("content")
            if (
                item.get("content_type") == "Issue"
                and isinstance(content, dict)
                and content.get("id") == issue_id
                and isinstance(item.get("id"), int)
            ):
                return item["id"]
        return None

    def add_issue(self, issue_id: int) -> int:
        """Put an Issue on the board (by its ``id``); returns the board item's id.

        GitHub refuses (HTTP 422) to add an Issue that is already on the board, as
        your board's #4 showed live; then its existing card is looked up and used. A board
        rule that adds new sub-issues puts the card there a moment before this request, and
        GitHub's list can lag behind, so the lookup is repeated a few times before giving up.
        """
        try:
            body = self._send("POST", "/items", {"type": "Issue", "id": issue_id})
        except ProjectError as exc:
            if exc.code != 422:
                raise
            existing = self.issue_item(issue_id)
            for _ in range(CARD_LOOKUPS - 1):
                if existing is not None:
                    break
                self._sleep(CARD_LOOKUP_WAIT_SECONDS)
                existing = self.issue_item(issue_id)
            if existing is None:
                raise GitHubError(
                    f"GitHub refused to add Issue id {issue_id} to project {self.number} "
                    "(HTTP 422) and it is not on the board either. Check that the Issue "
                    "exists and that the board's token may see its repository."
                ) from None
            return existing
        item = body.get("value", body) if isinstance(body, dict) and "id" not in body else body
        if not isinstance(item, dict) or not isinstance(item.get("id"), int):
            raise GitHubError("Unexpected response when adding an Issue to the board.")
        return item["id"]

    def set_field(self, item_id: int, field_id: int, option_id: str) -> None:
        """Set a single-select field (the Status column) of a card to one of its options."""
        self._send("PATCH", f"/items/{item_id}", {"fields": [{"id": field_id, "value": option_id}]})

    def project(self) -> Response:
        return self._get()

    def user_issue_types(self) -> list[dict[str, Any]]:
        """The issue types of the board token's account: ``GET /user/issue-types``.

        A classic token needs the ``read:user`` scope; GitHub does not say what a fine-grained
        token needs. Each entry has ``name`` and ``is_enabled``; a user has at most 25 types.
        """
        response = self._get_url(f"{API}/user/issue-types", ISSUE_TYPES_VERSION)
        if not isinstance(response.body, list):
            raise GitHubError("GitHub's answer for the account's issue types was not a list.")
        return [kind for kind in response.body if isinstance(kind, dict) and kind.get("name")]

    def fields(self) -> list[dict[str, Any]]:
        return self._pages("/fields?per_page=100")

    def items(self, field_ids: Sequence[int] = ()) -> list[dict[str, Any]]:
        """Every card on the board, with the values of the fields `field_ids` names."""
        wanted = ",".join(str(int(field_id)) for field_id in field_ids)
        return self._pages("/items?per_page=100" + (f"&fields={wanted}" if wanted else ""))
