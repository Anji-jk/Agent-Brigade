"""The attempts a person added to a task that had used all it was allowed (Retry once more).

``control/<KEY>.extra`` holds the count. It is added to BRIGADE_MAX_RETRIES for that task only,
so every later loop of the run allows the same number of attempts.
"""

import json
from pathlib import Path

from core.files.atomic import write_json_atomic
from core.runs import STORY_KEY_PATTERN, utc_now
from pipeline.control.signals import task_control as control


def _path(run_dir: Path, key: str) -> Path:
    if not isinstance(key, str) or not STORY_KEY_PATTERN.fullmatch(key):
        raise ValueError(f"Not a tracker key: {key!r}")
    return Path(run_dir) / control.FOLDER / f"{key}.extra"


def read(run_dir: Path, key: str) -> int:
    """How many attempts a person added to `key`; 0 when none (or the note is unreadable)."""
    try:
        count = json.loads(_path(run_dir, key).read_text(encoding="utf-8"))["extra"]
    except (OSError, ValueError, KeyError, TypeError):
        return 0
    return count if isinstance(count, int) and count > 0 else 0


def grant(run_dir: Path, key: str) -> int:
    """Add one attempt to `key`; returns the new count."""
    count = read(run_dir, key) + 1
    write_json_atomic(_path(run_dir, key), {"extra": count, "at": utc_now()})
    return count
