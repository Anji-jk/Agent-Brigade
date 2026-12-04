import pytest

from pipeline.stages.judge import judge_report as jr
from tests.pipeline.stages.judge_setup import judge, said, worktree
from tests.pipeline.stages.team_setup import (
    NEW_TEST,
    REWRITTEN,
    TeamRunner,
    answer_of_reviewer,
    answer_of_tester,
    declared,
    team_project,
)
from tests.pipeline.workspace.repo import git


def rewriting(reviewer_said=(), **answer):
    return TeamRunner(
        tester={"tests/test_old.py": REWRITTEN, "tests/test_new.py": NEW_TEST},
        tester_text=answer_of_tester(**answer),
        reviewer_text=answer_of_reviewer(test_changes=list(reviewer_said)),
    )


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
