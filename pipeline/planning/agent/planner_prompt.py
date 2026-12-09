"""The message the Planner receives: the story and the project, as data.

Every rule the Planner follows is in .claude/agents/planner.md. This module only puts facts
into one message: where the project is, the story, its sub-tasks with their tracker links and
numbered acceptance criteria, and the tracked file list. For a re-plan it also holds the
previous plan with its report and review, and the changes a person asked for. Nothing is cut
short. The Planner gets no tracker tool and no credentials, only this text.
"""

import json
from pathlib import Path
from typing import Any

from core.trackers.models import Story, WorkItem
from pipeline.planning.plan.story_tasks import criteria_list

SYSTEM_MARKER = "[Message from the Brigade system]"
PLAN_FIELDS = (
    "files",
    "complexity",
    "parallel_safe",
    "expected_outcome",
    "verification",
    "doc_target",
    "context",
)
KEPT_WITH_A_PLAN = ("context_report", "review")


def _said(text: str) -> str:
    return (text or "").strip() or "(no description)"


def _numbered(item: WorkItem) -> list[str]:
    criteria = criteria_list(item.acceptance_criteria)
    if not criteria:
        return []
    lines = [f"{number}. {criterion}" for number, criterion in enumerate(criteria, 1)]
    return ["", "Acceptance criteria, numbered:", *lines]


def _subtask(item: WorkItem) -> str:
    labels = ", ".join(item.labels) or "none"
    return "\n".join(
        [
            f"### {item.key}  {item.summary}",
            f"Status: {item.status} | Priority: {item.priority or 'none'} | Labels: {labels}",
            f"Blocked by in the tracker: {', '.join(item.blocked_by) or 'nothing'}",
            "",
            _said(item.description),
            *_numbered(item),
        ]
    )


def subtask_blocks(story: Story) -> str:
    """Every open sub-task as the agents read it, in the tracker's order."""
    return "\n\n".join(_subtask(item) for item in story.open_subtasks())


def story_block(story: Story) -> list[str]:
    main = story.story
    epic = f"{story.epic.key} {story.epic.summary}" if story.epic else "(none)"
    return [
        "## Story",
        f"--- BEGIN STORY {main.key} ---",
        f"Title: {main.summary}",
        f"Epic: {epic}",
        "",
        _said(main.description),
        "--- END STORY ---",
    ]


def _clean(text: str) -> str:
    """A person's text without lines that imitate Brigade's own markers."""
    lines = [
        line
        for line in text.strip().splitlines()
        if not line.lstrip().startswith((SYSTEM_MARKER, "--- BEGIN", "--- END"))
    ]
    return _said("\n".join(lines))


def plan_as_json(record: dict[str, Any]) -> str:
    """A plan with sub-task keys instead of T1, T2: the agents' own vocabulary."""
    keys = {task["id"]: task["jira_key"] for task in record["tasks"]}
    tasks = [
        {
            "key": task["jira_key"],
            "depends_on": [keys[blocker] for blocker in task["depends_on"]],
            "dependency_reasons": {
                keys[blocker]: reason for blocker, reason in task["dependency_reasons"].items()
            },
            **{name: task.get(name) for name in PLAN_FIELDS},
        }
        for task in record["tasks"]
    ]
    return json.dumps(
        {
            "summary": record.get("summary", ""),
            "commands": record.get("commands") or {"setup": [], "project_checks": []},
            "tasks": tasks,
            **{name: record[name] for name in KEPT_WITH_A_PLAN if record.get(name)},
        },
        indent=1,
    )


def _money(budget: float | None) -> str:
    if budget is None:
        return "none set"
    return f"${budget:g} for planning and building this story together"


def planner_prompt(
    story: Story,
    *,
    project_root: Path,
    base_branch: str,
    docs_dir: str,
    files: str,
    budget: float | None = None,
    previous: dict[str, Any] | None = None,
    changes: str | None = None,
) -> str:
    """The whole first message for one planning run (a re-plan adds `previous` and `changes`)."""
    done = [f"- {item.key}  {item.summary} ({item.status})" for item in story.subtasks if item.done]
    docs = f"{docs_dir}/" if docs_dir else "(none: the project has no docs folder)"
    lines = [
        f"Plan the story {story.story.key}.",
        "",
        "## Project",
        f"Project folder: {project_root}",
        f"Base branch: {base_branch}",
        f"Docs folder: {docs}",
        f"Story budget: {_money(budget)}",
        "",
        *story_block(story),
        "",
        "## Open sub-tasks, in the tracker's order",
        "",
        subtask_blocks(story),
        "",
        "## Done in the tracker (context only, not planned)",
        "\n".join(done) or "(none)",
    ]
    if previous:
        lines += ["", f"## Your previous plan (run {previous['run_id']})", plan_as_json(previous)]
    if changes and changes.strip():
        lines += [
            "",
            "## Changes asked for by the person who reviews the plan",
            "--- BEGIN CHANGES ---",
            _clean(changes),
            "--- END CHANGES ---",
        ]
    return "\n".join([*lines, "", "## Tracked files of the project", files])


def fix_prompt(problems: str) -> str:
    """The message that sends a refused answer back."""
    return (
        f"{SYSTEM_MARKER}\n"
        "Your answer was checked and cannot be saved:\n"
        f"{problems}\n"
        "Fix these points and send the whole JSON object again."
    )
