"""The Folder field's Browse button: the server opens the window and gives back the path."""

import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from backend.services.common.planning_types import Conflict, PlanningServiceError
from backend.services.projects import folder_picker
from tests.backend.test_app import make_settings


def answering(monkeypatch, path="", error=None):
    """Stand in for the window: it answers `path`, or fails with `error`."""
    asked = []

    def run(command, **options):
        asked.append(command)
        if error:
            raise error
        return subprocess.CompletedProcess(command, 0, stdout=path.encode("utf-8"))

    monkeypatch.setattr(folder_picker.subprocess, "run", run)
    return asked


def test_the_chosen_folder_comes_back_in_the_computers_own_form(monkeypatch, tmp_path):
    asked = answering(monkeypatch, (tmp_path / "Zoë app").as_posix())
    assert folder_picker.pick_folder("C:/code") == str(tmp_path / "Zoë app")
    assert Path(asked[0][-2]).name == "folder_dialog.py" and asked[0][-1] == "C:/code"


def test_closing_the_window_chooses_nothing(monkeypatch):
    answering(monkeypatch, "")
    assert folder_picker.pick_folder() is None


@pytest.mark.parametrize(
    "error",
    [
        subprocess.CalledProcessError(1, "python"),
        subprocess.TimeoutExpired("python", 600),
        OSError("no python"),
    ],
)
def test_a_window_that_fails_says_to_type_the_path(monkeypatch, error):
    answering(monkeypatch, error=error)
    with pytest.raises(PlanningServiceError, match="Type the folder path"):
        folder_picker.pick_folder()
    answering(monkeypatch, "")
    assert folder_picker.pick_folder() is None  # the next try is not blocked


def test_only_one_window_at_a_time(monkeypatch):
    def run(command, **options):
        with pytest.raises(Conflict, match="already open"):
            folder_picker.pick_folder()
        return subprocess.CompletedProcess(command, 0, stdout=b"")

    monkeypatch.setattr(folder_picker.subprocess, "run", run)
    assert folder_picker.pick_folder() is None


def test_the_page_asks_for_a_folder(monkeypatch, tmp_path):
    answering(monkeypatch, str(tmp_path))
    with TestClient(create_app(make_settings(tmp_path))) as client:
        answer = client.post("/api/projects/folder", json={"start": ""})
        assert answer.status_code == 200, answer.text
        assert answer.json() == {"folder": str(tmp_path)}
