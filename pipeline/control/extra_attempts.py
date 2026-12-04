"""Attempts a person added to one task, on top of BRIGADE_MAX_RETRIES.

``control/<KEY>.extra`` holds how many. A task that used all its attempts is Failed for good;
"Retry once more" adds one here, so the limit of that task (and no other) is one higher. The
count stays, so a loop that is started again still knows the task may have that attempt.
"""

import json
from pathlib import Path

from core.files.atomic import write_json_atomic
from core.runs import STORY_KEY_PATTERN, utc_now
from pipeline.control import task_control as control


def _path(run_dir: Path, key: str) -> Path:
    if not isinstance(key, str) or not STORY_KEY_PATTERN.fullmatch(key):
        raise ValueError(f"Not a Jira key: {key!r}")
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
