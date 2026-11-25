"""The `claude -p` command line and the settings file that restricts one agent run.

How an agent is restricted, when started by ClaudeCliRunner:
- --tools: the only built-in tools it has (Bash for the Publisher; Read, Grep and Glob for the
  Planner; never Edit, Write or web unless a request names them);
- a settings file with permissions.allow listing the exact commands it may run, and
  --permission-mode dontAsk, so anything not listed is refused instead of asked about;
- permissions.deny in the same file: files it may never read, such as every .env;
- --max-turns and --max-budget-usd: how many steps and how many dollars one run may use;
- --add-dir: folders besides the Agent-Brigade folder it may read (the project being planned);
- --setting-sources project: your personal Claude Code settings (which may allow more) are
  not loaded; --strict-mcp-config: no MCP servers.
"""

from pathlib import Path, PurePath
from typing import Any

from pipeline.runner.agent_types import AgentRequest


def claude_settings(
    allowed_bash: tuple[str, ...],
    deny: tuple[str, ...] = (),
    shells: tuple[str, ...] = ("Bash",),
) -> dict[str, Any]:
    """The Claude Code settings for one run: only these command lines, and never `deny`.

    On Windows without Git Bash Claude Code has no Bash tool and runs commands with PowerShell,
    so a command line is allowed under each shell tool the agent was given (`shells`). Edit
    and Write are not allowed by rule: on Windows such an allow rule is ignored (a Claude Code
    bug), so an agent that edits runs in acceptEdits mode instead, see claude_command.
    """
    permissions: dict[str, Any] = {
        "allow": [f"{shell}({command})" for command in allowed_bash for shell in shells],
        "defaultMode": "dontAsk",
    }
    if deny:
        permissions["deny"] = list(deny)
    return {"permissions": permissions}


def path_rule(tool: str, folder: PurePath, pattern: str) -> str:
    """A permission rule for `pattern` under an absolute `folder`, e.g. Read(//c/proj/**/.env).

    Claude Code writes an absolute path with two leading slashes, and on Windows matches
    paths in POSIX form with the drive as a lower-case folder: C:\\Users becomes /c/Users.
    """
    posix = folder.as_posix()
    if folder.drive:
        posix = "/" + folder.drive[0].lower() + posix[len(folder.drive) :]
    return f"{tool}(/{posix.rstrip('/')}/{pattern})"


def secret_rules(*folders: PurePath) -> tuple[str, ...]:
    """Deny rules that keep every .env file in these folders, at any depth, unread."""
    return tuple(
        path_rule("Read", folder, pattern)
        for folder in folders
        for pattern in ("**/.env", "**/.env.*")
    )


def claude_command(
    executable: str, request: AgentRequest, settings_file: Path, agents_file: Path | None = None
) -> list[str]:
    command = [
        executable,
        "-p",  # the prompt comes on stdin: no length limit, no shell quoting
        "--agent",
        request.agent,
        "--output-format",
        "stream-json" if request.events_file else "json",
        *(["--verbose"] if request.events_file else []),  # Claude Code requires it with a stream
        "--tools",
        ",".join(request.tools),
        "--permission-mode",
        request.permission_mode,
        "--setting-sources",
        "project",
        "--settings",
        str(settings_file),
        "--strict-mcp-config",
    ]
    if request.permission_mode != "dontAsk":  # nobody can answer a prompt: deny what would ask
        command += ["--permission-prompts", "none"]
    if agents_file is not None:  # the definition is not under cwd: hand it over as a file
        command += ["--agents", str(agents_file)]
    if request.model:
        command += ["--model", request.model]
    if request.effort:
        command += ["--effort", request.effort]
    for folder in request.add_dirs:
        command += ["--add-dir", str(folder)]
    if request.max_turns is not None:
        command += ["--max-turns", str(request.max_turns)]
    if request.max_budget_usd is not None:
        command += ["--max-budget-usd", f"{request.max_budget_usd:.4f}"]
    if request.resume:
        return [*command, "--resume", request.session_id]
    return [*command, "--session-id", request.session_id]
