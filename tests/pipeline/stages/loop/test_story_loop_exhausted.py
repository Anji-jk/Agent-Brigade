"""A task that used all its attempts says why, and an attempt a person adds is built."""

from core.runs import run_directory
from pipeline.control.signals import extra_attempts
from pipeline.stages.loop import story_loop as s
from pipeline.stages.loop.story_report import FAILED
from tests.pipeline.stages.loop.test_story_loop import StoryRunner, project
from tests.pipeline.stages.stage_setup import FAIL, RUN


def failed_for_good(tmp_path):
    repo, config, engine = project(tmp_path, depends=False, first_verify=(FAIL,), max_retries=0)
    result = s.run_story(config, RUN, StoryRunner(), engine=engine)
    return repo, config, engine, result


def test_it_says_it_has_no_attempt_left(tmp_path):
    *_, result = failed_for_good(tmp_path)
    task = result.tasks["SMT-62"]
    assert task.status == FAILED
    assert task.attention["kind"] == "exhausted"
    assert "failed all 1 of its attempts" in task.attention["issue"]
    assert "Retry once more" in task.attention["suggested_fix"]


def test_an_added_attempt_is_built_by_the_next_loop_and_only_once(tmp_path):
    repo, config, engine, _ = failed_for_good(tmp_path)
    extra_attempts.grant(run_directory(repo, RUN), "SMT-62")
    result = s.run_story(config, RUN, StoryRunner(), engine=engine)
    task = result.tasks["SMT-62"]
    assert task.attempts == 2 and task.status == FAILED
    assert "failed all 2 of its attempts" in task.attention["issue"]
    again = StoryRunner()
    s.run_story(config, RUN, again, engine=engine)
    assert not any("SMT-62" in str(r.cwd) for r in again.requests)
