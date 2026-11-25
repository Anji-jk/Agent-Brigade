"""The Jira connection check: who am I, the space and its epics."""

import httpx

from core.settings import Settings
from core.trackers.jira.__main__ import check
from tests.core.trackers.jira_client_setup import SITE, issue_json, make


def test_check_lists_the_space_and_its_epics():
    def handler(request):
        path = request.url.path
        if path.endswith("/myself"):
            return httpx.Response(200, json={"displayName": "Anji"})
        if path.endswith("/project/SM"):
            return httpx.Response(200, json={"key": "SM", "name": "Skill Matrix"})
        return httpx.Response(
            200, json={"issues": [issue_json("SM-1", 1, "Epic", summary="Login")], "isLast": True}
        )

    settings = Settings.model_construct(jira_project_key="SM")
    lines = check(make(handler), settings)
    assert lines == [
        f"Connected to {SITE} as Anji",
        "Space SM: Skill Matrix",
        "Epics (1):",
        "  SM-1  Login  [To Do]",
    ]
