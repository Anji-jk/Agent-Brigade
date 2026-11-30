import json

import pytest

from pipeline.planning.agent import planner as p
from pipeline.planning.agent.planner_limits import load_reviewer_limits, reviewer_limits
from pipeline.planning.plan.plan_file import load_plan
from pipeline.runner.agent_types import AgentError
from tests.pipeline.planning.planning_setup import GOOD, planner, project, review
from tests.pipeline.planning.story_samples import answer, story

OBJECT = review(SMT_57=["The export already exists."])


def revised(*ids, **changes):
    body = answer(**changes)
    body["responses"] = [
        {"id": number, "action": "changed", "explanation": "Done."} for number in ids
    ]
    return json.dumps(body)


def run(tmp_path, answers, reviews, **options):
    repo, settings = project(tmp_path)
    fake = planner(tmp_path, *answers)
    fake.reviews = list(reviews)
    result = p.plan_story(story(), settings, fake, **options)
    return load_plan(repo, result.run_id), fake, repo


def test_an_agreed_plan_is_saved_as_agreed(tmp_path):
    record, fake, _ = run(tmp_path, [GOOD], [review()])
    assert record["review"]["status"] == "agreed" and record["review"]["revisions"] == 0
    assert record["plan_reviewer"]["rounds"] == 1 and record["planner"]["rounds"] == 1


def test_an_objection_goes_back_to_the_same_planner_session(tmp_path):
    better = revised("O1", SMT_57={"complexity": "medium"})
    record, fake, _ = run(tmp_path, [GOOD, better], [OBJECT, review()])
    first, second = fake.requests
    assert second.resume and second.session_id == first.session_id
    assert "The export already exists." in second.prompt
    assert record["review"]["status"] == "agreed" and record["review"]["revisions"] == 1
    assert record["tasks"][0]["complexity"] == "medium"
    assert record["review"]["responses"][0]["id"] == "O1"


def test_each_review_is_a_new_session_that_sees_the_earlier_answers(tmp_path):
    _, fake, _ = run(tmp_path, [GOOD, revised("O1")], [OBJECT, review()])
    first, second = fake.review_requests
    assert first.session_id != second.session_id and not second.resume
    assert "Done." in second.prompt


def test_after_two_revisions_the_plan_is_saved_with_its_objection(tmp_path):
    record, fake, _ = run(tmp_path, [GOOD, revised("O1"), revised("O2")], [OBJECT, OBJECT, OBJECT])
    found = record["review"]
    assert found["status"] == "objections" and found["revisions"] == 2
    assert found["reviews"][0]["objections"][0]["id"] == "O3"
    assert len(fake.requests) == 3 and len(fake.review_requests) == 3


def test_a_revision_without_responses_is_sent_back(tmp_path):
    _, fake, _ = run(tmp_path, [GOOD, GOOD, revised("O1")], [OBJECT, review()])
    assert "O1 has no response" in fake.requests[2].prompt


@pytest.mark.parametrize(
    "failure", [[AgentError("The agent stopped: boom")], ["no", "no"]], ids=["fails", "bad"]
)
def test_a_failed_reviewer_saves_the_plan_as_not_reviewed(tmp_path, failure):
    record, _, _ = run(tmp_path, [GOOD], failure)
    assert record["review"]["status"] == "not_reviewed"
    assert record["review"]["reason"] and record["tasks"]


def test_a_reviewer_with_no_money_left_is_said(tmp_path):
    record, fake, _ = run(tmp_path, [GOOD], [], budget=0.05)
    assert record["review"]["status"] == "not_reviewed"
    assert "$0.05" in record["review"]["reason"] and fake.review_requests == []


@pytest.mark.parametrize(
    "revisions",
    [["no", "no", "no"], [AgentError("The agent stopped: boom")]],
    ids=["bad", "fails"],
)
def test_a_failed_revision_keeps_the_last_valid_plan_and_its_objection(tmp_path, revisions):
    record, _, _ = run(tmp_path, [GOOD, *revisions], [OBJECT])
    assert record["review"]["status"] == "objections" and record["review"]["revisions"] == 0
    assert "revision could not be used" in record["review"]["reason"]
    assert record["review"]["reviews"][0]["objections"]


def test_a_failed_second_review_keeps_the_revised_plan_and_the_earlier_objection(tmp_path):
    better = revised("O1", SMT_57={"complexity": "medium"})
    record, _, _ = run(tmp_path, [GOOD, better], [OBJECT, "no", "no"])
    assert record["review"]["status"] == "not_reviewed"
    assert "revised plan was not reviewed" in record["review"]["reason"]
    assert record["tasks"][0]["complexity"] == "medium"
    assert record["review"]["reviews"][0]["objections"]


@pytest.mark.parametrize("who", ["reviewer", "revision"])
def test_a_changed_project_saves_nothing_even_when_a_plan_exists(tmp_path, who):
    def writes(request):
        (tmp_path / "proj" / "sneaky.txt").write_text("x", encoding="utf-8")
        raise AgentError("The agent stopped: boom")

    answers, reviews = ([GOOD], [writes]) if who == "reviewer" else ([GOOD, writes], [OBJECT])
    with pytest.raises(p.PlanningError, match="Git state changed"):
        run(tmp_path, answers, reviews)
    assert not (tmp_path / "proj" / ".agent-brigade").exists()


def test_both_agents_share_the_planning_money(tmp_path):
    _, fake, _ = run(tmp_path, [GOOD], [review()], budget=1)
    assert fake.review_requests[0].max_budget_usd == pytest.approx(0.99)


def test_the_reviewers_limits_come_from_the_table(tmp_path):
    _, fake, _ = run(tmp_path, [GOOD], [review()])
    limits = reviewer_limits()
    request = fake.review_requests[0]
    assert (request.max_turns, request.timeout) == (limits.max_turns, limits.timeout_seconds)
    assert (limits.max_turns, limits.timeout_seconds) == (100, 1800)
    bad = tmp_path / "p.toml"
    bad.write_text("[plan_reviewer]\nmax_turns = 0\n", encoding="utf-8")
    with pytest.raises(ValueError, match="plan_reviewer"):
        load_reviewer_limits(bad)


def test_each_response_is_kept_with_the_objection_it_answers(tmp_path):
    record, _, _ = run(tmp_path, [GOOD, revised("O1"), revised("O2")], [OBJECT, OBJECT, review()])
    kept = record["review"]["responses"]
    assert [item["id"] for item in kept] == ["O1", "O2"]
    assert kept[0]["key"] == "SMT-57" and kept[0]["finding"] == "The export already exists."
    assert kept[0]["action"] == "changed" and kept[0]["explanation"] == "Done."
