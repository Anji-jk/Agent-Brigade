"""An issue body: Brigade's hidden lines, its text, and edits that keep the hidden lines."""

import pytest

from core.trackers.errors import EditRefused
from core.trackers.github import body

MARK = "<!-- brigade item: 0123456789abcdef -->"


def test_digest_is_short_stable_and_differs_by_kind_parent_and_summary():
    one = body.digest("story", "SMT-1", "Pay")
    assert one == body.digest("story", "smt-1", " Pay ") and len(one) == 16
    others = {
        body.digest("sub-task", "SMT-1", "Pay"),
        body.digest("story", "SMT-2", "Pay"),
        body.digest("story", "SMT-1", "Paid"),
        body.digest("story", None, "Pay"),
    }
    assert one not in others and len(others) == 4


def test_new_body_starts_with_the_marker_and_ends_with_a_given_priority():
    assert body.new_body("abc", "Hello") == "<!-- brigade item: abc -->\nHello"
    made = body.new_body("abc", "Hello", "High -->")
    assert made.endswith("\n\n<!-- brigade priority: High -->")


def test_the_text_leaves_out_the_hidden_lines():
    made = body.new_body("abc", "Hello\r\nthere", "High")
    assert body.visible(made) == "Hello\nthere"
    assert body.visible("No marker here.") == "No marker here."
    assert body.visible("") == ""


def test_has_marker_matches_a_whole_line_only():
    assert body.has_marker(f"{MARK}\r\nText", "0123456789abcdef")
    assert not body.has_marker(f"quoted {MARK}", "0123456789abcdef")
    assert not body.has_marker(None, "0123456789abcdef")


def test_edit_replaces_once_and_keeps_the_hidden_lines_byte_for_byte():
    original = f"{MARK}\r\nPay by card.\r\n\r\n<!-- brigade priority: Low -->"
    text, native = body.edited(original, [("card", "cash")], ())
    assert text == "Pay by cash."
    assert native == f"{MARK}\r\nPay by cash.\n\n<!-- brigade priority: Low -->"


@pytest.mark.parametrize(
    ("find", "why"), [("", "empty"), ("nowhere", "not found"), ("a", "more than once")]
)
def test_edit_refuses_text_it_cannot_place(find, why):
    with pytest.raises(EditRefused, match=why):
        body.edited(f"{MARK}\nA banana.", [(find, "x")], ())


def test_edit_of_no_text_is_refused():
    for native in (None, "", f"{MARK}\n"):
        with pytest.raises(EditRefused, match="no description"):
            body.edited(native, [], ["it works"])


def test_add_criteria_goes_to_the_end_of_the_criteria_before_the_next_section():
    text = "Do it.\n\n### Acceptance criteria\n- [ ] one\n\n### Notes\nLater."
    changed, _native = body.edited(text, [], ["two", "- three"])
    assert changed == (
        "Do it.\n\n### Acceptance criteria\n- [ ] one\n- [ ] two\n- [ ] three\n\n### Notes\nLater."
    )


def test_add_criteria_adds_the_heading_when_there_is_none():
    changed, native = body.edited(f"{MARK}\nDo it.", [], ["it works"])
    assert changed == "Do it.\n\n### Acceptance criteria\n- [ ] it works"
    assert native == f"{MARK}\n{changed}"


def test_add_criteria_takes_a_checklist_line_or_a_star_bullet_as_one_criterion():
    changed, _native = body.edited("Do it.", [], ["- [ ] one", "* two", "+ [x] three"])
    assert changed.endswith("### Acceptance criteria\n- [ ] one\n- [ ] two\n- [ ] three")
