"""What every tracker adapter does, checked the same way for each (see conftest.py)."""

import pytest

from core.trackers.contract import PreparedEdit, Tracker
from core.trackers.errors import EditRefused
from core.trackers.names import IN_PROGRESS
from tests.core.trackers.contract.conftest import NAMES, needs_writes


def test_the_adapter_is_a_tracker(tracker):
    assert isinstance(tracker, Tracker)
    assert tracker.name


def test_read_story_returns_epic_and_subtasks(tracker):
    story = tracker.read_story("SMT-2")
    assert story.story.key == "SMT-2"
    assert story.story.summary == "Sign in"
    assert story.epic is not None and story.epic.key == "SMT-1"
    assert [item.key for item in story.subtasks] == ["SMT-3", "SMT-4"]
    assert story.subtasks[0].acceptance_criteria == "- the form shows"


def test_read_backlog_lists_every_item_in_key_order(tracker):
    items = tracker.read_backlog()
    assert [(i.key, i.kind, i.parent) for i in items] == [
        ("SMT-1", "epic", None),
        ("SMT-2", "story", "SMT-1"),
        ("SMT-3", "sub-task", "SMT-2"),
        ("SMT-4", "sub-task", "SMT-2"),
    ]
    assert "a user can sign in" in items[1].text


def test_create_item_returns_a_key_and_read_item_reads_it_back(tracker):
    needs_writes(tracker, "Task 12")
    key = tracker.create_item(
        "sub-task", "Save", "Save the profile.", parent="SMT-2", labels=["brigade"]
    )
    assert key.startswith("SMT-")
    item = tracker.read_item(key)
    assert item is not None
    assert (item.kind, item.summary, item.parent) == ("sub-task", "Save", "SMT-2")
    assert item.text == "Save the profile."
    assert "brigade" in item.labels
    assert key in [sub.key for sub in tracker.read_story("SMT-2").subtasks]


def test_read_item_of_unknown_key_is_none(tracker):
    assert tracker.read_item("SMT-999") is None


def test_prepare_edit_refuses_unfound_text_with_edit_refused(tracker):
    needs_writes(tracker, "Task 12")
    item = tracker.read_item("SMT-2")
    with pytest.raises(EditRefused):
        tracker.prepare_edit(item, [("not in the text", "x")])


def test_prepare_edit_changes_nothing_in_the_tracker(tracker):
    needs_writes(tracker, "Task 12")
    item = tracker.read_item("SMT-2")
    prepared = tracker.prepare_edit(item, [("email", "a passkey")], ["a user can sign out"])
    assert isinstance(prepared, PreparedEdit)
    assert "a passkey" in prepared.text and "a user can sign out" in prepared.text
    assert tracker.read_item("SMT-2").text == item.text


def test_apply_edit_changes_text_and_leaves_other_text(tracker):
    needs_writes(tracker, "Task 12")
    item = tracker.read_item("SMT-2")
    prepared = tracker.prepare_edit(item, [("email", "a passkey")], ["a user can sign out"])
    tracker.apply_edit("SMT-2", "Sign in again", prepared)
    after = tracker.read_item("SMT-2")
    assert after.summary == "Sign in again"
    assert "Users sign in with a passkey." in after.text
    criteria = tracker.read_story("SMT-2").story.acceptance_criteria
    assert "- a user can sign in" in criteria
    assert "- a user can sign out" in criteria


def test_apply_edit_with_only_a_summary_keeps_the_text(tracker):
    needs_writes(tracker, "Task 12")
    before = tracker.read_item("SMT-3").text
    tracker.apply_edit("SMT-3", "Form v2", None)
    after = tracker.read_item("SMT-3")
    assert (after.summary, after.text) == ("Form v2", before)


def test_add_blocked_by_shows_in_read_story_blocked_by(tracker):
    needs_writes(tracker, "Task 13")
    tracker.add_blocked_by("SMT-3", "SMT-4")
    subtasks = {item.key: item for item in tracker.read_story("SMT-2").subtasks}
    assert subtasks["SMT-4"].blocked_by == ("SMT-3",)
    assert subtasks["SMT-3"].blocked_by == ()


def test_move_sets_the_status_and_read_state_shows_it(tracker):
    needs_writes(tracker, "Task 13")
    known = tracker.known_statuses()
    assert not known or NAMES.in_progress in known
    tracker.move("SMT-3", IN_PROGRESS, current=NAMES.todo)
    assert tracker.read_state("SMT-3").status == NAMES.in_progress


def test_read_state_of_unknown_key_is_none(tracker):
    needs_writes(tracker, "Task 13")
    assert tracker.read_state("SMT-999") is None


def test_comment_and_labels_do_not_raise(tracker):
    needs_writes(tracker, "Task 13")
    tracker.add_comment("SMT-3", "Started by Brigade.")
    tracker.edit_labels("SMT-3", ["brigade-blocked"], [])
    assert "brigade-blocked" in tracker.read_state("SMT-3").labels
    tracker.edit_labels("SMT-3", [], ["brigade-blocked"])
    assert "brigade-blocked" not in tracker.read_state("SMT-3").labels


def test_get_item_of_unknown_key_is_none(tracker):
    assert tracker.get_item("SMT-999") is None
    found = tracker.get_item("SMT-2")
    assert (found.key, found.kind, found.parent_key) == ("SMT-2", "story", "SMT-1")


def test_search_finds_the_items_with_the_text(tracker):
    found = tracker.search("accounts")
    assert [(item.key, item.summary, item.kind) for item in found] == [
        ("SMT-1", "Accounts", "epic")
    ]
    assert tracker.search("no such words anywhere") == []


def test_list_epics_lists_the_epic(tracker):
    assert [epic.key for epic in tracker.list_epics()] == ["SMT-1"]


def test_board_items_have_kind_parent_and_status(tracker):
    rows = {row.key: row for row in tracker.board_items()}
    assert sorted(rows) == ["SMT-1", "SMT-2", "SMT-3", "SMT-4"]
    assert (rows["SMT-1"].type, rows["SMT-1"].parent_key) == ("epic", None)
    assert (rows["SMT-2"].type, rows["SMT-2"].parent_key) == ("story", "SMT-1")
    assert (rows["SMT-4"].type, rows["SMT-4"].parent_key) == ("sub-task", "SMT-2")
    assert rows["SMT-3"].status == NAMES.todo


def test_work_types_name_story_and_sub_task(tracker):
    types = tracker.work_types()
    assert types.story and types.sub_task


def test_browse_url_is_a_page_of_its_own_per_item(tracker):
    url = tracker.browse_url("SMT-2")
    assert url.startswith("https://") and url.endswith("2")
    assert tracker.browse_url("SMT-3") != url


def test_check_setup_of_a_good_board_is_ready(tracker):
    needs_writes(tracker, "Task 14")
    report = tracker.check_setup()
    assert report.tracker == tracker.name
    assert report.ready
    assert report.checks


def test_children_are_the_direct_children_in_key_order(tracker):
    assert [item.key for item in tracker.children("SMT-2")] == ["SMT-3", "SMT-4"]
    assert [item.key for item in tracker.children("SMT-1")] == ["SMT-2"]
    assert tracker.children("SMT-4") == []


def test_expected_text_of_plain_text_is_that_text(tracker):
    assert tracker.expected_text("Build the form.\n\nAcceptance criteria:\n- it shows") == (
        "Build the form.\n\nAcceptance criteria:\n- it shows"
    )
