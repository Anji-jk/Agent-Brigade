"""One conversation with a read-only planning agent: its money, its fix rounds and the Git guard.

An answer the checks refuse is sent back in the same session. If the project's Git state changes
during any run, nothing may be saved. Every run of a planning draws on one Purse, so the Planner
and the Plan Reviewer share the planning money.
"""

import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Any

from pipeline.planning.agent.planner_prompt import fix_prompt
from pipeline.planning.plan.plan_fields import PlanValidationError
from pipeline.planning.plan.plan_file import parse_planner_answer
from pipeline.runner.agent_types import (
    AgentError,
    AgentLimit,
    AgentReply,
    AgentRequest,
    AgentRunner,
)
from pipeline.workspace.vcs.git import repository_state

LEAST_USEFUL_USD = 0.05  # with less money than this left, another run is not started
# (prompt, session id, resume, money left, events file) -> the request for one run
MakeRequest = Callable[[str, str, bool, float, Path], AgentRequest]


class PlanningError(Exception):
    """Planning stopped; the message says why and is safe to show."""


class ProjectChanged(PlanningError):
    """The project's Git state changed during a read-only run, so nothing is saved."""


class Purse:
    """The money one planning may spend, and every reply that spent some of it."""

    def __init__(self, total: float) -> None:
        self.total = total
        self.replies: list[AgentReply] = []

    def left(self) -> float:
        return self.total - sum(reply.cost_usd or 0.0 for reply in self.replies)


class Conversation:
    def __init__(
        self,
        name: str,
        runner: AgentRunner,
        root: Path,
        purse: Purse,
        make_request: MakeRequest,
        events_dir: Path,
        fix_rounds: int,
        before: dict[str, Any],
    ) -> None:
        self.name, self.runner, self.root, self.purse = name, runner, root, purse
        self.make_request, self.fix_rounds, self.before = make_request, fix_rounds, before
        self.session_id = str(uuid.uuid4())
        slug = name.lower().replace(" ", "-")
        self.events = events_dir / f"{slug}-{self.session_id[:8]}.events.jsonl"
        self.replies: list[AgentReply] = []

    def _keep(self, reply: AgentReply) -> None:
        self.replies.append(reply)
        self.purse.replies.append(reply)

    def _run(self, prompt: str, money: float) -> AgentReply:
        request = self.make_request(prompt, self.session_id, bool(self.replies), money, self.events)
        failure: AgentError | None = None
        try:
            reply = self.runner.run(request)
        except AgentError as exc:
            failure = exc
            if isinstance(exc, AgentLimit) and exc.partial:
                self._keep(exc.partial)  # what it spent before it was cut short still counts
        if repository_state(self.root) != self.before:
            raise ProjectChanged(
                "The project's Git state changed while planning, so the plan was not saved. "
                f"The {self.name} may have broken its read-only rule: look at git status."
            )
        if failure:
            raise PlanningError(str(failure)) from None
        self._keep(reply)
        return reply

    def ask(self, prompt: str, check: Callable[[dict[str, Any]], dict[str, Any]]) -> dict[str, Any]:
        """Run the agent until `check` accepts its answer, within the fix rounds."""
        problems = ""
        for _ in range(self.fix_rounds + 1):
            left = self.purse.left()
            if left < LEAST_USEFUL_USD:
                raise PlanningError(
                    f"The {self.name} could not run: the ${self.purse.total:.2f} spending limit "
                    f"is used up. {problems}".strip()
                )
            reply = self._run(prompt, left)
            try:
                return check(parse_planner_answer(reply.text))
            except PlanValidationError as exc:
                problems = str(exc)
                prompt = fix_prompt(problems)
        raise PlanningError(
            f"The {self.name}'s answer was refused {self.fix_rounds + 1} times: {problems}"
        )


def usage(replies: list[AgentReply]) -> dict[str, Any]:
    """What these runs used, added up. None where Claude Code reported nothing."""

    def total(name: str) -> Any:
        values = [getattr(r, name) for r in replies if getattr(r, name) is not None]
        return sum(values) if values else None

    return {
        "rounds": len(replies),
        "num_turns": total("turns"),
        "total_cost_usd": total("cost_usd"),
        "duration_seconds": (total("duration_ms") or 0) / 1000 or None,
        "input_tokens": total("input_tokens"),
        "output_tokens": total("output_tokens"),
        "cache_tokens": total("cache_tokens"),
    }
