"""Continue as a note: the Stop is taken back, the attempt to go on with is named."""

import threading

import pytest

from pipeline.control.signals import continue_request as cont
from pipeline.control.signals import task_control as tc

KEY = "SMT-62"


def test_continue_takes_the_stop_back_and_names_the_attempt(tmp_path):
    tc.settle(tmp_path, KEY, tc.STOPPED, "tester", 2)
    cont.release(tmp_path, KEY, 2)
    assert tc.settled(tmp_path, KEY) is None
    assert cont.wanted(tmp_path, KEY) == 2


def test_a_task_stopped_before_it_had_an_attempt_leaves_no_note(tmp_path):
    tc.settle(tmp_path, KEY, tc.STOPPED, "builder", None)
    cont.release(tmp_path, KEY, None)
    assert tc.settled(tmp_path, KEY) is None
    assert cont.wanted(tmp_path, KEY) is None


def test_spent_removes_the_note_and_is_safe_twice(tmp_path):
    cont.release(tmp_path, KEY, 1)
    cont.spent(tmp_path, KEY)
    cont.spent(tmp_path, KEY)
    assert cont.wanted(tmp_path, KEY) is None


@pytest.mark.parametrize("text", ["", "nope", "[]", '{"attempt": true}', '{"attempt": "2"}'])
def test_a_damaged_note_names_no_attempt(tmp_path, text):
    path = tmp_path / "control" / f"{KEY}.continue"
    path.parent.mkdir(parents=True)
    path.write_text(text, encoding="utf-8")
    assert cont.wanted(tmp_path, KEY) is None


@pytest.mark.parametrize("attempt", [2, None])
def test_the_note_is_settled_before_the_stop_is_taken_back(tmp_path, monkeypatch, attempt):
    """A running loop may look at any moment: with the Stop gone, the note must already say
    what to do, or the loop takes the stopped attempt for one that needs a person."""
    tc.settle(tmp_path, KEY, tc.STOPPED, "tester", attempt)
    if attempt is None:
        stale = tmp_path / "control" / f"{KEY}.continue"
        stale.write_text('{"attempt": 1}', encoding="utf-8")
    seen = []
    real = tc.unsettle

    def looking(run_dir, key):
        seen.append(cont.wanted(run_dir, key))
        real(run_dir, key)

    monkeypatch.setattr(tc, "unsettle", looking)
    cont.release(tmp_path, KEY, attempt)
    assert seen == [attempt] and tc.settled(tmp_path, KEY) is None


def read_for_a_moment(path):
    """Hold `path` open the way the loop does while it reads it."""
    handle = path.open("rb")
    threading.Timer(0.3, handle.close).start()


def test_continue_waits_for_a_reader_of_the_stop(tmp_path):
    tc.settle(tmp_path, KEY, tc.STOPPED, "tester", 2)
    read_for_a_moment(tmp_path / "control" / f"{KEY}.json")
    cont.release(tmp_path, KEY, 2)
    assert tc.settled(tmp_path, KEY) is None and cont.wanted(tmp_path, KEY) == 2


def test_a_note_being_read_can_still_be_rewritten_and_spent(tmp_path):
    note = tmp_path / "control" / f"{KEY}.continue"
    cont.release(tmp_path, KEY, 1)
    read_for_a_moment(note)
    cont.release(tmp_path, KEY, 2)
    assert cont.wanted(tmp_path, KEY) == 2
    read_for_a_moment(note)
    cont.spent(tmp_path, KEY)
    assert not note.exists()


def test_a_key_that_is_not_a_jira_key_is_refused(tmp_path):
    with pytest.raises(ValueError):
        cont.release(tmp_path, "../x", 1)
