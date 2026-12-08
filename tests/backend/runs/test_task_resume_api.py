"""Resume over HTTP: a task that needs a person goes on, with the person's instruction."""

import json

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from core.runs import run_directory
from pipeline.control.process import launch as lc
from pipeline.control.signals import continue_request as cont
from pipeline.control.signals import guidance
from pipeline.stages.attempt import checkpoint
from pipeline.stages.loop import story_loop
from pipeline.workspace.vcs import layout
from pipeline.workspace.vcs.worktrees import remove_worktree
from tests.backend.runs.test_task_continue_api import OURS, PID, Launcher, Processes
from tests.pipeline.stages.loop.test_story_loop import StoryRunner, project
from tests.pipeline.stages.stage_setup import RUN

REVIEWER_EDITS = {"src/a.py": "x = 99\n"}  # a Reviewer that edits files: the attempt needs review


@pytest.fixture
def world(tmp_path):
    repo, config, engine = project(tmp_path, depends=False)
    config = config.model_copy(update={"data_dir": tmp_path})
    launcher, processes = Launcher(), Processes()
    app = create_app(config, loop_launcher=launcher, command_line=processes)
    with TestClient(app) as client:
        yield repo, config, engine, client, launcher, processes


def needing_a_person(world):
    """A loop ended with SMT-62 waiting for a person (its attempt needs review)."""
    repo, config, engine, *_ = world
    story_loop.run_story(config, RUN, StoryRunner(reviewer=REVIEWER_EDITS), engine=engine)
    return run_directory(repo, RUN)


def resume(client, key="SMT-62", message=None):
    body = None if message is None else {"message": message}
    return client.post(f"/api/runs/{RUN}/tasks/{key}/resume", json=body)


def test_resume_reopens_the_same_attempt_from_the_builder_and_starts_a_loop(world):
    repo, _, _, client, launcher, _ = world
    folder = needing_a_person(world)
    reply = resume(client, message="Fix it.")
    assert reply.status_code == 200
    body = reply.json()
    assert body["continuing"] == ["SMT-62"] and body["loop_started"] is True
    assert "SMT-62 from builder" in body["detail"]
    assert launcher.calls == [RUN] and cont.wanted(folder, "SMT-62") == 1
    assert checkpoint.completed(repo, RUN, "SMT-62", 1) == []  # a verdict would come out the same


def test_the_instruction_is_kept_for_the_attempt_the_builder_goes_on_in(world):
    repo, *_, client, _, _ = world
    folder = needing_a_person(world)
    assert resume(client, message="  Reject empty emails.  ").status_code == 200
    assert guidance.read(folder, "SMT-62", 1) == "Reject empty emails."


@pytest.mark.parametrize("message", [None, "", "   "])
def test_a_task_that_needs_review_is_not_resumed_without_an_instruction(world, message):
    repo, _, _, client, launcher, _ = world
    folder = needing_a_person(world)
    done = checkpoint.completed(repo, RUN, "SMT-62", 1)
    reply = resume(client, message=message)
    assert reply.status_code == 409 and "instruction" in reply.json()["detail"]
    assert launcher.calls == [] and cont.wanted(folder, "SMT-62") is None
    assert checkpoint.completed(repo, RUN, "SMT-62", 1) == done


def test_the_real_loop_then_tells_the_builder_what_the_person_said(world):
    repo, config, engine, client, *_ = world
    needing_a_person(world)
    resume(client, message="Reject empty emails.")
    runner = StoryRunner()
    story_loop.run_story(config, RUN, runner, engine=engine)
    prompts = [r.prompt for r in runner.of("builder")]
    assert prompts and "Reject empty emails." in prompts[0]  # the first Builder it started again


def test_a_task_that_does_not_need_a_person_is_refused(world):
    _, _, _, client, launcher, _ = world
    folder = needing_a_person(world)
    report = folder / "story-report.json"
    data = json.loads(report.read_text(encoding="utf-8"))
    data["tasks"]["SMT-63"]["status"] = "merged"
    report.write_text(json.dumps(data), encoding="utf-8")
    reply = resume(client, "SMT-63")  # merged: it needs nobody
    assert reply.status_code == 409 and "not waiting for a person" in reply.json()["detail"]
    assert launcher.calls == []


def test_a_run_with_no_report_has_nothing_to_resume(world):
    _, _, _, client, launcher, _ = world
    reply = resume(client)
    assert reply.status_code == 409 and "no report" in reply.json()["detail"]
    assert launcher.calls == []


def test_a_running_loop_is_not_asked_to_pick_the_task_up(world):
    repo, _, _, client, launcher, processes = world
    folder = needing_a_person(world)
    lc.write_launch(folder, lc.Launch(PID, ["py"], "t"))
    processes.running[PID] = OURS
    reply = resume(client)
    assert reply.status_code == 409 and "still going" in reply.json()["detail"]
    assert launcher.calls == [] and cont.wanted(folder, "SMT-62") is None


def test_a_task_that_is_not_in_the_plan_is_not_found(world):
    _, _, _, client, *_ = world
    needing_a_person(world)
    assert resume(client, "SMT-99").status_code == 404


def test_a_worktree_that_is_gone_is_said_plainly(world):
    repo, config, _, client, *_ = world
    needing_a_person(world)
    remove_worktree(
        repo, layout.attempt_worktree(config.worktrees_dir, RUN, "SMT-62", 1), discard_changes=True
    )
    reply = resume(client, message="Fix it.")
    assert reply.status_code == 409 and "cannot be continued" in reply.json()["detail"]


def test_an_instruction_that_is_too_long_is_refused(world):
    _, _, _, client, *_ = world
    needing_a_person(world)
    assert resume(client, message="x" * 2001).status_code == 422


def test_the_report_names_the_kind_the_page_shows_and_resume_still_starts_a_loop(world):
    repo, config, _, client, launcher, _ = world
    folder = needing_a_person(world)
    report = folder / "story-report.json"
    data = json.loads(report.read_text(encoding="utf-8"))
    assert data["tasks"]["SMT-62"]["attention"]["kind"] == "code"
    assert resume(client, message="Fix it.").status_code == 200 and launcher.calls == [RUN]


def attention_of(client, key="SMT-62"):
    tasks = client.get(f"/api/runs/{RUN}/progress").json()["tasks"]
    return next(t for t in tasks if t["key"] == key)["attention"]


def test_progress_shows_why_a_task_waits_for_a_person(world):
    _, _, _, client, *_ = world
    assert attention_of(client) is None  # nothing has run yet
    needing_a_person(world)
    found = attention_of(client)
    assert found["kind"] == "code" and "Attempt 1" in found["issue"]
    assert "instruction" in found["suggested_fix"]


def test_progress_stops_showing_it_once_the_task_is_resumed(world):
    _, _, _, client, *_ = world
    needing_a_person(world)
    resume(client, message="Fix it.")
    assert attention_of(client) is None


def old_report(world, detail):
    folder = needing_a_person(world)
    report = folder / "story-report.json"
    data = json.loads(report.read_text(encoding="utf-8"))
    data["tasks"]["SMT-62"].pop("attention")  # a report written before the cause was recorded
    data["tasks"]["SMT-62"]["detail"] = detail
    report.write_text(json.dumps(data), encoding="utf-8")


def test_an_old_report_is_read_back_into_the_right_kind(world):
    _, _, _, client, *_ = world
    old_report(world, "PrepareError: The branch x already exists.")
    found = attention_of(client)
    assert found["kind"] == "setup" and "already exists" in found["issue"]
    assert "Continue" in found["suggested_fix"]


def test_an_old_report_that_names_nothing_known_still_says_something(world):
    _, _, _, client, *_ = world
    old_report(world, "something odd happened")
    found = attention_of(client)
    assert found["kind"] == "unknown" and "something odd" in found["issue"]
    assert found["suggested_fix"]
