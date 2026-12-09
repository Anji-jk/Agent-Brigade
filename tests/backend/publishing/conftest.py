"""The publisher API tests' shared fixtures: the app with a fake Claude and a fake Jira, or a
fake GitHub for a GitHub project."""

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from backend.main import create_app
from core.settings import Settings
from tests.doubles.claude import FakeClaude
from tests.doubles.github import FakeGitHub
from tests.doubles.jira import SITE, FakeJira


def make_settings(tmp_path, tracker: str = "jira") -> Settings:
    return Settings(
        data_dir=tmp_path / "data",
        github_token=SecretStr("t"),
        tracker=tracker,
        base_branch="main",
        project_name="skill-matrix",
        worktree_root=tmp_path / "worktrees",
        max_retries=1,
        max_parallel=1,
        test_timeout=60,
        docs_dir="docs",
        jira_site_url=SITE,
        jira_email="a@b.c",
        jira_api_token=SecretStr("t"),
        jira_project_key="SMT",
        jira_status_todo="To Do",
        jira_status_in_progress="In Progress",
        jira_status_in_review="In Review",
        jira_status_done="Done",
        jira_status_error="Error",
        jira_sync=False,
        publisher_jira_read="auto",
        project_path=tmp_path / "project",
        repository="org/skill-matrix",
    )


@pytest.fixture
def world(tmp_path):
    claude = FakeClaude(tmp_path / "claude")
    jira = FakeJira().add("SMT-2", "epic", "Employee Profile")
    app = create_app(
        make_settings(tmp_path),
        runner=claude,
        tracker_factory=lambda own: jira.tracker(own.jira_project_key, site=own.jira_site_url),
        claude_home=tmp_path / "claude",
    )
    with TestClient(app) as client:
        yield client, claude, jira


@pytest.fixture
def github_world(tmp_path):
    """A GitHub project whose epic SMT-2 is issue 2 of the fake repository."""
    claude = FakeClaude(tmp_path / "claude")
    github = FakeGitHub().add(2, "epic", "Employee Profile")
    app = create_app(
        make_settings(tmp_path, tracker="github"),
        runner=claude,
        tracker_factory=lambda own: github.tracker(own.tracker_key),
        claude_home=tmp_path / "claude",
    )
    with TestClient(app) as client:
        yield client, claude, github
