"""Queries for the projects table. In core, so both the pipeline and the backend can use them."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from core.db.models import Project


def list_projects(session: Session) -> list[Project]:
    return list(session.scalars(select(Project).order_by(Project.name)))
