"""A Story in review or done that gets new Sub-tasks is moved to In Progress, by code."""

import pytest

from core.trackers.names import StatusNames
from pipeline.publisher.plan.guard import check_plan
from pipeline.publisher.plan.publish import publish
from pipeline.publisher.plan.stale import basis_of
from pipeline.publisher.tracker_copy.states import NO_FACTS
from tests.pipeline.publisher.plan.plan_setup import (
    jira,
    plan,
    row,
    story,
    update,
    view,
)

NAMES = StatusNames("To Do", "In Progress", "In Review", "Done", "Error")


def story_in(status: str):
    """The test space, with SMT-10 in the status given."""
    fake = jira()
    fake.issues["SMT-10"]["fields"]["status"] = {
        "name": status,
        "statusCategory": {"key": "done" if status == "Done" else "new"},
    }
    return fake


def publish_in(fake, raw, names=NAMES):
    seen = view(fake)
    tracker = fake.tracker(names=NAMES)
    checked = check_plan(raw, seen, tracker, "SMT")
    assert checked.ok, checked.problems
    return publish(
        checked.plan,
        tracker,
        "SMT",
        basis_of(checked.plan, seen),
        NO_FACTS,
        frozenset(),
        names,
    )


def title_only():
    """An update of SMT-10 that only renames it: no Sub-task, nothing else."""
    return plan(
        updates=[
            update(
                new_summary="Course waiting list and batches",
                edits=[],
                add_criteria=[],
                criteria_covered=[],
                subtask_edits=[],
                new_subtasks=[],
            )
        ]
    )


@pytest.mark.parametrize("status", ["In Review", "Done"])
def test_a_story_in_review_or_done_with_new_sub_tasks_moves_to_in_progress(status):
    fake = story_in(status)

    result = publish_in(fake, plan(updates=[update()]))

    assert result.ok, (result.error, result.mismatches)
    assert fake.moves == [("SMT-10", "In Progress")]
    assert fake.issues["SMT-10"]["fields"]["status"]["name"] == "In Progress"
    assert [(s.action, s.key, s.status) for s in result.steps][-1] == ("status", "SMT-10", "done")


@pytest.mark.parametrize("status", ["To Do", "In Progress"])
def test_a_story_that_is_open_already_is_left_where_it_is(status):
    fake = story_in(status)

    result = publish_in(fake, plan(updates=[update()]))

    assert result.ok, (result.error, result.mismatches)
    assert fake.moves == []
    assert fake.issues["SMT-10"]["fields"]["status"]["name"] == status


def test_an_update_without_new_sub_tasks_does_not_move_the_story():
    fake = story_in("In Review")

    result = publish_in(fake, title_only())

    assert result.ok, (result.error, result.mismatches)
    assert fake.moves == []
    assert "status" not in [s.action for s in result.steps]


def test_a_new_story_is_not_moved():
    fake = story_in("In Review")
    raw = plan(story(points=["R1"]), coverage=[row("R1", "new")])

    result = publish_in(fake, raw)

    assert result.ok, (result.error, result.mismatches)
    assert fake.moves == []


def test_without_status_names_nothing_is_moved():
    fake = story_in("In Review")

    result = publish_in(fake, plan(updates=[update()]), names=None)

    assert result.ok, (result.error, result.mismatches)
    assert fake.moves == []


def test_no_way_to_in_progress_is_reported_after_the_sub_tasks_were_created():
    fake = story_in("In Review")
    fake.workflow = {"In Review": ["Done"], "Done": []}

    result = publish_in(fake, plan(updates=[update()]))

    assert result.keys == ["SMT-100", "SMT-101"]
    assert result.error and "SMT-10" in result.error and "In Progress" in result.error
    assert fake.issues["SMT-10"]["fields"]["status"]["name"] == "In Review"
