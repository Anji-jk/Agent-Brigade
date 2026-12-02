"""The cost of one run of a session that is resumed: Claude Code reports the session's total."""

import io
import json
from pathlib import Path

import pytest

from pipeline.runner.agent_types import AgentLimit, AgentRequest
from pipeline.runner.claude_runner import ClaudeCliRunner

SESSION = "11111111-2222-3333-4444-555555555555"
OTHER = "99999999-2222-3333-4444-555555555555"


def result(total, output, session_output, session=SESSION, **extra):
    """A result event: `output` tokens of this call, `session_output` in Claude's running totals."""
    return {
        "type": "result",
        "subtype": "success",
        "is_error": False,
        "result": "done",
        "session_id": session,
        "total_cost_usd": total,
        "usage": {"output_tokens": output},
        "modelUsage": {"claude-opus": {"outputTokens": session_output}},
        **extra,
    }


class FakeProcess:
    pid = 1

    def __init__(self, event):
        self.stdin = io.BytesIO()
        self.stdout = [(json.dumps(event) + "\n").encode("utf-8")]
        self.stderr = io.BytesIO()

    def wait(self, timeout=None):
        return 0


def run(events_file: Path, event, session=SESSION, resume=False):
    runner = ClaudeCliRunner("claude", popen=lambda *_args, **_kwargs: FakeProcess(event))
    return runner.run(
        AgentRequest(
            agent="planner",
            prompt="Plan",
            cwd=events_file.parent,
            session_id=session,
            resume=resume,
            max_budget_usd=5.0,
            events_file=events_file,
        )
    )


def test_each_resumed_run_costs_only_what_it_added_to_the_session(tmp_path):
    events = tmp_path / "planner.events.jsonl"
    costs = [
        run(events, result(4.08, 51730, 51730)).cost_usd,
        run(events, result(4.826, 22951, 74681), resume=True).cost_usd,
        run(events, result(5.809, 27541, 102222), resume=True).cost_usd,
    ]
    assert costs == pytest.approx([4.08, 0.746, 0.983])


def test_a_total_that_covers_only_its_own_run_is_not_reduced(tmp_path):
    events = tmp_path / "planner.events.jsonl"
    run(events, result(0.32, 6498, 6498))
    reply = run(events, result(0.33, 7499, 7499), resume=True)
    assert reply.cost_usd == pytest.approx(0.33)


def test_another_session_in_the_same_file_is_not_subtracted(tmp_path):
    events = tmp_path / "reviewer.events.jsonl"
    run(events, result(0.32, 6498, 6498, session=OTHER), session=OTHER)
    reply = run(events, result(0.50, 7000, 13498), resume=True)
    assert reply.cost_usd == pytest.approx(0.50)


def test_a_resumed_run_cut_short_by_a_limit_reports_only_what_it_added(tmp_path):
    events = tmp_path / "planner.events.jsonl"
    run(events, result(4.0, 100, 100))
    stopped = result(4.5, 50, 150, is_error=True, subtype="error_max_budget_usd")
    with pytest.raises(AgentLimit) as caught:
        run(events, stopped, resume=True)
    assert caught.value.partial is not None
    assert caught.value.partial.cost_usd == pytest.approx(0.5)
