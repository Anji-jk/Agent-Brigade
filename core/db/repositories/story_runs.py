"""Queries for story_runs: one row per planning run of a story.

A row is made when planning starts, with the run id that names its folder and plan.json. Its
status then moves: planning -> waiting (a plan to review) or failed; waiting -> approved or
superseded (a re-plan replaced it); approved -> superseded (another plan of the story was
approved). The approved row is the story's run: Phase 4 builds from it.
An approved row goes back to planning and waiting while new sub-tasks are added to its run.
"""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from core.db.ids import in_id_order
from core.db.models import StoryRun

PLANNING, WAITING, APPROVED, SUPERSEDED, FAILED = (
    "planning",
    "waiting",
    "approved",
    "superseded",
    "failed",
)
STATUSES = (PLANNING, WAITING, APPROVED, SUPERSEDED, FAILED)


def run_id_taken(session: Session, run_id: str) -> bool:
    return session.scalar(select(StoryRun.id).where(StoryRun.run_id == run_id)) is not None


def start_run(
    session: Session,
    project_id: int,
    story_key: str,
    run_id: str,
    budget: float | None,
    now: datetime,
) -> StoryRun:
    row = StoryRun(
        project_id=project_id,
        story_key=story_key,
        run_id=run_id,
        status=PLANNING,
        budget=budget,
        started_at=now,
    )
    session.add(row)
    session.flush()
    return row


def get_run(session: Session, project_id: int, run_id: str) -> StoryRun | None:
    return session.scalar(
        select(StoryRun).where(StoryRun.project_id == project_id, StoryRun.run_id == run_id)
    )


def run_by_id(session: Session, run_id: str) -> StoryRun | None:
    """The row of a run id (ids are unique across projects)."""
    return session.scalar(select(StoryRun).where(StoryRun.run_id == run_id))


def _of_story(project_id: int, story_key: str):
    return select(StoryRun).where(
        StoryRun.project_id == project_id, StoryRun.story_key == story_key
    )


def runs_of_story(session: Session, project_id: int, story_key: str) -> list[StoryRun]:
    """Newest first."""
    query = _of_story(project_id, story_key).order_by(
        StoryRun.started_at.desc(), *in_id_order(StoryRun.id, newest_first=True)
    )
    return list(session.scalars(query))


def runs_with_status(
    session: Session, project_id: int, story_key: str, status: str
) -> list[StoryRun]:
    return list(session.scalars(_of_story(project_id, story_key).where(StoryRun.status == status)))


def latest_runs(session: Session, project_id: int) -> dict[str, StoryRun]:
    """Each story's newest run, by story key."""
    query = (
        select(StoryRun)
        .where(StoryRun.project_id == project_id)
        .order_by(StoryRun.started_at, *in_id_order(StoryRun.id))
    )
    return {row.story_key: row for row in session.scalars(query)}


def fail_unfinished(session: Session, reason: str, now: datetime) -> int:
    """Mark every run still planning as failed (Brigade stopped while it planned). A run that
    already had a plan was getting new sub-tasks: it is approved again, as it was."""
    rows = list(session.scalars(select(StoryRun).where(StoryRun.status == PLANNING)))
    for row in rows:
        row.status = APPROVED if row.plan_file else FAILED
        row.error, row.ended_at = reason, now
    session.flush()
    return len(rows)


def story_keys_with_status(session: Session, project_id: int, status: str) -> list[str]:
    """The stories that have a run in this status, by story key."""
    query = (
        select(StoryRun.story_key)
        .where(StoryRun.project_id == project_id, StoryRun.status == status)
        .distinct()
        .order_by(StoryRun.story_key)
    )
    return list(session.scalars(query))
