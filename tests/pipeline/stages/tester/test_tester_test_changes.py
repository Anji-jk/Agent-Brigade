import pytest

from pipeline.stages.tester import tester_report as tr
from tests.pipeline.stages.team_setup import (
    NEW_TEST,
    REWRITTEN,
    TeamRunner,
    answer_of_tester,
    declared,
    team_project,
)
from tests.pipeline.stages.tester_setup import run


def rewriting(**answer):
    return TeamRunner(
        tester={"tests/test_old.py": REWRITTEN, "tests/test_new.py": NEW_TEST},
        tester_text=answer_of_tester(**answer),
    )


def test_a_declared_change_is_allowed_and_listed_for_review(tmp_path):
    repo, config, engine = team_project(tmp_path)
    result = run(repo, config, engine, rewriting(updated=[declared()]))
    assert result.weakened == [] and result.reviewed_tests == ["tests/test_old.py"]
    assert result.updated_tests[0]["kind"] == "broken_test"
    assert "Updated test tests/test_old.py::test_old" in tr.format_tester(result)


def test_a_declaration_written_the_windows_way_matches(tmp_path):
    repo, config, engine = team_project(tmp_path)
    said = [declared(".\\tests\\test_old.py::test_old")]
    assert run(repo, config, engine, rewriting(updated=said)).weakened == []


def test_blocked_tests_are_kept(tmp_path):
    repo, config, engine = team_project(tmp_path)
    blocked = [{"test": "tests/test_old.py", "reason": "flaky"}]
    runner = TeamRunner(tester_text=answer_of_tester(blocked=blocked))
    result = run(repo, config, engine, runner)
    assert result.blocked_tests == blocked and result.problems


REMOVED = {"test": "tests/test_old.py::test_old", "kind": "removed", "reason": "planned",
           "replaced_by": "tests/test_new.py::test_new"}  # fmt: skip


def removing(content):
    return TeamRunner(
        tester={"tests/test_old.py": content, "tests/test_new.py": NEW_TEST},
        tester_text=answer_of_tester(updated=[REMOVED]),
    )


@pytest.mark.parametrize("content", ["# removed\n", None])
def test_a_removal_in_a_listed_file_is_allowed_and_reviewed(tmp_path, content):
    repo, config, engine = team_project(
        tmp_path, files=("src/a.py", "tests/test_old.py"), notes="Remove test_old."
    )
    result = run(repo, config, engine, removing(content))
    assert result.weakened == [] and result.reviewed_tests == ["tests/test_old.py"]
    assert "(removed, replaced by tests/test_new.py::test_new)" in tr.format_tester(result)


def test_a_removal_in_a_plan_without_notes_is_a_violation(tmp_path):
    repo, config, engine = team_project(tmp_path, files=("src/a.py", "tests/test_old.py"))
    result = run(repo, config, engine, removing(None))
    assert any("has no notes that call for it" in line for line in result.weakened)


def test_a_removal_in_an_unlisted_file_is_a_violation(tmp_path):
    repo, config, engine = team_project(tmp_path)
    result = run(repo, config, engine, removing(None))
    assert any("does not list this file" in line for line in result.weakened)
