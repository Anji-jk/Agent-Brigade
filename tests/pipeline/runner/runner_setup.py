"""What the Claude runner tests share: a request, a fake `subprocess.run` and a Claude answer."""

import json
import subprocess
from pathlib import Path

from pipeline.runner.agent_types import AgentRequest

CWD = Path("/repo")


def request(resume=False, prompt="Add a quiz"):
    return AgentRequest(
        agent="publisher",
        prompt=prompt,
        cwd=CWD,
        session_id="11111111-2222-3333-4444-555555555555",
        resume=resume,
        allowed_bash=("python -m pipeline.publisher.cli epics", "python -m x --key *"),
        timeout=30,
    )


class FakeRun:
    """Stands in for subprocess.run; remembers the call and the settings file it was given."""

    def __init__(
        self,
        stdout: str | bytes = "",
        stderr: str | bytes = "",
        returncode: int = 0,
        raises=None,
    ):
        self.result = subprocess.CompletedProcess([], returncode, stdout, stderr)
        self.raises = raises
        self.calls = []
        self.settings = {}

    def __call__(self, command, **kwargs):
        self.calls.append((command, kwargs))
        if "--settings" in command:
            settings_index = command.index("--settings")
            self.settings = json.loads(Path(command[settings_index + 1]).read_text())
        else:
            self.settings = {}
        if self.raises:
            raise self.raises
        return self.result


def answer(**extra):
    return json.dumps(
        {
            "type": "result",
            "subtype": "success",
            "is_error": False,
            "result": "Here is the proposal.",
            "session_id": "11111111-2222-3333-4444-555555555555",
            "total_cost_usd": 0.0123,
            "num_turns": 3,
            "duration_ms": 4567,
            **extra,
        }
    )
