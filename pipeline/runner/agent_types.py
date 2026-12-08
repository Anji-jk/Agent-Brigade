"""What an agent run is made of: the request, the reply, the errors and the runner interface.

Everything that starts an agent talks only to these, so another way of running agents (the
Claude Agent SDK, Strands, a hosted runner) can replace ClaudeCliRunner without changes elsewhere.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

DEFAULT_TIMEOUT_SECONDS = 600.0


class AgentError(Exception):
    """The agent could not be run, or stopped without a usable answer."""


class AgentStopped(AgentError):
    """A person asked for the task to stop (or cancel), so the agent was not run, or was killed."""


class AgentLimit(AgentError):
    """The agent ran into a limit it was given and was cut short; its work so far is not lost.

    `limit` is "turns", "time", "budget" (dollars) or "usage" (the account's allowance).
    `partial` is what it spent before it was cut short, when Claude Code said so (turns and
    dollars); a run killed for time has none."""

    def __init__(self, message: str, limit: str, partial: "AgentReply | None" = None) -> None:
        super().__init__(message)
        self.limit, self.partial = limit, partial


@dataclass(frozen=True)
class AgentRequest:
    agent: str  # the name in .claude/agents/<agent>.md
    prompt: str
    cwd: Path  # always the Agent-Brigade folder: agent files and transcripts are found from it
    session_id: str  # Claude's session id (a UUID)
    resume: bool  # True: continue that session; False: start a new one with this id
    allowed_bash: tuple[str, ...] = ()  # e.g. "python -m pipeline.publisher.cli epics"
    timeout: float = DEFAULT_TIMEOUT_SECONDS
    tools: tuple[str, ...] = ("Bash",)  # the built-in tools it has, nothing else
    add_dirs: tuple[Path, ...] = ()  # folders besides cwd it may read
    deny: tuple[str, ...] = ()  # permission rules it may never use, e.g. "Read(//c/x/.env)"
    permission_mode: str = "dontAsk"  # "acceptEdits": edits inside cwd pass, the rest is denied
    max_turns: int | None = None  # None: Claude Code's own limit
    max_budget_usd: float | None = None  # None: no spending cap for this run
    model: str | None = None  # a model alias; None: the agent file's own model
    effort: str | None = None  # low | medium | high | xhigh | max; None: the agent's own
    agent_file: Path | None = None  # an agent definition outside cwd, such as Brigade's builder.md
    events_file: Path | None = None  # keep Claude's event stream here, one line at a time, live
    stop_file: Path | None = None  # if this file exists the agent is not started, or is killed
    record_file: Path | None = None  # while the agent runs, its process is noted here
    env: tuple[tuple[str, str], ...] = ()  # variables added to the agent's environment


@dataclass(frozen=True)
class AgentReply:
    text: str
    session_id: str
    cost_usd: float | None = None
    turns: int | None = None
    duration_ms: int | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    cache_tokens: int | None = None
    model_used: str | None = None


class AgentRunner(Protocol):
    def run(self, request: AgentRequest) -> AgentReply: ...
