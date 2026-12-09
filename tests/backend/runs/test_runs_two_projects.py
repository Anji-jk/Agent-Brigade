"""A run of a project other than the one .env names: every run action uses its project."""

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from core.db import get_session
from core.db.models import Project
from core.project_settings import settings_for_run
from core.runs import run_directory
from pipeline.control.signals import task_control as tc
from pipeline.stages.loop import story_loop
from tests.backend.runs.test_task_continue_api import Launcher, Processes
from tests.doubles.projects import add_project
from tests.pipeline.stages.loop.test_story_loop import project
from tests.pipeline.stages.loop.test_story_loop_stop import AskingStory
from tests.pipeline.stages.stage_setup import RUN
from tests.pipeline.workspace.repo import make_repo


@pytest.fixture
def world(tmp_path):
    repo, config, engine = project(tmp_path)  # the project of RUN
    config = config.model_copy(update={"data_dir": tmp_path})
    other = make_repo(tmp_path / "other")
    with get_session(engine) as session:
        # the run was prepared in tmp_path/bw: that is <worktree root>/<key> for this project
        session.get(Project, 1).tracker_key = "bw"
        add_project(session, "Other", other, "OTH")
    # .env names the other project, so anything that reads it looks in the wrong folder
    base = config.model_copy(
        update={"project_path": other, "project_name": "Other", "worktree_root": tmp_path}
    )
    launcher = Launcher()
    app = create_app(base, loop_launcher=launcher, command_line=Processes())
    with TestClient(app) as client:
        yield repo, base, engine, client, launcher


def test_start_uses_the_runs_own_project(world):
    repo, _, _, client, launcher = world
    reply = client.post(f"/api/runs/{RUN}/start")
    assert reply.status_code == 200, reply.text
    assert launcher.calls == [RUN]
    assert (run_directory(repo, RUN) / "launch.json").is_file()


def test_progress_of_a_run_of_the_other_project(world):
    _, _, _, client, _ = world
    reply = client.get(f"/api/runs/{RUN}/progress")
    assert reply.status_code == 200, reply.text
    assert [task["key"] for task in reply.json()["tasks"]] == ["SMT-62", "SMT-63"]


def test_continue_looks_for_the_worktree_under_the_project_key(world, tmp_path):
    repo, base, engine, client, launcher = world
    with get_session(engine) as session:
        own = settings_for_run(session, base, RUN)
    assert own.worktrees_dir == tmp_path / "bw"
    story_loop.run_story(own, RUN, AskingStory(repo, "SMT-62", tc.STOP), engine=engine)
    assert (own.worktrees_dir / RUN).is_dir()

    reply = client.post(f"/api/runs/{RUN}/tasks/SMT-62/continue")
    assert reply.status_code == 200, reply.text
    assert launcher.calls == [RUN]
