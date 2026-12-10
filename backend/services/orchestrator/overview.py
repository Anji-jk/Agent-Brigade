"""What the runs of one project add up to: the Orchestrator's Overview tab.

Reading only. A project whose folder cannot be opened still has its rows, from the database alone.

The sums come from the database (core.db.repositories.overview_rows). Two small reads of files
sit on top, both with a fallback: a run's planned task count from its plan.json (a plan lists
tasks the loop never reached; the file is read once and the count kept), and, for a run the
database shows unfinished, whether its loop is still alive (build_state). The page asks every
few seconds, so no process is looked at: a loop is alive when its heartbeat is fresh.
"""

from pathlib import Path

from sqlalchemy import Engine
from sqlalchemy.orm import Session

from backend.schemas.overview import (
    CostOut,
    GroupOut,
    OverviewOut,
    RunPageOut,
    RunRowOut,
    RunsOut,
    TasksOut,
    TimeOut,
    TokensOut,
)
from backend.services.common.planning_types import PlanningServiceError
from backend.services.common.run_lookup import project_root
from core.db import get_session
from core.db.models import Project, StoryRun
from core.db.repositories import overview_rows as rows
from core.project_settings import find_project, settings_for
from core.runs import run_directory
from core.settings import Settings
from pipeline.control.process import state
from pipeline.planning.plan.plan_file import PlanFileError, load_plan, plan_path

FINISHED, RUNNING, STOPPED, FAILED, INTERRUPTED = (
    "finished",
    "running",
    "stopped",
    "failed",
    "interrupted",
)
# (project, run id) -> (when its plan file last changed, tasks in it), once read
_PLANNED: dict[tuple[Path, str], tuple[int, int]] = {}


def _no_process(_pid: int) -> None:
    return None


def planned_tasks(root: Path | None, run_id: str) -> int | None:
    """How many tasks the run's plan lists; None when the plan file cannot be read."""
    if root is None:
        return None
    try:
        changed = plan_path(root, run_id).stat().st_mtime_ns
        known = _PLANNED.get((root, run_id))
        if known is None or known[0] != changed:  # new sub-tasks may have been added
            known = _PLANNED[(root, run_id)] = (changed, len(load_plan(root, run_id)["tasks"]))
    except (OSError, ValueError, PlanFileError, KeyError, TypeError):
        return None
    return known[1]


def run_state(root: Path | None, run_id: str, usage: rows.RunUsage, planned: int) -> str:
    if planned and usage.merged >= planned:
        return FINISHED
    if root is not None:
        built = state.build_state(run_directory(root, run_id), run_id, _no_process, quick=True)
        if built in (state.RUNNING, state.INTERRUPTED, state.FINISHED):
            return built
    return FAILED if usage.statuses.get("error") else STOPPED


def _seconds(usage: rows.RunUsage) -> int:
    if usage.first_start is None or usage.last_end is None:
        return 0
    return max(0, int((usage.last_end - usage.first_start).total_seconds()))


def _group(one: rows.AgentGroup) -> GroupOut:
    return GroupOut(**one.__dict__)


def _folder(base: Settings, project: Project) -> Path | None:
    try:
        return project_root(settings_for(base, project))
    except PlanningServiceError:
        return None


class OverviewService:
    def __init__(self, settings: Settings, engine: Engine) -> None:
        self._settings = settings
        self._engine = engine

    def _chosen(self, session: Session, project_id: int | None) -> tuple[int, Path | None]:
        """The project asked for (the only one when none is), and its repository folder."""
        found = find_project(session, self._settings, project_id)
        return found.id, _folder(self._settings, found)

    def overview(self, project_id: int | None = None) -> OverviewOut:
        with get_session(self._engine) as session:
            pid, root = self._chosen(session, project_id)
            runs = rows.build_runs(session, pid)
            usage = rows.usage_by_run(session, pid)
            planning = rows.planning_totals(session, pid)
            approved = rows.stories_approved(session, pid)
            roles = [_group(g) for g in rows.agents_grouped(session, pid, by_model=False)]
            models = [_group(g) for g in rows.agents_grouped(session, pid, by_model=True)]
            table = [self._row(root, run, title, usage[run.id]) for run, title in runs]
        return self._put_together(table, usage, planning, roles, models, approved)

    def run_page(self, page: int, size: int, project_id: int | None = None) -> RunPageOut:
        """One page of the runs, newest first; only this page's rows are built."""
        with get_session(self._engine) as session:
            pid, root = self._chosen(session, project_id)
            runs = rows.build_runs(session, pid)
            usage = rows.usage_by_run(session, pid) if runs else {}
            pages = max(1, -(-len(runs) // size))
            page = min(page, pages - 1)
            chosen = runs[page * size : (page + 1) * size]
            items = [self._row(root, run, title, usage[run.id]) for run, title in chosen]
        return RunPageOut(total=len(runs), page=page, pages=pages, size=size, items=items)

    @staticmethod
    def _row(root: Path | None, run: StoryRun, title: str | None, use: rows.RunUsage) -> RunRowOut:
        from_plan = planned_tasks(root, run.run_id or "")
        planned = use.tasks if from_plan is None else from_plan
        return RunRowOut(
            run_id=run.run_id or "",
            story_key=run.story_key,
            title=title,
            state=run_state(root, run.run_id or "", use, planned),
            tasks_merged=use.merged,
            tasks_planned=planned,
            planned_from="database" if from_plan is None else "plan",
            attempts=use.attempts,
            input_tokens=use.input_tokens + (run.plan_input_tokens or 0),
            output_tokens=use.output_tokens + (run.plan_output_tokens or 0),
            cost=use.cost + (run.cost or 0.0),
            wall_clock_seconds=_seconds(use),
            started_at=run.started_at,
        )

    @staticmethod
    def _put_together(
        table: list[RunRowOut],
        usage: dict[int, rows.RunUsage],
        planning: rows.PlanningTotals,
        roles: list[GroupOut],
        models: list[GroupOut],
        approved: int,
    ) -> OverviewOut:
        every = list(usage.values())
        by_state: dict[str, int] = {}
        newest: dict[
            str, str
        ] = {}  # story key -> the state of its newest run (the list is newest first)
        for one in table:
            by_state[one.state] = by_state.get(one.state, 0) + 1
            newest.setdefault(one.story_key, one.state)
        build = sum(u.cost for u in every)
        if planning.plans:
            roles.append(
                GroupOut(
                    name="planner",
                    runs=planning.plans,
                    cost=planning.cost,
                    input_tokens=planning.input_tokens,
                    output_tokens=planning.output_tokens,
                )
            )
        return OverviewOut(
            runs=RunsOut(
                total=len(table),
                stories_approved=approved,
                by_state=by_state,
                stories=len(newest),
                stories_complete=sum(1 for s in newest.values() if s == FINISHED),
                stories_active=sum(1 for s in newest.values() if s == RUNNING),
            ),
            tasks=TasksOut(
                planned=sum(one.tasks_planned for one in table),
                merged=sum(u.merged for u in every),
                attempts=sum(u.attempts for u in every),
                retries=sum(max(0, u.attempts - u.tasks_tried) for u in every),
            ),
            cost=CostOut(build=build, planning=planning.cost, total=build + planning.cost),
            tokens=TokensOut(
                input=sum(u.input_tokens for u in every) + planning.input_tokens,
                output=sum(u.output_tokens for u in every) + planning.output_tokens,
                cache=sum(u.cache_tokens for u in every) + planning.cache_tokens,
                planning_plans=planning.plans,
                planning_recorded=planning.recorded,
            ),
            time=TimeOut(
                wall_clock_seconds=sum(one.wall_clock_seconds for one in table),
                agent_seconds=sum(u.agent_seconds for u in every),
                planning_seconds=planning.seconds,
            ),
            by_role=sorted(roles, key=lambda g: (-g.cost, g.name)),
            by_model=models,
        )
