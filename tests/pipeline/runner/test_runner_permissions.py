"""What an agent may run, read and edit: tools, folders, deny rules and the agent header."""

from dataclasses import replace
from pathlib import Path, PurePosixPath, PureWindowsPath

from pipeline.runner import agent_file
from pipeline.runner import command as command_module
from pipeline.runner.agent_types import AgentRequest
from pipeline.runner.claude_runner import ClaudeCliRunner
from tests.pipeline.runner.runner_setup import CWD, FakeRun, answer, request


def test_a_read_only_agent_gets_its_tools_folders_and_deny_rules():
    run = FakeRun(stdout=answer())
    planner = AgentRequest(
        agent="planner",
        prompt="Plan SMT-56",
        cwd=CWD,
        session_id="11111111-2222-3333-4444-555555555555",
        resume=False,
        tools=("Read", "Grep", "Glob"),
        add_dirs=(Path("/work/skill-matrix"),),
        deny=("Read(//work/skill-matrix/**/.env)",),
        max_turns=10,
    )
    ClaudeCliRunner("claude", run).run(planner)
    command = run.calls[0][0]
    assert command[command.index("--tools") + 1] == "Read,Grep,Glob"
    assert command[command.index("--add-dir") + 1] == str(Path("/work/skill-matrix"))
    assert command[command.index("--max-turns") + 1] == "10"
    assert run.settings["permissions"] == {
        "allow": [],
        "defaultMode": "dontAsk",
        "deny": ["Read(//work/skill-matrix/**/.env)"],
    }


def test_path_rules_use_two_slashes_and_the_windows_drive_as_a_folder():
    windows = PureWindowsPath("C:/Users/anji/Skill Matrix")
    assert command_module.path_rule("Read", windows, "**/.env") == (
        "Read(//c/Users/anji/Skill Matrix/**/.env)"
    )
    assert command_module.path_rule(
        "Read", PurePosixPath("/home/anji/sm/"), ".agent-brigade/**"
    ) == ("Read(//home/anji/sm/.agent-brigade/**)")


def test_secret_rules_cover_every_env_file_in_every_folder():
    rules = command_module.secret_rules(PurePosixPath("/a"), PurePosixPath("/b"))
    assert rules == (
        "Read(//a/**/.env)",
        "Read(//a/**/.env.*)",
        "Read(//b/**/.env)",
        "Read(//b/**/.env.*)",
    )


def test_an_agents_header_is_read_from_its_file(tmp_path):
    folder = tmp_path / ".claude" / "agents"
    folder.mkdir(parents=True)
    (folder / "planner.md").write_text(
        "---\nname: planner\nmodel: opus\ndescription: a: b\n---\n\nmodel: not this\n", "utf-8"
    )
    (folder / "plain.md").write_text("No header here.\n", "utf-8")
    header = agent_file.agent_header(tmp_path, "planner")
    assert header == {"name": "planner", "model": "opus", "description": "a: b"}
    assert agent_file.agent_header(tmp_path, "plain") == {}


def test_the_real_planner_header_is_read_only_opus():
    header = agent_file.agent_header(Path(__file__).resolve().parents[3], "planner")
    assert header["model"] == "opus"
    assert header["tools"] == "Read, Grep, Glob"


def test_settings_allow_each_line_under_each_shell_and_deny_the_rest():
    permissions = command_module.claude_settings(
        ("npm run build",), ("Read(//c/x/.env)",), ("Bash", "PowerShell")
    )["permissions"]
    assert permissions["allow"] == ["Bash(npm run build)", "PowerShell(npm run build)"]
    assert permissions["deny"] == ["Read(//c/x/.env)"]
    assert permissions["defaultMode"] == "dontAsk"


def test_an_editing_agent_runs_in_accept_edits_mode_and_prompts_are_denied():
    plain = command_module.claude_command("claude", request(), Path("s.json"))
    assert plain[plain.index("--permission-mode") + 1] == "dontAsk"
    assert "--permission-prompts" not in plain  # the Publisher is unchanged
    edits = command_module.claude_command(
        "claude", replace(request(), permission_mode="acceptEdits"), Path("s")
    )
    assert edits[edits.index("--permission-mode") + 1] == "acceptEdits"
    assert edits[edits.index("--permission-prompts") + 1] == "none"
