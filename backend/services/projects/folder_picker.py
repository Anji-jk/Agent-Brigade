"""The computer's own "select folder" window, for the Folder field of the Projects page.

A browser never tells a page the full path of a folder, so the server, which runs on the same
machine, opens the window (folder_dialog.py).
"""

import subprocess
import sys
import threading
from pathlib import Path

from backend.services.common.planning_types import Conflict, PlanningServiceError

DIALOG = Path(__file__).with_name("folder_dialog.py")
WAIT = 600  # seconds the window may stay open
_one_window = threading.Lock()


def pick_folder(start: str = "") -> str | None:
    """The folder the user chose, opening at `start`; None when the window was closed."""
    if not _one_window.acquire(blocking=False):
        raise Conflict("A folder window is already open. Look for it behind the browser.")
    try:
        done = subprocess.run(
            [sys.executable, "-I", str(DIALOG), start],
            capture_output=True,
            timeout=WAIT,
            check=True,
        )
    except (OSError, subprocess.SubprocessError):
        raise PlanningServiceError(
            "The folder window could not be used. Type the folder path instead."
        ) from None
    finally:
        _one_window.release()
    chosen = done.stdout.decode("utf-8").strip()
    return str(Path(chosen)) if chosen else None
