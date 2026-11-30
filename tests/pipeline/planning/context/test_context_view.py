from pipeline.planning.plan.plan_view import format_plan
from tests.pipeline.planning.planning_setup import planned


def objection(number, finding):
    return {
        "id": number,
        "finding": finding,
        "suggestion": "Extend it.",
        "evidence": [{"path": "app/batches.ex", "name": "Batch"}],
    }


def disputed_record(tmp_path):
    record = planned(tmp_path)[0].record
    told = record["context_report"]
    told["understanding"] = {"summary": "Export skills.", "assumptions": ["CSV only."]}
    told["guide_gaps"] = ["No map from features to files."]
    told["tasks"][0]["criteria"][0] = {
        "number": 1,
        "status": "partly",
        "remaining": "The date column.",
        "evidence": [{"path": "lib/export.ex", "name": "to_csv"}],
    }
    told["tasks"][0]["actions"][0]["existing"] = [
        {"path": "lib/export.ex", "name": "to_csv", "why_not": "No date."}
    ]
    record["review"] = {
        "status": "objections",
        "reason": "",
        "revisions": 2,
        "summary": "Checked.",
        "read": ["lib/export.ex"],
        "reviews": [{"key": "SMT-57", "objections": [objection("O3", "Batches exist.")]}],
        "plan_objections": [objection("O4", "A rule is broken.")],
        "guide_gaps": ["No glossary."],
        "responses": [
            {
                **objection("O1", "Dates exist."),
                "key": "SMT-57",
                "action": "disputed",
                "explanation": "They hold no dates.",
            }
        ],
    }
    return record


def test_the_review_result_and_understanding_come_before_the_tasks(tmp_path):
    text = format_plan(disputed_record(tmp_path), "p")
    top = text[: text.index("Tasks (3)")]
    assert "Review:      NEEDS YOUR ATTENTION (2 open objections)" in top
    assert "Understood:  Export skills." in top and "Assumes:     CSV only." in top
    assert "Guide gap:   No map from features to files." in top
    assert "Guide gap:   No glossary." in top
    assert "Objection:   O4 A rule is broken. -> Extend it." in top


def test_each_task_shows_coverage_actions_and_the_review(tmp_path):
    text = format_plan(disputed_record(tmp_path), "p")
    first = text[text.index("  T1  SMT-57") : text.index("  T2  SMT-58")]
    assert "Criterion 1: PARTLY - Skill, level and date columns." in first
    assert "Evidence:  to_csv (lib/export.ex)" in first
    assert "Remaining: The date column." in first
    assert "CREATE NEW: SMT-57 work" in first and "Why:       Nothing does this yet." in first
    assert "Existing:  to_csv (lib/export.ex) - not used: No date." in first
    assert "Reviewer:  OBJECTION O3 Batches exist. -> Extend it." in first
    assert "Shown by:  Batch (app/batches.ex)" in first
    assert "Answered:  O1 disputed: Dates exist. - They hold no dates." in first
    second = text[text.index("  T2  SMT-58") : text.index("  T3  SMT-59")]
    assert "Reviewer:  no objection" in second


def test_agreed_and_not_reviewed_plans_are_said(tmp_path):
    record = planned(tmp_path)[0].record
    assert "Review:      Agreed by the Plan Reviewer" in format_plan(record, "p")
    record["review"] = {**record["review"], "status": "not_reviewed", "reason": "No money."}
    text = format_plan(record, "p")
    assert "Review:      NOT REVIEWED - No money." in text and "Reviewer:  no objection" not in text


def test_a_missing_guide_is_said(tmp_path):
    record = planned(tmp_path)[0].record
    record["context_report"]["guide_found"] = False
    assert "This project has no CLAUDE.md." in format_plan(record, "p")


def test_the_budget_counts_both_agents(tmp_path):
    record = planned(tmp_path, budget=1)[0].record
    assert "planning used $0.02, so $0.98 is left" in format_plan(record, "p")


def test_a_plan_saved_before_reviews_shows_as_it_did(tmp_path):
    record = planned(tmp_path)[0].record
    for added in ("context_report", "review", "plan_reviewer"):
        del record[added]
    text = format_plan(record, "p")
    assert "Review:" not in text and "Criterion 1" not in text and "Tasks (3)" in text
