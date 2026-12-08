"""Give a brigade.db made with number ids its readable ids, once, keeping every row.

SQLite cannot change a column's type, so every table with ids is rebuilt: a new table, the rows
copied with their prefixes, the old one dropped and the new one renamed. All of it is one
transaction, after a copy of the whole file is saved beside it.
"""

import sqlite3
from pathlib import Path

from sqlalchemy import Engine, Integer, inspect
from sqlalchemy.schema import CreateIndex, CreateTable

from core.db.ids import PrefixedId
from core.db.models import Base

COPY_NAME = "brigade-before-ids"


class ConversionError(RuntimeError):
    """The database was left as it was; the message says why."""


def convert_ids(engine: Engine) -> Path | None:
    """Convert a database with number ids; return the saved copy, or None if there was none."""
    if not _has_number_ids(engine):
        return None
    _refuse_unknown_columns(engine)
    raw = engine.raw_connection()
    connection = raw.driver_connection
    isolation = connection.isolation_level
    connection.isolation_level = None  # BEGIN and COMMIT are written out below
    cursor = connection.cursor()
    try:
        copy = _save_copy(connection, Path(engine.url.database))
        cursor.execute("PRAGMA foreign_keys=OFF")  # only works outside a transaction
        cursor.execute("BEGIN IMMEDIATE")
        try:
            if not _is_number_column(cursor, "projects"):  # another process converted it
                cursor.execute("COMMIT")
                return None
            broken_before = len(cursor.execute("PRAGMA foreign_key_check").fetchall())
            _convert_all(cursor, engine.dialect)
            if len(cursor.execute("PRAGMA foreign_key_check").fetchall()) > broken_before:
                raise ConversionError("Converting would break links between rows.")
            cursor.execute("COMMIT")
        except BaseException:
            cursor.execute("ROLLBACK")
            raise
        return copy
    finally:
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
        connection.isolation_level = isolation
        raw.close()


def _prefixed_tables() -> list:
    return [
        table
        for table in Base.metadata.sorted_tables
        if any(isinstance(column.type, PrefixedId) for column in table.columns)
    ]


def _has_number_ids(engine: Engine) -> bool:
    inspector = inspect(engine)
    if "projects" not in inspector.get_table_names():
        return False
    columns = {c["name"]: c["type"] for c in inspector.get_columns("projects")}
    return isinstance(columns["id"], Integer)


def _is_number_column(cursor, table: str) -> bool:
    columns = cursor.execute(f'PRAGMA table_info("{table}")').fetchall()
    return any(name == "id" and "INT" in kind.upper() for _, name, kind, *_ in columns)


def _refuse_unknown_columns(engine: Engine) -> None:
    """Rebuilding would lose a column the models do not know."""
    inspector = inspect(engine)
    for table in _prefixed_tables():
        extra = {c["name"] for c in inspector.get_columns(table.name)} - set(table.columns.keys())
        if extra:
            raise ConversionError(
                f"{table.name} has columns this version does not know ({', '.join(sorted(extra))})."
            )


def _save_copy(connection: sqlite3.Connection, database: Path) -> Path:
    copy, number = database.with_name(f"{COPY_NAME}.db"), 1
    while copy.exists():
        number += 1
        copy = database.with_name(f"{COPY_NAME}-{number}.db")
    target = sqlite3.connect(copy)
    try:
        connection.backup(target)
    finally:
        target.close()
    return copy


def _convert_all(cursor, dialect) -> None:
    for table in _prefixed_tables():
        key = next(iter(table.primary_key.columns))
        highest = None
        if isinstance(key.type, PrefixedId):
            highest = cursor.execute(f'SELECT MAX("{key.name}") FROM "{table.name}"').fetchone()[0]
        _rebuild(cursor, table, dialect)
        if highest is not None:
            cursor.execute(
                "INSERT OR REPLACE INTO id_counters (prefix, last) VALUES (?, ?)",
                (key.type.prefix, int(highest)),
            )


def _rebuild(cursor, table, dialect) -> None:
    new = f"{table.name}__new"
    create = str(CreateTable(table).compile(dialect=dialect))
    name = dialect.identifier_preparer.format_table(table)
    cursor.execute(create.replace(f"CREATE TABLE {name} ", f'CREATE TABLE "{new}" ', 1))
    names, values = [], []
    for column in table.columns:
        quoted = f'"{column.name}"'
        names.append(quoted)
        if isinstance(column.type, PrefixedId):
            prefix = column.type.prefix
            values.append(
                f"CASE WHEN {quoted} IS NULL THEN NULL "
                f"ELSE '{prefix}-' || CAST({quoted} AS INTEGER) END"
            )
        else:
            values.append(quoted)
    cursor.execute(
        f'INSERT INTO "{new}" ({", ".join(names)}) SELECT {", ".join(values)} FROM "{table.name}"'
    )
    cursor.execute(f'DROP TABLE "{table.name}"')
    cursor.execute(f'ALTER TABLE "{new}" RENAME TO "{table.name}"')
    for index in table.indexes:
        cursor.execute(str(CreateIndex(index).compile(dialect=dialect)))
