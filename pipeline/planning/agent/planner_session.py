"""How the Planner is run and how its answer is checked.

The Planner runs from the Agent-Brigade folder (where .claude/agents/planner.md is found) and
may also read the project folder, but never a .env file or the project's .agent-brigade/ folder.
Its event stream is kept, because the checks need to know which files it opened. How many turns,
dollars and seconds a run may use comes from planner_limits.py, never from this file.
"""

from pathlib import Path
from typing import Any

from core.trackers.models import Story
from pipeline.planning.agent.planner_limits import planner_limits
from pipeline.planning.agent.review_session import checked_responses
from pipeline.planning.context.context_evidence import check_context_report
from pipeline.planning.plan.plan_fields import PlanValidationError
from pipeline.planning.plan.project_commands import check_commands
from pipeline.planning.plan.story_plan import merge_planner_output
from pipeline.planning.plan.story_tasks import jira_tasks
from pipeline.runner.agent_types import AgentRequest
from pipeline.runner.command import path_rule, secret_rules

REPO_ROOT = Path(__file__).resolve().parents[3]  # the Agent-Brigade folder
AGENT = "planner"
TOOLS = ("Read", "Grep", "Glob")
FIX_ROUNDS = 2  # times a refused answer is sent back


def read_only_rules(root: Path) -> tuple[str, ...]:
    """What no planning agent may read."""
    return (*secret_rules(REPO_ROOT, root), path_rule("Read", root, ".agent-brigade/**"))


def planner_request(
    root: Path, prompt: str, session_id: str, resume: bool, money: float, events: Path
) -> AgentRequest:
    limits = planner_limits()
    return AgentRequest(
        agent=AGENT,
        prompt=prompt,
        cwd=REPO_ROOT,
        session_id=session_id,
        resume=resume,
        timeout=limits.timeout_seconds,
        tools=TOOLS,
        add_dirs=(root,),
        deny=read_only_rules(root),
        max_turns=limits.max_turns,
        max_budget_usd=round(money, 4),
        events_file=events,
    )


def checked_answer(
    story: Story,
    answer: dict[str, Any],
    root: Path,
    docs_dir: str,
    opened: set[str],
    objections: tuple[dict[str, Any], ...] | list[dict[str, Any]] = (),
) -> dict[str, Any]:
    """The answer joined to the tracker's fields, with its commands, report and responses checked.

    Everything is checked before anything is refused, so the Planner is told every problem in
    one message.
    """
    criteria = {task["jira_key"]: len(task["acceptance_criteria"]) for task in jira_tasks(story)}
    checks = {
        "plan": lambda: merge_planner_output(story, answer, docs_dir),
        "commands": lambda: check_commands(answer.get("commands"), root),
        "context_report": lambda: check_context_report(
            answer.get("context_report"), answer.get("tasks"), criteria, root, opened
        ),
        "responses": lambda: checked_responses(answer.get("responses"), list(objections)),
    }
    found: dict[str, Any] = {}
    problems: list[str] = []
    for name, check in checks.items():
        try:
            found[name] = check()
        except PlanValidationError as exc:
            problems.append(str(exc))
    if problems:
        raise PlanValidationError(" ".join(problems))
    plan = found.pop("plan")
    return {**plan, **found}
