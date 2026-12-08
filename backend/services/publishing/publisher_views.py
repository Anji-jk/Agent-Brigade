"""Reading Publisher chats back: the list of previous chats and one chat with its plans.

The second half of PublisherService (publisher.py), which provides the settings, the database
and the checks these use.
"""

from sqlalchemy import select

from backend.services.publishing import chat_memory
from backend.services.publishing.proposals import shown
from backend.services.publishing.publisher_records import (
    confirmed_keys,
    confirmed_records,
    open_proposal,
)
from backend.services.publishing.publisher_types import ChatSummary, ChatView
from core.db import get_session
from core.db.ids import in_id_order
from core.db.models import ChatSession
from core.files import uploads
from pipeline.publisher.agent.transcript import Bubble, read_chat

MAX_LISTED_CHATS = 100
TITLE_CHARS = 80


class PublisherViews:
    """`self` is the PublisherService."""

    def list_chats(self, project_id: int | None = None) -> list[ChatSummary]:
        own = self._of_project(project_id)
        with get_session(self._engine) as session:
            rows = session.scalars(
                select(ChatSession)
                .where(ChatSession.project_id == own.project_id)
                .order_by(*in_id_order(ChatSession.id, newest_first=True))
                .limit(MAX_LISTED_CHATS)
            ).all()
            keys = {row.id: confirmed_keys(session, row.id) for row in rows}
        summaries = []
        for row in rows:
            bubbles = self._bubbles(row.claude_session_id)
            first = next((b.text for b in bubbles or [] if b.role == "user"), None)
            title = " ".join(first.split())[:TITLE_CHARS] if first else None
            summaries.append(ChatSummary(row.id, row.created_at, title, keys[row.id]))
        return summaries

    def open_chat(self, chat_id: int) -> ChatView:
        with get_session(self._engine) as session:
            row = self._chat_row(session, chat_id)
            proposal = open_proposal(session, chat_id)
            records = confirmed_records(session, chat_id)
            session_id, created_at = row.claude_session_id, row.created_at
        return ChatView(
            chat_id,
            created_at,
            self._bubbles(session_id),
            proposal.id if proposal else None,
            shown(proposal.proposed_items) if proposal else None,
            records,
            uploads.list_files(self._uploads_dir, chat_id),
            chat_memory.load_shown(self._settings.data_dir, chat_id),
        )

    def _bubbles(self, session_id: str) -> list[Bubble] | None:
        try:
            return read_chat(session_id, self._cwd, self._claude_home)
        except (OSError, ValueError):
            return None
