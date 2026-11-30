"""What one run of a Claude session cost.

Claude Code reports `total_cost_usd` for a resumed session as the total of the whole session, so
the cost of one run is that total minus the total the session's previous run reported. The
previous result is found in the run's events file.
"""

import json
from pathlib import Path
from typing import Any


def earlier_result(events_file: Path, session_id: str) -> dict[str, Any]:
    """The last result event of this session already in the file, or {}."""
    found: dict[str, Any] = {}
    try:
        with events_file.open(encoding="utf-8", errors="replace") as lines:
            for line in lines:
                if '"result"' not in line:
                    continue
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if (
                    isinstance(event, dict)
                    and event.get("type") == "result"
                    and event.get("session_id") == session_id
                ):
                    found = event
    except OSError:
        return {}
    return found


def _session_output(result: dict[str, Any]) -> int:
    """The output tokens in the totals of `modelUsage`, added up over the models."""
    models = result.get("modelUsage")
    if not isinstance(models, dict):
        return 0
    return sum(
        model.get("outputTokens") or 0 for model in models.values() if isinstance(model, dict)
    )


def _own_output(result: dict[str, Any]) -> int:
    """The output tokens of this run alone."""
    usage = result.get("usage")
    return (usage.get("output_tokens") or 0) if isinstance(usage, dict) else 0


def run_cost(result: dict[str, Any], earlier: dict[str, Any]) -> float | None:
    """The dollars this run added to the session.

    The reported total is kept whole unless its token totals show that it also holds the earlier
    run, so that a total covering only this run is never reduced.
    """
    total, before = result.get("total_cost_usd"), earlier.get("total_cost_usd")
    if total is None or before is None:
        return total
    carried = _session_output(earlier)
    if not carried or _session_output(result) < carried + _own_output(result):
        return total
    return max(total - before, 0.0)
