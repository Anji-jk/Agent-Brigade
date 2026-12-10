"""New sub-tasks for a run that is already built, waiting beside its plan until a person decides.

The plan of the new sub-tasks only is saved as ``addition.json`` in the run's folder, in the same
shape as plan.json. Approve writes its links to Jira, appends its tasks to plan.json (the earlier
tasks stay as they are) and forgets how the last build ended, so the run can be started again:
the story loop skips every task already merged. Discard deletes the file and changes nothing.
"""

from pathlib import Path
from typing import Any

from core.files.atomic import write_json_atomic
from core.runs import run_directory, utc_now
from core.trackers.jira.client import JiraClient
from pipeline.control.process.launch import LAUNCH_FILE
from pipeline.planning.approval import ApprovalError, approve_plan
from pipeline.planning.plan.plan_fields import PlanValidationError
from pipeline.planning.plan.plan_file import (
    PlanFileError,
    load_plan,
    plan_path,
    validate_tasks,
)
from pipeline.planning.plan.story_plan import APPROVED
from pipeline.stages.loop.story_report import FILE as REPORT_FILE

ADDITION_FILE = "addition.json"


def has_addition(project_root: Path, run_id: str) -> bool:
    return plan_path(project_root, run_id, ADDITION_FILE).is_file()


def load_addition(project_root: Path, run_id: str) -> dict[str, Any]:
    return load_plan(project_root, run_id, ADDITION_FILE)


def discard_addition(project_root: Path, run_id: str) -> None:
    plan_path(project_root, run_id, ADDITION_FILE).unlink(missing_ok=True)


def renumber(tasks: list[dict[str, Any]], after: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """`tasks` with ids that follow the last id of `after`; their dependencies follow along."""
    last = max((int(task["id"][1:]) for task in after), default=0)
    ids = {task["id"]: f"T{last + number}" for number, task in enumerate(tasks, 1)}
    return [
        {
            **task,
            "id": ids[task["id"]],
            "depends_on": [ids[one] for one in task["depends_on"]],
            "dependency_reasons": {
                ids[one]: reason for one, reason in (task.get("dependency_reasons") or {}).items()
            },
        }
        for task in tasks
    ]


def _both(plan: dict, added: dict, block: str, name: str) -> list:
    return [*((plan.get(block) or {}).get(name) or []), *((added.get(block) or {}).get(name) or [])]


def merged_plan(plan: dict[str, Any], added: dict[str, Any]) -> dict[str, Any]:
    """plan.json with the addition's tasks, links, evidence and commands."""
    tasks = [*plan["tasks"], *added["tasks"]]
    record = {**plan, "tasks": validate_tasks(tasks), "commands": added["commands"]}
    approval, new = plan["approval"], added["approval"]
    record["approval"] = {
        **approval,
        "approved_at": new.get("approved_at"),
        **{
            name: _both(plan, added, "approval", name)
            for name in ("jira_links", "written", "already_in_jira")
        },
    }
    for block, names in (("context_report", ("tasks", "read")), ("review", ("reviews",))):
        if plan.get(block) and added.get(block):
            record[block] = {**plan[block], **{n: _both(plan, added, block, n) for n in names}}
    budget = added["config"].get("budget_usd")
    if budget is not None:
        record["config"] = {
            **plan["config"],
            "budget_usd": (plan["config"].get("budget_usd") or 0) + budget,
        }
    record["additions"] = [
        *(plan.get("additions") or []),
        {
            "approved_at": new.get("approved_at"),
            "tasks": [task["jira_key"] for task in added["tasks"]],
            "summary": added.get("summary"),
            "planner": added.get("planner"),
            "plan_reviewer": added.get("plan_reviewer"),
        },
    ]
    return record


def approve_addition(
    project_root: Path, run_id: str, client: JiraClient, space: str | None = None
) -> None:
    """Write the new links to Jira and append the new tasks to the run's plan."""
    try:
        added = load_addition(project_root, run_id)
        if (added.get("approval") or {}).get("status") != APPROVED:  # else: a stop after Jira
            added = approve_plan(project_root, run_id, client, space, ADDITION_FILE)
        plan = load_plan(project_root, run_id)
        planned = {task.get("jira_key") for task in plan["tasks"]}
        if not planned & {task["jira_key"] for task in added["tasks"]}:  # not appended yet
            write_json_atomic(plan_path(project_root, run_id), merged_plan(plan, added))
    except (PlanFileError, PlanValidationError) as exc:
        raise ApprovalError(str(exc)) from None
    folder = run_directory(project_root, run_id)
    for name in (REPORT_FILE, LAUNCH_FILE):  # how the last build ended no longer holds
        (folder / name).unlink(missing_ok=True)
    discard_addition(project_root, run_id)


def stamp(record: dict[str, Any]) -> dict[str, Any]:
    """The addition's config says what it is, for the page."""
    record["config"] = {**record["config"], "addition": True, "added_at": utc_now()}
    return record
