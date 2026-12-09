"""One GitHub issue as Brigade's items: backlog item, issue, work item, board row."""

import pytest

from core.trackers.errors import TrackerError
from core.trackers.github.items import Items, body_text, checklist_criteria
from core.trackers.names import StatusNames

NAMES = StatusNames("Todo", "In progress", "Needs Review", "Done", "Error")


def issue(number=2, kind="Story", body="Do it.\r\n\r\nMore.", state="open", labels=("a",)):
    return {
        "id": 1000 + number,
        "number": number,
        "title": " Sign in ",
        "body": body,
        "state": state,
        "labels": [{"name": label} for label in labels],
        "type": {"name": kind} if kind else None,
        "html_url": f"https://github.com/o/r/issues/{number}",
    }


def items(statuses=None) -> Items:
    return Items("SMT", NAMES, statuses or {})


def test_body_text_has_plain_line_ends_and_no_outer_space():
    assert body_text(issue()) == "Do it.\n\nMore."
    assert body_text(issue(body=None)) == ""


def test_the_text_of_every_read_leaves_out_brigade_s_marker():
    marked = issue(body="<!-- brigade item: 0123456789abcdef -->\r\nDo it.")
    assert items().backlog_item(marked, None).text == "Do it."
    assert items().issue(marked, None).description == "Do it."
    assert items().work_item(marked).description == "Do it."


def test_checklist_criteria_drop_the_boxes():
    text = "x\n\n### Acceptance criteria\n- [ ] one\n- [x] two\n* [X] three\n\n### Notes\nn"
    assert checklist_criteria(text) == "- one\n- two\n* three"
    assert checklist_criteria("Acceptance criteria:\n- plain") == "- plain"
    assert checklist_criteria("no criteria") is None


def test_backlog_item_keeps_the_body_as_native_text():
    item = items({1002: "In progress"}).backlog_item(issue(), parent=1)
    assert (item.key, item.kind, item.summary, item.parent) == (
        "SMT-2",
        "story",
        "Sign in",
        "SMT-1",
    )
    assert (item.status, item.status_category, item.labels) == (
        "In progress",
        "indeterminate",
        ("a",),
    )
    assert (item.text, item.native, item.links) == ("Do it.\n\nMore.", "Do it.\r\n\r\nMore.", ())


def test_an_empty_body_has_no_native_text():
    item = items().backlog_item(issue(body=""), parent=None)
    assert (item.text, item.native, item.status, item.status_category) == ("", None, "", "new")


@pytest.mark.parametrize(
    ("status", "state", "category"),
    [
        ("Todo", "open", "new"),
        (None, "open", "new"),
        ("Needs Review", "open", "indeterminate"),
        ("Error", "open", "indeterminate"),
        ("Done", "open", "done"),
        ("Todo", "closed", "done"),
        ("Somewhere else", "open", "new"),
    ],
)
def test_status_category_from_the_card_and_the_state(status, state, category):
    statuses = {1002: status} if status else {}
    assert items(statuses).backlog_item(issue(state=state), None).status_category == category


def test_issue_has_kind_status_and_parent():
    found = items({1003: "Done"}).issue(issue(3, "Subtask"), parent=2)
    assert (found.key, found.kind, found.status, found.parent_key) == (
        "SMT-3",
        "sub-task",
        "Done",
        "SMT-2",
    )
    assert (found.summary, found.description, found.labels) == (
        "Sign in",
        "Do it.\n\nMore.",
        ("a",),
    )


def test_work_item_is_done_when_closed_or_in_done():
    done = items({1003: "Done"}).work_item(issue(3, "Sub-task"))
    closed = items().work_item(issue(4, "Sub-task", state="closed"))
    open_ = items({1005: "Todo"}).work_item(issue(5, "Sub-task", labels=()))
    assert (done.done, closed.done, open_.done) == (True, True, False)
    assert (open_.type, open_.url, open_.status) == (
        "Sub-task",
        "https://github.com/o/r/issues/5",
        "Todo",
    )


def test_board_item_is_the_row_for_tracker_items():
    row = items({1001: "Todo"}).board_item(issue(1, "Epic"), parent=None)
    assert (row.key, row.type, row.summary, row.status, row.parent_key) == (
        "SMT-1",
        "epic",
        "Sign in",
        "Todo",
        None,
    )


def test_an_untyped_issue_is_refused_by_name():
    with pytest.raises(TrackerError, match="Issue #9"):
        items().backlog_item(issue(9, None), None)
