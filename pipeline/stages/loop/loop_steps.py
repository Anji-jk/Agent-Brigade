"""What the story loop does with one task: start it, collect it, merge it, retry or block it.

LoopSteps is the second half of the loop in story_loop.py. It holds no state of its own: it
reads and sets the loop's fields (the plan, what is running, the result) through ``self``.
"""

from concurrent.futures import FIRST_COMPLETED, Executor, Future, wait

from sqlalchemy import Engine

from core.db import get_session
from core.db.repositories import merge_rows
from pipeline.control.signals import extra_attempts
from pipeline.planning.plan.plan_order import overlapping_tasks
from pipeline.stages.attempt.attempt_log import AttemptLog
from pipeline.stages.attempt.interrupt import TaskInterrupted
from pipeline.stages.errors import BuildError
from pipeline.stages.loop import attention
from pipeline.stages.loop.retry import last_reasons, next_attempt_number
from pipeline.stages.loop.schedule import MERGED as IS_MERGED
from pipeline.stages.loop.schedule import start_blockers
from pipeline.stages.loop.story_report import (
    BLOCKED,
    CANCELLED,
    FAILED,
    MERGED,
    NEEDS_PERSON,
    PAUSED,
)
from pipeline.stages.loop.task_run import run_task
from pipeline.stages.merge.merge_run import merge_attempt

STOPPED = (FAILED, NEEDS_PERSON, BLOCKED, CANCELLED)  # final: the tasks that need it are Blocked


def task_key(task: dict) -> str:
    return task.get("jira_key") or task["id"]


def newest_attempt(engine: Engine, run_id: str, key: str) -> tuple[int, str | None] | None:
    """(the number, the outcome) of the task's newest attempt, or None."""
    with get_session(engine) as session:
        found = merge_rows.newest_attempt(session, run_id, key)
        return (found[1].number, found[1].outcome) if found else None


class LoopSteps:
    """Methods of the loop that move one task; `self` is the loop."""

    def merge(self, key: str, number: int) -> None:
        log = AttemptLog(self.root, self.run_id, key, number)
        log.emit("merge_started")
        try:
            merged = merge_attempt(self.settings, self.run_id, key, number, self.engine)
        except Exception as exc:  # noqa: BLE001 - a refused merge stops this task, not the story
            log.emit("merge_finished", merged=False, error=str(exc))
            self.stop(key, NEEDS_PERSON, f"merge refused: {exc}", attention.from_merge(key, exc))
            return
        log.emit("merge_finished", merged=merged.merged, how=merged.kind)
        if merged.merged:
            self.result.tasks[key].status = MERGED
            self.note("task_merged", key=key, attempt=number, how=merged.kind)
        else:
            self.note("task_failed", key=key, attempt=number, reason="could not be merged")

    def holding(self) -> set[str]:
        """The tasks that hold the story's place: running, or stopped by a person (Continue
        resumes them, so nothing that must not run beside them starts in the meantime)."""
        paused = {key for key, outcome in self.result.tasks.items() if outcome.status == PAUSED}
        return set(self.running) | paused

    def can_start(self, task: dict, resume: bool = False) -> bool:
        """A free place, nothing it must not run beside, and its start rules met. A task that is
        continued has met them already: it holds its place among the running tasks."""
        if len(self.running) >= self.limit:
            return False
        holders = set(self.running) if resume else self.holding()
        if holders and not (task["parallel_safe"] and all(self.safe[k] for k in holders)):
            return False
        near = {task_key(self.by_id[i]) for i in overlapping_tasks(self.plan["tasks"], task["id"])}
        if near & set(self.running):  # a task not in the database yet cannot be seen by Git
            return False
        if resume:
            return True
        return not start_blockers(self.root, self.plan, self.run_id, task_key(task), self.engine)

    def start(self, pool: Executor, key: str, number: int, resume: bool = False) -> None:
        if resume:
            self.hearing.started_again(key, number)
        else:
            self.note("task_started", key=key, attempt=number)
        more = {"resume": True} if resume else {}
        future = pool.submit(
            run_task, self.settings, self.run_id, key, self.runner, number, self.engine, **more
        )
        self.running[key] = (future, number)
        self.result.tasks[key].attempts = number

    def finish(self, key: str, number: int, future: Future) -> None:
        try:
            done = future.result()
        except TaskInterrupted as exc:
            self.hearing.interrupted(key, exc.state, exc.stage, exc.reason)
            return
        except Exception as exc:  # noqa: BLE001 - one task's crash must not end the others
            self.stop(
                key, NEEDS_PERSON, f"{type(exc).__name__}: {exc}", attention.from_error(key, exc)
            )
            return
        if done.ok:
            if self.hearing.late_request(key, number):
                return
            self.note("task_done", key=key, attempt=number)
            self.merge(key, number)
        else:
            self.note("task_failed", key=key, attempt=number, reason="judge: not done")

    def collect(self) -> None:
        """Wait until at least one running task has ended, then deal with every ended one."""
        ended, _ = wait([f for f, _ in self.running.values()], return_when=FIRST_COMPLETED)
        for key, (future, number) in list(self.running.items()):
            if future in ended:
                del self.running[key]
                self.finish(key, number, future)

    def blocked_by_dependency(self, task: dict, key: str) -> bool:
        """Block `key` when a task it depends on is final (failed, cancelled...). A task a person
        only Stopped is not final: what depends on it waits, as it does for any unmerged task."""
        for dependency in task["depends_on"]:
            name = task_key(self.by_id[dependency])
            if self.result.tasks[name].status in STOPPED:
                self.stop(
                    key,
                    BLOCKED,
                    f"{name} did not finish, and {key} depends on it",
                    attention.from_dependency(key, name),
                )
                return True
        return False

    def retry_number(self, key: str, number: int, kind: str | None) -> int | None:
        """The number the last attempt had, or the one a retry would replace; None: the task
        stops here (it used its attempts, or its attempt needs a person) and has been told so."""
        if kind == "failed":
            extra = extra_attempts.read(self.run_dir, key)
            try:
                return (
                    next_attempt_number(
                        self.engine, self.run_id, key, self.settings.max_retries, extra
                    )
                    - 1
                )
            except BuildError as exc:
                reasons = last_reasons(self.root, self.run_id, key, number)
                self.stop(key, FAILED, str(exc), attention.from_exhausted(key, number, reasons))
                return None
        if kind != "new":
            self.stop(
                key,
                NEEDS_PERSON,
                f"attempt {number} is {kind or 'unfinished'}",
                attention.from_attempt(key, number, kind),
            )
            return None
        return number

    def step(self, task: dict, states: dict[str, str], pool: Executor) -> bool:
        """Move one task if it can move. True: something happened."""
        key = task_key(task)
        outcome = self.result.tasks[key]
        if outcome.status == PAUSED:
            self.hearing.released(key)
        if outcome.status in STOPPED or outcome.status == PAUSED or key in self.running:
            return False
        if states.get(key) == IS_MERGED:
            outcome.status, outcome.detail = MERGED, "already merged"
            return False
        said = self.hearing.heard(key)
        if said is not None:  # a person's word about this task, settled now or earlier
            return said
        newest = newest_attempt(self.engine, self.run_id, key)
        if newest:
            outcome.attempts = newest[0]
        if self.blocked_by_dependency(task, key):
            return True
        number, kind = newest or (0, "new")
        if newest and self.hearing.continuing(key) == number:
            if not self.can_start(task, resume=True):
                return False
            self.start(pool, key, number, resume=True)
            return True
        if kind == "done":
            self.merge(key, number)
            return True
        number = self.retry_number(key, number, kind)
        if number is None:
            return True
        if not self.can_start(task):
            return False
        self.start(pool, key, number + 1)
        return True
