"""Is the context report complete? Every sub-task, criterion and new file answered for.

These checks use only the tracker's sub-tasks and the plan's own file lists, so they hold for any
project. Each returns sentences the Planner can act on.
"""

from collections import Counter
from pathlib import Path
from typing import Any

from pipeline.planning.context.context_report import normal_path


def planned_files(tasks: object) -> dict[str, dict[str, list[str]]]:
    """Each answered task's "files" and "read_first" by key. Anything malformed is skipped."""
    found: dict[str, dict[str, list[str]]] = {}
    for task in tasks if isinstance(tasks, list) else []:
        if not isinstance(task, dict) or not isinstance(task.get("key"), str):
            continue
        context = task.get("context") if isinstance(task.get("context"), dict) else {}
        lists = {"files": task.get("files"), "read_first": context.get("read_first")}
        found[task["key"]] = {
            name: [normal_path(p) for p in value if isinstance(p, str)]
            if isinstance(value, list)
            else []
            for name, value in lists.items()
        }
    return found


def _criteria_problems(entry: dict[str, Any], count: int) -> list[str]:
    key, problems = entry["key"], []
    listed = Counter(item["number"] for item in entry["criteria"])
    for number in range(1, count + 1):
        if not listed[number]:
            problems.append(f"{key}: criterion {number} is not listed.")
        elif listed[number] > 1:
            problems.append(f"{key}: criterion {number} is listed twice.")
    problems += [f"{key} has no criterion {number}." for number in sorted(listed) if number > count]
    for item in entry["criteria"]:
        where = f"{key} criterion {item['number']} is {item['status']}"
        if item["status"] != "not_done" and not item["evidence"]:
            problems.append(f"{where}, so it needs evidence.")
        if item["status"] != "done" and not item["remaining"]:
            problems.append(f"{where}, so say what remains.")
    return problems


def _action_problems(entry: dict[str, Any]) -> list[str]:
    key, problems = entry["key"], []
    unfinished = any(item["status"] != "done" for item in entry["criteria"])
    if unfinished and not entry["actions"]:
        problems.append(f"{key} has unfinished criteria, so it needs at least one action.")
    for action in entry["actions"]:
        where = f"{key}: the {action['decision']} action {action['what']!r}"
        if action["decision"] != "new" and not action["existing"]:
            problems.append(f"{where} names nothing existing.")
        if action["decision"] == "new":
            problems += [
                f"{where}: say why {item['name']} is not used (why_not)."
                for item in action["existing"]
                if not item.get("why_not")
            ]
    return problems


def _uncovered(entry: dict[str, Any], files: list[str], root: Path) -> list[str]:
    covered = {path for action in entry["actions"] for path in action["files"]}
    return [
        f"{entry['key']}: {path} will be created but is in no action of that sub-task."
        for path in files
        if path not in covered and not (root / path).exists()
    ]


def coverage_problems(
    report: dict[str, Any], tasks: object, criteria: dict[str, int], root: Path
) -> list[str]:
    """What the report leaves unanswered. `criteria` is each open sub-task's criterion count."""
    planned = planned_files(tasks)
    counted = Counter(entry["key"] for entry in report["tasks"])
    problems = [f"context_report: {key} has no entry." for key in criteria if not counted[key]]
    problems += [f"context_report: {key} is reported twice." for key, n in counted.items() if n > 1]
    for entry in report["tasks"]:
        key = entry["key"]
        if key not in criteria:
            problems.append(f"context_report: {key} is not an open sub-task.")
            continue
        problems += _criteria_problems(entry, criteria[key])
        problems += _action_problems(entry)
        problems += _uncovered(entry, planned.get(key, {}).get("files", []), root)
    return problems
