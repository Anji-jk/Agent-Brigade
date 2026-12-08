import pytest
from sqlalchemy import Integer, MetaData, text

from core.db import conversion as converting
from core.db import get_session, init_db, make_engine
from core.db.ids import PrefixedId
from core.db.models import Base
from tests.doubles.projects import add_project

ROWS = (
    "INSERT INTO projects (id, name, local_path, base_branch) VALUES (1, 'A', 'a', 'main')",
    "INSERT INTO tracker_items (key, project_id, type, summary) VALUES ('AA-1', 1, 'story', 's')",
    "INSERT INTO story_runs (id, project_id, story_key, status) VALUES (4, 1, 'AA-1', 'x')",
    "INSERT INTO sub_tasks (id, story_run_id, key, status) VALUES (1, 4, 'AA-1', 'done')",
    "INSERT INTO attempts (id, sub_task_id, number) VALUES (2, 1, 1)",
    "INSERT INTO merges (id, attempt_id, kind) VALUES (1, 2, 'real')",
)
TABLES = ("projects", "tracker_items", "story_runs", "sub_tasks", "attempts", "merges")


@pytest.fixture
def old_database(tmp_path):
    """A brigade.db with number ids, as it was before ids were readable."""
    engine = make_engine(tmp_path / "brigade.db")
    old = MetaData()
    for table in Base.metadata.sorted_tables:
        if table.name == "id_counters":
            continue
        for column in table.to_metadata(old).columns:
            if isinstance(column.type, PrefixedId):
                column.type = Integer()
    old.create_all(engine)
    with engine.begin() as connection:
        for row in ROWS:
            connection.execute(text(row))
    yield engine
    engine.dispose()


def stored(engine, query):
    with engine.connect() as connection:
        return [row[0] for row in connection.execute(text(query))]


def row_counts(engine):
    return [stored(engine, f"SELECT COUNT(*) FROM {table}")[0] for table in TABLES]


def test_an_old_database_keeps_every_row_and_link(old_database, tmp_path):
    before = row_counts(old_database)
    init_db(old_database)
    assert (tmp_path / "brigade-before-ids.db").is_file()
    assert row_counts(old_database) == before
    assert stored(old_database, "SELECT id FROM story_runs") == ["RUN-4"]
    assert stored(old_database, "SELECT sub_task_id FROM attempts") == ["TSK-1"]
    assert stored(old_database, "SELECT project_id FROM attempts") == ["PRO-1"]
    assert stored(old_database, "SELECT project_id FROM merges") == ["PRO-1"]
    assert stored(old_database, "PRAGMA foreign_key_check") == []
    assert converting.convert_ids(old_database) is None


def test_the_next_id_follows_the_highest_old_one(old_database, tmp_path):
    init_db(old_database)
    with get_session(old_database) as session:
        assert add_project(session, "B", tmp_path / "b", "BB").id == 2
    assert stored(old_database, "SELECT last FROM id_counters WHERE prefix = 'RUN'") == [4]


def test_a_conversion_that_fails_half_way_changes_nothing(old_database, monkeypatch):
    done = []

    def fail_on_the_third(cursor, table, dialect):
        done.append(table.name)
        if len(done) == 3:
            raise RuntimeError("stopped half way")
        real(cursor, table, dialect)

    real = converting._rebuild
    monkeypatch.setattr(converting, "_rebuild", fail_on_the_third)
    with pytest.raises(RuntimeError, match="half way"):
        init_db(old_database)
    assert stored(old_database, "SELECT id FROM projects") == [1]
    assert stored(old_database, "SELECT sub_task_id FROM attempts") == [1]
