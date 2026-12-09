"""The Status of each card on the project's board (a GitHub Project), read through REST.

`GET /users/{owner}/projectsV2/{number}/fields` finds the single-select Status field, and
`GET /users/{owner}/projectsV2/{number}/items?fields=<its id>` lists every card with that
field's value; without `fields` GitHub gives only the title. A card's Status is the name of
the chosen option; the project's five status names are the board's column names. So where a
card is now is always read from the board; Brigade keeps no copy of it.
"""

from typing import Any

from core.trackers.errors import TrackerError
from core.trackers.github.clients.projects import ProjectClient

STATUS = "status"


def _status(project: ProjectClient) -> dict[str, Any]:
    """The board's Status field; raises TrackerError when it has none."""
    for field in project.fields():
        if str(field.get("name") or "").strip().lower() == STATUS and isinstance(
            field.get("id"), int
        ):
            return field
    raise TrackerError(
        f"Project {project.number} of {project.owner} has no Status field. Add a single-select "
        "Status field with a column for each of the project's five statuses."
    )


def status_field(project: ProjectClient) -> int:
    """The id of the board's Status field; raises TrackerError when it has none."""
    return _status(project)["id"]


def status_options(project: ProjectClient) -> tuple[int, dict[str, str]]:
    """The Status field's id, and the id of each of its options by the option's name.

    The field's options come as `{id, name: {raw, html}}`; a card is moved by an option's id."""
    field = _status(project)
    options: dict[str, str] = {}
    for option in field.get("options") or []:
        name = _option_name(option) if isinstance(option, dict) else None
        if name and option.get("id") is not None:
            options[name] = str(option["id"])
    return field["id"], options


def _option_name(value: Any) -> str | None:
    """The chosen option's name: GitHub gives it as text or as {raw, html}."""
    if isinstance(value, dict):
        value = value.get("name")
    if isinstance(value, dict):
        value = value.get("raw")
    return str(value) if value else None


def status_of_card(card: dict[str, Any], field_id: int) -> str | None:
    """The Status of one card, or None when it has none."""
    for field in card.get("fields") or []:
        if isinstance(field, dict) and (
            field.get("id") == field_id or str(field.get("name") or "").lower() == STATUS
        ):
            return _option_name(field.get("value"))
    return None


def card_statuses(project: ProjectClient) -> dict[int, str]:
    """The Status of every issue on the board, by the issue's `id` (not its number)."""
    field_id = status_field(project)
    statuses: dict[int, str] = {}
    for card in project.items([field_id]):
        content = card.get("content")
        if card.get("content_type") != "Issue" or not isinstance(content, dict):
            continue
        status = status_of_card(card, field_id)
        if isinstance(content.get("id"), int) and status:
            statuses[content["id"]] = status
    return statuses


def card_of(project: ProjectClient, field_id: int, issue_id: int) -> tuple[int, str | None] | None:
    """The card of the issue with this `id`: its item id and its Status; None when it has none."""
    for card in project.items([field_id]):
        content = card.get("content")
        if (
            card.get("content_type") == "Issue"
            and isinstance(content, dict)
            and content.get("id") == issue_id
            and isinstance(card.get("id"), int)
        ):
            return card["id"], status_of_card(card, field_id)
    return None
