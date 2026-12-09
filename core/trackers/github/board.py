"""The Status of each card on the project's board (a GitHub Project), read through REST.

`GET /users/{owner}/projectsV2/{number}/fields` finds the single-select Status field, and
`GET /users/{owner}/projectsV2/{number}/items?fields=<its id>` lists every card with that
field's value; without `fields` GitHub gives only the title. A card's Status is the name of
the chosen option; the project's five status names are the board's column names.
"""

from typing import Any

from core.trackers.errors import TrackerError
from core.trackers.github.clients.projects import ProjectClient

STATUS = "status"


def status_field(project: ProjectClient) -> int:
    """The id of the board's Status field; raises TrackerError when it has none."""
    for field in project.fields():
        if str(field.get("name") or "").strip().lower() == STATUS and isinstance(
            field.get("id"), int
        ):
            return field["id"]
    raise TrackerError(
        f"Project {project.number} of {project.owner} has no Status field. Add a single-select "
        "Status field with a column for each of the project's five statuses."
    )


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
