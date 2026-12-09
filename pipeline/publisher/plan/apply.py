"""The new description of an existing item, after a plan's edits."""

from collections.abc import Iterable, Sequence
from dataclasses import replace

from core.trackers.contract import PreparedEdit, Tracker
from core.trackers.errors import EditRefused
from core.trackers.models import BacklogItem
from pipeline.publisher.plan.plan_model import Edit


def edited(
    tracker: Tracker, item: BacklogItem, edits: Iterable[Edit], criteria: Sequence[str] = ()
) -> tuple[PreparedEdit | None, list[str]]:
    """(the new description, or None if it does not change; what was refused).

    Each edit is tried on its own, so every refused one is listed; nothing is written."""
    edits = tuple(edits)
    if not edits and not criteria:
        return None, []
    current, prepared, refused = item, None, []
    steps = [([(e.find, e.replace)], ()) for e in edits]
    if criteria:
        steps.append(([], tuple(criteria)))
    for replacements, added in steps:
        try:
            prepared = tracker.prepare_edit(current, replacements, added)
        except EditRefused as exc:
            message = f"{item.key}: {exc}"
            if message not in refused:
                refused.append(message)
            continue
        current = replace(current, text=prepared.text, native=prepared.native)
    return (None if refused else prepared), refused
