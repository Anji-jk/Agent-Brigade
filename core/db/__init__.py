"""The central database. Import models from core.db.models, sessions from here."""

from sqlalchemy import Engine

from core.db.conversion import convert_ids
from core.db.engine import get_engine, get_session, make_engine, session_factory
from core.db.models import Base
from core.db.upgrade import add_missing_columns, fill_project_ids


def init_db(engine: Engine | None = None) -> Engine:
    """Create missing tables, then add columns an older brigade.db lacks and fill the project ids
    of its rows. Safe on every start.

    A database with number ids is converted to readable ids once (conversion.py), after a copy.

    Never drops or overwrites what is there. No migrations yet: Alembic comes once the schema
    settles; until then a new column must allow empty values (see upgrade.py).
    """
    engine = engine or get_engine()
    Base.metadata.create_all(engine)
    add_missing_columns(engine)
    fill_project_ids(engine)
    convert_ids(engine)
    return engine


__all__ = [
    "Base",
    "get_engine",
    "get_session",
    "init_db",
    "make_engine",
    "session_factory",
]
