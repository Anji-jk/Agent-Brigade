"""Is the context report backed by the project's files, and were those files really opened?

``opened_files`` reads the agent's event stream: a file counts as opened when a Read call on it
returned without an error. A search result does not count. ``check_context_report`` runs every
check on a report and names all problems at once. Nothing here knows what kind of project is
being planned.
"""

import json
import os
from collections.abc import Iterable
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any

from pipeline.planning.context.context_checks import coverage_problems, planned_files
from pipeline.planning.context.context_report import parse_report
from pipeline.planning.plan.plan_fields import PlanValidationError

GUIDE = "CLAUDE.md"
BINARY_SAMPLE_BYTES = 8192


def _same(path: Path) -> str:
    """One spelling per file: resolved, and on Windows without regard to letter case."""
    return os.path.normcase(str(path.resolve()))


def _is_secret(path: str) -> bool:
    parts = PurePosixPath(path).parts
    name = parts[-1].lower() if parts else ""
    return name == ".env" or name.startswith(".env.") or ".agent-brigade" in parts


def refusal(root: Path, path: str) -> str | None:
    """Why `path` cannot be cited as a project file, or None when it can."""
    if PurePosixPath(path).is_absolute() or PureWindowsPath(path).is_absolute():
        return f"{path}: write it as a path relative to the project folder."
    if _is_secret(path):
        return f"{path}: this file is closed to agents."
    target = (root / path).resolve()
    if not target.is_relative_to(root.resolve()):
        return f"{path}: it is outside the project folder."
    if not target.is_file():
        return f"{path}: there is no such file in the project."
    return None


def _blocks(event: object) -> list[dict[str, Any]]:
    message = event.get("message") if isinstance(event, dict) else None
    content = message.get("content") if isinstance(message, dict) else None
    return [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []


def _events(events: Path) -> Iterable[dict[str, Any]]:
    try:
        lines = events.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return
    for line in lines:
        try:
            yield from _blocks(json.loads(line))
        except ValueError:
            continue


def opened_files(events: Path, root: Path) -> set[str]:
    """The project files this event stream shows were read successfully."""
    asked: dict[str, str] = {}
    opened: set[str] = set()
    for block in _events(events):
        if block.get("type") == "tool_use" and block.get("name") == "Read":
            given = block.get("input")
            path = given.get("file_path") if isinstance(given, dict) else None
            if isinstance(path, str):
                asked[str(block.get("id"))] = path
        elif block.get("type") == "tool_result" and not block.get("is_error"):
            path = asked.get(str(block.get("tool_use_id")))
            if path and Path(path).resolve().is_relative_to(root.resolve()):
                opened.add(_same(Path(path)))
    return opened


def read_problems(read: list[str], root: Path, opened: set[str]) -> list[str]:
    """Every file said to be read exists in the project and was opened."""
    problems = []
    for path in read:
        why = refusal(root, path)
        if why:
            problems.append(why)
        elif _same(root / path) not in opened:
            problems.append(f"{path} is in read but was not opened with Read.")
    return problems


def cited_problems(items: list[dict[str, str]], read: list[str], root: Path) -> list[str]:
    """Every cited file was read, and holds the name it is cited for."""
    listed = {_same(root / path) for path in read if not refusal(root, path)}
    problems = []
    for item in items:
        path, name = item["path"], item["name"]
        why = refusal(root, path)
        if why:
            problems.append(why)
            continue
        if _same(root / path) not in listed:
            problems.append(f"{path} is cited but is not in read.")
        text = (root / path).read_text(encoding="utf-8", errors="replace")
        if name.casefold() not in text.casefold():
            problems.append(f"{path} does not contain {name}.")
    return problems


def _readable_text(path: Path) -> bool:
    try:
        with path.open("rb") as handle:
            return b"\x00" not in handle.read(BINARY_SAMPLE_BYTES)
    except OSError:
        return False


def required_problems(read: list[str], tasks: object, root: Path) -> list[str]:
    """The guide and every existing text file the plan uses were read."""
    listed = {_same(root / path) for path in read if not refusal(root, path)}
    problems = []
    if (root / GUIDE).is_file() and _same(root / GUIDE) not in listed:
        problems.append(f"{GUIDE} is not in context_report.read.")
    used = [p for lists in planned_files(tasks).values() for group in lists.values() for p in group]
    problems += [
        f"{path} is used by the plan but is not in context_report.read."
        for path in dict.fromkeys(used)
        if path != GUIDE
        and not refusal(root, path)
        and _readable_text(root / path)
        and _same(root / path) not in listed
    ]
    return problems


def _all_cited(report: dict[str, Any]) -> list[dict[str, str]]:
    found: list[dict[str, str]] = []
    for entry in report["tasks"]:
        for criterion in entry["criteria"]:
            found += criterion["evidence"]
        for action in entry["actions"]:
            found += action["existing"]
    return found


def check_context_report(
    raw: object, tasks: object, criteria: dict[str, int], root: Path, opened: set[str]
) -> dict[str, Any]:
    """The checked report, with whether the project has a guide; or every problem at once."""
    report = parse_report(raw)
    read = report["read"]
    problems = [
        *coverage_problems(report, tasks, criteria, root),
        *read_problems(read, root, opened),
        *cited_problems(_all_cited(report), read, root),
        *required_problems(read, tasks, root),
    ]
    if problems:
        raise PlanValidationError(" ".join(problems))
    return {**report, "guide_found": (root / GUIDE).is_file()}
