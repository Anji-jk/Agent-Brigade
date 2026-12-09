"""Reading one GitHub story for planning: its epic, its sub-tasks and what blocks each."""

import pytest

from core.trackers.errors import TrackerError
from core.trackers.github.items import Items
from core.trackers.github.story import read_story
from core.trackers.keys import StoryError
from core.trackers.names import StatusNames
from tests.doubles.github import FakeGitHub

NAMES = StatusNames("To Do", "In Progress", "In Review", "Done", "Error")


def board() -> FakeGitHub:
    return (
        FakeGitHub()
        .add(1, "epic", "Accounts")
        .add(2, "story", "Sign in", parent=1)
        .add(3, "sub-task", "Form", parent=2)
        .add(4, "sub-task", "Check", parent=2)
        .add(5, "sub-task", "Elsewhere", parent=7)
        .add(6, "story", "Loose")
    )


def read(fake: FakeGitHub, key: str):
    statuses = {1000 + number: status for number, status in fake.cards.items()}
    return read_story(fake.issues_client(), Items("SMT", NAMES, statuses), key)


def test_the_story_comes_with_its_epic_and_sub_tasks_in_order():
    story = read(board(), "smt-2")
    assert story.story.key == "SMT-2" and story.story.status == "To Do"
    assert (story.epic.key, story.epic.summary) == ("SMT-1", "Accounts")
    assert [sub.key for sub in story.subtasks] == ["SMT-3", "SMT-4"]


def test_a_story_with_no_parent_has_no_epic():
    story = read(board(), "SMT-6")
    assert story.epic is None and story.subtasks == ()


def test_blocked_by_keeps_only_sibling_sub_tasks_once_and_never_itself():
    fake = board()
    fake.blocked[4] = [3, 5, 3, 4, 1]
    story = read(fake, "SMT-2")
    assert [sub.blocked_by for sub in story.subtasks] == [(), ("SMT-3",)]


def test_an_unknown_story_is_named():
    with pytest.raises(StoryError, match="SMT-99 was not found"):
        read(board(), "SMT-99")


def test_a_sub_task_points_at_its_story():
    with pytest.raises(StoryError, match="SMT-3 is a sub-task; plan its story SMT-2"):
        read(board(), "SMT-3")


def test_a_sub_task_with_no_story_says_to_plan_its_story():
    with pytest.raises(StoryError, match=r"SMT-9 is a sub-task; plan its story\.$"):
        read(board().add(9, "sub-task", "Lone"), "SMT-9")


def test_an_epic_is_refused():
    with pytest.raises(StoryError, match="SMT-1 is an epic"):
        read(board(), "SMT-1")


def test_a_key_of_another_project_is_refused():
    with pytest.raises(TrackerError, match="not an item of this project"):
        read(board(), "PAY-2")


def test_an_untyped_sub_issue_is_refused():
    fake = board().add(8, None, "No type", parent=2)
    with pytest.raises(TrackerError):
        read(fake, "SMT-2")
