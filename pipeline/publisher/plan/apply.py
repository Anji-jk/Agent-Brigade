"""The new description of an existing item, after a plan's edits."""

from collections.abc import Iterable
from typing import Any

from core.trackers.errors import EditRefused
from core.trackers.jira.adf import adf_to_text
from core.trackers.jira.adf_edit import add_criteria, replace_text
from core.trackers.models import BacklogItem
from pipeline.publisher.plan.plan_model import Edit


def edited(
    item: BacklogItem, edits: Iterable[Edit], criteria: tuple[str, ...] = ()
) -> tuple[dict[str, Any] | None, list[str]]:
    """(the new Jira document, or None if the description does not change; what was refused)."""
    edits = tuple(edits)
    if not edits and not criteria:
        return None, []
    if item.native is None:
        return None, [f"{item.key}: it has no description to edit. Ask the user."]
    document, refused = item.native, []
    for edit in edits:
        try:
            document = replace_text(document, edit.find, edit.replace)
        except EditRefused as exc:
            refused.append(f"{item.key}: {exc}")
    if criteria:
        try:
            document = add_criteria(document, list(criteria))
        except EditRefused as exc:
            refused.append(f"{item.key}: {exc}")
    return (None if refused else document), refused


def text_of(document: dict[str, Any]) -> str:
    return adf_to_text(document).strip()
