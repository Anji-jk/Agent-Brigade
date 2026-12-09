"""What the Publisher service hands back, and the errors it raises (each knows its HTTP status)."""

from dataclasses import dataclass
from datetime import datetime

from core.db.models import PublishRecord
from core.files import uploads
from pipeline.publisher.agent.chat import Turn
from pipeline.publisher.agent.transcript import Bubble
from pipeline.publisher.plan.publish import PublishResult

CHAT_PREFIX = "PUB-"


class PublisherError(Exception):
    status = 400


class NotFound(PublisherError):
    status = 404


class Conflict(PublisherError):
    status = 409


def display_id(chat_id: int) -> str:
    return f"{CHAT_PREFIX}{chat_id}"


@dataclass(frozen=True)
class Upload:
    name: str  # as the user's computer named it
    data: bytes


@dataclass(frozen=True)
class TurnResult:
    chat_id: int
    turn: Turn
    proposal_id: int | None


@dataclass(frozen=True)
class ConfirmResult:
    chat_id: int
    record_id: int | None  # None when nothing was created
    result: PublishResult
    urls: dict[str, str]  # each created key's page, as the project's tracker gives it


@dataclass(frozen=True)
class ChatSummary:
    chat_id: int
    created_at: datetime | None
    title: str | None  # the first message, or None when the transcript was deleted
    created_keys: list[str]


@dataclass(frozen=True)
class ChatView:
    chat_id: int
    created_at: datetime | None
    bubbles: list[Bubble] | None  # None: Claude Code deleted the transcript
    proposal_id: int | None
    proposal: dict | None
    records: list[PublishRecord]  # confirmed, oldest first
    files: list[uploads.StoredFile]  # every document attached in this chat
    shown: dict[str, dict]  # what each plan showed of existing work (chat_memory.py)
