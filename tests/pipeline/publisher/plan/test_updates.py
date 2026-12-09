"""Plans that change existing work: what is accepted and every way one is refused."""

import pytest

from pipeline.publisher.plan.guard import check_plan, parse_plan
from pipeline.publisher.tracker_copy.states import NO_FACTS, Facts
from tests.pipeline.publisher.plan.plan_setup import (
    docs,
    jira,
    plan,
    row,
    story,
    subtask,
    tracker,
    update,
    view,
)

SUB_CRITERIA = "Acceptance criteria:\n- it works"


def problems(raw, facts=NO_FACTS, asked=frozenset(), fake=None):
    return check_plan(raw, view(fake or jira(), facts), tracker(fake), "SMT", asked).problems


def test_an_update_of_an_existing_story_passes():
    check = check_plan(plan(updates=[update()]), view(jira()), tracker(), "SMT")
    assert check.problems == ()
    assert check.plan is not None and check.plan.has_changes
    assert check.plan.counts() == {
        "stories": 0,
        "subtasks": 0,
        "updated_stories": 1,
        "added_subtasks": 2,
        "edited_subtasks": 1,
    }


def test_everything_covered_is_a_good_plan_with_nothing_to_publish():
    check = check_plan(plan(), view(jira()), tracker(), "SMT")
    assert check.ok and check.plan is not None and not check.plan.has_changes


@pytest.mark.parametrize(
    "change, expected",
    [
        ({"story": "SMT-99"}, "SMT-99 does not exist"),
        ({"story": "SMT-11"}, "SMT-11 is a sub-task, not a story"),
        ({"edits": [{"find": "no such text", "replace": "x"}]}, "was not found"),
        ({"edits": [{"find": "enrol", "replace": "x"}]}, "more than once"),
        ({"criteria_covered": []}, "'access starts after approval' has no Sub-task"),
        (
            {"criteria_covered": [{"criterion": "access starts after approval", "by": ["N9"]}]},
            "N9 is not a new or edited Sub-task",
        ),
        (
            {"edits": [{"find": "Acceptance criteria:", "replace": "Rules:"}]},
            "acceptance-criteria list",
        ),
        ({"new_subtasks": [subtask("Approval step", ref="N1")]}, "no documentation sub-task"),
        (
            {"new_subtasks": [docs(ref="N2"), subtask("Approval step", ref="N1")]},
            "must be the last",
        ),
        ({"new_subtasks": [subtask("join LIST", ref="N1"), docs(ref="N2")]}, "already has"),
        (
            {"new_subtasks": [subtask("A", ref="N1", description="none"), docs(ref="N2")]},
            "no 'Acceptance criteria:' line",
        ),
        ({"new_summary": "upload a certificate"}, "already exists"),
        (
            {"subtask_edits": [{"key": "SMT-20", "edits": []}]},
            "SMT-20 is not a Sub-task of SMT-10",
        ),
        (
            {
                "subtask_edits": [
                    {"key": "SMT-11", "edits": [{"find": SUB_CRITERIA, "replace": ""}]}
                ]
            },
            "SMT-11 would have no acceptance criteria",
        ),
        (
            {
                "edits": [{"find": "Acceptance criteria:", "replace": "Rules:"}],
                "add_criteria": [],
                "criteria_covered": [],
            },
            "'employees can join' would be lost",
        ),
    ],
)
def test_an_unsafe_or_incomplete_update_is_refused(change, expected):
    found = problems(plan(updates=[update(**change)]))
    assert any(expected in p for p in found), found


def test_a_criterion_may_not_disappear_unless_an_edit_names_it():
    gone = {"find": "- employees can join\n- everyone is enrolled", "replace": "- x"}
    named = update(
        edits=[gone],
        add_criteria=[],
        criteria_covered=[{"criterion": "x", "by": ["N1"]}],
    )
    assert problems(plan(updates=[named])) == ()


def test_a_done_sub_task_is_never_edited():
    done = {"key": "SMT-12", "edits": [{"find": "it works", "replace": "x"}]}
    found = problems(plan(updates=[update(subtask_edits=[done])]), asked=frozenset({"SMT-12"}))
    assert any("SMT-12 is Done" in p for p in found), found


def test_a_planned_sub_task_must_be_asked_about_first_and_may_be_edited_later():
    facts = Facts(planned=frozenset({"SMT-11"}))
    first = problems(plan(updates=[update()]), facts)
    assert any("SMT-11 is planned or started" in p for p in first), first
    assert problems(plan(updates=[update()]), facts, frozenset({"SMT-11"})) == ()


def test_a_busy_story_is_not_changed():
    found = problems(plan(updates=[update()]), Facts(busy_stories=frozenset({"SMT-10"})))
    assert any("SMT-10 is being planned or built" in p for p in found), found


def test_an_unstarted_documentation_sub_task_may_be_edited_instead_of_adding_one():
    fake = jira().add(
        "SMT-13",
        "sub-task",
        "Documentation: list",
        "SMT-10",
        "Old doc.\n- a\nAcceptance criteria:\n- written",
        labels=["documentation"],
    )
    edits = [{"key": "SMT-13", "edits": [{"find": "Old doc.", "replace": "New doc."}]}]
    only = update(subtask_edits=edits, new_subtasks=[subtask("Approval step", ref="N1")])
    assert problems(plan(updates=[only]), fake=fake) == ()


@pytest.mark.parametrize(
    "raw, expected",
    [
        (plan(coverage=[row(outcome="covered", reason="")]), "'reason' is missing"),
        (plan(coverage=[row(outcome="covered", items=[])]), "names no existing item"),
        (
            plan(
                coverage=[row(outcome="covered")],
                points=[{"id": "R1", "text": "a"}, {"id": "R2", "text": "b"}],
            ),
            "R2 has no coverage row",
        ),
        (plan(coverage=[row(outcome="update")]), "R1 says update, but no update"),
        (plan(coverage=[row(outcome="new")]), "R1 says new, but no new Story"),
        (plan(coverage=[row(outcome="question")]), "R1 says question, but no question"),
        (plan(coverage=[row(outcome="maybe")]), "outcome 'maybe'"),
        (plan(story(why_not="")), "'why_not' is missing"),
        (plan(story(points=["R7"])), "R7 is not one of the points"),
        (plan(updates=[update(), update()]), "SMT-10 is updated twice"),
        ('{"stories": []}', "no points"),
    ],
)
def test_the_coverage_must_account_for_every_point(raw, expected):
    found = parse_plan(raw).problems
    assert any(expected in p for p in found), found


def test_a_question_is_kept_with_the_plan():
    asked = {"id": "Q1", "points": ["R1"], "items": ["SMT-11"], "text": "Rewrite SMT-11?"}
    check = check_plan(
        plan(coverage=[row(outcome="question")], questions=[asked]), view(jira()), tracker(), "SMT"
    )
    assert check.ok and check.plan is not None
    assert check.plan.questions[0].items == ("SMT-11",)


@pytest.mark.parametrize("field", ["items", "closest"])
def test_every_key_the_plan_names_must_exist(field):
    value = ["SMT-99"] if field == "items" else "SMT-99"
    found = problems(plan(coverage=[row(outcome="covered", **{field: value})]))
    assert any("SMT-99 does not exist" in p for p in found), found


def test_changing_one_word_of_a_criterion_needs_the_whole_line_quoted():
    part = {"find": "can join", "replace": "may join"}
    whole = {"find": "- employees can join", "replace": "- employees may join"}
    covered = [{"criterion": "employees may join", "by": ["N1"]}]
    for edit, refused in ((part, True), (whole, False)):
        changed = update(edits=[edit], add_criteria=[], criteria_covered=covered)
        found = problems(plan(updates=[changed]))
        assert any("would be lost" in p for p in found) is refused, found
