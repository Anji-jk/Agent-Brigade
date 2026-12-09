"""A person's instruction for a task that is resumed, kept as a note the Builder reads.

``control/<KEY>.guidance`` holds the text and the attempt it is for. It is read when that attempt
goes on, so a resume that is interrupted and continued again still carries it. A resume without
an instruction clears it, so an old word never outlives the person's latest choice.
"""

import json
from pathlib import Path

from core.files.atomic import remove_file, write_json_atomic
from core.runs import STORY_KEY_PATTERN, utc_now
from pipeline.control.signals import task_control as control

MAX_CHARS = 2000


def _path(run_dir: Path, key: str) -> Path:
    if not isinstance(key, str) or not STORY_KEY_PATTERN.fullmatch(key):
        raise ValueError(f"Not a tracker key: {key!r}")
    return Path(run_dir) / control.FOLDER / f"{key}.guidance"


def save(run_dir: Path, key: str, attempt: int, message: str) -> None:
    """Keep `message` for `attempt`; an empty message clears the note."""
    text = message.strip()[:MAX_CHARS]
    if not text:
        clear(run_dir, key)
        return
    write_json_atomic(_path(run_dir, key), {"attempt": attempt, "message": text, "at": utc_now()})


def read(run_dir: Path, key: str, attempt: int) -> str:
    """The instruction kept for `attempt`, or "" when there is none (or it is unreadable)."""
    try:
        data = json.loads(_path(run_dir, key).read_text(encoding="utf-8"))
        message = data["message"]
    except (OSError, ValueError, KeyError, TypeError):
        return ""
    if data.get("attempt") != attempt or not isinstance(message, str):
        return ""
    return message.strip()


def clear(run_dir: Path, key: str) -> None:
    remove_file(_path(run_dir, key))
