"""Spending caps, turn limits and the usage read from an agent's answer."""

import json

import pytest

from pipeline.runner import reply as reply_module
from pipeline.runner.agent_types import AgentError, AgentRequest
from pipeline.runner.claude_runner import ClaudeCliRunner
from tests.pipeline.runner.runner_setup import FakeRun, answer, request


def test_a_spending_cap_is_passed_to_claude_code():
    run = FakeRun(stdout=answer())
    capped = AgentRequest(**{**request().__dict__, "max_budget_usd": 2.5})
    ClaudeCliRunner("claude", run).run(capped)
    command = run.calls[0][0]
    assert command[command.index("--max-budget-usd") + 1] == "2.5000"
    ClaudeCliRunner("claude", run).run(request())
    assert "--max-budget-usd" not in run.calls[1][0]


def test_a_run_that_hit_its_turn_limit_says_which_limit_and_how_big():
    run = FakeRun(stdout=answer(is_error=True, subtype="error_max_turns", result=""))
    limited = AgentRequest(**{**request().__dict__, "max_turns": 100})
    with pytest.raises(AgentError, match=r"stopped: it reached its limit of 100 turns \(error_max"):
        ClaudeCliRunner("claude", run).run(limited)


def test_a_run_that_hit_its_spending_limit_says_so():
    run = FakeRun(stdout=answer(is_error=True, subtype="error_max_budget_usd", result=""))
    capped = AgentRequest(**{**request().__dict__, "max_budget_usd": 5.0})
    with pytest.raises(AgentError, match=r"it reached its spending limit of \$5.00"):
        ClaudeCliRunner("claude", run).run(capped)


def test_a_limit_stop_without_a_known_limit_still_reports_the_reason():
    run = FakeRun(stdout=answer(is_error=True, subtype="error_max_turns", result=""))
    with pytest.raises(AgentError, match="publisher agent stopped: error_max_turns"):
        ClaudeCliRunner("claude", run).run(request())


def test_usage_and_model_are_read_from_the_result():
    stdout = json.dumps(
        {
            "result": "done",
            "session_id": "s1",
            "total_cost_usd": 0.5,
            "num_turns": 3,
            "duration_ms": 4000,
            "usage": {
                "input_tokens": 10,
                "output_tokens": 20,
                "cache_read_input_tokens": 30,
                "cache_creation_input_tokens": 5,
            },
            "modelUsage": {"claude-sonnet-5": {}},
        }
    )
    reply = reply_module.parse_reply(stdout, "", 0, request())
    assert (reply.input_tokens, reply.output_tokens, reply.cache_tokens) == (10, 20, 35)
    assert reply.model_used == "claude-sonnet-5"
    bare = reply_module.parse_reply('{"result": "x"}', "", 0, request())
    assert (bare.input_tokens, bare.cache_tokens, bare.model_used) == (None, None, None)
