import json

import pytest

from core.files import atomic
from core.files.atomic import remove_file, write_json_atomic


def test_writes_json_and_creates_the_folder(tmp_path):
    path = tmp_path / "a" / "b" / "plan.json"
    write_json_atomic(path, {"name": "Skill Matrix ✓", "n": [1, 2]})
    assert json.loads(path.read_text(encoding="utf-8")) == {"name": "Skill Matrix ✓", "n": [1, 2]}
    assert path.read_text(encoding="utf-8").endswith("}\n")


def test_replaces_an_existing_file(tmp_path):
    path = tmp_path / "plan.json"
    write_json_atomic(path, {"v": 1})
    write_json_atomic(path, {"v": 2})
    assert json.loads(path.read_text(encoding="utf-8")) == {"v": 2}
    assert [p.name for p in tmp_path.iterdir()] == ["plan.json"]


def test_a_failed_write_keeps_the_old_file_and_leaves_no_temporary(tmp_path):
    path = tmp_path / "plan.json"
    write_json_atomic(path, {"v": 1})
    with pytest.raises(TypeError):
        write_json_atomic(path, {"v": object()})  # not JSON
    assert json.loads(path.read_text(encoding="utf-8")) == {"v": 1}
    assert [p.name for p in tmp_path.iterdir()] == ["plan.json"]


def busy(times, then):
    """A file operation refused `times` times, as Windows refuses one on an open file."""
    left = [times]

    def action(*args, **kwargs):
        if left[0]:
            left[0] -= 1
            raise PermissionError("in use")
        return then(*args, **kwargs)

    return action


def test_remove_file_waits_for_a_file_in_use(tmp_path, monkeypatch):
    path = tmp_path / "note.json"
    path.write_text("{}", encoding="utf-8")
    monkeypatch.setattr(atomic.Path, "unlink", busy(2, atomic.Path.unlink))
    remove_file(path)
    assert not path.exists()
    remove_file(path)  # already gone is fine


def test_remove_file_gives_up_when_the_file_stays_in_use(tmp_path, monkeypatch):
    monkeypatch.setattr(atomic.Path, "unlink", busy(10**9, atomic.Path.unlink))
    with pytest.raises(PermissionError, match="in use"):
        remove_file(tmp_path / "note.json", wait=0.1)


def test_a_write_waits_for_a_target_in_use(tmp_path, monkeypatch):
    path = tmp_path / "plan.json"
    monkeypatch.setattr(atomic.os, "replace", busy(2, atomic.os.replace))
    write_json_atomic(path, {"v": 1})
    assert json.loads(path.read_text(encoding="utf-8")) == {"v": 1}
    assert [p.name for p in tmp_path.iterdir()] == ["plan.json"]


def test_a_failed_replace_leaves_no_temporary(tmp_path, monkeypatch):
    def refuse(*_):
        raise OSError("disk full")

    monkeypatch.setattr(atomic.os, "replace", refuse)
    with pytest.raises(OSError, match="disk full"):
        write_json_atomic(tmp_path / "plan.json", {"v": 1})
    assert list(tmp_path.iterdir()) == []
