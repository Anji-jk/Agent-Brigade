"""A GitHub item's labels, comments and "blocked by" dependencies."""

import pytest

from core.trackers.errors import TrackerError
from tests.doubles.github import FakeGitHub


def board() -> FakeGitHub:
    return (
        FakeGitHub()
        .add(1, "epic", "Accounts")
        .add(2, "story", "Sign in", parent=1)
        .add(3, "sub-task", "Form", parent=2, labels=["mine", "brigade-error"])
        .add(4, "sub-task", "Check", parent=2)
        .add(5, "sub-task", "Save", parent=2)
    )


def label_names(fake: FakeGitHub, number: int) -> list[str]:
    return [label["name"] for label in fake.issues[number]["labels"]]


def writes(fake: FakeGitHub) -> list[str]:
    return [method for method, _url in fake.requests if method != "GET"]


def test_edit_labels_adds_and_removes():
    fake = board()
    fake.tracker().edit_labels("SMT-3", ["brigade-merged", "mine"], ["brigade-error", "gone"])
    assert label_names(fake, 3) == ["mine", "brigade-merged"]
    assert fake.labels_created == ["brigade-merged"]
    assert writes(fake) == ["POST", "DELETE"]  # nothing for a label it has, or one it has not


def test_edit_labels_with_nothing_to_change_writes_nothing():
    fake = board()
    fake.tracker().edit_labels("SMT-3", ["mine"], ["other"])
    assert writes(fake) == []


def test_a_label_taken_off_meanwhile_is_not_an_error():
    fake = board()
    fake.fail_once("DELETE", "/labels/brigade-error", 404)
    fake.tracker().edit_labels("SMT-3", [], ["brigade-error"])


def test_edit_labels_of_a_missing_issue_names_it():
    with pytest.raises(TrackerError, match="#9"):
        board().tracker().edit_labels("SMT-9", ["x"], [])


def test_comment_is_posted_once_per_call():
    fake = board()
    tracker = fake.tracker()
    tracker.add_comment("SMT-3", "Started by Brigade.")
    tracker.add_comment("SMT-3", "Started by Brigade.")
    assert fake.comments == [(3, "Started by Brigade."), (3, "Started by Brigade.")]
    assert len(fake.sleeps) == 1  # the second waits for the first


def test_add_blocked_by_is_read_back_in_the_story():
    fake = board()
    tracker = fake.tracker()
    tracker.add_blocked_by("SMT-3", "SMT-5")
    tracker.add_blocked_by("SMT-4", "SMT-5")
    assert fake.blocked[5] == [3, 4]
    subtasks = {item.key: item.blocked_by for item in tracker.read_story("SMT-2").subtasks}
    assert subtasks == {"SMT-3": (), "SMT-4": (), "SMT-5": ("SMT-3", "SMT-4")}


def test_add_blocked_by_again_adds_nothing():
    fake = board()
    tracker = fake.tracker()
    tracker.add_blocked_by("SMT-3", "SMT-4")
    before = writes(fake)
    tracker.add_blocked_by("SMT-3", "SMT-4")
    assert writes(fake) == before and fake.blocked[4] == [3]


def test_a_blocker_outside_the_story_is_not_a_sibling_and_is_left_out():
    fake = board()
    fake.tracker().add_blocked_by("SMT-1", "SMT-4")
    subtasks = {item.key: item.blocked_by for item in fake.tracker().read_story("SMT-2").subtasks}
    assert subtasks["SMT-4"] == ()


def test_add_blocked_by_of_a_missing_issue_or_itself_is_refused():
    tracker = board().tracker()
    with pytest.raises(TrackerError, match="#9"):
        tracker.add_blocked_by("SMT-9", "SMT-4")
    with pytest.raises(TrackerError, match="#9"):
        tracker.add_blocked_by("SMT-4", "SMT-9")
    with pytest.raises(TrackerError, match="itself"):
        tracker.add_blocked_by("SMT-4", "SMT-4")


def test_a_refused_dependency_says_what_to_check():
    fake = board()
    fake.fail_once("POST", "/dependencies/blocked_by", 422)
    with pytest.raises(TrackerError) as info:
        fake.tracker().add_blocked_by("SMT-3", "SMT-4")
    message = str(info.value)
    assert "#4" in message and "#3" in message and "HTTP 422" in message
    assert info.value.status == 422
