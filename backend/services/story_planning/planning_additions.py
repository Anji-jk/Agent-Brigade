"""Adding new sub-tasks to a run that is already built: start, re-plan and discard.

These are methods of PlanningService (planning.py). The run keeps its row and id: approved ->
planning -> waiting -> approved again, by Approve or Discard.
"""

from sqlalchemy.orm import Session

from backend.services.common.planning_types import Conflict, RunView
from backend.services.common.run_lookup import open_run, project_root
from backend.services.story_planning.plan_again import PlanAgain
from backend.services.story_planning.planning_jobs import PlanningJob
from core.db import get_session
from core.db.models import StoryRun
from core.db.repositories import story_runs as runs
from core.settings import Settings
from pipeline.planning.addition import discard_addition, has_addition
from pipeline.planning.plan.plan_file import load_plan


class PlanningAdditions:
    """`self` is the PlanningService."""

    def _add_to_run(
        self, session: Session, own: Settings, key: str, again: PlanAgain, budget: float | None
    ) -> PlanningJob:
        if not again.can or again.run_id is None:
            raise Conflict(f"{key} has no new sub-task to add to its run, or its build is running.")
        row = self._row(session, own.project_id, again.run_id)
        row.status, row.error = runs.PLANNING, None
        return PlanningJob(
            row.project_id, key, again.run_id, budget, addition=True, leave_out=again.leave_out
        )

    def _replan_addition(
        self, session: Session, own: Settings, row: StoryRun, changes: str, budget: float | None
    ) -> PlanningJob | None:
        """The job that plans the waiting new sub-tasks again; None: the run has none."""
        root = project_root(own)
        if row.run_id is None or not has_addition(root, row.run_id):
            return None
        planned = frozenset(
            str(task.get("jira_key") or task["id"]) for task in load_plan(root, row.run_id)["tasks"]
        )
        row.status, row.error = runs.PLANNING, None
        return PlanningJob(
            row.project_id,
            row.story_key,
            row.run_id,
            budget,
            changes=changes,
            addition=True,
            leave_out=planned,
        )

    def discard(self, run_id: str) -> RunView:
        """Drop the new sub-tasks waiting for approval; the run is as it was before them."""
        with self._lock, get_session(self._engine) as session:
            row, own = open_run(session, self._settings, run_id)
            root = project_root(own)
            if row.status != runs.WAITING or not has_addition(root, run_id):
                raise Conflict(f"Run {run_id} has no new sub-tasks waiting for approval.")
            discard_addition(root, run_id)
            row.status, row.error = runs.APPROVED, None
        return self.run(run_id)
