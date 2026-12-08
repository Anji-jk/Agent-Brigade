"""Retries: which attempt number comes next, and what the next Builder is told.

An attempt that Failed (the checks, the Tester or the Reviewer found a defect, or it could not be
merged) is not repaired in place. The next attempt is a fresh worktree from the story tip as it
is now, and its Builder gets the feedback of the failed attempt: the judge's, or the merge's.
A task has its first attempt and at most BRIGADE_MAX_RETRIES retries (.env); after that it is
Failed for good.
"""

from pathlib import Path

from sqlalchemy import Engine

from core.db import get_session
from core.db.repositories import merge_rows
from core.runs import run_directory
from pipeline.control.signals import extra_attempts
from pipeline.control.signals import task_control as control
from pipeline.stages.attempt.stage_inputs import read_report, report_path
from pipeline.stages.errors import BuildError

RETRYABLE = ("failed", "needs_review")


def previous_feedback(root: Path, run_id: str, key: str, number: int) -> str:
    """What attempt `number - 1` left for its successor: its merge feedback, else its judge's."""
    if number < 2:
        return ""
    for stage in ("merge", "judge"):
        report = read_report(report_path(root, run_id, stage, key, number - 1))
        if report and str(report.get("feedback") or "").strip():
            return str(report["feedback"])
    return ""


def last_reasons(root: Path, run_id: str, key: str, number: int, size: int = 600) -> str:
    """Why attempt `number` failed, as the judge's reasons on one line (cut to `size`)."""
    report = read_report(report_path(root, run_id, "judge", key, number)) or {}
    reasons = [str(r).strip() for r in report.get("reasons") or [] if str(r).strip()]
    text = " ".join(reasons)
    return text if len(text) <= size else text[: size - 3].rstrip() + "..."


def used_all_attempts(
    engine: Engine, run_id: str, key: str, max_retries: int, extra: int = 0
) -> int | None:
    """The number of the last attempt when `key` failed it and has none left; else None.
    `extra` is what a person added (extra_attempts)."""
    with get_session(engine) as session:
        found = merge_rows.newest_attempt(session, run_id, key)
    if found is None:
        return None
    attempt = found[1]
    if attempt.outcome == "failed" and attempt.number >= 1 + max_retries + extra:
        return attempt.number
    return None


def next_attempt_number(
    engine: Engine, run_id: str, key: str, max_retries: int, extra: int = 0
) -> int:
    """The number of the retry of `key`. BuildError says why there is none.
    `extra` is the attempts a person added to this task (extra_attempts)."""
    with get_session(engine) as session:
        found = merge_rows.newest_attempt(session, run_id, key)
    if found is None:
        raise BuildError(f"{key} has no attempt yet in run {run_id}: start it with task.")
    _, attempt = found
    limit = 1 + max_retries + extra
    if attempt.outcome == "done":
        raise BuildError(
            f"Attempt {attempt.number} of {key} is Done: merge it, there is nothing to retry."
        )
    if attempt.outcome not in RETRYABLE:
        raise BuildError(
            f"Attempt {attempt.number} of {key} is not finished ({attempt.outcome or 'running'}): "
            "judge it first."
        )
    if attempt.number >= limit:
        raise BuildError(
            f"{key} has used all {limit} attempts (the first and {limit - 1} retries, "
            "BRIGADE_MAX_RETRIES in .env and any a person added): it is Failed for good. The "
            "tasks that depend on it cannot start."
        )
    return attempt.number + 1


def retryable_keys(
    engine: Engine, root: Path, run_id: str, keys: list[str], max_retries: int
) -> list[str]:
    """The tasks of `keys` a restarted loop would retry: Failed (or needing review), with an
    attempt left under the current limit, and not cancelled by a person."""
    run_dir = run_directory(root, run_id)
    found = []
    for key in keys:
        settled = control.settled(run_dir, key)
        if settled is not None and settled.state == control.CANCELLED:
            continue
        with get_session(engine) as session:
            newest = merge_rows.newest_attempt(session, run_id, key)
        if newest is None:
            continue
        attempt = newest[1]
        extra = extra_attempts.read(run_dir, key)
        if attempt.outcome in RETRYABLE and attempt.number < 1 + max_retries + extra:
            found.append(key)
    return found
