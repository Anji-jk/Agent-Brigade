"""How the Plan Reviewer is run and how its answer is checked.

Every rule it follows is in .claude/agents/plan-reviewer.md. The message holds facts only: the
story, the numbered criteria, the plan with its report, any earlier objections with the
Planner's responses, and the tracked file list. Each review is a new session.
"""

import json
from collections import Counter
from pathlib import Path
from typing import Any

from core.trackers.models import Story
from pipeline.planning.agent.planner_limits import reviewer_limits
from pipeline.planning.agent.planner_prompt import (
    SYSTEM_MARKER,
    plan_as_json,
    story_block,
    subtask_blocks,
)
from pipeline.planning.context.context_evidence import cited_problems, read_problems
from pipeline.planning.context.context_report import Fields
from pipeline.planning.plan.plan_fields import PlanValidationError
from pipeline.runner.agent_types import AgentRequest
from pipeline.runner.command import path_rule, secret_rules

REPO_ROOT = Path(__file__).resolve().parents[3]  # the Agent-Brigade folder
AGENT = "plan-reviewer"
TOOLS = ("Read", "Grep", "Glob")
FIX_ROUNDS = 1  # times a refused review is sent back
ACTIONS = ("changed", "disputed")


def reviewer_request(
    prompt: str,
    root: Path,
    session_id: str,
    resume: bool,
    money: float,
    events: Path,
) -> AgentRequest:
    limits = reviewer_limits()
    return AgentRequest(
        agent=AGENT,
        prompt=prompt,
        cwd=REPO_ROOT,
        session_id=session_id,
        resume=resume,
        timeout=limits.timeout_seconds,
        tools=TOOLS,
        add_dirs=(root,),
        deny=(*secret_rules(REPO_ROOT, root), path_rule("Read", root, ".agent-brigade/**")),
        max_turns=limits.max_turns,
        max_budget_usd=round(money, 4),
        events_file=events,
    )


def review_prompt(
    story: Story,
    *,
    project_root: Path,
    base_branch: str,
    docs_dir: str,
    files: str,
    plan: dict[str, Any],
    earlier: list[dict[str, Any]],
    responses: list[dict[str, str]],
) -> str:
    docs = f"{docs_dir}/" if docs_dir else "(none: the project has no docs folder)"
    lines = [
        f"Review the plan for story {story.story.key}.",
        "",
        "## Project",
        f"Project folder: {project_root}",
        f"Base branch: {base_branch}",
        f"Docs folder: {docs}",
        "",
        *story_block(story),
        "",
        "## Open sub-tasks, in the tracker's order",
        "",
        subtask_blocks(story),
        "",
        "## The plan to review",
        plan_as_json({key: value for key, value in plan.items() if key != "review"}),
    ]
    if earlier:
        lines += [
            "",
            "## Earlier objections",
            json.dumps(earlier, indent=1),
            "",
            "## The Planner's responses",
            json.dumps(responses, indent=1),
        ]
    return "\n".join([*lines, "", "## Tracked files of the project", files])


def revision_prompt(objections: list[dict[str, Any]]) -> str:
    """The message that hands the Planner the reviewer's objections."""
    return (
        f"{SYSTEM_MARKER}\n"
        "The Plan Reviewer objected to your plan:\n"
        f"{json.dumps(objections, indent=1)}\n"
        "Send the whole JSON object again, with `responses` answering each objection by its id."
    )


def open_objections(review: dict[str, Any]) -> list[dict[str, Any]]:
    """Every objection of a checked review, each with the sub-task it is about (or None)."""
    found = [
        {**objection, "key": entry["key"]}
        for entry in review.get("reviews", [])
        for objection in entry["objections"]
    ]
    return found + [{**objection, "key": None} for objection in review.get("plan_objections", [])]


def _objections(fields: Fields, raw: object, label: str, numbers: list[int]) -> list[dict]:
    found = []
    for where, item in fields.objects(raw, label):
        found.append(
            {
                "id": f"O{numbers[0]}",
                "finding": fields.text(item.get("finding"), f"{where}.finding"),
                "suggestion": fields.text(
                    item.get("suggestion"), f"{where}.suggestion", required=False
                ),
                "evidence": fields.cited(item.get("evidence", []), f"{where}.evidence"),
            }
        )
        numbers[0] += 1
    return found


def _coverage(reviews: list[dict[str, Any]], keys: list[str]) -> list[str]:
    counted = Counter(entry["key"] for entry in reviews)
    problems = [f"{key} has no review." for key in keys if not counted[key]]
    problems += [f"{key} is reviewed twice." for key, n in counted.items() if n > 1]
    return problems + [f"{key} is not an open sub-task." for key in counted if key not in keys]


def checked_review(
    story: Story, answer: dict[str, Any], root: Path, opened: set[str], first_id: int
) -> dict[str, Any]:
    """The reviewer's answer, checked; its objections numbered from `first_id`."""
    fields, numbers = Fields(), [first_id]
    review = {
        "summary": fields.text(answer.get("summary"), "summary"),
        "read": fields.paths(answer.get("read"), "read"),
        "reviews": [
            {
                "key": fields.text(item.get("key"), f"{where}.key"),
                "objections": _objections(
                    fields, item.get("objections"), f"{where}.objections", numbers
                ),
            }
            for where, item in fields.objects(answer.get("reviews"), "reviews")
        ],
        "plan_objections": _objections(
            fields, answer.get("plan_objections", []), "plan_objections", numbers
        ),
        "guide_gaps": fields.texts(answer.get("guide_gaps", []), "guide_gaps"),
    }
    cited = [item for objection in open_objections(review) for item in objection["evidence"]]
    problems = [
        *fields.problems,
        *_coverage(review["reviews"], [item.key for item in story.open_subtasks()]),
        *read_problems(review["read"], root, opened),
        *cited_problems(cited, review["read"], root),
    ]
    if problems:
        raise PlanValidationError(" ".join(problems))
    return review


def checked_responses(raw: object, objections: list[dict[str, Any]]) -> list[dict[str, str]]:
    """The Planner's answer to each open objection; none is asked of a first plan."""
    if not objections:
        return []
    fields = Fields()
    responses = [
        {
            "id": fields.text(item.get("id"), f"{where}.id"),
            "action": fields.choice(item.get("action"), f"{where}.action", ACTIONS),
            "explanation": fields.text(item.get("explanation"), f"{where}.explanation"),
        }
        for where, item in fields.objects(raw, "responses")
    ]
    wanted = [objection["id"] for objection in objections]
    counted = Counter(response["id"] for response in responses)
    problems = [*fields.problems]
    problems += [f"Objection {n} has no response." for n in wanted if not counted[n]]
    problems += [f"Objection {n} is answered twice." for n, c in counted.items() if c > 1]
    problems += [f"{n} is not an open objection." for n in counted if n and n not in wanted]
    if problems:
        raise PlanValidationError(" ".join(problems))
    return responses
