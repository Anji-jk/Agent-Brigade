import subprocess
import sys
from pathlib import Path

from core.trackers.models import BacklogItem

ROOT = Path(__file__).resolve().parents[3]


def test_models_can_be_imported_first():
    """A fresh interpreter importing models before anything else: no circular import."""
    result = subprocess.run(
        [sys.executable, "-c", "import core.trackers.models"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_a_backlog_item_keeps_its_text_and_the_trackers_own_form_of_it():
    item = BacklogItem("SMT-1", "story", "Courses", text="Do it", native={"type": "doc"})
    assert item.description == "Do it" and item.native == {"type": "doc"}
    assert item == BacklogItem("SMT-1", "story", "Courses", text="Do it")  # native is not compared
    assert hash(item) == hash(BacklogItem("SMT-1", "story", "Courses", text="Do it"))
