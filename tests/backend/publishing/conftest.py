"""The publisher API tests' shared fixture: the app with a fake Claude and a fake Jira."""

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from backend.main import create_app
from core.settings import Settings
from tests.doubles.claude import FakeClaude
from tests.doubles.jira import SITE, FakeJira


@pytest.fixture
def world(tmp_path):
    settings = Settings(
        data_dir=tmp_path / "data",
        github_token=SecretStr("t"),
        tracker="jira",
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
    claude = FakeClaude(tmp_path / "claude")
    jira = FakeJira().add("SMT-2", "epic", "Employee Profile")
    app = create_app(
        settings,
        runner=claude,
        tracker_factory=lambda own: jira.tracker(own.jira_project_key),
        claude_home=tmp_path / "claude",
    )
    with TestClient(app) as client:
        yield client, claude, jira
