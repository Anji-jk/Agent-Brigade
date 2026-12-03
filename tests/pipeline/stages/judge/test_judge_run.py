import pytest

from core.db import get_session
from core.db.models import AgentRun, Attempt, SubTask
from pipeline.stages.builder import builder_run as b
from pipeline.stages.judge import judge_report as jr
from pipeline.stages.judge import judge_run as j
from pipeline.stages.tester import tester_report as tr
from pipeline.stages.tester import tester_run as t
from tests.pipeline.stages.stage_setup import FAIL, OK, RUN, line
from tests.pipeline.stages.team_setup import (
    NEW_TEST,
    REWRITTEN,
    TeamRunner,
    answer_of_reviewer,
    answer_of_tester,
    built_and_checked,
    declared,
    team_project,
)
from tests.pipeline.workspace.repo import git


def judge(repo, config, engine, runner):
    """The stages in order, as `task` runs them. Returns the decision."""
    built_and_checked(repo, config, engine, runner)
    tested = t.run_tester(config, RUN, "SMT-62", runner, engine=engine)
    tr.write_tester_result(repo, tested)
    return j.judge_attempt(config, RUN, "SMT-62", runner, engine=engine)


def worktree(tmp_path):
    return tmp_path / "bw" / RUN / "SMT-62-1"


def rows(engine):
    with get_session(engine) as session:
        attempt = session.query(Attempt).one()
        sub = session.query(SubTask).one()
        roles = [r.role for r in session.query(AgentRun).order_by(AgentRun.id)]
        return attempt.outcome, attempt.commit_sha, sub.status, sub.current_stage, roles


def test_a_good_attempt_is_done_and_committed_with_exactly_its_files(tmp_path):
    repo, config, engine = team_project(tmp_path)
    runner = TeamRunner()
    result = judge(repo, config, engine, runner)
    assert result.outcome == "done" and result.commit and result.left_over == []
    wt = worktree(tmp_path)
    assert git(wt, "rev-parse", "HEAD") == result.commit
    assert git(wt, "log", "-1", "--format=%an|%s") == "Agent Brigade|SMT-62: Do T1"
    assert git(wt, "show", "--stat", "--format=", "HEAD").count("|") == 2
    assert git(wt, "status", "--porcelain") == ""
    assert "Acceptance criteria:\n- It works." in git(wt, "log", "-1", "--format=%B")
    assert rows(engine) == ("done", result.commit, "done", "decision",
                            ["builder", "tester", "reviewer"])  # fmt: skip
    text = jr.format_judge(result, jr.write_judge_report(repo, result))
    assert "DONE" in text and "met     1. It works." in text and "evidence 1" in text
    assert "Committed: " in text and "(not merged yet)" in text


def test_an_attempt_that_is_already_committed_is_not_judged_again(tmp_path):
    repo, config, engine = team_project(tmp_path)
    runner = TeamRunner()
    done = judge(repo, config, engine, runner)
    before, reviewers = rows(engine), len(runner.of("reviewer"))
    with pytest.raises(b.BuildError, match="already Done and committed"):
        j.judge_attempt(config, RUN, "SMT-62", runner, engine=engine)
    assert rows(engine) == before and rows(engine)[1] == done.commit  # the Done record is kept
    assert len(runner.of("reviewer")) == reviewers  # and the Reviewer was not paid again
    assert git(worktree(tmp_path), "rev-parse", "HEAD") == done.commit


def test_a_failing_new_check_fails_the_attempt_whatever_the_reviewer_says(tmp_path):
    repo, config, engine = team_project(tmp_path, verify=(OK, FAIL))
    runner = TeamRunner()  # the Reviewer says pass
    result = judge(repo, config, engine, runner)
    assert result.outcome == "failed" and result.commit is None and len(runner.of("reviewer")) == 1
    assert any("failed (exit 3)" in reason for reason in result.reasons)
    assert "Attempt 1 of this task" in result.feedback and "clean checkout" in result.feedback
    assert rows(engine)[:3] == ("failed", None, "error")
    assert git(worktree(tmp_path), "log", "--oneline").count("\n") == 1  # no new commit


def test_a_check_that_already_failed_at_baseline_is_left_to_the_reviewer(tmp_path):
    repo, config, engine = team_project(tmp_path, verify=(FAIL,), checks=(FAIL,))
    runner = TeamRunner()
    result = judge(repo, config, engine, runner)
    assert result.outcome == "done" and any("also failed before" in n for n in result.notes)
    prompt = runner.of("reviewer")[0].prompt
    assert "also failed before the Builder" in prompt and "Output before the Builder" in prompt


def test_the_reviewer_failing_a_criterion_fails_the_attempt_with_its_evidence(tmp_path):
    repo, config, engine = team_project(tmp_path, criteria=("A", "B"))
    said = answer_of_reviewer((True, False), problems=("src/a.py ignores B",))
    tester = answer_of_tester({1: ["tests/test_new.py"], 2: ["tests/test_new.py"]})
    result = judge(repo, config, engine, TeamRunner(reviewer_text=said, tester_text=tester))
    assert result.outcome == "failed" and result.commit is None
    assert (
        "Not met: B (evidence 2)" in result.reasons
        and "Reviewer: src/a.py ignores B" in result.reasons
    )
    assert "NOT MET 2. B" in jr.format_judge(result)


def test_an_unusable_reviewer_answer_sends_the_attempt_to_a_person(tmp_path):
    repo, config, engine = team_project(tmp_path, criteria=("A", "B"))
    said = answer_of_reviewer((True,))  # skips criterion 2, twice
    tester = answer_of_tester({1: ["tests/test_new.py"], 2: ["tests/test_new.py"]})
    result = judge(repo, config, engine, TeamRunner(reviewer_text=said, tester_text=tester))
    assert result.outcome == "needs_review" and result.commit is None
    assert "The Reviewer did not finish" in result.reasons[0] and "criteria: 2" in result.reasons[0]
    assert rows(engine)[0] == "needs_review"


def test_a_reviewer_that_edits_a_file_is_not_believed(tmp_path):
    repo, config, engine = team_project(tmp_path)
    result = judge(repo, config, engine, TeamRunner(reviewer={"src/a.py": "x = 99\n"}))
    assert result.outcome == "needs_review" and "read-only" in result.reasons[0]


def test_nothing_changed_or_a_protected_path_fails_without_paying_the_reviewer(tmp_path):
    repo, config, engine = team_project(tmp_path)
    runner = TeamRunner(builder={})
    result = judge(repo, config, engine, runner)
    assert result.outcome == "failed" and result.reasons == ["The Builder changed no files."]
    assert runner.of("tester") == [] and runner.of("reviewer") == []
    assert "Reviewer skipped" in jr.format_judge(result)
    repo, config, engine = team_project(tmp_path / "two")
    runner = TeamRunner(builder={"CLAUDE.md": "new rules", "src/a.py": "x"})
    result = judge(repo, config, engine, runner)
    assert result.outcome == "failed" and "CLAUDE.md" in result.reasons[0]
    assert runner.of("reviewer") == [] and result.commit is None


def test_a_tester_that_wrote_a_non_test_file_fails_the_attempt_but_the_reviewer_still_runs(
    tmp_path,
):
    repo, config, engine = team_project(tmp_path)
    runner = TeamRunner(tester={"tests/test_new.py": "x", "src/a.py": "x = 2\n"})
    result = judge(repo, config, engine, runner)
    assert result.outcome == "failed" and len(runner.of("reviewer")) == 1
    assert any("not tests" in reason for reason in result.reasons)


def test_a_tester_that_did_not_finish_sends_the_attempt_to_a_person_unpaid_reviewer(tmp_path):
    repo, config, engine = team_project(tmp_path)
    runner = TeamRunner(errors={"tester": "ran out of budget"})
    result = judge(repo, config, engine, runner)
    assert result.outcome == "needs_review" and "ran out of budget" in result.reasons[0]
    assert runner.of("reviewer") == [] and result.commit is None


def test_a_file_a_check_left_behind_is_reported_and_not_committed(tmp_path):
    leave = line("open('leftover.log', 'w').write('x')")
    repo, config, engine = team_project(tmp_path, verify=(leave,))
    result = judge(repo, config, engine, TeamRunner())
    assert result.outcome == "done" and result.left_over == ["leftover.log"]
    assert "leftover.log" not in git(worktree(tmp_path), "show", "--stat", "--format=", "HEAD")
    assert git(worktree(tmp_path), "status", "--porcelain") == "?? leftover.log"


def test_without_a_test_place_the_reviewer_alone_decides_and_says_so(tmp_path):
    repo, config, engine = team_project(tmp_path, old_test=False)
    runner = TeamRunner()
    result = judge(repo, config, engine, runner)
    assert result.outcome == "done" and runner.of("tester") == []
    assert "No Tester ran for this task." in runner.of("reviewer")[0].prompt
    assert git(worktree(tmp_path), "show", "--stat", "--format=", "HEAD").count("|") == 1


def test_judging_needs_a_built_and_checked_attempt(tmp_path):
    repo, config, engine = team_project(tmp_path)
    with pytest.raises(b.BuildError, match="build it first"):
        j.judge_attempt(config, RUN, "SMT-62", TeamRunner(), engine=engine)
    b.build_attempt(config, RUN, "SMT-62", TeamRunner(), engine=engine)
    with pytest.raises(b.BuildError, match="run check first"):
        j.judge_attempt(config, RUN, "SMT-62", TeamRunner(), engine=engine)


def rewriting(reviewer_said=(), **answer):
    return TeamRunner(
        tester={"tests/test_old.py": REWRITTEN, "tests/test_new.py": NEW_TEST},
        tester_text=answer_of_tester(**answer),
        reviewer_text=answer_of_reviewer(test_changes=list(reviewer_said)),
    )


def said(accepted):
    return [{"file": "tests/test_old.py", "accepted": accepted, "why": "because"}]


def test_an_accepted_test_change_is_done_and_committed(tmp_path):
    repo, config, engine = team_project(tmp_path)
    runner = rewriting(said(True), updated=[declared()])
    result = judge(repo, config, engine, runner)
    assert result.outcome == "done" and result.test_changes[0]["accepted"]
    prompt = runner.of("reviewer")[0].prompt
    assert "## Changes to existing tests" in prompt and "wrong expectation" in prompt
    assert "test change accepted: tests/test_old.py" in jr.format_judge(result)


def test_a_rejected_test_change_fails_a_passing_verdict(tmp_path):
    repo, config, engine = team_project(tmp_path)
    result = judge(repo, config, engine, rewriting(said(False), updated=[declared()]))
    assert result.outcome == "failed" and "rejected a test change" in result.feedback


def test_a_blocked_test_needs_a_person_without_paying_the_reviewer(tmp_path):
    repo, config, engine = team_project(tmp_path)
    blocked = [{"test": "tests/test_old.py", "reason": "flaky"}]
    runner = TeamRunner(tester_text=answer_of_tester(blocked=blocked))
    result = judge(repo, config, engine, runner)
    assert result.outcome == "needs_review" and runner.of("reviewer") == []
    assert "Blocked test: tests/test_old.py: flaky" in result.feedback


def test_a_test_change_too_large_to_review_needs_a_person(tmp_path):
    repo, config, engine = team_project(tmp_path)
    huge = REWRITTEN + "# x\n" * 12_000
    runner = TeamRunner(
        tester={"tests/test_old.py": huge, "tests/test_new.py": NEW_TEST},
        tester_text=answer_of_tester(updated=[declared()]),
    )
    result = judge(repo, config, engine, runner)
    assert result.outcome == "needs_review" and runner.of("reviewer") == []
    assert "too large to review" in result.reasons[0]


@pytest.mark.parametrize("content", ["# removed\n", None])
def test_a_planned_removal_with_a_replacement_ends_done(tmp_path, content):
    repo, config, engine = team_project(
        tmp_path, files=("src/a.py", "tests/test_old.py"), notes="Remove test_old."
    )
    removed = {"test": "tests/test_old.py::test_old", "kind": "removed", "reason": "planned",
               "replaced_by": "tests/test_new.py::test_new"}  # fmt: skip
    accepted = {"file": "tests/test_old.py", "accepted": True, "why": "planned"}
    runner = TeamRunner(
        tester={"tests/test_old.py": content, "tests/test_new.py": NEW_TEST},
        tester_text=answer_of_tester(updated=[removed]),
        reviewer_text=answer_of_reviewer(test_changes=[accepted]),
    )
    result = judge(repo, config, engine, runner)
    assert result.outcome == "done" and result.left_over == []
    (request,) = runner.of("reviewer")
    assert "Remove test_old." in request.prompt
    assert git(worktree(tmp_path), "status", "--porcelain") == ""


def test_a_removed_test_file_too_large_to_review_needs_a_person(tmp_path):
    big = "def test_big():\n" + "    assert 1 == 1\n" * 3000
    repo, config, engine = team_project(
        tmp_path, files=("src/a.py", "tests/test_big.py"), extra={"tests/test_big.py": big}
    )
    removed = {"test": "tests/test_big.py::test_big", "kind": "removed", "reason": "planned",
               "feature_removed": True}  # fmt: skip
    runner = TeamRunner(
        tester={"tests/test_big.py": None, "tests/test_new.py": NEW_TEST},
        tester_text=answer_of_tester(updated=[removed]),
    )
    assert judge(repo, config, engine, runner).outcome == "needs_review"


def test_a_builder_test_edit_fails_without_a_tester_or_a_reviewer(tmp_path):
    repo, config, engine = team_project(tmp_path)
    runner = TeamRunner(builder={"src/a.py": "x = 1\n", "tests/test_old.py": "x = 1\n"})
    result = judge(repo, config, engine, runner)
    assert result.outcome == "failed"
    assert runner.of("tester") == [] and runner.of("reviewer") == []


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
