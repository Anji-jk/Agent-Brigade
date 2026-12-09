"""A GitHub project's repository and board: what its keys point into, so locked once it has work.

A key such as SMT-12 is issue 12 of the project's repository and its status a card on its board,
as a Jira key belongs to its site: with items, chats or runs, neither may change.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.services.common.planning_types import Conflict
from core.db.models import ChatSession, Project, StoryRun, TrackerItem


def check_github_locks(
    session: Session, row: Project, tracker: str, repository: str, board: int | None
) -> None:
    """Refuses a new repository or board for a saved GitHub project that has work."""
    if tracker != "github" or not has_work(session, row):
        return
    if row.repository and repository != row.repository:
        raise Conflict(
            f"The repository cannot change: this project already has work in {row.repository}."
        )
    if row.board_number is not None and board != row.board_number:
        raise Conflict(
            f"The board cannot change: this project already has work on board {row.board_number}."
        )


def has_work(session: Session, row: Project) -> bool:
    """Whether the project has items, chats or runs."""
    return any(
        session.scalar(select(model).where(model.project_id == row.id).limit(1)) is not None
        for model in (TrackerItem, ChatSession, StoryRun)
    )
