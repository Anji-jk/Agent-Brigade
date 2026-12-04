"""Attempts a person added to one task: kept per task, counted up, and safe to read when damaged."""

import pytest

from pipeline.control.signals import extra_attempts as e

KEY = "SMT-62"


def test_a_task_with_nothing_added_reads_zero(tmp_path):
    assert e.read(tmp_path, KEY) == 0


def test_each_grant_adds_one_and_the_count_stays(tmp_path):
    assert e.grant(tmp_path, KEY) == 1
    assert e.grant(tmp_path, KEY) == 2
    assert e.read(tmp_path, KEY) == 2


def test_another_task_is_not_given_the_attempt(tmp_path):
    e.grant(tmp_path, KEY)
    assert e.read(tmp_path, "SMT-63") == 0


@pytest.mark.parametrize("text", ["", "not json", '{"at": 1}', '{"extra": "2"}', '{"extra": -1}'])
def test_a_damaged_note_reads_as_nothing_added(tmp_path, text):
    path = tmp_path / "control" / f"{KEY}.extra"
    path.parent.mkdir(parents=True)
    path.write_text(text, encoding="utf-8")
    assert e.read(tmp_path, KEY) == 0


def test_a_key_that_is_not_a_jira_key_is_refused(tmp_path):
    with pytest.raises(ValueError):
        e.grant(tmp_path, "../x")
