"""The checks after the Tester are saved beside the first ones, for the Documenter's facts."""

from pipeline.documenting.story_facts.facts import collect_facts
from pipeline.stages.tester import tester_run as t
from tests.pipeline.stages.stage_setup import FAIL, OK, RUN, line
from tests.pipeline.stages.team_setup import TeamRunner, team_project
from tests.pipeline.stages.tester_setup import run

NEEDS_THE_TEST = line("import os, sys; sys.exit(not os.path.exists('tests/test_new.py'))")
ALSO_BEFORE = "this command also failed before the story"


def saved(repo, engine, kind):
    (task,) = [task for task in collect_facts(engine, repo, RUN).tasks if task.key == "SMT-62"]
    return [check for check in task.attempts[0].checks if check.kind == kind]


def results(repo, engine, kind):
    return [(check.command, check.passed) for check in saved(repo, engine, kind)]


def test_a_line_that_passes_only_with_the_testers_tests_is_saved_both_times(tmp_path):
    repo, config, engine = team_project(tmp_path, verify=(NEEDS_THE_TEST,), checks=(OK,))
    run(repo, config, engine, TeamRunner())
    assert results(repo, engine, "verify") == [(NEEDS_THE_TEST, False)]
    assert results(repo, engine, "verify_after_tests") == [(OK, True), (NEEDS_THE_TEST, True)]
    assert saved(repo, engine, "changes") and saved(repo, engine, "scope")


def test_a_second_session_replaces_the_results_of_the_first(tmp_path):
    repo, config, engine = team_project(tmp_path, verify=(OK,))
    run(repo, config, engine, TeamRunner())
    t.run_tester(config, RUN, "SMT-62", TeamRunner(tester={}), engine=engine)
    assert results(repo, engine, "verify_after_tests") == [(OK, True)]


def test_a_second_session_that_does_not_finish_leaves_no_older_results(tmp_path):
    repo, config, engine = team_project(tmp_path, verify=(OK,))
    run(repo, config, engine, TeamRunner())
    t.run_tester(config, RUN, "SMT-62", TeamRunner(errors={"tester": "no"}), engine=engine)
    assert results(repo, engine, "verify_after_tests") == []
    assert results(repo, engine, "verify") == [(OK, True)]


def test_a_failure_that_was_there_before_the_story_says_so(tmp_path):
    repo, config, engine = team_project(tmp_path, verify=(OK,), checks=(FAIL,))
    run(repo, config, engine, TeamRunner())
    failed, passed = saved(repo, engine, "verify_after_tests")
    assert ALSO_BEFORE in failed.result and ALSO_BEFORE not in passed.result
