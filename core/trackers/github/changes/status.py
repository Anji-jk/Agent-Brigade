"""A GitHub item's status: the Status column of its card on the board, and open or closed.

Endpoints, as GitHub's REST reference gives them:

* `GET /users/{owner}/projectsV2/{number}/fields`: the Status field and its options, each
  `{id, name: {raw, html}}`.
* `GET /users/{owner}/projectsV2/{number}/items?fields=<id>`: every card with its Status.
* `PATCH /users/{owner}/projectsV2/{number}/items/{item_id} {fields: [{id, value}]}`: sets the
  card's Status; for a single-select field `value` is the option's id.
* `POST /users/{owner}/projectsV2/{number}/items {type, id}`: puts an issue with no card on the
  board first (ProjectClient.add_issue).
* `PATCH /repos/{owner}/{repo}/issues/{n}`: `{state: closed, state_reason: completed}` closes the
  issue, `{state: open}` opens it again.

A board lets a card go from any column to any other, so a move is one write: Jira's `via` (a
status to pass through) and `current` (where to go back to) are not needed here. Moving to done
closes the issue, any other move opens it again. Where a card is now is read from the board each
time; nothing is kept. Neither a move nor a read touches the issue's body.

A move writes in this order: the card is put on the board when it has none, then the issue is
closed or opened, and the card's Status is set last. So any write that fails leaves the card
outside the wanted column, and the next sync, which compares the card with the wanted status,
moves it again and finishes the step. Setting the card last also comes after GitHub's own
"item closed" board rule, which may move a closed issue's card to Done.
"""

from core.trackers.contract import ItemState
from core.trackers.errors import TrackerError
from core.trackers.github import reads
from core.trackers.github.board import card_of, card_statuses, status_options
from core.trackers.github.changes.writes import Writes
from core.trackers.github.items import labels_of


class BoardStatus:
    """The status of the issues of one repository on its board; `writes` spaces each write."""

    def __init__(self, writes: Writes) -> None:
        self.writes = writes
        self.issues, self.project = writes.issues, writes.project

    def known(self) -> set[str]:
        """The names of the Status field's options; empty when it has none."""
        return set(status_options(self.project)[1])

    def state(self, number: int) -> ItemState | None:
        """The card's Status ("" with no card or no Status) and the issue's labels; None when
        there is no such issue."""
        issue = reads.find_issue(self.issues, number)
        if issue is None:
            return None
        return ItemState(card_statuses(self.project).get(issue["id"], ""), labels_of(issue))

    def _option(self, name: str) -> tuple[int, str]:
        field, options = status_options(self.project)
        wanted = name.strip().lower()
        found = next((oid for n, oid in options.items() if n.strip().lower() == wanted), None)
        if found is None:
            raise TrackerError(
                f"Project {self.project.number} of {self.project.owner} has no Status option "
                f"named '{name}'. Its options are: {', '.join(options) or 'none'}. Add the "
                "option on the board, or change the status names on the Projects page."
            )
        return field, found

    def move(self, number: int, name: str, done: bool) -> None:
        """Put the issue's card in the Status option `name`; close the issue when `done`, else
        open it. Nothing is written when the issue or the option does not exist; the card's
        Status is written last (see the module docstring)."""
        issue = reads.find_issue(self.issues, number)
        if issue is None:
            raise TrackerError(
                f"Issue #{number} was not found in {self.issues.repository}, so it was not moved."
            )
        field, option = self._option(name)
        card = card_of(self.project, field, issue["id"])
        if card is None:
            card = (self.writes.spaced(lambda: self.project.add_issue(issue["id"])), None)
        item, status = card
        closed = issue.get("state") == "closed"
        if done and not closed:
            self.writes.write(lambda: self.issues.close_issue(number), f"close issue #{number}")
        elif not done and closed:
            self.writes.write(lambda: self.issues.reopen_issue(number), f"reopen issue #{number}")
        if (status or "").strip().lower() != name.strip().lower():
            self.writes.spaced(lambda: self.project.set_field(item, field, option))
