"""Proposals and Confirm: keeping a checked plan, creating it in the tracker, telling the agent.

The third part of PublisherService (publisher.py), which provides the settings, the database,
the per-chat lock and the checks these use.
"""

import json

from sqlalchemy.orm import Session

from backend.services.publishing import chat_memory
from backend.services.publishing.proposals import to_store, untold_note, with_result
from backend.services.publishing.publisher_records import (
    created_from,
    last_confirmed,
    open_proposal,
)
from backend.services.publishing.publisher_types import ConfirmResult, Conflict
from core.db import get_session
from core.db.models import ChatSession, PublishRecord
from core.trackers.contract import Tracker
from core.trackers.errors import TrackerError
from core.trackers.names import StatusNames
from pipeline.publisher.agent.chat import Turn
from pipeline.publisher.agent.transcript import find_transcript
from pipeline.publisher.plan.guard import Plan, parse_plan
from pipeline.publisher.plan.publish import PublishResult, publish


def _addresses(tracker: Tracker, keys: list[str]) -> dict[str, str]:
    """Each key's page as the tracker gives it; a key it cannot place has none."""
    urls = {}
    for key in keys:
        try:
            urls[key] = tracker.browse_url(key)
        except TrackerError:
            continue
    return urls


class PublisherConfirm:
    """`self` is the PublisherService."""

    def confirm(self, chat_id: int) -> ConfirmResult:
        with self._lock(chat_id):
            record_id, items, plan = self._take_proposal(chat_id)
            own = self._of_chat(chat_id)
            urls: dict[str, str] = {}
            if plan is None:  # cannot happen for a stored proposal
                result = PublishResult(error="The stored proposal is not a valid plan.")
            else:
                facts = self._facts(own)
                asked = chat_memory.load(self._settings.data_dir, chat_id).asked
                tracker = self._tracker_factory(own)
                try:
                    space = own.jira_project_key
                    names = StatusNames.from_settings(own)
                    basis = items.get("basis")
                    result = publish(plan, tracker, space, basis, facts, asked, names)
                    urls = _addresses(tracker, [c.key for c in result.created])
                finally:
                    tracker.close()
            with get_session(self._engine) as session:
                record = session.get(PublishRecord, record_id)
                if record is None:
                    raise Conflict("The proposal record no longer exists.")
                if not result.published_anything:  # the tracker is untouched: withdraw the proposal
                    session.delete(record)
                    record_id = None
                else:
                    record.created_keys = ",".join(result.keys)
                    record.proposed_items = with_result(items, result)
            return ConfirmResult(chat_id, record_id, result, urls)

    def _take_proposal(self, chat_id: int) -> tuple[int, dict, Plan | None]:
        """The open proposal, marked confirmed now so it cannot be confirmed twice."""
        with get_session(self._engine) as session:
            self._chat_row(session, chat_id)
            record = open_proposal(session, chat_id)
            if record is None:
                raise Conflict("There is no proposal to confirm. Ask the Publisher first.")
            items = record.proposed_items if isinstance(record.proposed_items, dict) else {}
            parsed = parse_plan(json.dumps(items))
            if parsed.plan is not None and parsed.plan.questions:
                raise Conflict(
                    "The proposal has an open question. Answer it, or ask for a plan without "
                    "that point."
                )
            record.confirmed_at = self._now()
            return record.id, items, None if parsed.problems else parsed.plan

    def _keep_proposal(self, chat_id: int, turn: Turn) -> int | None:
        items = to_store(turn)
        if items is None:
            return None
        with get_session(self._engine) as session:
            chat = session.get(ChatSession, chat_id)
            record = PublishRecord(
                project_id=chat.project_id, chat_session_id=chat_id, proposed_items=items
            )
            session.add(record)
            session.flush()
            return record.id

    def _untold_note(self, session: Session, chat_id: int, session_id: str) -> str | None:
        """What the last Confirm published, unless the agent was already told."""
        record = last_confirmed(session, chat_id)
        if record is None or record.created_keys is None:
            return None
        keys = [k for k in record.created_keys.split(",") if k]
        transcript = find_transcript(session_id, self._cwd, self._claude_home)
        return untold_note(record, created_from(record, keys), transcript)
