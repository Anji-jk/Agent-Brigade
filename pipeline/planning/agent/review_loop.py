"""The planning loop: the Planner plans, the Plan Reviewer challenges, the Planner revises.

    Planner -> checks -> Reviewer -> agreed
                              \\-> objections -> Planner revises (at most MAX_REVISIONS times)

A valid plan is never thrown away because of the reviewer or a revision: it is saved with what
is still open, for a person to decide. Only a changed Git state, or no valid first plan, saves
nothing.
"""

from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import Any

from core.trackers.models import Story
from pipeline.planning.agent.agent_conversation import (
    Conversation,
    PlanningError,
    ProjectChanged,
    Purse,
    usage,
)
from pipeline.planning.agent.planner_limits import planner_limits, reviewer_limits
from pipeline.planning.agent.planner_session import FIX_ROUNDS, checked_answer, planner_request
from pipeline.planning.agent.review_session import (
    FIX_ROUNDS as REVIEW_FIX_ROUNDS,
)
from pipeline.planning.agent.review_session import (
    checked_review,
    open_objections,
    review_prompt,
    reviewer_request,
    revision_prompt,
)
from pipeline.planning.context.context_evidence import opened_files
from pipeline.runner.agent_types import AgentRunner
from pipeline.workspace.vcs.git import repository_state

MAX_REVISIONS = 2
AGREED, OBJECTIONS, NOT_REVIEWED = "agreed", "objections", "not_reviewed"
NO_FINDINGS = {"summary": "", "read": [], "reviews": [], "plan_objections": [], "guide_gaps": []}


@dataclass(frozen=True)
class Facts:
    """What both agents are told and checked against."""

    story: Story
    root: Path
    base_branch: str
    docs_dir: str
    files: str
    events_dir: Path


@dataclass(frozen=True)
class Outcome:
    plan: dict[str, Any]  # the checked answer of the plan that is kept
    review: dict[str, Any]
    planner: dict[str, Any]  # metrics
    reviewer: dict[str, Any]


class _Loop:
    def __init__(self, facts: Facts, runner: AgentRunner, money: float) -> None:
        self.facts, self.runner = facts, runner
        self.purse = Purse(money)
        self.before = repository_state(facts.root)
        self.planner = self._conversation(
            "Planner", partial(planner_request, facts.root), FIX_ROUNDS
        )
        self.reviewers: list[Conversation] = []

    def _conversation(self, name: str, make_request: Any, fix_rounds: int) -> Conversation:
        return Conversation(
            name,
            self.runner,
            self.facts.root,
            self.purse,
            make_request,
            self.facts.events_dir,
            fix_rounds,
            self.before,
        )

    def plan(self, prompt: str, objections: list[dict[str, Any]]) -> dict[str, Any]:
        facts, planner = self.facts, self.planner

        def check(answer: dict[str, Any]) -> dict[str, Any]:
            opened = opened_files(planner.events, facts.root)
            return checked_answer(
                facts.story, answer, facts.root, facts.docs_dir, opened, objections
            )

        return planner.ask(prompt, check)

    def review(
        self, plan: dict[str, Any], earlier: list[dict[str, Any]], first_id: int
    ) -> dict[str, Any]:
        facts = self.facts

        def request(prompt, session_id, resume, money, events):
            return reviewer_request(prompt, facts.root, session_id, resume, money, events)

        reviewer = self._conversation("Plan Reviewer", request, REVIEW_FIX_ROUNDS)
        self.reviewers.append(reviewer)
        prompt = review_prompt(
            facts.story,
            project_root=facts.root,
            base_branch=facts.base_branch,
            docs_dir=facts.docs_dir,
            files=facts.files,
            plan=plan,
            earlier=earlier,
            responses=plan["responses"],
        )

        def check(answer: dict[str, Any]) -> dict[str, Any]:
            opened = opened_files(reviewer.events, facts.root)
            return checked_review(facts.story, answer, facts.root, opened, first_id)

        return reviewer.ask(prompt, check)

    def settle(self, plan: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
        """Review and revise until agreed, out of revisions, or one of the agents fails."""
        revisions, raised = 0, 0
        last: dict[str, Any] = NO_FINDINGS
        objections: list[dict[str, Any]] = []
        answered: list[dict[str, Any]] = []  # each response with the objection it answers

        def record(status: str, reason: str = "") -> dict[str, Any]:
            return {
                "status": status,
                "reason": reason,
                "revisions": revisions,
                **last,
                "responses": answered,
            }

        while True:
            try:
                last = self.review(plan, objections, raised + 1)
            except ProjectChanged:
                raise
            except PlanningError as exc:
                what = "The revised plan was not reviewed: " if revisions else ""
                return plan, record(NOT_REVIEWED, what + str(exc))
            objections = open_objections(last)
            if not objections:
                return plan, record(AGREED)
            if revisions == MAX_REVISIONS:
                return plan, record(OBJECTIONS)
            raised += len(objections)
            try:
                plan = self.plan(revision_prompt(objections), objections)
            except ProjectChanged:
                raise
            except PlanningError as exc:
                reason = f"The Planner's revision could not be used: {exc}"
                return plan, record(OBJECTIONS, reason)
            revisions += 1
            given = {response["id"]: response for response in plan["responses"]}
            answered += [{**objection, **given[objection["id"]]} for objection in objections]

    def metrics(self, conversations: list[Conversation], max_turns: int) -> dict[str, Any]:
        replies = [reply for each in conversations for reply in each.replies]
        return {
            "session_id": conversations[-1].session_id if conversations else None,
            "max_turns": max_turns,
            "max_budget_usd": round(self.purse.total, 4),
            **usage(replies),
        }


def plan_and_review(facts: Facts, runner: AgentRunner, first_prompt: str, money: float) -> Outcome:
    """A valid plan with its review. PlanningError when there is no plan to save."""
    loop = _Loop(facts, runner, money)
    plan, review = loop.settle(loop.plan(first_prompt, []))
    return Outcome(
        plan,
        review,
        loop.metrics([loop.planner], planner_limits().max_turns),
        loop.metrics(loop.reviewers, reviewer_limits().max_turns),
    )
