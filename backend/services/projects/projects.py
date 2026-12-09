"""The Projects use cases: list, add, edit, a folder's branches and the shared defaults.

A key code (a Jira space or a GitHub key code) and a folder each belong to one project. The key,
the tracker and a GitHub project's repository and board cannot change once the project has
items, chats or runs, the Jira site once it has items or runs, and the folder once it has runs,
because what is stored would then point somewhere else. A GitHub project needs a repository and
a board number; a Jira project has no board number.
"""

import re
import threading
from pathlib import Path
from urllib.parse import urlsplit

from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from backend.schemas.project import ProjectDefaultsOut, ProjectIn
from backend.services.common.planning_types import Conflict, NotFound, PlanningServiceError
from backend.services.projects.github_locks import check_github_locks
from core.db import get_session
from core.db.models import ChatSession, Project, StoryRun, TrackerItem
from core.db.repositories.projects import list_projects
from core.project_settings import settings_for
from core.settings import Settings, relative_docs_folder
from core.trackers.factory import browse_template
from pipeline.workspace.vcs.git import GitError, commit_of, repository_root, run_git

KEY_CODE = re.compile(r"[A-Z][A-Z0-9_]{0,9}")  # a Jira project key and a GitHub key code alike
KEY_RULE = "start with a letter, then letters, digits or underscores, 10 characters at most"
TRACKERS = ["jira", "github"]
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

    def browse_template(self, row: Project) -> str:
        """The address of one of the project's items, as its tracker gives it."""
        return browse_template(settings_for(self._base, row))

    def branches(self, folder: str) -> list[str]:
        root = _repository(folder)
        names = run_git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads")
        return sorted(n for n in names.splitlines() if not n.startswith(ATTEMPT_BRANCHES))

    def defaults(self) -> ProjectDefaultsOut:
        base = self._base
        return ProjectDefaultsOut(
            trackers=TRACKERS,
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
        tracker, board = _tracker_and_board(data, row)
        jira = tracker == "jira"
        if not name:
            raise PlanningServiceError("Give the project a name.")
        if not KEY_CODE.fullmatch(key):
            raise PlanningServiceError(
                f"{data.tracker_key} is not a key code such as SMT: {KEY_RULE}."
            )
        if any(p.name == name for p in others):
            raise Conflict(f"A project named {name} already exists.")
        if any(p.tracker_key == key for p in others):
            raise Conflict(f"The key {key} already belongs to another project.")
        repository = _repository_name(data, row)
        _check_board(tracker, board, repository)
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
        site = _site(data.jira_site_url, self._base.jira_site_url) if jira else None
        if row.id is not None:
            self._check_locks(session, row, tracker, key, site, root)
            check_github_locks(session, row, tracker, repository, board)

        row.name, row.tracker_key, row.local_path = name, key, str(root)
        row.tracker, row.board_number = tracker, board
        row.base_branch, row.docs_dir, row.jira_site_url = branch, docs, site
        if "repository" in data.model_fields_set:
            row.repository = repository or None
        for field in STATUSES:
            setattr(row, field, (getattr(data, field) or "").strip() or None)
        for field in PLAIN:
            setattr(row, field, getattr(data, field))

    def _check_locks(
        self, session: Session, row: Project, tracker: str, key: str, site: str | None, root: Path
    ) -> None:
        def has(model) -> bool:
            return (
                session.scalar(select(model).where(model.project_id == row.id).limit(1)) is not None
            )

        used = any(map(has, (TrackerItem, ChatSession, StoryRun)))
        current = row.tracker or "jira"
        if used and current != tracker:
            raise Conflict(
                f"The tracker cannot change: this project already has work in {current}."
            )
        if row.tracker_key and key != row.tracker_key and used:
            raise Conflict(
                "The key code cannot change: this project already has work under "
                f"{row.tracker_key}."
            )
        shared = self._base.jira_site_url
        old = row.jira_site_url or shared
        moved = old and (site or shared) != old  # a project with no site yet may be given one
        if moved and (has(TrackerItem) or has(StoryRun)):
            raise Conflict("The Jira site cannot change: this project already has work on it.")
        if _root_of(row.local_path) != root and has(StoryRun):
            raise Conflict("The folder cannot change: this project already has runs in it.")


def _repository_name(data: ProjectIn, row: Project) -> str:
    """The repository the form names; one it does not send is the one the row has."""
    if "repository" in data.model_fields_set:
        return (data.repository or "").strip()
    return row.repository or ""


def _tracker_and_board(data: ProjectIn, row: Project) -> tuple[str, int | None]:
    """The tracker and board the form names; ones it does not send are the ones the row has."""
    sent = data.model_fields_set
    tracker = data.tracker if "tracker" in sent else row.tracker or "jira"
    board = data.board_number if "board_number" in sent else row.board_number
    return tracker, board


def _check_board(tracker: str, board: int | None, repository: str) -> None:
    """A GitHub project needs a repository and a board; a Jira project has no board."""
    if tracker == "jira":
        if board is not None:
            raise PlanningServiceError("A Jira project has no board number.")
        return
    if not repository:
        raise PlanningServiceError("Give the GitHub project's repository, such as owner/name.")
    if board is None:
        raise PlanningServiceError("Give the GitHub project's board number.")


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
