"""Resume a task that needs a person, with an optional instruction for the Builder.

A task stopped for a person (the story loop's Needs a person) is final for the loop that stopped
it, and a Continue refuses it because nobody stopped it. Resume is the person's answer to it,
once they have looked at the issue and fixed what they could:

- the attempt was built but not accepted, left unfinished, or stopped: it goes on in the same
  attempt (its worktree, branch and reports). An instruction, or a "needs review" verdict, starts
  it again from the Builder; otherwise it goes on from the first stage it had not finished.
- the merge was refused (the attempt is Done): nothing is rebuilt, the new loop merges it again.
- there is no attempt (it could not be set up): the new loop starts it as a new one.

Refused: a task that is not waiting for a person, a loop that is still running, a run whose
budget is spent, or an attempt whose worktree or branch is gone. A running loop is not asked to
pick the task up; the person resumes once it has ended.
"""

import json
from pathlib import Path

from backend.schemas.run_control import ContinueOut
from backend.services.common.planning_types import Conflict, NotFound
from backend.services.runs.run_control import BRIGADE_FOLDER
from backend.services.runs.task_continue import OPEN, ContinueService
from core.db import get_session
from core.db.repositories import merge_rows
from pipeline.control.process.interrupted import clear_stale_lock
from pipeline.control.process.launch import loop_alive
from pipeline.control.signals import continue_request, guidance
from pipeline.stages.attempt import checkpoint
from pipeline.stages.attempt.attempt_resume import resume_ready
from pipeline.stages.errors import BuildError
from pipeline.stages.loop.story_report import FILE as REPORT_FILE
from pipeline.stages.loop.story_report import NEEDS_PERSON


class ResumeService(ContinueService):
    def resume_task(self, run_id: str, key: str, message: str = "") -> ContinueOut:
        with self._one_at_a_time:
            root, folder, budget_left = self._open(run_id)
            if key not in self._plan_keys(root, run_id):
                raise NotFound(f"Run {run_id} has no task {key}.")
            self._check_waiting(folder, run_id, key)
            if not budget_left:
                raise Conflict(f"The budget of run {run_id} is used up: raise it, then resume.")
            with get_session(self._engine) as session:
                found = merge_rows.newest_attempt(session, run_id, key)
            if found is None:
                return self._relaunch(run_id, key, folder, "It starts as a new attempt.")
            number, outcome = found[1].number, found[1].outcome
            if outcome == "done":
                return self._relaunch(run_id, key, folder, "Its merge is tried again.")
            if outcome not in (*OPEN, "needs_review"):
                raise Conflict(f"Attempt {number} of {key} is {outcome}: it cannot be resumed.")
            return self._resume_attempt(run_id, key, number, outcome, message, root, folder)

    def _check_waiting(self, folder: Path, run_id: str, key: str) -> None:
        """Conflict unless the finished loop's report says `key` waits for a person."""
        if loop_alive(folder, run_id, self._lines):
            raise Conflict(f"The loop of run {run_id} is still going: resume {key} once it ends.")
        try:
            report = json.loads((folder / REPORT_FILE).read_text(encoding="utf-8"))
            status = report["tasks"][key]["status"]
        except (OSError, ValueError, KeyError, TypeError):
            raise Conflict(
                f"{key} is not waiting for a person: the run has no report of it."
            ) from None
        if status != NEEDS_PERSON:
            raise Conflict(f"{key} is not waiting for a person: nothing to resume.")

    def _resume_attempt(
        self, run_id: str, key: str, number: int, outcome: str | None, message: str,
        root: Path, folder: Path,
    ) -> ContinueOut:  # fmt: skip
        try:
            resume_ready(self._settings, run_id, key, number)
        except BuildError as exc:
            raise Conflict(str(exc)) from None
        told = message.strip()
        guidance.save(folder, key, number, told)  # an empty message clears an older one
        if told or outcome == "needs_review":
            getattr(checkpoint, "reset")(root, run_id, key, number)  # a verdict would only come out the same
        stage = checkpoint.resume_stage(root, run_id, key, number)
        return self._go([(key, number, stage)], [], run_id, root, folder)

    def _relaunch(self, run_id: str, key: str, folder: Path, what: str) -> ContinueOut:
        """No attempt is reopened: a new loop decides the task from the database."""
        continue_request.release(folder, key, None)
        clear_stale_lock(folder, run_id, self._lines)
        self._launch(folder, run_id, BRIGADE_FOLDER)
        return ContinueOut(
            run_id=run_id,
            continuing=[key],
            skipped=[],
            loop_started=True,
            detail=f"A new loop was started for {key}. {what}",
        )