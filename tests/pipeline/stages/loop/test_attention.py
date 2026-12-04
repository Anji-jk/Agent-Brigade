from pipeline.stages.errors import BuildError
from pipeline.stages.loop import attention as a
from pipeline.stages.preparing.prepare import PrepareError
from pipeline.workspace.vcs.git import GitError


def test_a_leftover_branch_with_work_is_a_setup_problem_with_two_ways_out():
    found = a.from_error(
        "SMT-62", PrepareError("The branch agent-attempt/r/SMT-62-1 already exists.")
    )
    assert found.kind == a.SETUP
    assert "already exists" in found.issue
    assert "Continue" in found.suggested_fix and "discard" in found.suggested_fix.lower()


def test_any_other_refusal_to_prepare_is_a_setup_problem():
    for exc in (
        PrepareError("BRIGADE_PROJECT_PATH is empty in .env."),
        BuildError("x"),
        GitError("y"),
    ):
        found = a.from_error("SMT-62", exc)
        assert found.kind == a.SETUP and str(exc) in found.issue
        assert found.suggested_fix


def test_an_unexpected_crash_is_its_own_kind_and_keeps_its_text():
    found = a.from_error("SMT-62", RuntimeError("the machine fell over"))
    assert found.kind == a.CRASH
    assert "RuntimeError: the machine fell over" in found.issue
    assert "resume" in found.suggested_fix.lower()


def test_a_refused_merge_is_a_merge_problem():
    found = a.from_merge("SMT-62", RuntimeError("conflict in src/a.py"))
    assert found.kind == a.MERGE
    assert "conflict in src/a.py" in found.issue
    assert found.suggested_fix


def test_an_attempt_that_needs_review_is_a_code_problem_that_takes_an_instruction():
    found = a.from_attempt("SMT-62", 2, "needs_review")
    assert found.kind == a.CODE and "Attempt 2" in found.issue
    assert "instruction" in found.suggested_fix


def test_an_attempt_left_unfinished_is_resumed_as_it_is():
    for outcome in (None, "stopped", "built"):
        found = a.from_attempt("SMT-62", 1, outcome)
        assert found.kind == a.UNFINISHED and "Attempt 1" in found.issue
        assert "resume" in found.suggested_fix.lower()


def test_a_task_behind_one_that_did_not_finish_waits_for_it():
    found = a.from_dependency("SMT-63", "SMT-62")
    assert found.kind == a.DEPENDENCY
    assert "SMT-62" in found.issue and "SMT-62" in found.suggested_fix


def test_a_task_with_no_attempts_left_says_why_and_offers_one_more():
    found = a.from_exhausted("SMT-58", 4, "The Reviewer's verdict is fail.")
    assert found.kind == a.EXHAUSTED and "all 4" in found.issue
    assert "The Reviewer's verdict is fail." in found.issue
    assert "Retry once more" in found.suggested_fix
    assert "Why" not in a.from_exhausted("SMT-58", 4, "").issue  # nothing to add


def test_the_fields_are_plain_text_for_the_report():
    found = a.from_attempt("SMT-62", 1, "needs_review")
    assert found.as_dict() == {
        "kind": a.CODE,
        "issue": found.issue,
        "suggested_fix": found.suggested_fix,
    }


def read_back(detail: str) -> a.Attention:
    """The cause read back from `detail`, which must be one that is known."""
    found = a.from_detail("SMT-62", detail)
    assert found is not None
    return found


def test_an_old_report_with_a_prepare_error_is_read_as_a_setup_problem():
    detail = "PrepareError: The branch agent-attempt/r/SMT-62-1 already exists."
    found = read_back(detail)
    assert found.kind == a.SETUP and "already exists" in found.issue
    assert "Continue" in found.suggested_fix  # the same advice a fresh setup error gets


def test_an_old_report_with_a_refused_merge_is_read_as_a_merge_problem():
    found = read_back("merge refused: conflict in src/a.py")
    assert found.kind == a.MERGE and "conflict in src/a.py" in found.issue


def test_an_old_report_with_an_attempt_outcome_is_read_as_code_or_unfinished():
    assert read_back("attempt 2 is needs_review").kind == a.CODE
    unfinished = read_back("attempt 1 is unfinished")
    assert unfinished.kind == a.UNFINISHED and "Attempt 1" in unfinished.issue


def test_an_old_report_with_another_error_is_read_as_a_crash():
    found = read_back("RuntimeError: the machine fell over")
    assert found.kind == a.CRASH and "the machine fell over" in found.issue


def test_text_that_names_nothing_known_gives_no_answer():
    assert a.from_detail("SMT-62", "") is None
    assert a.from_detail("SMT-62", "something odd happened") is None
