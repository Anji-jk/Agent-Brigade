"""A built run that got a new task: only the new one is built, on the same story branch."""

from core.files.atomic import write_json_atomic
from pipeline.planning.plan.plan_file import load_plan, plan_path
from pipeline.stages.loop import story_loop as s
from pipeline.stages.loop.story_report import MERGED
from tests.pipeline.stages.loop.test_story_loop import StoryRunner, project, story_files
from tests.pipeline.stages.stage_setup import RUN
from tests.pipeline.workspace.repo import git


def test_only_the_added_task_is_built_on_top_of_the_earlier_work(tmp_path):
    repo, config, engine = project(tmp_path)
    plan = load_plan(repo, RUN)
    added = plan["tasks"].pop()  # the run is first built with one task
    write_json_atomic(plan_path(repo, RUN), plan)
    first = s.run_story(config, RUN, StoryRunner(), engine)
    assert first.tasks["SMT-62"].status == MERGED
    tip = git(repo, "rev-parse", f"agent/{RUN}")

    plan["tasks"].append(added)
    plan["additions"] = [{"tasks": ["SMT-63"]}]
    write_json_atomic(plan_path(repo, RUN), plan)
    runner = StoryRunner()
    second = s.run_story(config, RUN, runner, engine)

    assert {k: t.status for k, t in second.tasks.items()} == {"SMT-62": MERGED, "SMT-63": MERGED}
    assert runner.requests and all("SMT-62" not in str(r.cwd) for r in runner.requests)
    assert story_files(tmp_path) == {"a.py", "b.py"}
    assert git(repo, "merge-base", tip, f"agent/{RUN}") == tip  # built on top of it
