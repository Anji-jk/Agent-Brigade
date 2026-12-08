"""An agent is told its project through its environment, and only when there is one."""

from dataclasses import replace

from pipeline.runner.claude_runner import ClaudeCliRunner
from tests.pipeline.runner.runner_setup import FakeRun, answer, request


def env_of(request_):
    run = FakeRun(stdout=answer())
    ClaudeCliRunner(executable="claude", run=run).run(request_)
    return run.calls[0][1].get("env")


def test_the_agent_gets_the_variables_of_the_request():
    env = env_of(replace(request(), env=(("BRIGADE_PROJECT_ID", "2"),)))
    assert env["BRIGADE_PROJECT_ID"] == "2" and len(env) > 1


def test_without_variables_the_environment_is_left_alone():
    assert env_of(request()) is None
