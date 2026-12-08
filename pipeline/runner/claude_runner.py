"""The agent runner (technical document 7.1): the one place that knows how an agent is started.

Today that is Claude Code's command line, `claude -p`, with the agent definition from
.claude/agents/<name>.md. The command and its restrictions are in command.py, the answer is read
in reply.py, and the request, reply and errors are in agent_types.py.
"""

import json
import os
import shutil
import subprocess
import tempfile
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any, NoReturn

from core.runs import utc_now
from core.settings import child_environment
from pipeline.runner.agent_file import AgentFileError, agent_definitions
from pipeline.runner.agent_record import recorded
from pipeline.runner.agent_types import (
    AgentError,
    AgentLimit,
    AgentReply,
    AgentRequest,
    AgentStopped,
)
from pipeline.runner.command import claude_command, claude_settings
from pipeline.runner.reply import output_text, parse_reply
from pipeline.runner.session_cost import earlier_result
from pipeline.runner.stop_watch import DONE, STOPPED, wait_for
from pipeline.workspace.runtime.commands import kill_tree


def _environment(request: AgentRequest) -> dict[str, Any]:
    """`env=` for the process, only when the request adds variables."""
    return {"env": child_environment(dict(request.env))} if request.env else {}


class ClaudeCliRunner:
    """Runs an agent with the `claude` command. Tests pass a fake `run` instead of subprocess."""

    def __init__(
        self,
        executable: str | None = None,
        run: Callable[..., subprocess.CompletedProcess] = subprocess.run,
        popen: Callable[..., Any] = subprocess.Popen,
        kill: Callable[[Any], None] = kill_tree,
    ) -> None:
        self._executable = executable
        self._run = run
        self._popen = popen
        self._kill = kill

    def _give_up(self, process: Any, readers: list, how: str, request: AgentRequest) -> NoReturn:
        """Kill the agent that was stopped or ran too long, and say which."""
        self._kill(process)
        for reader in readers:
            reader.join(timeout=5)
        if how == STOPPED:
            raise AgentStopped(f"The {request.agent} agent was stopped on request.")
        raise AgentLimit(
            f"The {request.agent} agent did not finish within {request.timeout:.0f} seconds.",
            "time",
        )

    def _stream(self, command: list[str], request: AgentRequest) -> tuple[str, str, int]:
        """Run it keeping every event line and its time. (the result event, stderr, exit code)."""
        events = request.events_file
        assert events is not None
        events.parent.mkdir(parents=True, exist_ok=True)
        own_group = {} if os.name == "nt" else {"start_new_session": True}
        try:
            process = self._popen(
                command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                cwd=request.cwd, **own_group, **_environment(request),
            )  # fmt: skip
        except OSError as exc:
            raise AgentError(f"Claude Code could not be started: {exc}") from exc
        result_line, stderr = [""], []

        def read_events() -> None:
            # One UTC time per line, in the same file order: Claude's events carry no time.
            with (
                events.open("a", encoding="utf-8") as out,
                events.with_suffix(".times").open("a", encoding="utf-8") as times,
            ):
                for raw in process.stdout:
                    line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
                    out.write(line + "\n")
                    out.flush()
                    times.write(utc_now() + "\n")
                    times.flush()
                    if '"type"' in line and '"result"' in line:
                        try:
                            kind = json.loads(line).get("type")
                        except (ValueError, AttributeError):
                            continue
                        if kind == "result":
                            result_line[0] = line

        readers = [
            threading.Thread(target=read_events, daemon=True),
            threading.Thread(target=lambda: stderr.append(process.stderr.read()), daemon=True),
        ]
        for reader in readers:
            reader.start()
        try:
            process.stdin.write(request.prompt.encode("utf-8"))
            process.stdin.close()
        except OSError:
            pass  # it already stopped; its exit code and stderr say why
        with recorded(request.record_file, process.pid, request.session_id):
            code, how = wait_for(process, request.timeout, request.stop_file)
            if how != DONE or code is None:
                self._give_up(process, readers, how, request)
        for reader in readers:
            reader.join(timeout=5)
        return result_line[0], output_text(stderr[0] if stderr else b""), code

    def run(self, request: AgentRequest) -> AgentReply:
        if request.stop_file is not None and request.stop_file.exists():
            raise AgentStopped(f"The {request.agent} agent was not started: a stop was requested.")
        executable = self._executable or shutil.which("claude")
        if not executable:
            raise AgentError(
                "Claude Code was not found. Install it, then check that `claude --version` "
                "works in the terminal that starts Brigade."
            )
        with tempfile.TemporaryDirectory(prefix="brigade-agent-") as folder:
            settings_file = Path(folder) / "settings.json"
            settings = claude_settings(
                request.allowed_bash,
                request.deny,
                tuple(tool for tool in ("Bash", "PowerShell") if tool in request.tools),
            )
            settings_file.write_text(json.dumps(settings), "utf-8")
            agents_file = None
            if request.agent_file is not None:
                agents_file = Path(folder) / "agents.json"
                try:
                    definitions = agent_definitions(request.agent, request.agent_file)
                except AgentFileError as exc:
                    raise AgentError(str(exc)) from None
                agents_file.write_text(json.dumps(definitions), "utf-8")
            command = claude_command(executable, request, settings_file, agents_file)
            if request.events_file is not None:
                # read before the run appends its own result to the same file
                earlier = (
                    earlier_result(request.events_file, request.session_id)
                    if request.resume
                    else {}
                )
                line, error, code = self._stream(command, request)
                return parse_reply(line, error, code, request, earlier)
            try:
                # Bytes, not text mode: text mode on Windows turns every \n of the prompt into
                # \r\n, which Claude Code then stores in the transcript.
                done = self._run(
                    command,
                    input=request.prompt.encode("utf-8"),
                    capture_output=True,
                    cwd=request.cwd,
                    timeout=request.timeout,
                    **_environment(request),
                )
            except subprocess.TimeoutExpired:
                seconds = f"{request.timeout:.0f}"
                raise AgentLimit(
                    f"The {request.agent} agent did not finish within {seconds} seconds.", "time"
                ) from None
            except OSError as exc:
                raise AgentError(f"Claude Code could not be started: {exc}") from exc
        return parse_reply(
            output_text(done.stdout), output_text(done.stderr), done.returncode, request
        )
