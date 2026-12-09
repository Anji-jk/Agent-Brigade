"""Catch the board up from a finished run's story report (the jira-mirror command).

For a run whose tracker calls failed while it ran (the tracker was down, a status was missing
and has been fixed on the Projects page): the report says where every task ended, and the
mirror makes the tracker match.
"""

import json

from sqlalchemy import Engine

from core.db import init_db
from core.runs import run_directory
from core.settings import Settings
from core.trackers.contract import Tracker
from pipeline.stages.errors import BuildError
from pipeline.stages.loop.story_report import FILE, StoryResult, TaskOutcome
from pipeline.stages.preparing.prepare import approved_plan, project_root
from pipeline.tracker_sync.hook import make_sync


def catch_up(
    settings: Settings,
    run_id: str,
    engine: Engine | None = None,
    tracker: Tracker | None = None,
) -> list[str]:
    """Correct the tracker from the run's story report. Returns what could not be done, as text."""
    root = project_root(settings)
    plan = approved_plan(root, run_id)
    folder = run_directory(root, run_id)
    try:
        report = json.loads((folder / FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise BuildError(
            f"Run {run_id} has no story report: it has not run yet, or it is still running."
        ) from exc
    sync = make_sync(settings, folder, run_id, plan, init_db(engine), tracker)
    if sync is None:
        raise BuildError(
            "The tracker is not used for this run: Update the tracker during builds is off, or "
            "the project's tracker is not set up (see Check setup on the Projects page)."
        )
    tasks = {
        key: TaskOutcome(
            one["status"],
            int(one["attempts"]),
            str(one["detail"]),
            dict(one.get("attention") or {}),
        )
        for key, one in report["tasks"].items()
    }
    return sync.update(StoryResult(run_id, tasks), set(), finished=True)
