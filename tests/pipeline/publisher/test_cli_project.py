"""The Publisher's lookup command reads the space of the project the agent was started for."""

from core.db import get_session, init_db, make_engine
from pipeline.publisher.cli import run
from tests.doubles.jira import FakeJira
from tests.doubles.projects import add_project
from tests.pipeline.planning.ready.test_readiness import settings


def test_the_lookup_command_reads_the_chosen_space(tmp_path):
    base = settings(tmp_path, jira_project_key="AA")  # .env's own space
    engine = init_db(make_engine(base.db_path))
    with get_session(engine) as session:
        add_project(session, "A", tmp_path / "a", "AA")
        other = add_project(session, "B", tmp_path / "b", "BB").id
    engine.dispose()
    jira = FakeJira().add("AA-1", "epic", "Mine").add("BB-1", "epic", "Theirs")

    chosen = base.model_copy(update={"project_id": other})
    code, answer = run(
        ["epics"], settings=chosen, tracker_factory=lambda own: jira.tracker(own.jira_project_key)
    )
    assert code == 0, answer
    assert "BB-1" in str(answer) and "AA-1" not in str(answer)
