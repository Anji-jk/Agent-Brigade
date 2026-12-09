import pytest
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from core.db import get_session, init_db, make_engine
from core.db.models import StoryRun, TrackerItem
from core.db.repositories.projects import list_projects
from core.project_settings import (
    ProjectError,
    UnknownProject,
    find_project,
    project_for_key,
    seed_env_project,
    settings_for,
    settings_for_run,
)
from core.settings import Settings, child_environment, relative_docs_folder
from tests.doubles.projects import add_project


@pytest.fixture
def base(tmp_path):
    return Settings(
        _env_file=None,
        data_dir=tmp_path / "data",
        project_path=tmp_path / "env",
        project_name="Env",
        jira_project_key="ENV",
    )


@pytest.fixture
def session(base):
    engine = init_db(make_engine(base.db_path))
    with get_session(engine) as session:
        yield session
    engine.dispose()


def run_of(session, project, run_id):
    session.add(TrackerItem(key="PAY-1", project_id=project.id, type="story", summary="s"))
    session.flush()
    session.add(StoryRun(project_id=project.id, story_key="PAY-1", run_id=run_id, status="x"))
    session.flush()


def test_settings_for_takes_identity_from_the_row(session, base, tmp_path):
    row = add_project(session, "Payroll", tmp_path / "pay", "PAY", max_parallel=2, jira_sync=False)
    one = settings_for(base, row)
    assert (one.project_id, one.project_name, one.jira_project_key) == (row.id, "Payroll", "PAY")
    assert one.project_path == tmp_path / "pay"
    assert one.max_parallel == 2 and one.jira_sync is False
    assert one.max_retries == base.max_retries and one.jira_status_done == "Done"
    assert one.worktrees_dir == base.worktrees_dir / "PAY"


def test_settings_for_carries_tracker_key_and_board_number(session, base, tmp_path):
    row = add_project(
        session,
        "Pay",
        tmp_path / "pay",
        "SMT",
        tracker="github",
        board_number=4,
        repository="org/pay",
    )
    one = settings_for(base, row)
    assert (one.tracker, one.tracker_key, one.jira_project_key) == ("github", "SMT", "SMT")
    assert (one.github_project_number, one.repository) == (4, "org/pay")
    assert one.worktrees_dir == base.worktrees_dir / "SMT"


def test_a_jira_row_has_no_board_number_in_its_settings(session, base, tmp_path):
    one = settings_for(base, add_project(session, "Pay", tmp_path / "pay", "PAY"))
    assert (one.tracker, one.tracker_key, one.github_project_number) == ("jira", "PAY", None)


def test_a_row_without_a_key_has_an_empty_tracker_key(session, base, tmp_path):
    one = settings_for(base, add_project(session, "Old", tmp_path / "old", None))
    assert one.tracker_key == ""


def test_project_for_key_matches_tracker_key(session, base, tmp_path):
    add_project(session, "A", tmp_path / "a", "AA")
    add_project(session, "Pay", tmp_path / "pay", "SMT", tracker="github", board_number=4)
    assert project_for_key(session, base, "SMT-12").name == "Pay"
    assert project_for_key(session, base, "aa-1").name == "A"


def test_the_env_project_takes_the_tracker_env_names(session, base):
    github = base.model_copy(update={"tracker": "github"})
    assert seed_env_project(session, github).tracker == "github"


def test_a_project_has_its_own_jira_site_or_the_shared_one(session, base, tmp_path):
    shared = base.model_copy(update={"jira_site_url": "https://x.atlassian.net"})
    own = add_project(
        session, "Payroll", tmp_path / "pay", "PAY", jira_site_url="https://pay.atlassian.net"
    )
    plain = add_project(session, "Help", tmp_path / "help", "HD")
    assert settings_for(shared, own).jira_site_url == "https://pay.atlassian.net"
    assert settings_for(shared, plain).jira_site_url == "https://x.atlassian.net"


def test_a_row_without_a_key_borrows_nothing_from_env(session, base, tmp_path):
    row = add_project(session, "Old", tmp_path / "old", None)
    one = settings_for(base, row)
    assert (one.jira_project_key, one.repository) == ("", "")
    assert one.worktrees_dir == base.worktrees_dir


def test_the_env_project_is_the_first_row(session, base):
    row = seed_env_project(session, base)
    assert (row.name, row.tracker_key, row.base_branch) == ("Env", "ENV", "main")


def test_a_renamed_project_is_not_seeded_again(session, base):
    seed_env_project(session, base).name = "Renamed"
    session.flush()
    seed_env_project(session, base)
    assert [p.name for p in list_projects(session)] == ["Renamed"]


def test_env_never_overwrites_a_row(session, base):
    seed_env_project(session, base).base_branch = "dev"
    session.flush()
    assert seed_env_project(session, base).base_branch == "dev"


def test_an_old_row_named_as_env_gets_the_tracker_key_once(session, base, tmp_path):
    add_project(session, "Env", tmp_path / "env", None)
    assert seed_env_project(session, base).tracker_key == "ENV"


def test_two_projects_need_a_choice(session, base, tmp_path):
    add_project(session, "A", tmp_path / "a", "AA")
    add_project(session, "B", tmp_path / "b", "BB")
    with pytest.raises(ProjectError, match="Choose a project"):
        find_project(session, base, None)
    assert project_for_key(session, base, "BB-3").name == "B"
    with pytest.raises(UnknownProject):
        project_for_key(session, base, "ZZ-1")
    with pytest.raises(UnknownProject):
        find_project(session, base, 99)


def test_the_only_project_is_the_choice(session, base):
    assert find_project(session, base, None).name == "Env"
    # one project: a wrong key is left for the story-key check to refuse
    assert project_for_key(session, base, "ZZ-1").name == "Env"


def test_no_project_at_all(session, base):
    empty = base.model_copy(update={"project_path": None})
    with pytest.raises(ProjectError, match="No project yet"):
        find_project(session, empty, None)


def test_a_run_is_built_with_its_project(session, base, tmp_path):
    row = add_project(session, "Payroll", tmp_path / "pay", "PAY")
    run_of(session, row, "PAY-1-x")
    assert settings_for_run(session, base, "PAY-1-x").worktrees_dir == base.worktrees_dir / "PAY"
    assert settings_for_run(session, base, "no-such-run") is base


def test_a_run_with_worktrees_under_the_root_keeps_them(session, base, tmp_path):
    row = add_project(session, "Payroll", tmp_path / "pay", "PAY")
    run_of(session, row, "PAY-1-x")
    (base.worktrees_dir / "PAY-1-x").mkdir(parents=True)
    own = settings_for_run(session, base, "PAY-1-x")
    assert own.worktrees_dir == base.worktrees_dir and own.project_path == tmp_path / "pay"


def test_two_projects_cannot_share_a_tracker_key(session, tmp_path):
    add_project(session, "A", tmp_path / "a", "AA")
    with pytest.raises(IntegrityError):
        add_project(session, "B", tmp_path / "b", "AA")
    session.rollback()


def test_an_old_database_gains_the_new_columns(tmp_path):
    engine = make_engine(tmp_path / "old.db")
    with engine.begin() as connection:
        connection.execute(
            text(
                "CREATE TABLE projects (id INTEGER PRIMARY KEY, name VARCHAR NOT NULL UNIQUE, "
                "repository VARCHAR, local_path VARCHAR NOT NULL, base_branch VARCHAR NOT NULL)"
            )
        )
    init_db(engine)
    columns = {c["name"] for c in inspect(engine).get_columns("projects")}
    assert {"tracker_key", "max_parallel", "status_done"} <= columns
    engine.dispose()


def test_the_child_environment_adds_to_this_one(monkeypatch):
    monkeypatch.setenv("SOMETHING_HERE", "1")
    env = child_environment({"BRIGADE_PROJECT_ID": "2"})
    assert env["SOMETHING_HERE"] == "1" and env["BRIGADE_PROJECT_ID"] == "2"


def test_the_docs_folder_stays_inside_the_project():
    assert relative_docs_folder(" docs\\api/ ") == "docs/api"
    with pytest.raises(ValueError, match="inside the project"):
        relative_docs_folder("../x")
