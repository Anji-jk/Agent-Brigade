import json

import pytest

from pipeline.planning.agent.review_session import (
    checked_responses,
    checked_review,
    open_objections,
    review_prompt,
    reviewer_request,
    revision_prompt,
)
from pipeline.planning.plan.plan_fields import PlanValidationError
from tests.pipeline.planning.planning_setup import planned, review
from tests.pipeline.planning.story_samples import story


def said(**changes):
    return {**json.loads(review()), **changes}


def read_project(tmp_path):
    root = tmp_path / "p"
    root.mkdir()
    (root / "a.py").write_text("def export(): ...", encoding="utf-8")
    return root


def refused(tmp_path, answer, opened=frozenset()):
    with pytest.raises(PlanValidationError) as caught:
        checked_review(story(), answer, read_project(tmp_path), set(opened), 1)
    return str(caught.value)


def test_objections_get_numbers_that_go_on_from_the_last_review(tmp_path):
    answer = json.loads(review(SMT_57=["Already there."], SMT_58=["Wrong."]))
    answer["read"] = []
    answer["plan_objections"] = [{"finding": "A rule is broken.", "evidence": []}]
    found = checked_review(story(), answer, read_project(tmp_path), set(), 4)
    assert [item["id"] for item in open_objections(found)] == ["O4", "O5", "O6"]
    assert [item["key"] for item in open_objections(found)] == ["SMT-57", "SMT-58", None]


@pytest.mark.parametrize(
    "changes, problem",
    [
        ({"summary": ""}, "summary"),
        ({"reviews": []}, "SMT-57 has no review"),
        ({"reviews": "x"}, "reviews must be a list"),
        ({"plan_objections": [{"evidence": []}]}, "finding"),
        ({"read": ["gone.py"]}, "gone.py"),
        ({"read": ["a.py"]}, "a.py is in read but was not opened"),
    ],
)
def test_a_bad_review_is_named(tmp_path, changes, problem):
    assert problem in refused(tmp_path, said(**changes))


def test_an_unknown_or_repeated_review_is_named(tmp_path):
    twice = said()
    twice["reviews"] += [twice["reviews"][0], {"key": "XYZ-1", "objections": []}]
    found = refused(tmp_path, twice)
    assert "SMT-57 is reviewed twice" in found and "XYZ-1 is not an open sub-task" in found


def test_a_reviewers_evidence_must_have_been_read(tmp_path):
    cited = {"finding": "There.", "evidence": [{"path": "a.py", "name": "export"}]}
    found = refused(tmp_path, said(plan_objections=[cited]))
    assert "a.py is cited but is not in read" in found


OBJECTIONS = [{"id": "O1"}, {"id": "O2"}]


def response(number, action="changed"):
    return {"id": number, "action": action, "explanation": "Because."}


def test_every_objection_needs_a_response():
    assert checked_responses([response("O1"), response("O2", "disputed")], OBJECTIONS)
    for given, problem in (
        ([response("O1")], "O2 has no response"),
        ([response("O1"), response("O1"), response("O2")], "O1 is answered twice"),
        ([response("O1"), response("O2"), response("O9")], "O9 is not an open objection"),
        (None, "responses must be a list"),
        ([response("O1", "ignored"), response("O2")], "changed, disputed"),
    ):
        with pytest.raises(PlanValidationError, match=problem):
            checked_responses(given, OBJECTIONS)


def test_a_first_plan_needs_no_response():
    assert checked_responses(None, []) == []


def test_the_review_prompt_holds_the_story_the_plan_and_earlier_answers(tmp_path):
    record = planned(tmp_path)[0].record
    text = review_prompt(
        story(),
        project_root=tmp_path,
        base_branch="main",
        docs_dir="",
        files="a.py",
        plan=record,
        earlier=[{"id": "O1", "key": "SMT-57", "finding": "Already there."}],
        responses=[response("O1", "disputed")],
    )
    assert text.startswith("Review the plan for story SMT-56.")
    assert "1. Skill, level and date columns." in text and '"context_report"' in text
    assert "Already there." in text and '"disputed"' in text
    assert text.endswith("## Tracked files of the project\na.py")


def test_the_reviewer_is_read_only_and_records_its_events(tmp_path):
    request = reviewer_request("p", tmp_path, "id", False, 1.5, tmp_path / "r.jsonl")
    assert request.agent == "plan-reviewer" and request.tools == ("Read", "Grep", "Glob")
    assert request.events_file == tmp_path / "r.jsonl" and request.max_budget_usd == 1.5
    assert "/**/.env)" in " ".join(request.deny)


def test_the_revision_message_is_marked_as_brigades_and_lists_the_objections():
    text = revision_prompt([{"id": "O1", "key": "SMT-57", "finding": "Already there."}])
    assert text.startswith("[Message from the Brigade system]\n")
    assert '"O1"' in text and "Already there." in text
