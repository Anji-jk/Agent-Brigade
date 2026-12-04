"""The agent's final answer from `claude -p --output-format json`, or why it stopped."""

import json
from typing import Any

from pipeline.runner.agent_types import AgentError, AgentLimit, AgentReply, AgentRequest
from pipeline.runner.session_cost import run_cost

MAX_ERROR_CHARS = 500
LIMITS = {"error_max_turns": "turns", "error_max_budget_usd": "budget"}  # Claude Code's words
USAGE_LIMIT = "usage_limit_reached"  # its `api_error` when the account's allowance is used up


def stop_reason(result: dict[str, Any], request: AgentRequest) -> str:
    """Why the agent stopped, in words; a limit it hit says which one and how big it was."""
    subtype = result.get("subtype")
    if subtype == "error_max_turns" and request.max_turns:
        return f"it reached its limit of {request.max_turns} turns ({subtype})"
    if subtype == "error_max_budget_usd" and request.max_budget_usd:
        return f"it reached its spending limit of ${request.max_budget_usd:.2f} ({subtype})"
    return str(result.get("result") or subtype or "unknown error")


def _table(value: Any) -> dict[str, Any]:
    """`value` if it is a JSON object, else an empty one, so every .get() below is safe."""
    return value if isinstance(value, dict) else {}


def _reply(
    result: dict[str, Any], request: AgentRequest, earlier: dict[str, Any] | None = None
) -> AgentReply:
    usage = _table(result.get("usage"))
    models = _table(result.get("modelUsage"))
    cached = [usage.get("cache_read_input_tokens"), usage.get("cache_creation_input_tokens")]
    return AgentReply(
        text=str(result.get("result") or ""),
        session_id=str(result.get("session_id") or request.session_id),
        cost_usd=run_cost(result, earlier or {}),
        turns=result.get("num_turns"),
        duration_ms=result.get("duration_ms"),
        input_tokens=usage.get("input_tokens"),
        output_tokens=usage.get("output_tokens"),
        cache_tokens=sum(n for n in cached if isinstance(n, int)) if any(cached) else None,
        model_used=", ".join(models) or None,
    )


def parse_reply(
    stdout: str,
    stderr: str,
    returncode: int,
    request: AgentRequest,
    earlier: dict[str, Any] | None = None,
) -> AgentReply:
    """The agent's final answer from `claude -p --output-format json`.

    `earlier` is the previous result event of a resumed session, whose cost is not this run's."""
    try:
        result = json.loads(stdout)
    except ValueError:
        detail = (stderr or stdout).strip()[-MAX_ERROR_CHARS:] or "no output"
        raise AgentError(f"Claude Code exited with code {returncode}: {detail}") from None
    if not isinstance(result, dict):
        raise AgentError("Claude Code returned an unexpected answer.")
    if result.get("is_error") or result.get("subtype") not in (None, "success"):
        reason = stop_reason(result, request)
        message = f"The {request.agent} agent stopped: {reason[:MAX_ERROR_CHARS]}"
        limit = LIMITS.get(str(result.get("subtype")))
        if result.get("api_error") == USAGE_LIMIT:
            limit = "usage"
        if limit:
            raise AgentLimit(message, limit, _reply(result, request, earlier))
        raise AgentError(message)
    return _reply(result, request, earlier)


def output_text(output: bytes | str | None) -> str:
    if isinstance(output, bytes):
        return output.decode("utf-8", errors="replace")
    return output or ""
