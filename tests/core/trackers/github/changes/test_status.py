"""A GitHub item's status: its card's Status column on the board, and open or closed."""

import pytest

from core.trackers.errors import TrackerError
from core.trackers.names import DONE, IN_PROGRESS, IN_REVIEW, TODO, StatusNames
from tests.doubles.github import FakeGitHub


def board() -> FakeGitHub:
    return (
        FakeGitHub()
        .add(1, "epic", "Accounts")
        .add(2, "story", "Sign in", parent=1, labels=["ui"])
        .add(3, "sub-task", "Form", parent=2)
    )


def writes(fake: FakeGitHub) -> list[tuple[str, str]]:
    """Each write as its method and the last two parts of its path."""
    return [(m, "/".join(url.split("/")[-2:])) for m, url in fake.requests if m != "GET"]


def test_move_sets_the_column_by_name():
    fake = board()
    names = StatusNames(
        "to do", "IN PROGRESS", "In Review", "Done", "Error"
    )  # case is not compared
    fake.tracker(names=names).move("SMT-3", IN_PROGRESS)
    assert fake.cards[3] == "In Progress"
    assert writes(fake) == [("PATCH", "items/5003")]


def test_move_to_done_closes_the_issue_and_back_reopens():
    fake = board()
    tracker = fake.tracker()
    tracker.move("SMT-3", DONE)
    assert (fake.cards[3], fake.issues[3]["state"]) == ("Done", "closed")
    tracker.move("SMT-3", DONE)  # already there and closed: nothing more is written
    tracker.move("SMT-3", IN_PROGRESS)
    assert (fake.cards[3], fake.issues[3]["state"]) == ("In Progress", "open")
    tracker.move("SMT-3", TODO)  # already open: only the card moves
    assert writes(fake) == [
        ("PATCH", "issues/3"),
        ("PATCH", "items/5003"),
        ("PATCH", "issues/3"),
        ("PATCH", "items/5003"),
        ("PATCH", "items/5003"),
    ]


def test_move_changes_the_issue_state_before_the_card_so_a_failure_leaves_the_card_behind():
    fake = board().add(4, "sub-task", "Check", parent=2, status=None)
    fake.fail_once("PATCH", "/issues/4")
    with pytest.raises(TrackerError):
        fake.tracker().move("SMT-4", DONE)
    assert (fake.cards[4], fake.issues[4]["state"]) == (None, "open")  # on the board, unmoved
    fake.tracker().move("SMT-4", DONE)
    assert (fake.cards[4], fake.issues[4]["state"]) == ("Done", "closed")
    assert writes(fake) == [
        ("POST", "3/items"),
        ("PATCH", "issues/4"),
        ("PATCH", "issues/4"),
        ("PATCH", "items/5004"),
    ]


def test_move_with_unknown_column_lists_the_boards_columns():
    fake = board()
    names = StatusNames("To Do", "In Progress", "Needs review", "Done", "Error")
    with pytest.raises(TrackerError) as info:
        fake.tracker(names=names).move("SMT-3", IN_REVIEW)
    message = str(info.value)
    assert "Needs review" in message
    assert "To Do, In Progress, In Review, Done, Error" in message
    assert writes(fake) == []


def test_move_ignores_via_and_current_because_a_board_allows_any_move():
    fake = board()
    fake.tracker().move("SMT-3", IN_REVIEW, current="To Do", via=IN_PROGRESS)
    assert fake.cards[3] == "In Review"
    assert writes(fake) == [("PATCH", "items/5003")]


def test_move_puts_an_issue_without_a_card_on_the_board_first():
    fake = board().add(4, "sub-task", "Check", parent=2, status=None)
    fake.tracker().move("SMT-4", IN_PROGRESS)
    assert fake.cards[4] == "In Progress"
    assert writes(fake) == [("POST", "3/items"), ("PATCH", "items/5004")]


def test_move_of_a_missing_issue_names_it_and_writes_nothing():
    fake = board()
    with pytest.raises(TrackerError, match="#9"):
        fake.tracker().move("SMT-9", DONE)
    assert writes(fake) == []


def test_a_refused_card_move_is_a_tracker_error_without_the_token():
    fake = board()
    fake.fail_once("PATCH", "/items/5003", 403)
    with pytest.raises(TrackerError) as info:
        fake.tracker().move("SMT-3", DONE)
    assert "BRIGADE_GITHUB_PROJECT_TOKEN" in str(info.value) and "Bearer" not in str(info.value)
    assert (fake.cards[3], fake.issues[3]["state"]) == ("To Do", "closed")  # the card is last


def test_known_statuses_are_the_board_options():
    fake = board()
    tracker = fake.tracker()
    assert tracker.known_statuses() == set(fake.statuses)
    fake.statuses = []
    assert tracker.known_statuses() == set()
    fake.status_field = False
    with pytest.raises(TrackerError, match="no Status field"):
        tracker.known_statuses()


def test_known_statuses_of_an_unreachable_board_raise():
    fake = board()
    fake.fail_once("GET", "/fields", 500)
    with pytest.raises(TrackerError):
        fake.tracker().known_statuses()


def test_read_state_is_the_card_status_and_the_labels():
    fake = board()
    fake.cards[2] = "In Review"
    tracker = fake.tracker()
    state = tracker.read_state("SMT-2")
    assert (state.status, state.labels) == ("In Review", ("ui",))
    assert tracker.read_state("SMT-9") is None
    assert tracker.read_state("SMT-4") is None


def test_read_state_of_an_issue_without_a_card_or_a_status_is_empty():
    fake = board().add(4, "sub-task", status=None).add(5, "sub-task")
    fake.cards[5] = None
    tracker = fake.tracker()
    assert tracker.read_state("SMT-4").status == ""
    assert tracker.read_state("SMT-5").status == ""


def test_read_state_and_move_never_touch_the_body():
    fake = board()
    fake.issues[3]["body"] = "<!-- brigade item: 0123456789abcdef -->\nBuild."
    tracker = fake.tracker()
    tracker.move("SMT-3", DONE)
    tracker.read_state("SMT-3")
    assert fake.issues[3]["body"] == "<!-- brigade item: 0123456789abcdef -->\nBuild."
