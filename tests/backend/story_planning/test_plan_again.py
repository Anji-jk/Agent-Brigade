"""Plan again: an approved story that got new sub-tasks, and the branch its new plan builds on."""

import subprocess

import pytest
from fastapi.testclient import TestClient

from backend.services.story_planning import plan_again
from core.db import get_session
from core.db.models import SubTask
from core.db.repositories import story_runs
from tests.backend.story_planning.test_planning_api import make_world, plan
from tests.pipeline.planning.planning_setup import GOOD


@pytest.fixture
def world(tmp_path):
    app, repo, config, jira, claude = make_world(tmp_path, GOOD, GOOD, GOOD)
    with TestClient(app) as client:
        assert client.post("/api/tracker/sync").status_code == 200
        yield client, app, repo, jira


def story_of(client):
    (epic,) = client.get("/api/tracker/tree").json()["epics"]
    (story,) = epic["stories"]
    return story


def approved(client):
    run_id = plan(client)["run_id"]
    assert client.post(f"/api/runs/{run_id}/approve").status_code == 200
    return run_id


def add_subtask(client, jira, key="SMT-61", **extra):
    jira.add(key, "sub-task", "A new piece", "SMT-56", "Acceptance criteria:\n- It works.", **extra)
    assert client.post("/api/tracker/sync").status_code == 200


def mark_merged(app, run_id):
    """The run merged one sub-task into its story branch."""
    with get_session(app.state.engine) as session:
        row = story_runs.run_by_id(session, run_id)
        session.add(
            SubTask(
                project_id=row.project_id,
                story_run_id=row.id,
                key="SMT-57",
                status="done",
                current_stage="merged",
            )
        )
        return row.branch


def make_branch(repo, branch):
    subprocess.run(["git", "branch", branch], cwd=repo, check=True, capture_output=True)


def test_a_story_without_a_plan_cannot_be_planned_again(world):
    client, *_ = world
    assert story_of(client)["plan_again"] == {"can": False, "new_subtasks": 0, "base": None}


def test_an_approved_story_whose_plan_covers_its_sub_tasks_cannot(world):
    client, *_ = world
    approved(client)
    assert story_of(client)["plan_again"] == {"can": False, "new_subtasks": 0, "base": None}


def test_a_plan_waiting_for_approval_is_replanned_not_planned_again(world):
    client, _, _, jira = world
    plan(client)
    add_subtask(client, jira)
    assert story_of(client)["plan_again"]["can"] is False


def test_a_new_sub_task_after_approval_opens_plan_again_on_the_project_base(world):
    client, _, _, jira = world
    approved(client)
    add_subtask(client, jira)
    assert story_of(client)["plan_again"] == {"can": True, "new_subtasks": 1, "base": None}


def test_a_new_sub_task_that_is_already_done_does_not(world):
    client, _, _, jira = world
    approved(client)
    add_subtask(client, jira, status="Done", done=True)
    assert story_of(client)["plan_again"]["can"] is False


def test_merged_work_makes_the_runs_story_branch_the_base(world):
    client, app, repo, jira = world
    run_id = approved(client)
    add_subtask(client, jira)
    make_branch(repo, mark_merged(app, run_id))
    again = story_of(client)["plan_again"]
    assert again == {"can": True, "new_subtasks": 1, "base": f"agent/{run_id}"}
    checks = client.post("/api/stories/SMT-56/checks").json()
    assert checks["base_branch"] == f"agent/{run_id}"


def test_merged_work_on_a_branch_that_is_gone_falls_back_to_the_project_base(world):
    client, app, _, jira = world
    run_id = approved(client)
    add_subtask(client, jira)
    mark_merged(app, run_id)  # no branch is made
    assert story_of(client)["plan_again"] == {"can": True, "new_subtasks": 1, "base": None}


def test_a_running_loop_closes_plan_again(world, monkeypatch):
    client, _, _, jira = world
    approved(client)
    add_subtask(client, jira)
    monkeypatch.setattr(plan_again, "loop_alive", lambda *_: True)
    assert story_of(client)["plan_again"] == {"can": False, "new_subtasks": 1, "base": None}


def test_planning_again_is_accepted_for_an_approved_story(world):
    client, _, _, jira = world
    first = approved(client)
    add_subtask(client, jira)
    assert plan(client)["run_id"] != first


def test_decide_counts_only_open_sub_tasks_the_plan_does_not_cover():
    class Item:
        def __init__(self, key, status):
            self.key, self.status = key, status

    items = [Item("A-1", "Done"), Item("A-2", "To Do"), Item("A-3", "to do"), Item("A-4", None)]
    one = plan_again.decide(items, "Done", {"A-2"}, False, "agent/x")
    assert one == plan_again.PlanAgain(True, 2, "agent/x")
    assert plan_again.decide(items, "done", {"A-2", "A-3", "A-4"}, False, None).can is False
    assert plan_again.decide(items, "Done", set(), True, None).can is False
