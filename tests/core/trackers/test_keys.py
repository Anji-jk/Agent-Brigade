import pytest

from core.trackers.jira.story import read_story
from core.trackers.keys import StoryError, check_story_key, format_story
from tests.doubles.jira import FakeJira

CRITERIA = "Do the thing.\n\nAcceptance criteria:\n- One works\n- Two works\n\nNotes: keep it small"


def board() -> FakeJira:
    return (
        FakeJira()
        .add("SMT-2", "epic", "Employee Profile")
        .add("SMT-10", "story", "Export skills", "SMT-2", "Export the matrix.", priority="High")
        .add("SMT-11", "sub-task", "Formatter", "SMT-10", CRITERIA, labels=("backend",))
        .add("SMT-12", "sub-task", "Command", "SMT-10", CRITERIA)
        .add("SMT-13", "sub-task", "Docs", "SMT-10", "No criteria here.")
        .add("SMT-14", "sub-task", "Old work", "SMT-10", CRITERIA, status="Done", done=True)
        .block("SMT-12", "SMT-11")
    )


# ---------- keys ----------


@pytest.mark.parametrize("key", ["smt-9", " SMT-9 ", "AB_1-12"])
def test_good_keys_are_upper_cased(key):
    assert check_story_key(key) == key.strip().upper()


@pytest.mark.parametrize("key", ["", "SMT", "SMT-0", "9-SMT", "SMT 9", "SMT-9; drop"])
def test_bad_keys_are_refused(key):
    with pytest.raises(StoryError, match="not a Jira key"):
        check_story_key(key)


def test_a_key_from_another_space_is_refused():
    with pytest.raises(StoryError, match="not in the Jira space SMT"):
        check_story_key("KAN-9", "smt")


# ---------- printing ----------


def test_format_lists_criteria_blockers_and_what_is_missing():
    text = format_story(read_story(board().client(), "SMT-10"))
    assert "Story:   SMT-10  Export skills" in text
    assert "Epic:    SMT-2  Employee Profile" in text
    assert "Sub-tasks: 4 (3 open)" in text
    assert "blocked by SMT-11" in text
    assert "        - One works" in text
    assert "acceptance criteria: NONE FOUND" in text
    assert text.endswith('Add an "Acceptance criteria:" part to their descriptions in Jira.')
    assert "No acceptance criteria found in: SMT-13." in text


def test_format_of_a_story_without_subtasks():
    lonely = FakeJira().add("SMT-5", "story", "Alone")
    text = format_story(read_story(lonely.client(), "SMT-5"))
    assert "Epic:    (none)" in text and text.endswith("The story has no sub-tasks.")
