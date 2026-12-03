"""Writing a JSON file so that a reader never sees half of it, and removing one.

The text goes to a temporary file in the same folder, is flushed to disk, and then replaces the
target in one step (``os.replace``). A stop half-way leaves the old file, or no file, never a
broken one.

Windows refuses to replace or delete a file while another thread or process holds it open, so
both are tried again for a short time.
"""

import json
import os
import tempfile
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

BUSY_SECONDS = 2.0  # how long a file in use is waited for
BUSY_PAUSE = 0.02


def _when_free(action: Callable[[], object], wait: float) -> None:
    """Run `action`, again while the file is in use; PermissionError after `wait` seconds."""
    deadline = time.monotonic() + wait
    while True:
        try:
            action()
            return
        except PermissionError:
            if time.monotonic() >= deadline:
                raise
            time.sleep(BUSY_PAUSE)


def remove_file(path: Path, wait: float = BUSY_SECONDS) -> None:
    """Delete `path` if it is there, waiting while someone else has it open."""
    path = Path(path)
    _when_free(lambda: path.unlink(missing_ok=True), wait)


def write_json_atomic(path: Path, data: Any) -> None:
    """Write ``data`` as indented JSON to ``path``, replacing it in one step."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())
        _when_free(lambda: os.replace(temporary, path), BUSY_SECONDS)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise
