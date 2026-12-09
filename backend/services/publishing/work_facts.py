"""What Brigade knows about work already planned or being built, for the Publisher.

The tracker cannot say that a To Do Sub-task is in a plan. Brigade's database can, and so can the
plan files in the project, which also cover plans made from the command line. Whatever cannot be
read counts against editing: its whole Story is protected, so the user is asked first.
"""

import re
from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from core.db.models import StoryRun, SubTask
from core.db.repositories import story_runs as runs
from core.runs import PROJECT_FOLDER, RUNS_FOLDER, run_directory
from pipeline.control.process import state as build
from pipeline.control.process.processes import CommandLine
from pipeline.planning.plan.plan_file import PLAN_FILE_NAME, PlanFileError, load_plan
from pipeline.publisher.tracker_copy.states import Facts

_RUN_STORY = re.compile(r"^([A-Z][A-Z0-9_]{0,9}-[1-9][0-9]{0,9})-")


@dataclass
class _Found:
    planned: set[str] = field(default_factory=set)
    protected: set[str] = field(default_factory=set)
    busy: set[str] = field(default_factory=set)

    def facts(self) -> Facts:
        return Facts(frozenset(self.planned), frozenset(self.protected), frozenset(self.busy))


def _plan(root: Path, run_id: str) -> dict | None:
    try:
        return load_plan(root, run_id)
    except (PlanFileError, ValueError):
        return None


def _tasks(record: dict) -> set[str]:
    return {task["jira_key"] for task in record["tasks"] if task.get("jira_key")}


def _running(root: Path, run_id: str, lines: CommandLine) -> bool:
    try:
        return build.build_state(run_directory(root, run_id), run_id, lines, quick=True) == (
            build.RUNNING
        )
    except ValueError:
        return False


def _from_database(
    found: _Found, session: Session, project_id: int, root: Path | None, lines: CommandLine
) -> None:
    rows = session.scalars(select(StoryRun).where(StoryRun.project_id == project_id)).all()
    started = select(SubTask.key).join(StoryRun, SubTask.story_run_id == StoryRun.id)
    found.planned.update(session.scalars(started.where(StoryRun.project_id == project_id)))
    for row in rows:
        if row.status == runs.PLANNING:
            found.protected.add(row.story_key)
            found.busy.add(row.story_key)
            continue
        if root is None or row.run_id is None:
            continue
        if _running(root, row.run_id, lines):
            found.busy.add(row.story_key)
        if row.status in (runs.WAITING, runs.APPROVED):
            record = _plan(root, row.run_id)
            if record is None:
                found.protected.add(row.story_key)
            else:
                found.planned.update(_tasks(record))


def _from_files(found: _Found, root: Path, lines: CommandLine) -> None:
    folder = root / PROJECT_FOLDER / RUNS_FOLDER
    if not folder.is_dir():
        return
    for run in folder.iterdir():
        if not (run / PLAN_FILE_NAME).is_file():
            continue
        record = _plan(root, run.name)
        story = _RUN_STORY.match(run.name)
        if record is None:
            if story:
                found.protected.add(story[1])
            continue
        if (record.get("approval") or {}).get("status") != "superseded":
            found.planned.update(_tasks(record))
        key = (record.get("source") or {}).get("key")
        if key and _running(root, run.name, lines):
            found.busy.add(key)


def work_facts(session: Session, project_id: int, root: Path | None, lines: CommandLine) -> Facts:
    found = _Found()
    _from_database(found, session, project_id, root, lines)
    if root is not None:
        _from_files(found, root, lines)
    return found.facts()
