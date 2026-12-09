"""The Projects use cases: list, add, edit, a folder's branches and the shared defaults.

A Jira space and a folder each belong to one project. The Jira key cannot change once the
project has Jira items, chats or runs, the Jira site once it has items or runs, and the folder
once it has runs, because what is stored would then point somewhere else.
"""

import re
import threading
from pathlib import Path
from urllib.parse import urlsplit

from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from backend.schemas.project import ProjectDefaultsOut, ProjectIn
from backend.services.common.planning_types import Conflict, NotFound, PlanningServiceError
from core.db import get_session
from core.db.models import ChatSession, Project, StoryRun, TrackerItem
from core.db.repositories.projects import list_projects
from core.settings import Settings, relative_docs_folder
from pipeline.workspace.vcs.git import GitError, commit_of, repository_root, run_git

JIRA_KEY = re.compile(r"[A-Z][A-Z0-9_]{0,9}")
CLOUD_HOST = re.compile(r"[a-z0-9-]+\.(atlassian\.net|jira\.com)")
ATTEMPT_BRANCHES = "agent-attempt/"  # one try of one task: never a base branch
# the settings a project may leave empty: sent as they are
PLAIN = ("jira_sync", "max_retries", "max_parallel", "test_timeout")
STATUSES = (
    "status_todo",
    "status_in_progress",
    "status_in_review",
    "status_done",
    "status_error",
)


class ProjectService:
    def __init__(self, base: Settings, engine: Engine) -> None:
        self._base = base
        self._engine = engine
        self._lock = threading.Lock()  # one add or edit at a time: the checks stay true

    def projects(self) -> list[Project]:
        with get_session(self._engine) as session:
            return list_projects(session)

    def add(self, data: ProjectIn) -> Project:
        with self._lock, get_session(self._engine) as session:
            row = Project()
            self._fill(session, row, data)
            session.add(row)
            session.flush()
            return row

    def update(self, project_id: int, data: ProjectIn) -> Project:
        with self._lock, get_session(self._engine) as session:
            row = session.get(Project, project_id)
            if row is None:
                raise NotFound(f"Project {project_id} was not found.")
            self._fill(session, row, data)
            return row

    def branches(self, folder: str) -> list[str]:
        root = _repository(folder)
        names = run_git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads")
        return sorted(n for n in names.splitlines() if not n.startswith(ATTEMPT_BRANCHES))

    def defaults(self) -> ProjectDefaultsOut:
        base = self._base
        return ProjectDefaultsOut(
            docs_dir=base.docs_dir,
            jira_site_url=base.jira_site_url,
            jira_sync=base.jira_sync,
            status_todo=base.jira_status_todo,
            status_in_progress=base.jira_status_in_progress,
            status_in_review=base.jira_status_in_review,
            status_done=base.jira_status_done,
            status_error=base.jira_status_error,
            max_retries=base.max_retries,
            max_parallel=base.max_parallel,
            test_timeout=base.test_timeout,
        )

    def _fill(self, session: Session, row: Project, data: ProjectIn) -> None:
        """Check everything first, then write: a refused edit changes nothing."""
        others = [p for p in session.scalars(select(Project)) if p.id != row.id]
        name = data.name.strip()
        key = data.tracker_key.strip().upper()
        if not name:
            raise PlanningServiceError("Give the project a name.")
        if not JIRA_KEY.fullmatch(key):
            raise PlanningServiceError(f"{data.tracker_key} is not a Jira key such as SM.")
        if any(p.name == name for p in others):
            raise Conflict(f"A project named {name} already exists.")
        if any(p.tracker_key == key for p in others):
            raise Conflict(f"The Jira key {key} already belongs to another project.")
        root = _repository(data.local_path)
        # only a folder being taken is refused: older rows may already share one
        taken = row.id is None or _root_of(row.local_path) != root
        if taken and any(p.local_path and _root_of(p.local_path) == root for p in others):
            raise Conflict("That folder already belongs to another project.")
        branch = data.base_branch.strip()
        if commit_of(root, f"refs/heads/{branch}") is None:
            raise PlanningServiceError(f"The branch {branch} does not exist in {root}.")
        try:
            docs = relative_docs_folder(data.docs_dir) if data.docs_dir else None
        except ValueError as exc:
            raise PlanningServiceError(f"Docs folder: {exc}.") from None
        site = _site(data.jira_site_url, self._base.jira_site_url)
        if row.id is not None:
            self._check_locks(session, row, key, site, root)

        row.name, row.tracker_key, row.local_path = name, key, str(root)
        row.base_branch, row.docs_dir, row.jira_site_url = branch, docs, site
        if "repository" in data.model_fields_set:
            row.repository = (data.repository or "").strip() or None
        for field in STATUSES:
            setattr(row, field, (getattr(data, field) or "").strip() or None)
        for field in PLAIN:
            setattr(row, field, getattr(data, field))

    def _check_locks(
        self, session: Session, row: Project, key: str, site: str | None, root: Path
    ) -> None:
        def has(model) -> bool:
            return (
                session.scalar(select(model).where(model.project_id == row.id).limit(1)) is not None
            )

        if (
            row.tracker_key
            and key != row.tracker_key
            and any(map(has, (TrackerItem, ChatSession, StoryRun)))
        ):
            raise Conflict(
                "The Jira key cannot change: this project already has work under "
                f"{row.tracker_key}."
            )
        shared = self._base.jira_site_url
        old = row.jira_site_url or shared
        moved = old and (site or shared) != old  # a project with no site yet may be given one
        if moved and (has(TrackerItem) or has(StoryRun)):
            raise Conflict("The Jira site cannot change: this project already has work on it.")
        if _root_of(row.local_path) != root and has(StoryRun):
            raise Conflict("The folder cannot change: this project already has runs in it.")


def _site(value: str | None, shared: str) -> str | None:
    """A project's own Jira site; None means the shared one.

    The Jira email and token from .env are sent to it, so only a Jira Cloud address is taken,
    or the host .env already uses.
    """
    site = (value or "").strip().rstrip("/")
    if not site and not shared:
        raise PlanningServiceError(
            "Give the project's Jira site, such as https://your-name.atlassian.net."
        )
    if not site or site == shared:
        return site or None
    refused = PlanningServiceError(
        "Give the Jira site as https://your-name.atlassian.net, with nothing after it."
    )
    try:
        parts, own = urlsplit(site), urlsplit(shared)
    except ValueError:
        raise refused from None
    host = parts.netloc.lower()
    trusted = CLOUD_HOST.fullmatch(host) or (host and host == own.netloc.lower())
    if parts.scheme != "https" or parts.path or parts.query or parts.fragment or not trusted:
        raise refused
    return f"https://{host}"


def _repository(folder: str) -> Path:
    path = Path(folder.strip()).expanduser()
    if not folder.strip() or not path.is_dir():
        raise PlanningServiceError(f"{folder} is not a folder.")
    try:
        return repository_root(path)
    except GitError:
        raise PlanningServiceError(f"{folder} is not inside a Git repository.") from None


def _root_of(saved: str) -> Path:
    """The repository a saved folder is in (.env may name a folder inside it); else the folder."""
    try:
        return _repository(saved)
    except PlanningServiceError:
        return Path(saved).resolve()
