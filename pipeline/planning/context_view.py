"""The Planner's evidence and the Plan Reviewer's result as text, for the plan view.

A plan saved without them (an older plan) gets no extra lines.
"""

from typing import Any

DECISIONS = {"reuse": "REUSE", "extend": "EXTEND", "new": "CREATE NEW"}
STATUSES = {"done": "DONE", "partly": "PARTLY", "not_done": "NOT DONE"}
NO_GUIDE = "This project has no CLAUDE.md."


def _label(name: str, text: str) -> str:
    return f"{name + ':':<13}{text}"


def _suggested(objection: dict[str, Any]) -> str:
    suggestion = objection.get("suggestion")
    return f"{objection['finding']}" + (f" -> {suggestion}" if suggestion else "")


def _named(item: dict[str, str]) -> str:
    return f"{item['name']} ({item['path']})"


def open_count(review: dict[str, Any]) -> int:
    in_tasks = sum(len(entry["objections"]) for entry in review.get("reviews", []))
    return in_tasks + len(review.get("plan_objections", []))


def verdict(review: dict[str, Any]) -> str:
    """The review's result in one line."""
    if review["status"] == "agreed":
        revised = review.get("revisions")
        after = f" after {revised} revision(s)" if revised else ""
        return f"Agreed by the Plan Reviewer{after}"
    if review["status"] == "not_reviewed":
        return f"NOT REVIEWED - {review['reason']}"
    count = open_count(review)
    plural = "" if count == 1 else "s"
    reason = f" {review['reason']}" if review.get("reason") else ""
    return f"NEEDS YOUR ATTENTION ({count} open objection{plural}){reason}"


def header_lines(record: dict[str, Any]) -> list[str]:
    """The review result, the requirement as understood, guide gaps and plan-wide objections."""
    report, review = record.get("context_report"), record.get("review")
    if not report:
        return []
    lines = [_label("Review", verdict(review))] if review else []
    told = report["understanding"]
    lines.append(_label("Understood", told["summary"]))
    lines += [_label("Assumes", text) for text in told.get("assumptions", [])]
    if report.get("guide_found") is False:
        lines.append(_label("Guide gap", NO_GUIDE))
    gaps = [*report.get("guide_gaps", []), *(review or {}).get("guide_gaps", [])]
    lines += [_label("Guide gap", text) for text in dict.fromkeys(gaps)]
    lines += [
        _label("Objection", f"{item['id']} {_suggested(item)}")
        for item in (review or {}).get("plan_objections", [])
    ]
    return lines


def _coverage_lines(entry: dict[str, Any], criteria: list[str]) -> list[str]:
    lines = []
    for item in entry["criteria"]:
        number = item["number"]
        words = criteria[number - 1] if number <= len(criteria) else ""
        lines.append(f"      Criterion {number}: {STATUSES[item['status']]} - {words}")
        lines += [f"        Evidence:  {_named(shown)}" for shown in item["evidence"]]
        if item["remaining"]:
            lines.append(f"        Remaining: {item['remaining']}")
    return lines


def _action_lines(entry: dict[str, Any]) -> list[str]:
    lines = []
    for action in entry["actions"]:
        lines.append(f"      {DECISIONS[action['decision']]}: {action['what']}")
        lines.append(f"        Why:       {action['why']}")
        for item in action["existing"]:
            unused = f" - not used: {item['why_not']}" if item.get("why_not") else ""
            lines.append(f"        Existing:  {_named(item)}{unused}")
        if action["files"]:
            lines.append(f"        Files:     {', '.join(action['files'])}")
    return lines


def _review_lines(key: str, review: dict[str, Any]) -> list[str]:
    found = [
        objection
        for entry in review.get("reviews", [])
        if entry["key"] == key
        for objection in entry["objections"]
    ]
    lines = []
    for objection in found:
        lines.append(f"      Reviewer:  OBJECTION {objection['id']} {_suggested(objection)}")
        lines += [f"        Shown by:  {_named(item)}" for item in objection["evidence"]]
    if not found and review["status"] != "not_reviewed":
        lines.append("      Reviewer:  no objection")
    lines += [
        f"      Answered:  {item['id']} {item['action']}: {item['finding']} - {item['explanation']}"
        for item in review.get("responses", [])
        if item.get("key") == key
    ]
    return lines


def task_lines(record: dict[str, Any], task: dict[str, Any]) -> list[str]:
    """One sub-task's coverage, actions and review."""
    report, review = record.get("context_report"), record.get("review")
    entries = {entry["key"]: entry for entry in (report or {}).get("tasks", [])}
    entry = entries.get(task["jira_key"])
    if entry is None:
        return []
    lines = _coverage_lines(entry, task["acceptance_criteria"]) + _action_lines(entry)
    return lines + (_review_lines(task["jira_key"], review) if review else [])
