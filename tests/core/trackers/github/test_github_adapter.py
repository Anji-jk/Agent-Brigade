"""The GitHub adapter's reads over the fake GitHub; its writes are not built yet."""

import pytest

from core.trackers.contract import Tracker
from core.trackers.errors import TrackerError
from core.trackers.keys import StoryError
from tests.doubles.github import REPO, FakeGitHub


def board() -> FakeGitHub:
    return (
        FakeGitHub()
        .add(1, "epic", "Accounts", body="All about accounts.")
        .add(2, "story", "Sign in", parent=1, body="Sign in with email.")
        .add(3, "sub-task", "Form", parent=2, status="In Progress")
        .add(4, "bug", "Crash", parent=1, state="closed", status=None)
        .add(6, "epic", "Billing")
    )


def test_the_adapter_is_a_tracker_named_github():
    tracker = board().tracker()
    assert isinstance(tracker, Tracker)
    assert tracker.name == "github"
    tracker.close()


@pytest.mark.parametrize(
    ("method", "args"),
    [
        ("check_setup", ()),
        ("create_item", ("story", "S", "T")),
        ("prepare_edit", (None, [])),
        ("apply_edit", ("SMT-2", "S", None)),
        ("add_blocked_by", ("SMT-2", "SMT-3")),
        ("read_state", ("SMT-2",)),
        ("known_statuses", ()),
        ("move", ("SMT-2", "done")),
        ("add_comment", ("SMT-2", "hi")),
        ("edit_labels", ("SMT-2", ["a"], [])),
    ],
)
def test_writes_are_not_built_yet(method, args):
    fake = board()
    with pytest.raises(TrackerError, match="^not built yet$"):
        getattr(fake.tracker(), method)(*args)


def test_browse_url_is_the_issue_page():
    assert board().tracker().browse_url("SMT-12") == f"https://github.com/{REPO}/issues/12"


def test_a_key_of_another_code_is_refused():
    with pytest.raises(TrackerError, match="SMT"):
        board().tracker().read_item("ABC-2")


def test_work_types_use_the_names_the_issues_use():
    fake = FakeGitHub().add(1, "story", type_name="story").add(2, "sub-task", type_name="Subtask")
    types = fake.tracker().work_types()
    assert (types.story, types.sub_task) == ("story", "Subtask")


def test_read_item_has_parent_status_and_text():
    item = board().tracker().read_item("SMT-3")
    assert (item.key, item.kind, item.parent, item.status) == (
        "SMT-3",
        "sub-task",
        "SMT-2",
        "In Progress",
    )
    assert board().tracker().read_item("SMT-99") is None


def test_get_item_reads_a_closed_bug_as_a_done_story():
    found = board().tracker().get_item("SMT-4")
    assert (found.kind, found.parent_key, found.status) == ("story", "SMT-1", None)


def test_list_epics_in_key_order_up_to_the_limit():
    tracker = board().tracker()
    assert [epic.key for epic in tracker.list_epics()] == ["SMT-1", "SMT-6"]
    assert [epic.key for epic in tracker.list_epics(limit=1)] == ["SMT-1"]


def test_search_looks_in_titles_and_bodies_without_case():
    tracker = board().tracker()
    assert [item.key for item in tracker.search("EMAIL")] == ["SMT-2"]
    assert [item.key for item in tracker.search("s", limit=2)] == ["SMT-1", "SMT-2"]


def test_children_are_sub_issues_in_number_order():
    fake = board()
    tracker = fake.tracker()
    assert [(c.key, c.kind) for c in tracker.children("SMT-1")] == [
        ("SMT-2", "story"),
        ("SMT-4", "story"),
    ]
    assert [c.key for c in tracker.children("SMT-1", limit=1)] == ["SMT-2"]
    assert tracker.children("SMT-99") == []


def test_board_items_list_every_issue_with_its_card_status():
    rows = {row.key: row for row in board().tracker().board_items()}
    assert sorted(rows) == ["SMT-1", "SMT-2", "SMT-3", "SMT-4", "SMT-6"]
    assert (rows["SMT-3"].type, rows["SMT-3"].parent_key, rows["SMT-3"].status) == (
        "sub-task",
        "SMT-2",
        "In Progress",
    )
    assert rows["SMT-4"].status is None


def test_read_story_refuses_a_sub_task_and_an_epic():
    tracker = board().tracker()
    with pytest.raises(StoryError, match="SMT-3 is a sub-task; plan its story SMT-2"):
        tracker.read_story("SMT-3")
    with pytest.raises(StoryError, match="SMT-1 is an epic"):
        tracker.read_story("SMT-1")
    with pytest.raises(StoryError, match="SMT-99 was not found"):
        tracker.read_story("SMT-99")


def test_a_story_without_an_epic_reads():
    story = FakeGitHub().add(5, "story", "Alone").tracker().read_story("SMT-5")
    assert (story.epic, story.subtasks) == (None, ())


def test_expected_text_is_the_text():
    assert board().tracker().expected_text("a\n\n- b") == "a\n\n- b"


def with_untyped() -> FakeGitHub:
    """The board plus an untyped issue and a custom-typed one, both under the epic."""
    fake = board().add(7, None, "Old accounts issue", parent=1)
    return fake.add(8, "story", "Accounts task", parent=1, type_name="Task")


def test_listings_skip_issues_without_a_brigade_type():
    tracker = with_untyped().tracker()
    assert [item.key for item in tracker.read_backlog()] == [
        "SMT-1",
        "SMT-2",
        "SMT-3",
        "SMT-4",
        "SMT-6",
    ]
    assert [row.key for row in tracker.board_items()] == [
        "SMT-1",
        "SMT-2",
        "SMT-3",
        "SMT-4",
        "SMT-6",
    ]
    assert [item.key for item in tracker.search("accounts")] == ["SMT-1"]
    assert [epic.key for epic in tracker.list_epics()] == ["SMT-1", "SMT-6"]
    assert [child.key for child in tracker.children("SMT-1")] == ["SMT-2", "SMT-4"]


@pytest.mark.parametrize("read", ["get_item", "read_item", "read_story"])
@pytest.mark.parametrize(("key", "has"), [("SMT-7", "no type"), ("SMT-8", "type Task")])
def test_asking_for_an_untyped_issue_by_key_names_it(read, key, has):
    tracker = with_untyped().tracker()
    with pytest.raises(TrackerError, match=f"Issue #{key[4:]} has no usable issue type") as info:
        getattr(tracker, read)(key)
    assert has in str(info.value) and "https://github.com/settings/issue-types" in str(info.value)


def test_an_untyped_sub_task_stops_reading_its_story():
    fake = board().add(9, None, "Loose", parent=2)
    with pytest.raises(TrackerError, match="Issue #9"):
        fake.tracker().read_story("SMT-2")
