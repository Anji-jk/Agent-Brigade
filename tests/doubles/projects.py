"""A project row for tests that need more than the one .env names."""

from pathlib import Path

from sqlalchemy.orm import Session

from core.db.models import Project


def add_project(session: Session, name: str, folder: Path, tracker_key: str, **fields) -> Project:
    fields.setdefault("base_branch", "main")
    row = Project(name=name, local_path=str(folder), tracker_key=tracker_key, **fields)
    session.add(row)
    session.flush()
    return row
