"""How each step of an attempt ended: its status, a one-line summary and the detail."""

from collections.abc import Callable
from typing import Any

from pipeline.feed.parsers.tool_text import one_line


def counted(number: int, word: str) -> str:
    return f"{number} {word}" if number == 1 else f"{number} {word}s"


def bullet_lines(values: object) -> str:
    return "\n".join(f"- {value}" for value in values) if isinstance(values, list) else ""


def _usage(entry: dict[str, Any]) -> list[str]:
    parts = []
    if isinstance(entry.get("cost_usd"), int | float):
        parts.append(f"${entry['cost_usd']:.4f}")
    if isinstance(entry.get("turns"), int):
        parts.append(f"{entry['turns']} turns")
    if isinstance(entry.get("seconds"), int | float):
        parts.append(f"{entry['seconds']:.1f}s")
    return parts


def _builder_outcome(entry: dict[str, Any]) -> dict[str, Any]:
    if not entry.get("ok"):
        error = str(entry.get("error") or "")
        return {"status": "error", "summary": one_line(error) or "failed", "detail": error}
    changed = entry.get("changed")
    files = [counted(changed, "file") + " changed"] if isinstance(changed, int) else []
    return {"status": "ok", "summary": " · ".join([*files, *_usage(entry)]) or "done"}


def _tester_outcome(entry: dict[str, Any]) -> dict[str, Any]:
    if entry.get("error"):
        error = str(entry["error"])
        return {"status": "error", "summary": one_line(error), "detail": error}
    wrote = entry.get("wrote")
    files = [counted(wrote, "test file") + " written"] if isinstance(wrote, int) else []
    return {"status": "ok", "summary": " · ".join([*files, *_usage(entry)]) or "done"}


def _judge_outcome(entry: dict[str, Any]) -> dict[str, Any]:
    outcome = str(entry.get("outcome"))
    shown = "sent back for corrections" if outcome == "retry" else outcome
    summary = shown + (f" · verdict {entry['verdict']}" if entry.get("verdict") else "")
    commit = f"\ncommit: {entry['commit']}" if entry.get("commit") else ""
    return {
        "status": "ok" if outcome == "done" else "error",
        "summary": summary,
        "detail": bullet_lines(entry.get("reasons")) + commit,
    }


def _merge_outcome(entry: dict[str, Any]) -> dict[str, Any]:
    if entry.get("merged"):
        return {"status": "ok", "summary": f"merged · {entry.get('how')}"}
    error = str(entry.get("error") or "")
    return {"status": "error", "summary": "not merged", "detail": error}


def _checks_outcome(entry: dict[str, Any]) -> dict[str, Any]:
    commands = entry.get("failed_commands") or []
    failed = [*(entry.get("failures") or []), *(f"command failed: {line}" for line in commands)]
    ok = bool(entry.get("passed")) and not failed
    return {
        "status": "ok" if ok else "error",
        "summary": "passed" if ok else "failed",
        "detail": bullet_lines(failed),
    }


OUTCOMES: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] = {
    "checks_finished": _checks_outcome,
    "builder_finished": _builder_outcome,
    "tester_finished": _tester_outcome,
    "judge_finished": _judge_outcome,
    "merge_finished": _merge_outcome,
}
