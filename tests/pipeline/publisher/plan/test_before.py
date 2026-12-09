"""The existing items a reviewer is shown: enough to group a Sub-task under its Story."""

from pipeline.publisher.plan.guard import check_plan
from pipeline.publisher.plan.stale import basis_of, before_of
from tests.pipeline.publisher.plan.plan_setup import jira, plan, row, tracker, view


def test_a_named_sub_task_brings_its_story_so_the_page_can_group_it():
    seen = view(jira())
    raw = plan(coverage=[row(outcome="covered", items=["SMT-12"])])
    check = check_plan(raw, seen, tracker(), "SMT")
    assert check.ok, check.problems

    shown = before_of(check.plan, seen)

    assert shown["SMT-12"]["parent"] == "SMT-10" and shown["SMT-12"]["kind"] == "sub-task"
    assert shown["SMT-10"]["summary"] == "Course waiting list"
    assert "SMT-10" not in basis_of(check.plan, seen)["named"]  # showing it changes no check
