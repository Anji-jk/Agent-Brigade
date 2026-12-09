"""Changing part of a Jira description: only the block that holds the text may change."""

import copy

import pytest

from core.trackers.errors import EditRefused
from core.trackers.jira.adf import adf_to_text, text_to_adf
from core.trackers.jira.adf_edit import add_criteria, replace_text
from core.trackers.jira.criteria import acceptance_criteria

TEXT = (
    "Employees join a waiting list.\n\n"
    "When HR creates a batch, enrol everyone.\n\n"
    "Acceptance criteria:\n- one\n- two"
)


def text(node):
    return {"type": "text", "text": node}


def paragraph(value, **extra):
    return {"type": "paragraph", "content": [{**text(value), **extra}]}


def bullets(*values):
    return {
        "type": "bulletList",
        "content": [{"type": "listItem", "content": [paragraph(v)]} for v in values],
    }


def doc(*blocks):
    return {"type": "doc", "version": 1, "content": list(blocks)}


TABLE = {
    "type": "table",
    "content": [
        {"type": "tableRow", "content": [{"type": "tableCell", "content": [paragraph("x")]}]}
    ],
}


def test_only_the_block_with_the_text_changes():
    before = text_to_adf(TEXT)
    original = copy.deepcopy(before)

    after = replace_text(before, "enrol everyone", "send an email")

    assert before == original  # the input is not changed
    assert after["content"][0] == before["content"][0]
    assert after["content"][2] == before["content"][2]
    assert "When HR creates a batch, send an email." in adf_to_text(after)


def test_other_rich_blocks_are_sent_back_untouched():
    rich = paragraph("Important", marks=[{"type": "strong"}])
    before = doc(rich, TABLE, paragraph("old rule"))
    after = replace_text(before, "old rule", "new rule")
    assert after["content"][:2] == [rich, TABLE]


def test_a_line_of_a_multi_line_paragraph_can_be_replaced():
    after = replace_text(text_to_adf(TEXT), "- two", "- two, with the date")
    assert acceptance_criteria(adf_to_text(after)) == "- one\n- two, with the date"


def test_an_item_of_a_bullet_list_can_be_replaced():
    after = replace_text(doc(bullets("one", "two")), "two", "three")
    assert after == doc(bullets("one", "three"))


def test_a_bullet_may_be_quoted_with_its_dash():
    after = replace_text(doc(bullets("one", "two")), "- two", "- three")
    assert after == doc(bullets("one", "three"))


@pytest.mark.parametrize(
    "document, find, reason",
    [
        (doc(paragraph("a b a")), "a", "more than once"),
        (doc(paragraph("same"), paragraph("same")), "same", "more than once"),
        (doc(paragraph("abc")), "zzz", "was not found"),
        (doc(paragraph("first"), paragraph("second")), "first\n\nsecond", "was not found"),
        (doc(paragraph("bold rule", marks=[{"type": "strong"}])), "bold rule", "formatting"),
        (doc(TABLE), "x", "formatting"),
        (doc(paragraph("abc")), "", "empty"),
    ],
)
def test_an_edit_that_could_damage_the_description_is_refused(document, find, reason):
    with pytest.raises(EditRefused, match=reason):
        replace_text(document, find, "new")


def test_text_also_inside_a_rich_block_counts_as_a_second_match():
    with pytest.raises(EditRefused, match="more than once"):
        replace_text(doc(paragraph("x"), TABLE), "x", "y")


def test_criteria_join_the_list_written_as_one_paragraph():
    after = add_criteria(text_to_adf(TEXT + "\n\nDependencies:\nnone"), ["three"])
    assert acceptance_criteria(adf_to_text(after)) == "- one\n- two\n- three"
    assert adf_to_text(after).rstrip().endswith("Dependencies:\nnone")


def test_criteria_join_a_bullet_list_after_the_label():
    before = doc(paragraph("Acceptance criteria:"), bullets("one"), paragraph("Notes: keep"))
    after = add_criteria(before, ["two"])
    assert after == doc(
        paragraph("Acceptance criteria:"), bullets("one", "two"), paragraph("Notes: keep")
    )


def test_a_second_block_of_the_same_section_gets_the_new_line():
    before = doc(paragraph("Acceptance criteria:"), paragraph("one"), paragraph("two"))
    after = add_criteria(before, ["three"])
    assert acceptance_criteria(adf_to_text(after)).split() == ["one", "two", "-", "three"]


@pytest.mark.parametrize(
    "document, reason",
    [
        (doc(paragraph("No list here")), "no acceptance-criteria list"),
        (doc(paragraph("Acceptance criteria:"), TABLE), "formatting"),
    ],
)
def test_criteria_are_not_guessed_into_an_unclear_description(document, reason):
    with pytest.raises(EditRefused, match=reason):
        add_criteria(document, ["new"])
