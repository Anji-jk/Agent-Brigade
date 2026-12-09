"""The loop over the whole story: build, merge and retry every task until none can move.

run_story   goes over the plan's tasks, again and again, and moves each one that can move:
            - a Done attempt that is not merged yet is merged;
            - a Failed one is retried, until it has used all its attempts (then Failed for good);
            - a task never built is started when its dependencies are merged;
            - a task whose dependency is Failed, Blocked or needs a person is Blocked;
            - an attempt that needs a person (Needs review, Builder error, left unfinished) is
              not retried: money is not spent on a problem that code cannot explain;
            - a task a person Stopped is skipped, and the tasks that depend on it keep waiting;
              a task a person Cancelled is final, and the tasks that depend on it are Blocked;
            - a task a person Continued goes on in the same attempt, from the stage it reached.
Tasks that may run together do: up to BRIGADE_MAX_PARALLEL at once. A task waits only when
a rule says so: its dependencies are not merged, it may touch the same files as a running
task, or it is not parallel-safe (then it runs alone, and nothing starts beside it).
Only the agent work (build, check, test, judge) runs in worker threads. Everything else, the
decisions, the merges and the event log, happens in this thread, one thing at a time, so two
tasks that finish together never merge together.
It stops when nothing runs and a whole pass moves nothing. Git is the truth for "merged", so
running it again resumes: merged tasks are skipped and cost nothing. One loop at a time per
run (a lock file). The story run's status is not touched here.
"""

from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path

from sqlalchemy import Engine

from core.db import init_db
from core.runs import run_directory
from core.settings import Settings
from core.trackers.contract import Tracker
from pipeline.control.process.heartbeat import beating
from pipeline.runner.agent_types import AgentRunner
from pipeline.stages.loop import attention, events
from pipeline.stages.loop.loop_hearing import Hearing
from pipeline.stages.loop.loop_steps import LoopSteps, task_key
from pipeline.stages.loop.schedule import task_states
from pipeline.stages.loop.story_report import (
    FILE as REPORT_FILE,
)
from pipeline.stages.loop.story_report import (
    StoryResult,
    TaskOutcome,
    write_story_report,
)
from pipeline.stages.preparing.prepare import approved_plan, project_root
from pipeline.tracker_sync.background import BackgroundSync
from pipeline.tracker_sync.hook import make_sync
from pipeline.workspace.runtime.lock import run_lock


class _Loop(LoopSteps):
    def __init__(
        self,
        settings: Settings,
        run_id: str,
        runner: AgentRunner,
        engine: Engine,
        tracker: Tracker | None = None,
    ):
        self.settings, self.run_id, self.runner, self.engine = settings, run_id, runner, engine
        self.root: Path = project_root(settings)
        self.run_dir = run_directory(self.root, run_id)
        self.plan = approved_plan(self.root, run_id)
        self.by_id = {t["id"]: t for t in self.plan["tasks"]}
        self.safe = {task_key(t): bool(t["parallel_safe"]) for t in self.plan["tasks"]}
        self.result = StoryResult(run_id, {task_key(t): TaskOutcome() for t in self.plan["tasks"]})
        self.hearing = Hearing(engine, self.root, run_id, self.result, self.note)
        self.limit = max(1, settings.max_parallel)
        self.running: dict[str, tuple[Future, int]] = {}  # key -> (its worker, attempt number)
        sync = make_sync(settings, self.run_dir, run_id, self.plan, engine, tracker)
        self.sync = BackgroundSync(sync) if sync else None  # the tracker never slows the loop

    def push(self, finished: bool = False) -> None:
        """Let the tracker show where the build is (best effort: it never stops the build)."""
        if self.sync:
            self.sync.update(self.result, set(self.running), finished)

    def note(self, kind: str, **data) -> None:
        events.record(self.root, self.run_id, kind, **data)

    def stop(
        self, key: str, status: str, detail: str, why: attention.Attention | None = None
    ) -> None:
        """Settle the task. `why` names the cause for the page (issue, suggested fix)."""
        task = self.result.tasks[key]
        task.status, task.detail = status, detail
        task.attention = why.as_dict() if why else {}
        self.note("task_stopped", key=key, status=status, detail=detail, attention=task.attention)

    def run(self) -> StoryResult:
        self.note("story_started", tasks=len(self.plan["tasks"]), parallel=self.limit)
        with ThreadPoolExecutor(max_workers=self.limit) as pool:
            while True:
                moved = False
                for task in self.plan["tasks"]:
                    states = task_states(self.root, self.run_id, self.engine)
                    did = self.step(task, states, pool)
                    moved = did or moved
                    if did:
                        self.push()
                if self.running:
                    self.collect()
                    self.push()
                elif not moved:
                    break
        self.note("story_finished" if self.result.ok else "story_stopped", **self.result.statuses())
        self.push(finished=True)
        if self.sync:
            self.sync.close()  # waits a little for the tracker, then lets the run end
        return self.result


def run_story(
    settings: Settings,
    run_id: str,
    runner: AgentRunner,
    engine: Engine | None = None,
    tracker: Tracker | None = None,
) -> StoryResult:
    """Run every task of the approved plan to merged, or as far as it can go."""
    engine = init_db(engine)
    root = project_root(settings)
    approved_plan(root, run_id)  # refuse early, before the lock folder is made
    folder = run_directory(root, run_id)
    with run_lock(folder), beating(folder):
        (run_directory(root, run_id) / REPORT_FILE).unlink(missing_ok=True)  # the old word is stale
        result = _Loop(settings, run_id, runner, engine, tracker).run()
    write_story_report(root, result)
    return result
