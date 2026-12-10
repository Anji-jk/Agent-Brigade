"""The background half of Plan and Re-plan.

A planning run takes minutes, so the request that starts it only makes the story_runs row
(status planning) and hands a PlanningJob to an executor. run_job then reads the story from
Jira, plans it (pipeline.planning) and writes the outcome on the row: waiting, with the plan
file, branch and cost; or failed, with the reason. A re-plan that succeeds also marks the row
it came from superseded. Nothing here raises: every stop ends as a failed row.

An addition (new sub-tasks for a built run) is planned on that run's own row: waiting when it
worked; when it did not, back to approved (or to waiting, for a re-plan of it) with the reason.
"""

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import Engine

from backend.services.story_planning.plan_again import without
from core.db import get_session
from core.db.models import Project
from core.db.repositories.story_runs import APPROVED, FAILED, SUPERSEDED, WAITING, get_run
from core.project_settings import settings_for
from core.settings import Settings
from core.trackers.errors import TrackerError
from core.trackers.jira.client import JiraClient
from core.trackers.jira.story import read_story
from pipeline.planning.agent.add_tasks import plan_addition
from pipeline.planning.agent.planner import NotReady, PlanningError, PlanResult, plan_story
from pipeline.planning.agent.replan import replan_story
from pipeline.planning.ready.readiness import format_checks
from pipeline.runner.agent_types import AgentRunner

log = logging.getLogger(__name__)
MAX_ERROR_CHARS = 8000


@dataclass(frozen=True)
class PlanningJob:
    project_id: int
    story_key: str
    run_id: str
    budget: float | None
    previous_run_id: str | None = None  # set for a re-plan
    changes: str | None = None
    addition: bool = False  # new sub-tasks for the run `run_id`, which is already built
    leave_out: frozenset[str] = frozenset()  # sub-tasks that are not planned again


@dataclass(frozen=True)
class JobContext:
    settings: Settings
    engine: Engine
    runner: AgentRunner
    client_factory: Callable[[Settings], JiraClient]
    now: Callable[[], datetime]


def _plan(job: PlanningJob, context: JobContext) -> PlanResult:
    with get_session(context.engine) as session:
        settings = settings_for(context.settings, session.get(Project, job.project_id))
    client = context.client_factory(settings)
    try:
        story = read_story(
            client, job.story_key, settings.jira_project_key or None, settings.jira_status_done
        )
    finally:
        client.close()
    story = without(story, job.leave_out)
    if job.addition:
        return plan_addition(
            story,
            settings,
            context.runner,
            job.run_id,
            budget=job.budget,
            changes=job.changes,
        )
    if job.previous_run_id:
        return replan_story(
            story,
            settings,
            context.runner,
            job.previous_run_id,
            job.changes or "",
            budget=job.budget,
            run_id=job.run_id,
        )
    return plan_story(story, settings, context.runner, budget=job.budget, run_id=job.run_id)


def _planning_total(record: dict, name: str) -> float | None:
    """What the Planner and the Plan Reviewer used together; None if neither reported it."""
    values = [(record.get(agent) or {}).get(name) for agent in ("planner", "plan_reviewer")]
    known = [value for value in values if value is not None]
    return sum(known) if known else None


def _record_usage(row, record: dict, add: bool) -> None:
    """What planning used; an addition adds to what the run's earlier planning used."""
    for column, name in (
        ("cost", "total_cost_usd"),
        ("plan_input_tokens", "input_tokens"),
        ("plan_output_tokens", "output_tokens"),
        ("plan_cache_tokens", "cache_tokens"),
        ("plan_seconds", "duration_seconds"),
    ):
        used = _planning_total(record, name)
        before = getattr(row, column) if add else None
        if before is not None:
            used = before + (used or 0)
        setattr(row, column, used)


def _finish(job: PlanningJob, context: JobContext, result: PlanResult | None, error: str) -> None:
    with get_session(context.engine) as session:
        row = get_run(session, job.project_id, job.run_id)
        if row is None:  # deleted by hand while planning: nothing to record on
            return
        row.ended_at = context.now()
        if result is None:
            kept = WAITING if job.changes else APPROVED  # what the run was before
            row.status = kept if job.addition else FAILED
            row.error = error[:MAX_ERROR_CHARS]
            return
        row.status, row.error = WAITING, None
        _record_usage(row, result.record, job.addition)
        if job.addition:
            return  # the run keeps its plan file and branch
        row.plan_file = str(result.path)
        row.branch = result.record["config"]["branch"]
        if job.previous_run_id:
            old = get_run(session, job.project_id, job.previous_run_id)
            if old is not None:
                old.status = SUPERSEDED


def run_job(job: PlanningJob, context: JobContext) -> None:
    """Plan (or re-plan) one story and record how it ended. Runs in a worker thread."""
    result, error = None, ""
    try:
        result = _plan(job, context)
    except NotReady as exc:
        error = format_checks(exc.checks)
    except PlanningError as exc:
        error = str(exc)
    except TrackerError as exc:
        error = f"Could not read {job.story_key} from Jira: {exc}"
    except Exception as exc:  # a worker thread has no one to raise to: keep it on the row
        log.exception("Planning run %s stopped unexpectedly", job.run_id)
        error = f"Planning stopped unexpectedly: {type(exc).__name__}: {exc}"
    _finish(job, context, result, error)
