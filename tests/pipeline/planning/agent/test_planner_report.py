"""What plan_story does with the Planner's context report and the agents' event streams."""

import json

import pytest

from pipeline.planning.agent import planner as p
from pipeline.planning.plan.plan_file import load_plan
from tests.pipeline.planning.planning_setup import GOOD, planned, planner, project
from tests.pipeline.planning.story_samples import ANSWER, answer, story


def test_the_context_report_is_saved_with_the_plan(tmp_path):
    result, _, repo = planned(tmp_path)
    record = load_plan(repo, result.run_id)
    assert record["context_report"] == {**ANSWER["context_report"], "guide_found": True}


def test_a_gap_in_the_report_is_sent_back_then_fixed(tmp_path):
    no_report = json.dumps({k: v for k, v in ANSWER.items() if k != "context_report"})
    result, fake, _ = planned(tmp_path, no_report, GOOD)
    assert "context_report is missing" in fake.requests[1].prompt
    assert result.record["planner"]["rounds"] == 2


def test_task_and_report_problems_go_back_in_one_message(tmp_path):
    both = {**answer(SMT_57={"complexity": "huge"}), "context_report": None}
    _, fake, _ = planned(tmp_path, json.dumps(both), GOOD)
    sent = fake.requests[1].prompt
    assert "complexity must be one of" in sent and "context_report is missing" in sent


def test_a_file_claimed_but_never_opened_is_refused(tmp_path):
    repo, settings = project(tmp_path)
    fake = planner(tmp_path, GOOD, GOOD, GOOD)
    fake.unread = {"README.md"}
    with pytest.raises(p.PlanningError, match="README.md is in read but was not opened"):
        p.plan_story(story(), settings, fake)


def test_the_event_streams_are_kept_outside_the_project(tmp_path):
    result, fake, repo = planned(tmp_path)
    (request,), (second,) = fake.requests, fake.review_requests
    folder = tmp_path / "data" / "planning" / result.run_id
    assert request.events_file.parent == folder and second.events_file.parent == folder
    assert request.events_file != second.events_file
