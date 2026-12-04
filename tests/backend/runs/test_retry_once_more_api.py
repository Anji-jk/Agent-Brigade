"""Retry once more over HTTP: a task that failed every attempt it was allowed gets one more."""

import json

from fastapi.testclient import TestClient

from backend.main import create_app
from core.db import get_session
from core.db.models import StoryRun
from core.runs import run_directory
from pipeline.control.process import launch as lc
from pipeline.control.signals import extra_attempts, guidance
from pipeline.stages.loop import story_loop
from tests.backend.runs.test_task_continue_api import OURS, PID, Launcher, Processes
from tests.pipeline.stages.loop.test_story_loop import StoryRunner, project
from tests.pipeline.stages.stage_setup import RUN
from tests.pipeline.stages.team_setup import answer_of_reviewer

REJECTED = [answer_of_reviewer(met=(False,))]  # the Reviewer fails the first attempt


def world(tmp_path, retries_now=0, processes=None):
    """A run whose first task failed its only attempt (no retries when it ran), and a page's
    server started with `retries_now` retries allowed."""
    repo, config, engine = project(tmp_path, max_retries=0)
    config = config.model_copy(update={"data_dir": tmp_path})
    story_loop.run_story(config, RUN, StoryRunner(reviewer_text=REJECTED), engine=engine)
    launcher = Launcher()
    later = config.model_copy(update={"max_retries": retries_now})
    app = create_app(later, loop_launcher=launcher, command_line=processes or Processes())
    return repo, config, engine, app, launcher


def retry(client, key="SMT-62", message=None):
    body = None if message is None else {"message": message}
    return client.post(f"/api/runs/{RUN}/tasks/{key}/retry", json=body)


def attention_of(client, key="SMT-62"):
    tasks = client.get(f"/api/runs/{RUN}/progress").json()["tasks"]
    return next(t for t in tasks if t["key"] == key)["attention"]


def test_progress_shows_a_task_with_no_attempts_left_so_the_page_can_offer_one_more(tmp_path):
    *_, app, _ = world(tmp_path)
    with TestClient(app) as client:
        found = attention_of(client)
    assert found["kind"] == "exhausted" and "all 1" in found["issue"]
    assert "Retry once more" in found["suggested_fix"]


def test_it_adds_one_attempt_and_starts_a_loop(tmp_path):
    repo, _, _, app, launcher = world(tmp_path)
    with TestClient(app) as client:
        reply = retry(client)
    assert reply.status_code == 200
    body = reply.json()
    assert body["continuing"] == ["SMT-62"] and body["loop_started"] is True
    assert "attempt: 2" in body["detail"]
    assert launcher.calls == [RUN]
    assert extra_attempts.read(run_directory(repo, RUN), "SMT-62") == 1


def test_the_instruction_is_kept_for_the_new_attempt(tmp_path):
    repo, _, _, app, _ = world(tmp_path)
    with TestClient(app) as client:
        assert retry(client, message="  Record the saved id.  ").status_code == 200
    assert guidance.read(run_directory(repo, RUN), "SMT-62", 2) == "Record the saved id."


def test_the_real_loop_builds_the_new_attempt_and_tells_the_builder(tmp_path):
    repo, config, engine, app, _ = world(tmp_path)
    with TestClient(app) as client:
        assert retry(client, message="Record the saved id.").status_code == 200
    runner = StoryRunner()
    result = story_loop.run_story(config, RUN, runner, engine=engine)  # still max_retries=0
    assert result.ok and result.tasks["SMT-62"].attempts == 2
    first = runner.of("builder")[0].prompt
    assert "Record the saved id." in first and "fail" in first.lower()  # and what failed before


def test_the_task_goes_back_to_failed_when_the_added_attempt_fails_too(tmp_path):
    repo, config, engine, app, _ = world(tmp_path)
    with TestClient(app) as client:
        retry(client)
        story_loop.run_story(config, RUN, StoryRunner(reviewer_text=REJECTED * 2), engine=engine)
        found = attention_of(client)
        assert found["kind"] == "exhausted" and "all 2" in found["issue"]
        assert retry(client).status_code == 200  # a person may add another
    assert extra_attempts.read(run_directory(repo, RUN), "SMT-62") == 2


def test_a_task_with_attempts_left_is_refused(tmp_path):
    repo, _, _, app, launcher = world(tmp_path, retries_now=2)
    with TestClient(app) as client:
        reply = retry(client)
    assert reply.status_code == 409 and "attempts left" in reply.json()["detail"]
    assert launcher.calls == [] and extra_attempts.read(run_directory(repo, RUN), "SMT-62") == 0


def test_a_task_that_did_not_fail_is_refused(tmp_path):
    repo, _, _, app, launcher = world(tmp_path)
    report = run_directory(repo, RUN) / "story-report.json"
    data = json.loads(report.read_text(encoding="utf-8"))
    data["tasks"]["SMT-62"]["status"] = "needs_person"
    report.write_text(json.dumps(data), encoding="utf-8")
    with TestClient(app) as client:
        reply = retry(client)
    assert reply.status_code == 409 and "not Failed" in reply.json()["detail"]
    assert launcher.calls == []


def test_a_running_loop_is_not_asked_to_retry(tmp_path):
    processes = Processes()
    repo, _, _, app, launcher = world(tmp_path, processes=processes)
    lc.write_launch(run_directory(repo, RUN), lc.Launch(PID, ["py"], "t"))
    processes.running[PID] = OURS
    with TestClient(app) as client:
        reply = retry(client)
    assert reply.status_code == 409 and "still going" in reply.json()["detail"]
    assert launcher.calls == []


def test_a_used_up_budget_refuses_it(tmp_path):
    repo, _, engine, app, launcher = world(tmp_path)
    with get_session(engine) as session:
        for row in session.query(StoryRun).filter(StoryRun.run_id == RUN):
            row.budget = 0.01
    with TestClient(app) as client:
        reply = retry(client)
    assert reply.status_code == 409 and "budget" in reply.json()["detail"].lower()
    assert launcher.calls == []


def test_a_task_that_is_not_in_the_plan_is_not_found(tmp_path):
    *_, app, _ = world(tmp_path)
    with TestClient(app) as client:
        assert retry(client, "SMT-99").status_code == 404


def test_an_instruction_that_is_too_long_is_refused(tmp_path):
    *_, app, _ = world(tmp_path)
    with TestClient(app) as client:
        assert retry(client, message="x" * 2001).status_code == 422
