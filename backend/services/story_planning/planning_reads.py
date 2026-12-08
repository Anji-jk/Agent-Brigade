"""Reading for Planning: the board tree, the checks before planning, and runs with their plans.

The second half of PlanningService (planning.py), which provides the settings, the database and
the checks these use.
"""

from pathlib import Path

from backend.services.common.planning_types import RunView
from backend.services.story_planning.planning_tree import TreeView, build_tree
from core.db import get_session
from core.db.models import StoryRun
from core.db.repositories import story_runs as runs
from core.db.repositories.tracker_items import board, last_synced
from core.trackers.jira.story import check_story_key, read_story
from pipeline.planning.plan.plan_file import PlanFileError, load_plan
from pipeline.planning.ready.readiness import StoryCheck, run_checks


class PlanningReads:
    """`self` is the PlanningService."""

    def tree(self) -> TreeView:
        with get_session(self._engine) as session:
            project_id = self._project_id(session)
            return build_tree(
                self._settings.jira_project_key,
                board(session, project_id),
                runs.latest_runs(session, project_id),
                last_synced(session, project_id),
            )

    def checks(self, key: str) -> StoryCheck:
        """The checks before planning (they read Jira and Git and start nothing)."""
        key = check_story_key(key, self._settings.jira_project_key or None)
        client = self._client_factory(self._settings)
        try:
            story = read_story(client, key, self._settings.jira_project_key or None)
        finally:
            client.close()
        return run_checks(story, self._settings)

    def checks_context(self) -> tuple[str, str]:
        """The project folder (empty if none is set) and the base branch the checks look at."""
        folder = self._settings.project_path
        return (str(folder) if folder else "", self._settings.base_branch)

    def run(self, run_id: str) -> RunView:
        with get_session(self._engine) as session:
            row = self._row(session, self._project_id(session), run_id)
        if not row.plan_file or row.status == runs.FAILED:
            return RunView(row, None)
        plan_file = Path(row.plan_file)
        try:
            return RunView(row, load_plan(plan_file.parents[3], run_id))
        except (PlanFileError, IndexError, ValueError) as exc:
            return RunView(row, None, f"The plan file could not be read: {exc}")

    def story_runs(self, key: str) -> list[StoryRun]:
        key = check_story_key(key, self._settings.jira_project_key or None)
        with get_session(self._engine) as session:
            return runs.runs_of_story(session, self._project_id(session), key)
