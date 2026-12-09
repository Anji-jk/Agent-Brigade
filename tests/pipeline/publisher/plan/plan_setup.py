"""A small space and plan builders shared by the plan tests."""

import json

from core.trackers.contract import Tracker
from pipeline.publisher.tracker_copy.states import NO_FACTS, Facts
from pipeline.publisher.tracker_copy.view import JiraView, view_of
from tests.doubles.jira import FakeJira

CRITERIA = "Context.\nAcceptance criteria:\n- it works"
STORY_TEXT = (
    "Employees join a waiting list.\n\n"
    "When HR creates a batch, enrol everyone.\n\n"
    "Acceptance criteria:\n- employees can join\n- everyone is enrolled"
)


def jira() -> FakeJira:
    return (
        FakeJira()
        .add("SMT-2", "epic", "Learning")
        .add("SMT-10", "story", "Course waiting list", "SMT-2", STORY_TEXT, status="In Review")
        .add("SMT-11", "sub-task", "Enrol on batch", "SMT-10", "Enrol everyone.\n" + CRITERIA)
        .add("SMT-12", "sub-task", "Join list", "SMT-10", CRITERIA, status="Done", done=True)
        .add("SMT-20", "story", "Upload a certificate", "SMT-2", CRITERIA)
    )


def view(fake: FakeJira, facts: Facts = NO_FACTS) -> JiraView:
    return view_of(fake.tracker().read_backlog(), facts)


def tracker(fake: FakeJira | None = None) -> Tracker:
    """The tracker the guard asks how an edit reads; editing is pure, so any fake will do."""
    return (fake or jira()).tracker()


def subtask(summary="Build the API", **extra):
    return {"summary": summary, "description": CRITERIA, "labels": ["backend"], **extra}


def docs(summary="Documentation: how it works", **extra):
    return {"summary": summary, "description": CRITERIA, "labels": ["documentation"], **extra}


def story(summary="Certificate expiry reminder", epic="SMT-2", subtasks=None, **extra):
    return {
        "ref": "S1",
        "epic": epic,
        "summary": summary,
        "description": CRITERIA,
        "points": ["R1"],
        "closest": "SMT-20",
        "why_not": "SMT-20 is about uploading, not reminders.",
        "subtasks": [subtask(), docs()] if subtasks is None else subtasks,
        **extra,
    }


def update(**extra):
    """SMT-10 changes behaviour: new rule, one new criterion, its old Sub-task rewritten."""
    return {
        "story": "SMT-10",
        "points": ["R1"],
        "edits": [{"find": "enrol everyone", "replace": "send an email"}],
        "add_criteria": ["access starts after approval"],
        "criteria_covered": [{"criterion": "access starts after approval", "by": ["N1"]}],
        "subtask_edits": [
            {"key": "SMT-11", "edits": [{"find": "Enrol everyone.", "replace": "Email them."}]}
        ],
        "new_subtasks": [subtask("Approval step", ref="N1"), docs(ref="N2")],
        **extra,
    }


def row(point="R1", outcome="new", **extra):
    items = {"covered": ["SMT-20"], "update": ["SMT-10"]}.get(outcome, [])
    return {"point": point, "outcome": outcome, "items": items, "reason": "because", **extra}


def plan(*stories, updates=(), coverage=None, points=None, questions=()):
    stories = list(stories)
    if coverage is None:
        coverage = [row(outcome="update" if updates else "new" if stories else "covered")]
    return json.dumps(
        {
            "points": points or [{"id": r["point"], "text": "a point"} for r in coverage],
            "coverage": coverage,
            "stories": stories,
            "updates": list(updates),
            "questions": list(questions),
        }
    )
