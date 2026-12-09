"""Reading for Planning: the board tree, the checks before planning, and runs with their plans.

The second half of PlanningService (planning.py), which provides the settings, the database and
the checks these use.
"""

from pathlib import Path

from backend.services.common.planning_types import RunView
from backend.services.common.run_lookup import open_run
from backend.services.story_planning.planning_tree import TreeView, build_tree
from core.db import get_session
from core.db.models import StoryRun
from core.db.repositories import story_runs as runs
from core.db.repositories.tracker_items import board, last_synced
from core.trackers.jira.story import read_story
from core.trackers.keys import check_story_key
from pipeline.planning.plan.plan_file import PlanFileError, load_plan
from pipeline.planning.ready.readiness import StoryCheck, run_checks


class PlanningReads:
    """`self` is the PlanningService."""

    def tree(self, project_id: int | None = None) -> TreeView:
        with get_session(self._engine) as session:
            own = self._of_project(session, project_id)
            return build_tree(
                own.jira_project_key,
                board(session, own.project_id),
                runs.latest_runs(session, own.project_id),
                last_synced(session, own.project_id),
            )

    def checks(self, key: str) -> StoryCheck:
        """The checks before planning (they read Jira and Git and start nothing)."""
        with get_session(self._engine) as session:
            own = self._of_key(session, key)
        key = check_story_key(key, own.jira_project_key or None)
        client = self._client_factory(own)
        try:
            story = read_story(client, key, own.jira_project_key or None)
        finally:
            client.close()
        return run_checks(story, own)

    def checks_context(self, key: str) -> tuple[str, str]:
        """The project folder (empty if none is set) and the base branch the checks look at."""
        with get_session(self._engine) as session:
            own = self._of_key(session, key)
        folder = own.project_path
        return (str(folder) if folder else "", own.base_branch)

    def run(self, run_id: str) -> RunView:
        with get_session(self._engine) as session:
            row = open_run(session, self._settings, run_id)[0]
        if not row.plan_file or row.status == runs.FAILED:
            return RunView(row, None)
        plan_file = Path(row.plan_file)
        try:
            return RunView(row, load_plan(plan_file.parents[3], run_id))
        except (PlanFileError, IndexError, ValueError) as exc:
            return RunView(row, None, f"The plan file could not be read: {exc}")

    def story_runs(self, key: str) -> list[StoryRun]:
        with get_session(self._engine) as session:
            own = self._of_key(session, key)
            key = check_story_key(key, own.jira_project_key or None)
            return runs.runs_of_story(session, own.project_id, key)
