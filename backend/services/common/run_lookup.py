"""Finding a run: its database row, its project's settings and its repository folder."""

from pathlib import Path

from sqlalchemy.orm import Session

from backend.services.common.planning_types import NotFound, PlanningServiceError
from core.db.models import StoryRun
from core.db.repositories import story_runs as runs
from core.project_settings import NO_PROJECT, seed_env_project, settings_for_run
from core.runs import RunIdError, validate_run_id
from core.settings import Settings
from pipeline.workspace.vcs.git import GitError, repository_root

_ROOTS: dict[Path, Path] = {}  # folder -> its repository's top folder, once found


def project_root(settings: Settings) -> Path:
    """The project's repository folder. Asking Git costs about a second on some Windows setups
    and every page read needs it, so a found answer is kept (a repository does not move while
    the server runs); a failure is never kept, so fixing the folder and retrying works."""
    folder = settings.project_path
    if folder is None:
        raise PlanningServiceError(NO_PROJECT)
    if folder in _ROOTS:
        return _ROOTS[folder]
    try:
        _ROOTS[folder] = repository_root(folder)
    except GitError as exc:
        raise PlanningServiceError(str(exc)) from None
    return _ROOTS[folder]


def open_run(session: Session, base: Settings, run_id: str) -> tuple[StoryRun, Settings]:
    """The run's row and the settings of its project, or NotFound: a run id that cannot be one
    is not found either."""
    seed_env_project(session, base)
    try:
        validate_run_id(run_id)
    except RunIdError:
        raise NotFound(f"Run {run_id} was not found in this project.") from None
    row = runs.run_by_id(session, run_id)
    if row is None:
        raise NotFound(f"Run {run_id} was not found in this project.")
    return row, settings_for_run(session, base, run_id)
