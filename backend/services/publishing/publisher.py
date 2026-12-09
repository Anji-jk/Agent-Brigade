"""The Publisher use cases: chats, proposals, Confirm and Previous Chats.

The agent work (running the Publisher, checking its plan, creating in Jira, reading a transcript)
is in pipeline.publisher. This service adds what needs the database:
- a chat is a chat_sessions row, shown as PUB-1, holding Claude's session id;
- a checked plan is a publish_records row without confirmed_at: the proposal Confirm creates.
  Any new message withdraws it, because the agent may change the plan in its answer;
- Confirm stores the confirm time, every publish step and the created keys (in creation order:
  the new Sub-tasks of each update, then each new Story and its Sub-tasks), and the agent is told
  what was published before the user's next message. An open question blocks Confirm;
- each message goes with a copy of Jira, full or changes only, from what chat_memory.py says the
  chat already has, and with what Brigade knows is planned or being built (work_facts.py);
- one message or Confirm at a time per chat, because a Claude session cannot take two at once;
- attached documents: their text goes into the message (pipeline.publisher.agent.attachments) and
the original files are kept in <BRIGADE_DATA_DIR>/uploads/PUB-000001/, after the agent answered.
"""

import threading
from collections.abc import Callable, Generator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import Engine
from sqlalchemy.orm import Session

from backend.services.publishing import chat_memory
from backend.services.publishing.publisher_confirm import PublisherConfirm
from backend.services.publishing.publisher_files import prepare_files, save_files
from backend.services.publishing.publisher_records import withdraw_open_proposal
from backend.services.publishing.publisher_types import (
    Conflict,
    NotFound,
    PublisherError,
    TurnResult,
    Upload,
    display_id,
)
from backend.services.publishing.publisher_views import PublisherViews
from backend.services.publishing.turn_memory import after_turn, before_turn
from backend.services.publishing.work_facts import work_facts
from core.db import get_session
from core.db.models import ChatSession, Project
from core.files import uploads
from core.project_settings import (
    ProjectError,
    UnknownProject,
    find_project,
    settings_for,
)
from core.settings import Settings
from core.trackers.jira.client import JiraClient
from pipeline.control.process.processes import CommandLine, command_line
from pipeline.publisher.agent.attachments import message_with_files
from pipeline.publisher.agent.chat import REPO_ROOT, PublisherChat
from pipeline.publisher.agent.transcript import CLAUDE_HOME, find_transcript
from pipeline.publisher.tracker_copy.states import Facts
from pipeline.runner.agent_types import AgentRunner


class PublisherService(PublisherViews, PublisherConfirm):
    def __init__(
        self,
        settings: Settings,
        engine: Engine,
        runner: AgentRunner,
        client_factory: Callable[[Settings], JiraClient] = JiraClient.from_settings,
        claude_home: Path = CLAUDE_HOME,
        cwd: Path = REPO_ROOT,
        now: Callable[[], datetime] = lambda: datetime.now(UTC),
        lines: CommandLine = command_line,
    ) -> None:
        self._settings = settings
        self._engine = engine
        self._runner = runner
        self._client_factory = client_factory
        self._claude_home = claude_home
        self._cwd = cwd
        self._now = now
        self._command_line = lines
        self._uploads_dir = settings.data_dir / "uploads"
        self._locks: dict[int, threading.Lock] = {}
        self._locks_guard = threading.Lock()

    # ---------- use cases ----------

    def start(
        self, message: str, files: list[Upload] | None = None, project_id: int | None = None
    ) -> TurnResult:
        """A new chat. The row and the files are written only after the agent answered, so a
        failed start leaves nothing behind."""
        own = self._of_project(project_id)  # fail early when there is no such project
        prepared = prepare_files(message, files or [], already=0)
        turn = self._chat_for(own).send(
            message_with_files(message, [(n, t) for n, t, _ in prepared]), facts=self._facts(own)
        )
        with get_session(self._engine) as session:
            row = ChatSession(
                project_id=own.project_id,
                claude_session_id=turn.session_id,
                created_at=self._now(),
            )
            session.add(row)
            session.flush()
            chat_id = row.id
        save_files(self._uploads_dir, chat_id, prepared)
        after_turn(self._settings.data_dir, chat_id, turn, chat_memory.Memory())
        return TurnResult(chat_id, turn, self._keep_proposal(chat_id, turn))

    def send(self, chat_id: int, message: str, files: list[Upload] | None = None) -> TurnResult:
        with self._lock(chat_id):
            own = self._of_chat(chat_id)
            with get_session(self._engine) as session:
                row = self._chat_row(session, chat_id)
                session_id = row.claude_session_id
            already = len(uploads.list_files(self._uploads_dir, chat_id))
            prepared = prepare_files(message, files or [], already)
            prompt = message_with_files(message, [(n, t) for n, t, _ in prepared])
            with get_session(self._engine) as session:
                withdraw_open_proposal(session, chat_id)
                note = self._untold_note(session, chat_id, session_id)
            if note and prompt:
                prompt = f"{note}\n\n{prompt}"
            transcript = find_transcript(session_id, self._cwd, self._claude_home)
            memory = before_turn(self._settings.data_dir, chat_id, transcript)
            turn = self._chat_for(own).send(
                prompt,
                session_id,
                facts=self._facts(own),
                memory=memory.sent,
                asked=memory.asked,
                matched=memory.matched,
                read_epics=memory.read_epics,
            )
            save_files(self._uploads_dir, chat_id, prepared)
            after_turn(self._settings.data_dir, chat_id, turn, memory)
            return TurnResult(chat_id, turn, self._keep_proposal(chat_id, turn))

    def file_path(self, chat_id: int, stored_name: str) -> Path:
        with get_session(self._engine) as session:
            self._chat_row(session, chat_id)
        path = uploads.find(self._uploads_dir, chat_id, stored_name)
        if path is None:
            raise NotFound(f"{stored_name} is not a file of {display_id(chat_id)}.")
        return path

    # ---------- helpers ----------

    def _of_project(self, project_id: int | None) -> Settings:
        """The settings of the project the page chose (the only one when it chose none)."""
        try:
            with get_session(self._engine) as session:
                project = find_project(session, self._settings, project_id)
                return settings_for(self._settings, project)
        except UnknownProject as exc:
            raise NotFound(str(exc)) from None
        except ProjectError as exc:
            raise PublisherError(str(exc)) from None

    def _of_chat(self, chat_id: int) -> Settings:
        """The settings of the project a chat was started in."""
        with get_session(self._engine) as session:
            row = self._chat_row(session, chat_id)
            return settings_for(self._settings, session.get(Project, row.project_id))

    def _chat_for(self, own: Settings) -> PublisherChat:
        return PublisherChat(own, self._runner, self._client_factory, repo_root=self._cwd)

    def _chat_row(self, session: Session, chat_id: int) -> ChatSession:
        row = session.get(ChatSession, chat_id)
        if row is None:
            raise NotFound(f"Chat {display_id(chat_id)} was not found in this project.")
        return row

    def _facts(self, own: Settings) -> Facts:
        with get_session(self._engine) as session:
            return work_facts(session, own.project_id, own.project_path, self._command_line)

    @contextmanager
    def _lock(self, chat_id: int) -> Generator[None, None, None]:
        with self._locks_guard:
            lock = self._locks.setdefault(chat_id, threading.Lock())
        if not lock.acquire(blocking=False):
            raise Conflict("The Publisher is still answering in this chat. Wait for it.")
        try:
            yield
        finally:
            lock.release()
