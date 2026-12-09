"""Shared by the Issues client tests: a fake urlopen that records the requests it gets."""

from core.trackers.github.clients import issues as github_client

REPO = "Anji-jk/Agent-lab"
SECRET = "ghp_SUPERSECRETTOKEN123"


class FakeResponse:
    def __init__(self, body):
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def capture_urlopen(monkeypatch):
    """Replace urlopen and record the requests it receives."""
    state = {"requests": [], "body": b"{}", "error": None}

    def fake_urlopen(request, timeout=None):
        state["requests"].append(request)
        if state["error"] is not None:
            raise state["error"]
        return FakeResponse(state["body"])

    monkeypatch.setattr(github_client.urllib.request, "urlopen", fake_urlopen)
    return state
