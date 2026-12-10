"""Reading for Planning: the board tree, the checks before planning, and runs with their plans.

The second half of PlanningService (planning.py), which provides the settings, the database and
the checks these use.
"""

from pathlib import Path

from backend.services.common.planning_types import RunView
from backend.services.common.run_lookup import open_run
from backend.services.story_planning.plan_again import on_story_branch, plan_again_of, without
from backend.services.story_planning.planning_tree import TreeView, build_tree
from core.db import get_session
from core.db.models import StoryRun
from core.db.repositories import story_runs as runs
from core.db.repositories.tracker_items import board, last_synced
from core.trackers.jira.story import check_story_key, read_story
from pipeline.planning.addition import has_addition, load_addition
from pipeline.planning.plan.plan_file import PlanFileError, load_plan
from pipeline.planning.ready.readiness import StoryCheck, run_checks
from pipeline.workspace.vcs import layout


class PlanningReads:
    """`self` is the PlanningService."""

    def tree(self, project_id: int | None = None) -> TreeView:
        with get_session(self._engine) as session:
            own = self._of_project(session, project_id)
            view = build_tree(
                own.jira_project_key,
                board(session, own.project_id),
                runs.latest_runs(session, own.project_id),
                last_synced(session, own.project_id),
            )
            for epic in view.epics:
                for node in epic.stories:
                    node.plan_again = plan_again_of(session, own, node.item.key, node.latest_run)
            return view

    def checks(self, key: str) -> StoryCheck:
        """The checks before planning (they read Jira and Git and start nothing)."""
        with get_session(self._engine) as session:
            own = self._of_key(session, key)
            key = check_story_key(key, own.jira_project_key or None)
            again = plan_again_of(session, own, key)
        client = self._client_factory(own)
        try:
            story = read_story(client, key, own.jira_project_key or None, own.jira_status_done)
        finally:
            client.close()
        if again.can:
            story = without(story, again.leave_out)
        with on_story_branch(own, again) as seen:
            return run_checks(story, seen)

    def checks_context(self, key: str) -> tuple[str, str]:
        """The project folder (empty if none is set) and the base branch the checks look at."""
        with get_session(self._engine) as session:
            own = self._of_key(session, key)
            again = plan_again_of(session, own, check_story_key(key, own.jira_project_key or None))
        if again.base and again.run_id:
            return (str(layout.story_worktree(own.worktrees_dir, again.run_id)), again.base)
        folder = own.project_path
        return (str(folder) if folder else "", own.base_branch)

    def run(self, run_id: str) -> RunView:
        with get_session(self._engine) as session:
            row = open_run(session, self._settings, run_id)[0]
        if not row.plan_file or row.status == runs.FAILED:
            return RunView(row, None)
        plan_file = Path(row.plan_file)
        root = plan_file.parents[3]
        try:
            if row.status == runs.WAITING and has_addition(root, run_id):
                added = load_addition(root, run_id)
                return RunView(row, added, earlier_plan=load_plan(root, run_id))
            return RunView(row, load_plan(root, run_id))
        except (PlanFileError, IndexError, ValueError) as exc:
            return RunView(row, None, f"The plan file could not be read: {exc}")

    def story_runs(self, key: str) -> list[StoryRun]:
        with get_session(self._engine) as session:
            own = self._of_key(session, key)
            key = check_story_key(key, own.jira_project_key or None)
            return runs.runs_of_story(session, own.project_id, key)
