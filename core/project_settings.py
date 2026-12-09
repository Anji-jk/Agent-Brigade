"""The settings of one project: the shared settings with that project's row laid over them.

Everything downstream takes a Settings, so a use case asks here for its project's copy and the
rest of the code stays as it is. A project's folder, branch, repository, tracker, key code and
board number come only from its row; the Jira site, status names, limits and the docs folder
fall back to the shared value.
"""

from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from core.db import get_session, init_db, make_engine
from core.db.models import Project, StoryRun
from core.settings import Settings

NO_PROJECT = "No project yet: add one on the Projects page."

# columns that fall back to the shared setting when empty: column -> setting
OPTIONAL = {
    "docs_dir": "docs_dir",
    "jira_site_url": "jira_site_url",
    "jira_sync": "jira_sync",
    "status_todo": "jira_status_todo",
    "status_in_progress": "jira_status_in_progress",
    "status_in_review": "jira_status_in_review",
    "status_done": "jira_status_done",
    "status_error": "jira_status_error",
    "max_retries": "max_retries",
    "max_parallel": "max_parallel",
    "test_timeout": "test_timeout",
}


class ProjectError(ValueError):
    """The project cannot be told from what was given."""


class UnknownProject(ProjectError):
    """No such project."""


def seed_env_project(session: Session, base: Settings) -> Project | None:
    """The project .env names becomes the first row, once. The row is never overwritten after.

    An older row of that name with no Jira key is given .env's key. Returns the row of that
    name, or None when .env names no folder or the projects are already managed on the page.
    """
    name = base.resolved_project_name
    if not name or base.project_path is None:
        return None
    key = base.jira_project_key or None
    row = session.scalars(select(Project).where(Project.name == name)).first()
    if row is None:
        if session.scalars(select(Project.id).limit(1)).first() is not None:
            return None
        row = Project(
            name=name,
            repository=base.repository or None,
            local_path=str(base.project_path),
            base_branch=base.base_branch,
            tracker=base.tracker,
            tracker_key=key,
        )
        session.add(row)
    elif row.tracker_key is None and key and _with_key(session, key) is None:
        row.tracker_key = key
    session.flush()
    return row


def _with_key(session: Session, key: str) -> Project | None:
    return session.scalars(select(Project).where(Project.tracker_key == key)).first()


def _all(session: Session, base: Settings) -> list[Project]:
    seed_env_project(session, base)
    rows = list(session.scalars(select(Project)))
    if not rows:
        raise ProjectError(NO_PROJECT)
    return rows


def find_project(session: Session, base: Settings, project_id: int | None) -> Project:
    """The project with this id; with no id, the only one there is."""
    if project_id is not None:
        row = session.get(Project, project_id)
        if row is None:
            raise UnknownProject(f"Project {project_id} was not found.")
        return row
    rows = _all(session, base)
    if len(rows) > 1:
        raise ProjectError("Choose a project.")
    return rows[0]


def project_for_key(session: Session, base: Settings, issue_key: str) -> Project:
    """The project an item key such as PAY-12 belongs to.

    With one project it is that one, and the story-key check refuses a key of another space.
    """
    rows = _all(session, base)
    if len(rows) == 1:
        return rows[0]
    prefix = issue_key.strip().upper().rpartition("-")[0]
    for row in rows:
        if prefix and row.tracker_key == prefix:
            return row
    raise UnknownProject(f"{issue_key} belongs to no project here.")


def settings_for(base: Settings, project: Project) -> Settings:
    key = project.tracker_key or ""
    own = {
        setting: getattr(project, column)
        for column, setting in OPTIONAL.items()
        if getattr(project, column) is not None
    }
    return base.model_copy(
        update={
            "project_id": project.id,
            "project_name": project.name,
            "project_path": Path(project.local_path) if project.local_path else None,
            "base_branch": project.base_branch,
            "repository": project.repository or "",
            "tracker": project.tracker or "jira",
            "tracker_key": key,
            "jira_project_key": key,
            "github_project_number": project.board_number,
            "worktree_root": base.worktrees_dir / key if key else base.worktrees_dir,
            **own,
        }
    )


def settings_for_run(session: Session, base: Settings, run_id: str) -> Settings:
    """The settings of the project a run belongs to; `base` for a run with no row."""
    row = session.scalars(select(StoryRun).where(StoryRun.run_id == run_id)).first()
    if row is None:
        return base
    project = session.get(Project, row.project_id)
    if project is None:
        return base
    own = settings_for(base, project)
    # a run begun before projects had their own folder has its worktrees directly under the root
    if (base.worktrees_dir / run_id).is_dir():
        return own.model_copy(update={"worktree_root": base.worktrees_dir})
    return own


def command_settings(
    base: Settings, *, run_id: str | None = None, issue_key: str | None = None
) -> Settings:
    """The settings a command line works with: the project of its run id or story key.

    `base` itself while there is no database or no project yet: .env is then all there is.
    """
    if not base.db_path.is_file():
        return base
    engine = init_db(make_engine(base.db_path))
    try:
        with get_session(engine) as session:
            if run_id is not None:
                return settings_for_run(session, base, run_id)
            seed_env_project(session, base)
            if session.scalars(select(Project.id).limit(1)).first() is None:
                return base
            return settings_for(base, project_for_key(session, base, issue_key or ""))
    finally:
        engine.dispose()
