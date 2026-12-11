"""Plan only the new sub-tasks of a built run, reading the code on its story branch.

The run keeps its id and branch. The Planner reads the run's story worktree, so a person does not
have to check the branch out. The result is saved as the run's addition (planning/addition.py);
plan.json is not changed until it is approved. With `changes`, the waiting addition is re-planned.
"""

from core.files.atomic import write_json_atomic
from core.settings import Settings
from core.trackers.contract import SetupReport
from core.trackers.models import Story
from pipeline.planning.addition import (
    ADDITION_FILE,
    discard_addition,
    load_addition,
    renumber,
    stamp,
)
from pipeline.planning.agent.planner import PlanningError, PlanResult, plan_story
from pipeline.planning.plan.plan_fields import MAX_TASKS
from pipeline.planning.plan.plan_file import PlanFileError, load_plan, plan_path
from pipeline.runner.agent_types import AgentRunner
from pipeline.workspace.vcs import layout
from pipeline.workspace.vcs.git import GitError, repository_root
from pipeline.workspace.vcs.story_checkout import story_checkout


def plan_addition(
    story: Story,
    settings: Settings,
    runner: AgentRunner,
    run_id: str,
    *,
    budget: float | None = None,
    changes: str | None = None,
    setup: SetupReport | None = None,
) -> PlanResult:
    """`story` has every sub-task the run already planned marked done. `setup` is the tracker's
    setup report: a tracker that is not set up stops planning."""
    if settings.project_path is None:
        raise PlanningError("This project has no folder: set it on the Projects page.")
    try:
        root = repository_root(settings.project_path)
        plan = load_plan(root, run_id)
        previous = load_addition(root, run_id) if changes else None
        if len(plan["tasks"]) + len(story.open_subtasks()) > MAX_TASKS:
            raise PlanningError(f"A run may have at most {MAX_TASKS} tasks.")
        discard_addition(root, run_id)
        try:
            with story_checkout(root, settings.worktrees_dir, run_id) as checkout:
                on_branch = settings.model_copy(
                    update={"project_path": checkout, "base_branch": layout.story_branch(run_id)}
                )
                result = plan_story(
                    story,
                    on_branch,
                    runner,
                    run_id=run_id,
                    budget=budget,
                    previous=previous,
                    changes=changes,
                    setup=setup,
                    into=root,
                    name=ADDITION_FILE,
                )
        except Exception:
            if previous:  # the plan that was waiting still is
                write_json_atomic(plan_path(root, run_id, ADDITION_FILE), previous)
            raise
    except (GitError, PlanFileError) as exc:
        raise PlanningError(str(exc)) from None
    record = stamp(result.record)
    record["tasks"] = renumber(record["tasks"], plan["tasks"])
    write_json_atomic(result.path, record)
    return PlanResult(run_id, result.path, record, result.checks)
