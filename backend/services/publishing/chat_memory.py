"""What a Publisher chat already has of the tracker, kept beside Brigade's data.

`sent`: a fingerprint per item of the copy the chat was sent. `asked`: the Sub-task keys the
Publisher has asked the user about. `compactions`: how often Claude Code had shortened the chat
when the memory was saved. `matched` and `read_epics`: a large project's chat reads Epic by
Epic, and these are the ones it has read. Lost or unreadable memory means: send the full
copy again.

A second file keeps, per plan, the existing items as the user saw them and the Epics read,
so a reopened chat shows the same titles and statuses. Without it a plan is drawn with keys only.
"""

import json
from dataclasses import dataclass, field
from pathlib import Path

from core.files.atomic import write_json_atomic

FOLDER = "publisher"


@dataclass(frozen=True)
class Memory:
    sent: dict[str, str] | None = None
    asked: frozenset[str] = frozenset()
    compactions: int = 0
    matched: bool = False
    read_epics: dict[str, str] = field(default_factory=dict)


def _path(data_dir: Path, chat_id: int) -> Path:
    return data_dir / FOLDER / f"{chat_id}.json"


def load_shown(data_dir: Path, chat_id: int) -> dict[str, dict]:
    """What each plan of the chat showed of existing work, by plan key (proposals.plan_key)."""
    try:
        path = data_dir / FOLDER / f"{chat_id}.shown.json"
        return dict(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError):
        return {}


def keep_shown(data_dir: Path, chat_id: int, key: str, shown: dict) -> None:
    path = data_dir / FOLDER / f"{chat_id}.shown.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    write_json_atomic(path, {**load_shown(data_dir, chat_id), key: shown})


def load(data_dir: Path, chat_id: int) -> Memory:
    try:
        raw = json.loads(_path(data_dir, chat_id).read_text(encoding="utf-8"))
        return Memory(
            dict(raw["sent"]),
            frozenset(raw["asked"]),
            int(raw["compactions"]),
            bool(raw.get("matched")),
            dict(raw.get("read_epics") or {}),
        )
    except (OSError, ValueError, KeyError, TypeError):
        return Memory()


def save(data_dir: Path, chat_id: int, memory: Memory) -> None:
    path = _path(data_dir, chat_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_json_atomic(
        path,
        {
            "sent": memory.sent or {},
            "asked": sorted(memory.asked),
            "compactions": memory.compactions,
            "matched": memory.matched,
            "read_epics": memory.read_epics,
        },
    )
