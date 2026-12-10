"""When a story that has an approved plan can be planned again, and from which branch.

A story whose newest run is approved can be planned again when it has sub-tasks that are not
Done in Jira and that the approved plan does not cover (they were added after the approval), and
no loop is working on it. What the new plan is depends on what the approved run built:

- it merged work and its story branch is there: only the new sub-tasks are planned, and they are
  added to that run (same run id, same branch; planning/addition.py);
- it merged work but the branch is gone (merged and deleted): a new run from the project's base
  branch, with only the new sub-tasks;
- it built nothing: a new run from the base branch that plans every sub-task that is not Done.
"""

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, replace

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.services.common.planning_types import PlanningServiceError
from backend.services.common.run_lookup import project_root
from core.db.models import StoryRun, SubTask, TrackerItem
from core.db.repositories import story_runs as runs
from core.runs import run_directory
from core.settings import Settings
from core.trackers.models import Story
from pipeline.control.process.launch import loop_alive
from pipeline.planning.plan.plan_file import PlanFileError, load_plan
from pipeline.workspace.vcs.git import commit_of
from pipeline.workspace.vcs.story_checkout import story_checkout

MERGED = "merged"  # the stage a merged sub-task ends in


@dataclass(frozen=True)
class PlanAgain:
    can: bool = False
    new_subtasks: int = 0  # not Done, and not in the approved plan
    base: str | None = None  # the branch to build on; None: the project's base branch
    run_id: str | None = None  # the approved run
    leave_out: frozenset[str] = frozenset()  # sub-tasks the new plan does not plan again


def is_done(status: str | None, done_name: str) -> bool:
    return (status or "").strip().lower() == done_name.strip().lower()


def decide(
    subtasks: Sequence[TrackerItem],
    done_name: str,
    plan_keys: set[str],
    loop_running: bool,
    story_branch: str | None,
) -> PlanAgain:
    """`story_branch` is the approved run's branch when it merged work and still exists."""
    new = [s for s in subtasks if not is_done(s.status, done_name) and s.key not in plan_keys]
    return PlanAgain(bool(new) and not loop_running, len(new), story_branch)


def subtasks_of(session: Session, story_key: str) -> list[TrackerItem]:
    return list(
        session.scalars(
            select(TrackerItem).where(
                TrackerItem.parent_key == story_key, TrackerItem.type == "sub-task"
            )
        )
    )


def _merged_any(session: Session, run: StoryRun) -> bool:
    found = session.scalar(
        select(SubTask.id)
        .where(SubTask.story_run_id == run.id, SubTask.current_stage == MERGED)
        .limit(1)
    )
    return found is not None


def plan_again_of(
    session: Session, own: Settings, story_key: str, run: StoryRun | None = None
) -> PlanAgain:
    """What Plan again means for the story now. `run` is its newest run, looked up if not given."""
    if run is None:
        found = runs.runs_of_story(session, own.project_id, story_key)
        run = found[0] if found else None
    if run is None or run.status != runs.APPROVED or not run.run_id:
        return PlanAgain()
    subtasks = subtasks_of(session, story_key)
    if all(is_done(s.status, own.jira_status_done) for s in subtasks):
        return PlanAgain()  # nothing to plan: spare reading the plan file
    try:
        root = project_root(own)
        plan = load_plan(root, run.run_id)
    except (PlanningServiceError, PlanFileError):
        return PlanAgain()
    keys = {str(task.get("jira_key") or task["id"]) for task in plan["tasks"]}
    merged = _merged_any(session, run)
    branch = run.branch if merged else None
    if branch and commit_of(root, f"refs/heads/{branch}") is None:
        branch = None
    running = loop_alive(run_directory(root, run.run_id), run.run_id)
    found = decide(subtasks, own.jira_status_done, keys, running, branch)
    return replace(found, run_id=run.run_id, leave_out=frozenset(keys if merged else ()))


def without(story: Story, keys: frozenset[str]) -> Story:
    """The story with these sub-tasks marked done: they are context, not work to plan."""
    subtasks = tuple(replace(s, done=True) if s.key in keys else s for s in story.subtasks)
    return replace(story, subtasks=subtasks)


@contextmanager
def on_story_branch(own: Settings, again: PlanAgain) -> Iterator[Settings]:
    """The settings to check the story with: when the new sub-tasks go on the run's story
    branch, a checkout of that branch stands in for the project folder."""
    if not (again.base and again.run_id):
        yield own
        return
    with story_checkout(project_root(own), own.worktrees_dir, again.run_id) as folder:
        yield own.model_copy(update={"project_path": folder, "base_branch": again.base})
