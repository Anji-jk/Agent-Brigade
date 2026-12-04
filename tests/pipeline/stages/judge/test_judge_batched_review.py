import pytest

from tests.pipeline.stages.judge_setup import judge, rows, said
from tests.pipeline.stages.team_setup import (
    NEW_TEST,
    REWRITTEN,
    TeamRunner,
    answer_of_reviewer,
    answer_of_tester,
    declared,
    team_project,
)

SECOND = "tests/test_second.py"
SECOND_TEST = "def test_second():\n    pass\n"
LONG = "# x\n" * 3000  # two files changed by this much do not fit in one review


def reviewing_two(tmp_path, answers, cost=0.01):
    """A project whose Tester changes two old test files so much that they need two reviews."""
    repo, config, engine = team_project(tmp_path, extra={SECOND: SECOND_TEST})
    runner = TeamRunner(
        tester={
            "tests/test_old.py": REWRITTEN + LONG,
            SECOND: SECOND_TEST + LONG,
            "tests/test_new.py": NEW_TEST,
        },
        tester_text=answer_of_tester(updated=[declared(), declared(SECOND)]),
        reviewer_text=answers,
        costs={"reviewer": cost},
    )
    return repo, config, engine, runner


def first_answer(accepted=True):
    verdict = "pass" if accepted else "fail"
    return answer_of_reviewer(verdict=verdict, test_changes=said(accepted))


def later_answer(accepted=True):
    judged = [{"file": SECOND, "accepted": accepted, "why": "second"}]
    verdict = "pass" if accepted else "fail"
    return answer_of_reviewer(met=(), verdict=verdict, test_changes=judged)


def test_test_changes_too_large_for_one_review_are_reviewed_in_parts(tmp_path):
    repo, config, engine, runner = reviewing_two(tmp_path, [first_answer(), later_answer()])
    result = judge(repo, config, engine, runner)
    assert result.outcome == "done" and result.verdict == "pass"
    first, second = runner.of("reviewer")
    assert "judge each one, by number" in first.prompt and "## The diff" in first.prompt
    assert "Judge each file: tests/test_old.py\n" in first.prompt
    assert "## Test-only review" in second.prompt and "## The diff" not in second.prompt
    assert f"Judge each file: {SECOND}\n" in second.prompt
    assert first.session_id != second.session_id and not second.resume
    assert second.max_budget_usd == pytest.approx(first.max_budget_usd - 0.01)
    assert [row["file"] for row in result.test_changes] == ["tests/test_old.py", SECOND]
    assert [row["criterion"] for row in result.criteria] == [1]
    assert result.usage["cost_usd"] == pytest.approx(0.02) and result.usage["turns"] == 6
    assert rows(engine)[4] == ["builder", "tester", "reviewer", "reviewer"]


def test_a_later_review_does_not_undo_an_earlier_rejection(tmp_path):
    answers = [first_answer(accepted=False), later_answer()]
    repo, config, engine, runner = reviewing_two(tmp_path, answers)
    result = judge(repo, config, engine, runner)
    assert result.outcome == "failed" and result.verdict == "fail" and result.commit is None
    assert len(runner.of("reviewer")) == 2
    assert any("rejected a test change: tests/test_old.py" in r for r in result.reasons)


def test_a_rejection_in_a_later_review_fails_the_attempt(tmp_path):
    answers = [first_answer(), later_answer(accepted=False)]
    repo, config, engine, runner = reviewing_two(tmp_path, answers)
    result = judge(repo, config, engine, runner)
    assert result.outcome == "failed" and result.verdict == "fail"
    assert any(f"rejected a test change: {SECOND}" in r for r in result.reasons)


def test_a_later_review_that_does_not_finish_sends_the_attempt_to_a_person(tmp_path):
    unusable = answer_of_reviewer()  # judges a criterion and not the listed file, twice
    repo, config, engine, runner = reviewing_two(tmp_path, [first_answer(), unusable])
    result = judge(repo, config, engine, runner)
    assert result.outcome == "needs_review" and result.commit is None and result.verdict is None
    assert "The Reviewer did not finish" in result.reasons[0]
    assert [row["file"] for row in result.test_changes] == ["tests/test_old.py"]
    asked_again = runner.of("reviewer")[2]
    assert asked_again.resume and '"criteria": []' in asked_again.prompt
    assert result.usage["cost_usd"] == pytest.approx(0.03)


def test_the_reviews_share_one_spending_cap(tmp_path):
    repo, config, engine, runner = reviewing_two(tmp_path, [first_answer()], cost=50.0)
    result = judge(repo, config, engine, runner)
    assert result.outcome == "needs_review" and len(runner.of("reviewer")) == 1
    assert "spending cap" in result.reasons[0]


def test_one_large_test_file_is_still_reviewed(tmp_path):
    repo, config, engine = team_project(tmp_path)
    runner = TeamRunner(
        tester={"tests/test_old.py": REWRITTEN + "# x\n" * 5000, "tests/test_new.py": NEW_TEST},
        tester_text=answer_of_tester(updated=[declared()]),
        reviewer_text=first_answer(),
    )
    assert judge(repo, config, engine, runner).outcome == "done"
    assert len(runner.of("reviewer")) == 1
