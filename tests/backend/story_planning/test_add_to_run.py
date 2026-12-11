"""New sub-tasks of a built story are added to its run: same run id, same story branch."""

import json
import subprocess

import pytest
from fastapi.testclient import TestClient

from core.db import get_session
from core.db.repositories import story_runs
from pipeline.planning.plan.plan_file import load_plan
from pipeline.stages.loop.story_report import FILE as REPORT_FILE
from tests.backend.story_planning.test_plan_again import (
    add_subtask,
    approved,
    make_branch,
    mark_merged,
    story_of,
)
from tests.backend.story_planning.test_planning_api import make_world, plan
from tests.pipeline.planning.planning_setup import GOOD
from tests.pipeline.planning.story_samples import entry, report_task

NEW = json.dumps(
    {
        "summary": "One more piece.",
        "tasks": [entry("SMT-61", files=["backend/export/more.py"])],
        "context_report": {
            "understanding": {"summary": "More.", "assumptions": [], "other_names": []},
            "guide_gaps": [],
            "read": ["CLAUDE.md", "README.md"],
            "tasks": [report_task("SMT-61", 1, ["backend/export/more.py"])],
        },
    }
)
AGREED = json.dumps(
    {
        "summary": "Checked.",
        "read": [],
        "reviews": [{"key": "SMT-61", "objections": []}],
        "plan_objections": [],
        "guide_gaps": [],
    }
)


@pytest.fixture
def world(tmp_path):
    """A run whose work is merged on its story branch, and one new sub-task, SMT-61."""
    app, repo, config, jira, claude = make_world(tmp_path, GOOD, NEW, NEW)
    with TestClient(app) as client:
        assert client.post("/api/tracker/sync").status_code == 200
        run_id = approved(client)
        make_branch(repo, mark_merged(app, run_id))
        for key in ("SMT-57", "SMT-58", "SMT-59"):  # built: Jira shows them in review
            jira.issues[key]["fields"]["status"]["name"] = "In Review"
        add_subtask(client, jira)
        claude.reviews = [AGREED, AGREED]
        yield client, app, repo, run_id, claude


def get_run(client, run_id):
    return client.get(f"/api/runs/{run_id}").json()


def keys(record):
    return [task["jira_key"] for task in record["tasks"]]


def test_the_checks_pass_without_checking_out_the_story_branch(world):
    client, _, _, run_id, _ = world
    checks = client.post("/api/stories/SMT-56/checks").json()
    assert checks["ready"], checks["text"]
    assert checks["base_branch"] == f"agent/{run_id}"


def test_with_the_story_branch_gone_a_new_run_plans_only_the_new_sub_task(world):
    client, _, repo, run_id, _ = world
    subprocess.run(["git", "branch", "-D", f"agent/{run_id}"], cwd=repo, check=True)
    second = plan(client)["run_id"]
    assert second != run_id
    out = get_run(client, second)
    assert out["status"] == "waiting", out["error"]
    assert keys(out["plan"]) == ["SMT-61"]
    assert out["plan"]["config"]["base_ref"] == "main"


def test_planning_keeps_the_run_id_and_plans_only_the_new_sub_task(world):
    client, _, repo, run_id, _ = world
    before = load_plan(repo, run_id)
    assert plan(client)["run_id"] == run_id
    out = get_run(client, run_id)
    assert out["status"] == "waiting", out["error"]
    assert keys(out["plan"]) == ["SMT-61"]
    assert out["plan"]["tasks"][0]["id"] == "T4"  # numbered after the run's last task
    assert out["plan"]["config"]["addition"] is True
    assert load_plan(repo, run_id) == before  # nothing changes before approval
    assert len(client.get("/api/stories/SMT-56/runs").json()) == 1


def test_the_approved_plan_is_still_given_while_new_tasks_wait(world):
    client, _, repo, run_id, _ = world
    before = load_plan(repo, run_id)
    assert get_run(client, run_id)["earlier_plan"] is None
    plan(client)
    out = get_run(client, run_id)
    assert out["earlier_plan"] == before
    assert set(out["run_as"]) == {"T1", "T2", "T3", "T4"}  # sizes for both plans' tasks
    client.post(f"/api/runs/{run_id}/approve")
    assert get_run(client, run_id)["earlier_plan"] is None  # one plan again


def test_approving_appends_the_task_and_lets_the_run_start_again(world):
    client, _, repo, run_id, _ = world
    before = load_plan(repo, run_id)
    folder = repo / ".agent-brigade" / "runs" / run_id
    (folder / REPORT_FILE).write_text('{"ok": true}', encoding="utf-8")
    (folder / "launch.json").write_text('{"pid": 1}', encoding="utf-8")
    plan(client)
    response = client.post(f"/api/runs/{run_id}/approve")
    assert response.status_code == 200, response.text
    assert response.json()["status"] == "approved"
    after = load_plan(repo, run_id)
    assert keys(after) == ["SMT-57", "SMT-58", "SMT-59", "SMT-61"]
    assert after["tasks"][:3] == before["tasks"]
    assert after["config"]["base_commit"] == before["config"]["base_commit"]
    assert after["approval"]["status"] == "approved"
    assert [a["tasks"] for a in after["additions"]] == [["SMT-61"]]
    assert after["additions"][0]["summary"] == "One more piece."
    assert not (folder / "addition.json").exists()
    assert not (folder / REPORT_FILE).exists()  # the build is not "finished" any more
    assert not (folder / "launch.json").exists()
    assert story_of(client)["plan_again"]["can"] is False


def test_discarding_leaves_the_run_as_it_was(world):
    client, _, repo, run_id, _ = world
    before = load_plan(repo, run_id)
    plan(client)
    response = client.post(f"/api/runs/{run_id}/discard")
    assert response.status_code == 200, response.text
    assert response.json()["status"] == "approved"
    assert keys(response.json()["plan"]) == keys(before)
    assert load_plan(repo, run_id) == before
    assert story_of(client)["plan_again"]["can"] is True


def test_only_waiting_new_tasks_can_be_discarded(world):
    client, _, _, run_id, _ = world
    assert client.post(f"/api/runs/{run_id}/discard").status_code == 409


def test_a_failed_planning_leaves_the_run_approved_and_says_why(world):
    client, _, repo, run_id, claude = world
    claude.answers[:] = ["no JSON here"] * 5
    before = load_plan(repo, run_id)
    plan(client)
    out = get_run(client, run_id)
    assert out["status"] == "approved" and out["error"]
    assert load_plan(repo, run_id) == before


def test_replanning_the_new_tasks_stays_in_the_same_run(world):
    client, _, repo, run_id, _ = world
    plan(client)
    response = client.post(f"/api/runs/{run_id}/replan", json={"changes": "Smaller."})
    assert response.status_code == 202, response.text
    assert response.json()["run_id"] == run_id
    out = get_run(client, run_id)
    assert out["status"] == "waiting", out["error"]
    assert keys(out["plan"]) == ["SMT-61"]


def test_a_server_stop_while_adding_leaves_the_run_approved(world):
    _, app, _, run_id, _ = world
    with get_session(app.state.engine) as session:
        story_runs.run_by_id(session, run_id).status = story_runs.PLANNING
    app.state.planning.recover()
    with get_session(app.state.engine) as session:
        assert story_runs.run_by_id(session, run_id).status == story_runs.APPROVED
