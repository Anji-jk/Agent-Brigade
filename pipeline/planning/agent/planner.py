"""Plan one story with the read-only Planner agent and save the checked plan.

    readiness checks -> Planner -> code checks -> Plan Reviewer -> plan.json

Both agents only read the project (Read, Grep, Glob). The loop between them is in
review_loop.py. A plan may carry a budget for the whole story (planning and building), and a
re-plan (replan.py) passes the previous plan and the changes a person asked for. No tracker call,
database or Git write happens here: the branch agent/<run_id> is only named.
"""

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from core.runs import new_run_id, run_directory, validate_run_id
from core.settings import Settings
from core.trackers.contract import SetupReport
from core.trackers.models import Story
from pipeline.planning.agent.agent_conversation import PlanningError
from pipeline.planning.agent.planner_limits import planner_limits
from pipeline.planning.agent.planner_prompt import planner_prompt
from pipeline.planning.agent.planner_session import AGENT, REPO_ROOT
from pipeline.planning.agent.review_loop import Facts, Outcome, plan_and_review
from pipeline.planning.plan.plan_fields import PlanValidationError
from pipeline.planning.plan.plan_file import PLAN_FILE_NAME, load_plan, plan_path, save_plan
from pipeline.planning.plan.story_plan import WAITING
from pipeline.planning.plan.story_tasks import jira_tasks
from pipeline.planning.ready.readiness import StoryCheck, run_checks
from pipeline.runner.agent_file import agent_header
from pipeline.runner.agent_types import AgentRunner
from pipeline.workspace.vcs.git import (
    GitError,
    commit_of,
    repository_root,
    tracked_files,
    validate_base_ref,
)

__all__ = ["REPO_ROOT", "NotReady", "PlanResult", "PlanningError", "plan_story"]


class NotReady(PlanningError):
    """A readiness check failed, so the Planner was not started."""

    def __init__(self, checks: StoryCheck) -> None:
        super().__init__(f"{len(checks.failed)} readiness check(s) failed.")
        self.checks = checks


@dataclass(frozen=True)
class PlanResult:
    run_id: str
    path: Path
    record: dict[str, Any]
    checks: StoryCheck


def docs_folder(root: Path, configured: str) -> str:
    """The docs folder the plan may point at: the configured one, if the project has it."""
    return configured if configured and (root / configured).is_dir() else ""


def check_budget(budget: float | None) -> float | None:
    """The story budget in dollars, or None when none was set."""
    if budget is None:
        return None
    if isinstance(budget, bool) or not isinstance(budget, (int, float)):
        raise PlanningError("The budget must be a number of dollars.")
    if not math.isfinite(budget) or budget <= 0:
        raise PlanningError("The budget must be more than $0.")
    return float(budget)


def plan_record(story: Story, outcome: Outcome, config: dict) -> dict[str, Any]:
    """plan.json's content, in Agent Lab's schema_version 2 shape."""
    checked = outcome.plan
    item, epic = story.story, story.epic
    return {
        "source": {
            "kind": "jira",
            "key": item.key,
            "url": item.url,
            "epic": {"key": epic.key, "summary": epic.summary} if epic else None,
        },
        "issue": {"key": item.key, "title": item.summary, "url": item.url},
        "config": config,
        "summary": checked["summary"],
        "commands": checked["commands"],
        "tasks": checked["tasks"],
        "skipped_subtasks": [{"key": s.key, "status": s.status} for s in story.subtasks if s.done],
        "orchestrator_notes": checked["notes"],
        "approval": {"status": WAITING, "jira_links": checked["jira_links"]},
        "context_report": checked["context_report"],
        "review": outcome.review,
        "planner": outcome.planner,
        "plan_reviewer": outcome.reviewer,
    }


def plan_story(
    story: Story,
    settings: Settings,
    runner: AgentRunner,
    *,
    run_id: str | None = None,
    budget: float | None = None,
    previous: dict[str, Any] | None = None,
    changes: str | None = None,
    setup: SetupReport | None = None,
    into: Path | None = None,
    name: str = PLAN_FILE_NAME,
) -> PlanResult:
    """Check, plan and save one story. PlanningError (or NotReady) says why it stopped.

    `budget` is the most the whole story may spend, planning and building together; it is
    written into the plan and lowers this run's own spending limit if it is smaller.
    `previous` and `changes` make this a re-plan; replan.py is the way to ask for one.
    `setup` is the tracker's setup report: a tracker that is not set up stops planning.
    `into` and `name` save the plan in another project folder or file than the one that is read
    (add_tasks.py reads a story worktree and saves beside the run's plan).
    """
    budget = check_budget(budget)
    try:
        jira_tasks(story)
    except PlanValidationError as exc:
        raise PlanningError(str(exc)) from None
    checks = run_checks(story, settings, setup)
    if not checks.ready:
        raise NotReady(checks)
    try:
        if settings.project_path is None:
            raise PlanningError("A project folder must be configured before planning.")
        root = repository_root(settings.project_path)
        base = validate_base_ref(settings.base_branch)
        run_id = (
            validate_run_id(run_id)
            if run_id
            else new_run_id(
                story.story.key, lambda candidate: run_directory(root, candidate).exists()
            )
        )
        store = into or root
        if plan_path(store, run_id, name).exists():
            raise PlanningError(f"A plan already exists for run {run_id}.")
        docs = docs_folder(root, settings.docs_dir)
        files = tracked_files(root)
        prompt = planner_prompt(
            story,
            project_root=root,
            base_branch=base,
            docs_dir=docs,
            files=files,
            budget=budget,
            previous=previous,
            changes=changes,
        )
        money = planner_limits().money_for(budget)
        events = settings.data_dir / "planning" / run_id
        facts = Facts(story, root, base, docs, files, events)
        outcome = plan_and_review(facts, runner, prompt, money)
        config = {
            "base_ref": base,
            "base_commit": commit_of(root, base),
            "model": agent_header(REPO_ROOT, AGENT).get("model"),
            "timeout_seconds": planner_limits().timeout_seconds,
            "run_id": run_id,
            "branch": f"agent/{run_id}",
            "worktree_path": None,
            "docs_dir": docs or None,
            "budget_usd": budget,
            "replan": (
                {"from_run": previous["run_id"], "changes": (changes or "").strip()}
                if previous
                else None
            ),
        }
        save_plan(store, run_id, plan_record(story, outcome, config), name)
    except GitError as exc:
        raise PlanningError(str(exc)) from None
    saved = load_plan(store, run_id, name)
    return PlanResult(run_id, plan_path(store, run_id, name), saved, checks)
