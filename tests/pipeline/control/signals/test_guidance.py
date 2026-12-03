"""A person's instruction for a task that is resumed: kept for its attempt, read by the Builder."""

import pytest

from pipeline.control.signals import guidance as g

KEY = "SMT-62"


def test_the_instruction_is_kept_for_its_attempt(tmp_path):
    g.save(tmp_path, KEY, 2, "  Reject empty emails.  ")
    assert g.read(tmp_path, KEY, 2) == "Reject empty emails."


def test_another_attempt_or_task_does_not_get_it(tmp_path):
    g.save(tmp_path, KEY, 2, "Reject empty emails.")
    assert g.read(tmp_path, KEY, 1) == ""
    assert g.read(tmp_path, "SMT-63", 2) == ""


def test_a_new_instruction_replaces_the_old_one(tmp_path):
    g.save(tmp_path, KEY, 1, "first")
    g.save(tmp_path, KEY, 1, "second")
    assert g.read(tmp_path, KEY, 1) == "second"


def test_saving_nothing_clears_it_and_clearing_twice_is_safe(tmp_path):
    g.save(tmp_path, KEY, 1, "first")
    g.save(tmp_path, KEY, 1, "   ")
    assert g.read(tmp_path, KEY, 1) == ""
    g.clear(tmp_path, KEY)
    g.clear(tmp_path, KEY)


def test_a_long_instruction_is_cut_to_the_limit(tmp_path):
    g.save(tmp_path, KEY, 1, "x" * (g.MAX_CHARS + 500))
    assert len(g.read(tmp_path, KEY, 1)) == g.MAX_CHARS


@pytest.mark.parametrize("text", ["", "not json", '{"attempt": 1}', '{"attempt": 1, "message": 5}'])
def test_a_damaged_note_reads_as_no_instruction(tmp_path, text):
    path = tmp_path / "control" / f"{KEY}.guidance"
    path.parent.mkdir(parents=True)
    path.write_text(text, encoding="utf-8")
    assert g.read(tmp_path, KEY, 1) == ""


def test_a_key_that_is_not_a_jira_key_is_refused(tmp_path):
    with pytest.raises(ValueError):
        g.save(tmp_path, "../x", 1, "hi")
