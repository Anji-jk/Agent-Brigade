"""What the Jira client tests share: a client on a mock transport and an issue's JSON."""

import json

import httpx

from core.trackers.jira.client import JiraClient

SITE = "https://x.atlassian.net"
TOKEN = "topsecret-token"


def issue_json(key, level=0, name="Story", parent=None, summary="S", **fields):
    data = {
        "summary": summary,
        "issuetype": {"name": name, "hierarchyLevel": level, "subtask": level == -1},
        "status": {"name": "To Do"},
        **fields,
    }
    if parent:
        data["parent"] = {"key": parent}
    return {"key": key, "fields": data}


def make(handler, seen=None, sleeps=None):
    def wrapped(request: httpx.Request) -> httpx.Response:
        if seen is not None:
            seen.append(request)
        return handler(request)

    return JiraClient(
        SITE,
        "a@b.com",
        TOKEN,
        transport=httpx.MockTransport(wrapped),
        sleep=(sleeps.append if sleeps is not None else lambda _s: None),
    )


def body(request):
    return json.loads(request.content)
