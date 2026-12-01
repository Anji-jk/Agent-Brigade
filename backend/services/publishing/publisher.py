"""The Publisher use cases: chats, proposals, Confirm and Previous Chats.

The agent work (running the Publisher, checking its plan, creating in Jira, reading a transcript)
is in pipeline.publisher. This service adds what needs the database:
- a chat is a chat_sessions row, shown as PUB-000001, holding Claude's session id;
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

import json
import threading
from collections.abc import Callable, Generator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import Engine
from sqlalchemy.orm import Session

from backend.services.publishing import chat_memory
from backend.services.publishing.proposals import plan_key, to_store, untold_note, with_result
from backend.services.publishing.publisher_files import prepare_files, save_files
from backend.services.publishing.publisher_records import (
    created_from,
    last_confirmed,
    open_proposal,
    withdraw_open_proposal,
)
from backend.services.publishing.publisher_types import (
    ConfirmResult,
    Conflict,
    NotFound,
    PublisherError,
    TurnResult,
    Upload,
    display_id,
)
from backend.services.publishing.publisher_views import PublisherViews
from backend.services.publishing.work_facts import work_facts
from core.db import get_session
from core.db.models import ChatSession, Project, PublishRecord
from core.db.repositories.projects import sync_env_project
from core.files import uploads
from core.settings import Settings
from core.trackers.jira.client import JiraClient
from pipeline.control.process.processes import CommandLine, command_line
from pipeline.publisher.agent.attachments import message_with_files
from pipeline.publisher.agent.chat import REPO_ROOT, PublisherChat, Turn
from pipeline.publisher.agent.transcript import CLAUDE_HOME, compactions, find_transcript
from pipeline.publisher.jira_copy.states import Facts
from pipeline.publisher.plan.guard import Plan, parse_plan
from pipeline.publisher.plan.publish import PublishResult, publish
from pipeline.runner.agent_types import AgentRunner


class PublisherService(PublisherViews):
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
        self._client_factory = client_factory
        self._claude_home = claude_home
        self._cwd = cwd
        self._now = now
        self._command_line = lines
        self._uploads_dir = settings.data_dir / "uploads"
        self._chat = PublisherChat(settings, runner, client_factory, repo_root=cwd)
        self._locks: dict[int, threading.Lock] = {}
        self._locks_guard = threading.Lock()

    # ---------- use cases ----------

    def start(self, message: str, files: list[Upload] | None = None) -> TurnResult:
        """A new chat. The row and the files are written only after the agent answered, so a
        failed start leaves nothing behind."""
        self._project_id()  # fail early when .env names no project
        prepared = prepare_files(message, files or [], already=0)
        turn = self._chat.send(
            message_with_files(message, [(n, t) for n, t, _ in prepared]), facts=self._facts()
        )
        with get_session(self._engine) as session:
            row = ChatSession(
                project_id=self._project_id(session),
                claude_session_id=turn.session_id,
                created_at=self._now(),
            )
            session.add(row)
            session.flush()
            chat_id = row.id
        save_files(self._uploads_dir, chat_id, prepared)
        self._remember(chat_id, turn, chat_memory.Memory())
        return TurnResult(chat_id, turn, self._keep_proposal(chat_id, turn))

    def send(self, chat_id: int, message: str, files: list[Upload] | None = None) -> TurnResult:
        with self._lock(chat_id):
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
            memory = self._memory(chat_id, session_id)
            turn = self._chat.send(
                prompt, session_id, facts=self._facts(), memory=memory.sent, asked=memory.asked
            )
            save_files(self._uploads_dir, chat_id, prepared)
            self._remember(chat_id, turn, memory)
            return TurnResult(chat_id, turn, self._keep_proposal(chat_id, turn))

    def file_path(self, chat_id: int, stored_name: str) -> Path:
        with get_session(self._engine) as session:
            self._chat_row(session, chat_id)
        path = uploads.find(self._uploads_dir, chat_id, stored_name)
        if path is None:
            raise NotFound(f"{stored_name} is not a file of {display_id(chat_id)}.")
        return path

    def confirm(self, chat_id: int) -> ConfirmResult:
        with self._lock(chat_id):
            record_id, items, plan = self._take_proposal(chat_id)
            if plan is None:  # cannot happen for a stored proposal
                result = PublishResult(error="The stored proposal is not a valid plan.")
            else:
                facts = self._facts()
                asked = chat_memory.load(self._settings.data_dir, chat_id).asked
                client = self._client_factory(self._settings)
                try:
                    space = self._settings.jira_project_key
                    result = publish(plan, client, space, items.get("basis"), facts, asked)
                finally:
                    client.close()
            with get_session(self._engine) as session:
                record = session.get(PublishRecord, record_id)
                if record is None:
                    raise Conflict("The proposal record no longer exists.")
                if not result.published_anything:  # Jira is untouched: withdraw the proposal
                    session.delete(record)
                    record_id = None
                else:
                    record.created_keys = ",".join(result.keys)
                    record.proposed_items = with_result(items, result)
            return ConfirmResult(chat_id, record_id, result)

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

    # ---------- helpers ----------

    def _project_id(self, session: Session | None = None) -> int:
        if session is None:
            with get_session(self._engine) as own:
                return self._project_id(own)
        project: Project | None = sync_env_project(session, self._settings)
        if project is None:
            raise PublisherError("No project: BRIGADE_PROJECT_PATH is empty in .env.")
        return project.id

    def _chat_row(self, session: Session, chat_id: int) -> ChatSession:
        row = session.get(ChatSession, chat_id)
        if row is None or row.project_id != self._project_id(session):
            raise NotFound(f"Chat {display_id(chat_id)} was not found in this project.")
        return row

    def _facts(self) -> Facts:
        with get_session(self._engine) as session:
            project_id = self._project_id(session)
            return work_facts(session, project_id, self._settings.project_path, self._command_line)

    def _memory(self, chat_id: int, session_id: str) -> chat_memory.Memory:
        """What the chat has of Jira. Once Claude Code has shortened the chat since it was
        saved, the copy may be gone, so the memory of what was sent is dropped."""
        memory = chat_memory.load(self._settings.data_dir, chat_id)
        path = find_transcript(session_id, self._cwd, self._claude_home)
        count = compactions(path) if path is not None else 0
        sent = None if count > memory.compactions else memory.sent
        return chat_memory.Memory(sent, memory.asked, count)

    def _remember(self, chat_id: int, turn: Turn, before: chat_memory.Memory) -> None:
        asked = {k for q in turn.plan.questions for k in q.items} if turn.plan else set()
        memory = chat_memory.Memory(turn.sent, before.asked | asked, before.compactions)
        chat_memory.save(self._settings.data_dir, chat_id, memory)
        if turn.plan is not None:
            key = plan_key(turn.plan)
            chat_memory.keep_shown(self._settings.data_dir, chat_id, key, turn.before or {})

    def _keep_proposal(self, chat_id: int, turn: Turn) -> int | None:
        items = to_store(turn)
        if items is None:
            return None
        with get_session(self._engine) as session:
            record = PublishRecord(chat_session_id=chat_id, proposed_items=items)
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
