"""The Planning use cases: Sync, the board tree, Check, Plan, Re-plan, Approve and the runs.

The planning itself is in pipeline.planning; this service adds what needs the database:
- every planning run is a story_runs row, named by its run id (SMT-56-20261112-a3f9);
- Plan and Re-plan answer at once and plan in the background (planning_jobs.py); the page asks
  for the run's status, so a reload loses nothing. One planning run per story at a time;
- Approve writes the plan's links to the tracker. One approved run per story: approving another plan
  of the story marks the earlier approved one superseded, in its row and in its plan.json;
- new sub-tasks of a built run are added to it, on the same row (planning_additions.py);
- a run left planning when Brigade stopped is marked failed at the next start (recover).
"""

import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import Engine
from sqlalchemy.orm import Session

from backend.services.common.planning_types import (
    STOPPED,
    Conflict,
    Executor,
    NotFound,
    PlanningServiceError,
    RunView,
    run_id_of,
)
from backend.services.common.run_lookup import open_run
from backend.services.story_planning.plan_again import plan_again_of
from backend.services.story_planning.planning_additions import PlanningAdditions
from backend.services.story_planning.planning_jobs import JobContext, PlanningJob, run_job
from backend.services.story_planning.planning_reads import PlanningReads
from core.db import get_session
from core.db.models import StoryRun, TrackerItem
from core.db.repositories import story_runs as runs
from core.project_settings import (
    NO_PROJECT,
    find_project,
    project_for_key,
    settings_for,
)
from core.runs import new_run_id, run_directory
from core.settings import Settings
from core.trackers.factory import TrackerFactory, tracker_for
from core.trackers.keys import check_story_key
from core.trackers.sync import SyncResult, sync_board
from pipeline.planning.addition import approve_addition, has_addition
from pipeline.planning.approval import ApprovalError, approve_plan, mark_superseded
from pipeline.planning.plan.plan_file import PlanFileError
from pipeline.runner.agent_types import AgentRunner
from pipeline.workspace.vcs.git import repository_root


def _project_id(own: Settings) -> int:
    """The id of the project `own` belongs to; settings of no project cannot plan."""
    if own.project_id is None:
        raise PlanningServiceError("No project is chosen: choose one on the Projects page.")
    return own.project_id


class PlanningService(PlanningAdditions, PlanningReads):
    def __init__(
        self,
        settings: Settings,
        engine: Engine,
        runner: AgentRunner,
        tracker_factory: TrackerFactory = tracker_for,
        executor: Executor | None = None,
        now: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None:
        self._settings = settings
        self._engine = engine
        self._tracker_factory = tracker_factory
        self._executor = executor or ThreadPoolExecutor(2, thread_name_prefix="planning")
        self._now = now
        self._context = JobContext(settings, engine, runner, tracker_factory, now)
        self._lock = threading.Lock()  # starting runs and approving: one decision at a time

    # ---------- start and stop ----------

    def recover(self) -> int:
        with get_session(self._engine) as session:
            return runs.fail_unfinished(session, STOPPED, self._now())

    def close(self) -> None:
        shutdown = getattr(self._executor, "shutdown", None)
        if shutdown:
            shutdown(wait=False, cancel_futures=True)

    # ---------- the board ----------

    def sync(self, project_id: int | None = None) -> SyncResult:
        with get_session(self._engine) as session:
            own = self._of_project(session, project_id)
        tracker = self._tracker_factory(own)
        try:
            items = tracker.board_items()
            with get_session(self._engine) as session:
                return sync_board(session, _project_id(own), items, own.jira_project_key)
        finally:
            tracker.close()

    # ---------- planning ----------

    def plan(self, key: str, budget: float | None) -> StoryRun:
        with self._lock, get_session(self._engine) as session:
            own = self._of_key(session, key)
            key = check_story_key(key, own.jira_project_key or None)
            item = session.get(TrackerItem, key)
            if item is None or item.project_id != own.project_id or item.type != "story":
                raise NotFound(f"{key} is not a story on the board: Sync from the tracker first.")
            again = plan_again_of(session, own, key)
            if again.base and again.run_id:
                job = self._add_to_run(session, own, key, again, budget)
            else:
                row = self._start(session, own, key, budget)
                leave_out = again.leave_out if again.can else frozenset()
                job = PlanningJob(row.project_id, key, run_id_of(row), budget, leave_out=leave_out)
        return self._submit(job)

    def replan(self, run_id: str, changes: str, budget: float | None) -> StoryRun:
        changes = (changes or "").strip()
        if not changes:
            raise PlanningServiceError("Say what should change: a re-plan needs your idea.")
        with self._lock, get_session(self._engine) as session:
            old, own = open_run(session, self._settings, run_id)
            if old.status != runs.WAITING:
                hint = " Plan the story again instead." if old.status == runs.APPROVED else ""
                raise Conflict(
                    f"Run {run_id} is {old.status}: only a plan waiting for approval can be "
                    f"re-planned.{hint}"
                )
            job = self._replan_addition(session, own, old, changes, budget)
            if job is None:
                budget = budget if budget is not None else old.budget
                row = self._start(session, own, old.story_key, budget)
                job = PlanningJob(
                    row.project_id, row.story_key, run_id_of(row), budget, run_id, changes
                )
        return self._submit(job)

    def approve(self, run_id: str) -> RunView:
        with self._lock:
            with get_session(self._engine) as session:
                row, own = open_run(session, self._settings, run_id)
                project_id = row.project_id
                if row.status != runs.WAITING:
                    raise Conflict(
                        f"Run {run_id} is {row.status}: only a waiting plan can be approved."
                    )
                earlier = [
                    run_id_of(other)
                    for other in runs.runs_with_status(
                        session, project_id, row.story_key, runs.APPROVED
                    )
                ]
            if own.project_path is None:
                raise PlanningServiceError(NO_PROJECT)
            root = repository_root(own.project_path)
            approving = approve_addition if has_addition(root, run_id) else approve_plan
            tracker = self._tracker_factory(own)
            try:
                approving(root, run_id, tracker)
            finally:
                tracker.close()
            with get_session(self._engine) as session:
                row = self._row(session, project_id, run_id)
                row.status, row.error = runs.APPROVED, None
                for other in earlier:
                    self._replace_approved(session, project_id, root, other, run_id)
        return self.run(run_id)

    # ---------- helpers ----------

    def _of_project(self, session: Session, project_id: int | None) -> Settings:
        """The settings of the project the page chose (the only one when it chose none)."""
        return settings_for(self._settings, find_project(session, self._settings, project_id))

    def _of_key(self, session: Session, key: str) -> Settings:
        """The settings of the project a story key belongs to."""
        return settings_for(self._settings, project_for_key(session, self._settings, key))

    def _row(self, session: Session, project_id: int, run_id: str) -> StoryRun:
        row = runs.get_run(session, project_id, run_id)
        if row is None:
            raise NotFound(f"Run {run_id} was not found in this project.")
        return row

    def _start(self, session: Session, own: Settings, key: str, budget: float | None) -> StoryRun:
        project_id = _project_id(own)
        if runs.runs_with_status(session, project_id, key, runs.PLANNING):
            raise Conflict(f"{key} is already being planned: wait for that run to finish.")
        folder = own.project_path

        def taken(candidate: str) -> bool:
            on_disk = folder is not None and run_directory(folder, candidate).exists()
            return on_disk or runs.run_id_taken(session, candidate)

        run_id = new_run_id(key, taken, self._now)
        return runs.start_run(session, project_id, key, run_id, budget, self._now())

    def _submit(self, job: PlanningJob) -> StoryRun:
        try:
            self._executor.submit(run_job, job, self._context)
        except RuntimeError as exc:  # the executor is shutting down
            with get_session(self._engine) as session:
                row = self._row(session, job.project_id, job.run_id)
                row.status, row.error, row.ended_at = runs.FAILED, str(exc), self._now()
        with get_session(self._engine) as session:
            return self._row(session, job.project_id, job.run_id)

    def _replace_approved(
        self, session: Session, project_id: int, root: Path, run_id: str, new_run_id: str
    ) -> None:
        """One approved run per story: the earlier one is kept, marked replaced."""
        try:
            mark_superseded(root, run_id, new_run_id, approved_too=True)
        except (ApprovalError, PlanFileError):
            pass  # the row is what Brigade builds from; a missing or odd file changes nothing
        self._row(session, project_id, run_id).status = runs.SUPERSEDED
