import pytest
from pydantic import SecretStr
from sqlalchemy import select

from core.db import get_session, make_engine
from core.db.models import Project
from core.settings import Settings
from core.trackers.jira import __main__ as cli
from core.trackers.jira import sync as sync_module
from core.trackers.jira.client import JiraClient
from core.trackers.jira.errors import JiraError
from core.trackers.jira.sync import board_items
from core.trackers.sync import SyncError
from tests.doubles.jira import FakeJira


def board() -> FakeJira:
    return (
        FakeJira()
        .add("SMT-2", "epic", "Profile")
        .add("SMT-10", "story", "Export", "SMT-2")
        .add("SMT-11", "sub-task", "Formatter", "SMT-10", "Acceptance criteria:\n- works")
        .add("KAN-1", "story", "Another space")
    )


def test_board_items_reads_only_the_space():
    items = board_items(board().client(), "SMT")
    assert [(i.key, i.type, i.parent_key) for i in items] == [
        ("SMT-2", "epic", None),
        ("SMT-10", "story", "SMT-2"),
        ("SMT-11", "sub-task", "SMT-10"),
    ]


def test_a_jira_error_is_raised_before_anything_is_synced():
    jira = board()
    jira.down = True
    with pytest.raises(Exception, match="unreachable"):
        board_items(jira.client(), "SMT")


def test_an_empty_space_key_is_refused_before_reading_jira():
    jira = board()
    with pytest.raises(SyncError, match="no Jira key"):
        board_items(jira.client(), "")
    assert jira.requests == []


def test_a_space_over_the_limit_is_refused(monkeypatch):
    monkeypatch.setattr(sync_module, "MAX_ITEMS", 2)
    with pytest.raises(SyncError, match="more than 2 work items"):
        board_items(board().client(), "SMT")


# ---------- the command line ----------


def settings(tmp_path, *, with_project: bool = True) -> Settings:
    """Settings for the tests only: defaults plus these values, never the real .env."""
    return Settings.model_construct(
        jira_project_key="SMT",
        project_path=tmp_path / "sm" if with_project else None,
        data_dir=tmp_path / "data",
        project_name="Skill Matrix",
    )


def test_cli_sync_and_story(tmp_path):
    jira, config = board(), settings(tmp_path)
    lines = cli.sync(jira.client(), config)
    assert lines[0].startswith("Synced SMT: 1 epics, 1 stories, 1 sub-tasks")
    assert lines[1].startswith("Last synced: ") and lines[1].endswith(" UTC")
    assert (tmp_path / "data" / "brigade.db").is_file()
    text = cli.story(jira.client(), config, "smt-10")[0]
    assert "Sub-tasks: 1 (1 open)" in text and "        - works" in text


def test_cli_sync_needs_a_project(tmp_path):
    with pytest.raises(SyncError, match="No project yet"):
        cli.sync(board().client(), settings(tmp_path, with_project=False))


def test_cli_main_reports_errors_without_a_traceback(tmp_path, monkeypatch, capsys):
    jira = board()
    monkeypatch.setattr(cli, "get_settings", lambda: settings(tmp_path))
    monkeypatch.setattr(cli.JiraClient, "from_settings", classmethod(lambda c, s: jira.client()))
    assert cli.main(["story", "SMT-99"]) == 1
    assert "Jira story failed: SMT-99 was not found" in capsys.readouterr().err
    assert cli.main(["story", "SMT-10"]) == 0
    assert "Story:   SMT-10  Export" in capsys.readouterr().out


def test_cli_talks_to_the_projects_own_jira_site(tmp_path, monkeypatch):
    jira, config, used = board(), settings(tmp_path), []
    cli.sync(jira.client(), config)  # adds the project row
    engine = make_engine(config.db_path)
    with get_session(engine) as session:
        session.scalars(select(Project)).one().jira_site_url = "https://smt.atlassian.net"
    engine.dispose()

    def connect(_cls, own):
        used.append(own.jira_site_url)
        return jira.client()

    monkeypatch.setattr(cli, "get_settings", lambda: config)
    monkeypatch.setattr(cli.JiraClient, "from_settings", classmethod(connect))
    assert cli.main(["sync"]) == 0
    assert cli.main(["story", "SMT-10"]) == 0
    assert used == ["https://smt.atlassian.net"] * 2


def test_cli_check_reads_the_projects_space_not_envs(tmp_path, monkeypatch, capsys):
    jira, config = board(), settings(tmp_path)
    cli.sync(jira.client(), config)  # adds the project row
    bare = config.model_copy(update={"jira_project_key": ""})  # .env names no space
    monkeypatch.setattr(cli, "get_settings", lambda: bare)
    monkeypatch.setattr(cli.JiraClient, "from_settings", classmethod(lambda c, s: jira.client()))
    assert cli.main(["check"]) == 0
    assert "Space SMT" in capsys.readouterr().out


def test_a_project_with_no_site_is_sent_to_the_projects_page():
    config = Settings.model_construct(
        jira_site_url="", jira_email="a@b.c", jira_api_token=SecretStr("t")
    )
    with pytest.raises(JiraError, match="no Jira site: add it on the Projects page"):
        JiraClient.from_settings(config)
