"""Readable ids: the database holds PRO-1, RUN-4 and so on, and Python keeps the number.

A column of type PrefixedId writes the prefix and reads it off again, so queries, services and
web addresses work with plain numbers while the database stays readable on its own. Numbers come
from one counter per prefix, so no number is used twice. Text order would put ATT-10 before
ATT-2, so order by an id with in_id_order.
"""

from sqlalchemy import Connection, String, func, text
from sqlalchemy.types import TypeDecorator


class PrefixedId(TypeDecorator):
    impl = String
    cache_ok = True

    def __init__(self, prefix: str) -> None:
        super().__init__()
        self.prefix = prefix

    def process_bind_param(self, value, dialect):
        return None if value is None else f"{self.prefix}-{int(value)}"

    def process_result_value(self, value, dialect):
        return None if value is None else int(str(value).rpartition("-")[2])


def next_number(connection: Connection, prefix: str) -> int:
    """The next number of a prefix. One statement, so two processes never get the same."""
    return connection.execute(
        text(
            "INSERT INTO id_counters (prefix, last) VALUES (:prefix, 1) "
            "ON CONFLICT (prefix) DO UPDATE SET last = last + 1 RETURNING last"
        ),
        {"prefix": prefix},
    ).scalar_one()


def in_id_order(column, newest_first: bool = False) -> tuple:
    """order_by terms that follow the number: shorter ids first, then by text."""
    terms = (func.length(column), column)
    return tuple(term.desc() for term in terms) if newest_first else terms
