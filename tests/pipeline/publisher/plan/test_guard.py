from pathlib import Path

import pytest

from pipeline.publisher.plan import guard
from pipeline.publisher.plan.guard import (
    check_plan,
    find_plan_block,
    parse_plan,
    without_plan_block,
)
from pipeline.publisher.tracker_copy.snapshot import COPY_END, COPY_START
from tests.pipeline.publisher.plan.plan_setup import (
    CRITERIA,
    docs,
    jira,
    plan,
    row,
    story,
    subtask,
    tracker,
    view,
)


def parsed(*stories):
    return parse_plan(plan(*(stories or [story()])))


def checked(raw):
    return check_plan(raw, view(jira()), tracker(), "SMT")


def test_the_last_plan_block_is_taken_and_removed_from_the_text():
    reply = 'Old:\n```plan\n{"a": 1}\n```\nNew tree\n```plan\n{"b": 2}\n```'
    assert find_plan_block(reply) == '{"b": 2}'
    assert without_plan_block(reply) == "Old:\n\nNew tree"
    assert find_plan_block("no block here") is None


def test_a_good_plan_passes():
    check = checked(plan(story()))
    assert check.ok and check.problems == ()
    assert check.plan is not None
    assert check.plan.counts() == {"stories": 1, "subtasks": 2}
    first = check.plan.as_dict()["stories"][0]
    assert first["epic"] == "SMT-2" and first["subtasks"][0]["labels"] == ("backend",)


@pytest.mark.parametrize(
    "item, expected",
    [
        (story(description="no criteria"), "no 'Acceptance criteria:' line"),
        (story(subtasks=[subtask(description="none")]), "sub-task 1: the description has no"),
        (story(subtasks=[subtask(labels=["two words"])]), "label 'two words' is not one word"),
        (story(subtasks=[subtask(priority="Urgent")]), "priority 'Urgent' is not one of"),
        (story(summary="x" * 256), "longer than 255 characters"),
        (story(summary="two\nlines"), "must be one line"),
        (story(epic=""), "'epic' is missing"),
        (story(subtasks=[subtask(), subtask()]), "appears twice under this story"),
        (story(subtasks="later"), "'subtasks' must be a list"),
    ],
)
def test_rule_breaks_are_named(item, expected):
    check = parsed(item)
    assert not check.ok
    assert any(expected in p for p in check.problems), check.problems


def test_the_same_story_twice_in_the_plan_is_refused():
    check = parsed(story(), story(summary="certificate  EXPIRY reminder"))
    assert any("appears twice in the plan" in p for p in check.problems)


@pytest.mark.parametrize(
    "raw, expected",
    [("{not json", "not valid JSON"), ('{"stories": []}', "no points"), ("[1]", "no points")],
)
def test_a_broken_plan_block_is_refused(raw, expected):
    check = parse_plan(raw)
    assert check.plan is None and expected in check.problems[0]


def test_too_many_stories_are_refused():
    many = [story(summary=f"Story {n}") for n in range(guard.MAX_STORIES + 1)]
    assert "split it" in parsed(*many).problems[0]


@pytest.mark.parametrize(
    "epic, expected",
    [
        ("SMT-99", "Epic SMT-99 does not exist"),
        ("SMT-20", "SMT-20 is a story, not an Epic"),
        ("OTHER-1", "OTHER-1 is not an Epic key of space SMT"),
    ],
)
def test_the_epic_must_be_a_real_epic_of_the_space(epic, expected):
    check = checked(plan(story(epic=epic)))
    assert not check.ok and len(check.problems) == 1 and check.problems[0].startswith(expected)


def test_a_story_that_already_exists_under_the_epic_is_refused():
    check = checked(plan(story(summary="upload a  Certificate")))
    assert check.problems == (
        "Story 'upload a  Certificate' already exists under SMT-2 as SMT-20.",
    )


def test_rule_breaks_are_reported_before_the_jira_checks():
    check = checked(plan(story(description="none", epic="SMT-99")))
    assert not check.ok and not any("SMT-99" in p for p in check.problems)


def test_a_story_saying_nothing_is_close_needs_no_closest_item():
    assert checked(plan(story(closest=None, why_not="Nothing is close."))).ok


def test_a_title_used_under_any_epic_is_refused():
    fake = jira().add("SMT-3", "epic", "Other").add("SMT-31", "story", "Same title", "SMT-3")
    check = check_plan(
        plan(story(summary="same TITLE"), coverage=[row()]), view(fake), tracker(fake), "SMT"
    )
    assert any("already exists under SMT-3 as SMT-31" in p for p in check.problems)


def test_allowed_commands_are_the_ones_the_agent_definition_teaches():
    text = (Path(__file__).resolve().parents[4] / ".claude/agents/publisher.md").read_text(
        encoding="utf-8"
    )
    assert len(guard.ALLOWED_COMMANDS) == 3
    for command in guard.ALLOWED_COMMANDS:
        assert command.removesuffix(" *") in text


def test_the_agent_definition_quotes_the_copy_markers_the_code_writes():
    text = (Path(__file__).resolve().parents[4] / ".claude/agents/publisher.md").read_text(
        encoding="utf-8"
    )
    assert COPY_START in text and COPY_END in text


def test_a_story_without_a_documentation_subtask_is_refused():
    check = parsed(story(subtasks=[subtask()]))
    assert any("no documentation sub-task" in p for p in check.problems)


def test_a_story_without_any_subtask_is_refused():
    check = parsed(story(subtasks=[]))
    assert any("no documentation sub-task" in p for p in check.problems)


@pytest.mark.parametrize(
    "wrong",
    [
        {"summary": "Documentation: x", "description": CRITERIA},  # no label
        {"summary": "Write the docs", "description": CRITERIA, "labels": ["documentation"]},
    ],
)
def test_the_title_and_the_label_are_both_needed(wrong):
    check = parsed(story(subtasks=[subtask(), wrong]))
    assert any("no documentation sub-task" in p for p in check.problems)


def test_the_documentation_subtask_must_be_the_last():
    check = parsed(story(subtasks=[docs(), subtask()]))
    assert any("exactly one documentation sub-task" in p for p in check.problems)


def test_two_documentation_subtasks_are_refused():
    check = parsed(story(subtasks=[subtask(), docs(), docs("Documentation: more")]))
    assert any("exactly one documentation sub-task" in p for p in check.problems)


def test_the_check_ignores_case():
    last = docs("DOCUMENTATION: how it works", labels=["Documentation"])
    assert parsed(story(subtasks=[subtask(), last])).problems == ()
