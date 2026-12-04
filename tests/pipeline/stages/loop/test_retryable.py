"""Which tasks a restarted loop would retry: Failed ones that still have an attempt left."""

from core.runs import run_directory
from pipeline.control.signals import extra_attempts
from pipeline.control.signals import task_control as tc
from pipeline.stages.loop import story_loop as s
from pipeline.stages.loop.retry import retryable_keys, used_all_attempts
from tests.pipeline.stages.loop.test_story_loop import StoryRunner, project
from tests.pipeline.stages.stage_setup import FAIL, RUN
from tests.pipeline.stages.team_setup import answer_of_reviewer

KEYS = ["SMT-62", "SMT-63"]


def failed_for_good(tmp_path, max_retries=0):
    repo, config, engine = project(tmp_path, first_verify=(FAIL,), max_retries=max_retries)
    s.run_story(config, RUN, StoryRunner(), engine=engine)
    return repo, engine


def test_a_task_that_used_all_its_attempts_is_not_retryable(tmp_path):
    repo, engine = failed_for_good(tmp_path, max_retries=0)
    assert retryable_keys(engine, repo, RUN, KEYS, max_retries=0) == []


def test_raising_the_retries_makes_it_retryable_and_leaves_its_blocked_dependent_out(tmp_path):
    repo, engine = failed_for_good(tmp_path, max_retries=0)
    assert retryable_keys(engine, repo, RUN, KEYS, max_retries=2) == ["SMT-62"]


def test_an_attempt_a_person_added_makes_it_retryable_at_the_same_limit(tmp_path):
    repo, engine = failed_for_good(tmp_path, max_retries=0)
    assert retryable_keys(engine, repo, RUN, KEYS, max_retries=0) == []
    extra_attempts.grant(run_directory(repo, RUN), "SMT-62")
    assert retryable_keys(engine, repo, RUN, KEYS, max_retries=0) == ["SMT-62"]


def test_the_task_that_used_all_its_attempts_is_named_with_its_last_number(tmp_path):
    repo, engine = failed_for_good(tmp_path, max_retries=0)
    assert used_all_attempts(engine, RUN, "SMT-62", 0) == 1
    assert used_all_attempts(engine, RUN, "SMT-62", 2) is None  # attempts left
    assert used_all_attempts(engine, RUN, "SMT-62", 0, extra=1) is None  # one was added
    assert used_all_attempts(engine, RUN, "SMT-63", 0) is None  # never started


def test_the_loop_builds_the_added_attempt_and_the_story_goes_on(tmp_path):
    repo, config, engine = project(tmp_path, max_retries=0)
    rejected = StoryRunner(reviewer_text=[answer_of_reviewer(met=(False,))])
    first = s.run_story(config, RUN, rejected, engine=engine)
    assert first.statuses()["SMT-62"] == "failed" and first.tasks["SMT-62"].attempts == 1
    extra_attempts.grant(run_directory(repo, RUN), "SMT-62")
    again = s.run_story(config, RUN, StoryRunner(), engine=engine)
    assert again.ok and again.tasks["SMT-62"].attempts == 2  # the added one merged
    assert again.statuses() == {"SMT-62": "merged", "SMT-63": "merged"}


def test_the_added_attempt_is_only_one(tmp_path):
    repo, config, engine = project(tmp_path, max_retries=0)
    extra_attempts.grant(run_directory(repo, RUN), "SMT-62")
    both = [answer_of_reviewer(met=(False,)), answer_of_reviewer(met=(False,))]
    result = s.run_story(config, RUN, StoryRunner(reviewer_text=both), engine=engine)
    assert result.tasks["SMT-62"].attempts == 2 and not result.ok
    assert result.tasks["SMT-62"].attention["kind"] == "exhausted"
    assert "all 2" in result.tasks["SMT-62"].attention["issue"]


def test_a_task_that_never_started_is_not_retryable(tmp_path):
    repo, config, engine = project(tmp_path)
    assert retryable_keys(engine, repo, RUN, KEYS, max_retries=2) == []


def test_a_cancelled_task_is_never_retryable(tmp_path):
    repo, engine = failed_for_good(tmp_path, max_retries=0)
    tc.settle(run_directory(repo, RUN), "SMT-62", tc.CANCELLED, "judge", 1)
    assert retryable_keys(engine, repo, RUN, KEYS, max_retries=2) == []
