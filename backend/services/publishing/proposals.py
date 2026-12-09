"""A proposal as it is stored, shown and confirmed.

A proposal is the checked plan plus `before` (the existing items it names, as the user must
see them), `scope` (a large project's Epics read, else None) and `basis` (the tracker items it was
made from). After Confirm it also holds `result`, every publish step and how it ended. The
page never needs `basis`.
"""

import hashlib
import json
from dataclasses import asdict
from pathlib import Path

from core.db.models import PublishRecord
from pipeline.publisher.agent.chat import Turn
from pipeline.publisher.plan.guard import Plan, parse_plan
from pipeline.publisher.plan.publish import PublishResult
from pipeline.publisher.plan.result import NOTE_START, Step, created_note
from pipeline.publisher.tracker_copy.history import Seen, before_from


def shown(items: dict | None) -> dict | None:
    return {k: v for k, v in items.items() if k != "basis"} if isinstance(items, dict) else None


def shown_with(turn: Turn) -> dict:
    """What the page shows beside the plan itself."""
    return {"before": turn.before or {}, "scope": turn.scope}


def plan_of(turn: Turn) -> dict | None:
    """The turn's plan as the page draws it."""
    return {**turn.plan.as_dict(), **shown_with(turn)} if turn.plan else None


def plan_key(plan: Plan) -> str:
    return hashlib.sha256(json.dumps(plan.as_dict(), sort_keys=True).encode("utf-8")).hexdigest()


def replayed(raw: str | None, shown_items: dict[str, dict], seen: Seen) -> dict | None:
    """A plan block from the transcript, with what it showed of existing work at the time:
    as Brigade saved it, or, for older chats, read back from the tracker copies sent."""
    try:
        data = json.loads(raw) if raw else None
    except ValueError:
        return None
    if not isinstance(data, dict):
        return None
    parsed = parse_plan(raw or "").plan
    before = shown_items.get(plan_key(parsed)) if parsed else None
    return {**data, **(before or {"before": before_from(seen, data)})}


def to_store(turn: Turn) -> dict | None:
    """What to keep, or None when there is nothing to confirm and nothing waiting."""
    if turn.plan is None or not (turn.plan.has_changes or turn.plan.questions):
        return None
    return {**turn.plan.as_dict(), **shown_with(turn), "basis": turn.basis}


def with_result(items: dict, result: PublishResult) -> dict:
    outcome = {
        "steps": [asdict(step) for step in result.steps],
        "error": result.error,
        "mismatches": result.mismatches,
    }
    return {**items, "result": outcome}


def untold_note(record: PublishRecord, keys: list, transcript: Path | None) -> str | None:
    """The note about `record` for the agent, unless its transcript shows it was told."""
    if transcript is not None:
        text = transcript.read_text(encoding="utf-8", errors="replace")
        told = f"{NOTE_START}\n(publish record {record.id})"
        if json.dumps(told)[1:-1] in text:
            return None
    return created_note(stored_result(record, keys), record.id)


def stored_result(record: PublishRecord, keys: list) -> PublishResult:
    """What a confirmed record published, for the note the agent is told. `keys`: Created."""
    items = record.proposed_items if isinstance(record.proposed_items, dict) else {}
    outcome = items.get("result") or {}
    return PublishResult(
        created=keys,
        error=outcome.get("error"),
        mismatches=list(outcome.get("mismatches") or []),
        steps=[Step(**step) for step in outcome.get("steps") or []],
    )
