"""A ready Skill Matrix style project, settings for it, and a fake Planner, for planning tests."""

import json

from pipeline.planning.agent.planner import plan_story
from tests.doubles.claude import FakeClaude
from tests.doubles.jira import FakeJira
from tests.pipeline.planning.ready.test_readiness import ready_project, settings
from tests.pipeline.planning.story_samples import ANSWER, story

GOOD = json.dumps(ANSWER)


def review(**objections):
    """A reviewer's answer; review(SMT_57=["finding"]) objects to that sub-task."""
    raised = {name.replace("_", "-"): found for name, found in objections.items()}
    return json.dumps(
        {
            "summary": "Checked.",
            "read": ["README.md"] if raised else [],
            "reviews": [
                {
                    "key": key,
                    "objections": [
                        {"finding": finding, "suggestion": "Reuse it.", "evidence": []}
                        for finding in raised.get(key, [])
                    ],
                }
                for key in ("SMT-57", "SMT-58", "SMT-59")
            ],
            "plan_objections": [],
            "guide_gaps": [],
        }
    )


class PlanningClaude(FakeClaude):
    """The Planner answers from the script; the Plan Reviewer agrees unless told otherwise."""

    def __init__(self, claude_home, *answers):
        super().__init__(claude_home, *answers)
        self.reviews = []
        self.review_requests = []

    def run(self, request):
        if request.agent != "plan-reviewer":
            return super().run(request)
        self.review_requests.append(request)
        return self.answer(request, self.reviews.pop(0) if self.reviews else review())


def project(tmp_path):
    """(repo, settings): a clean checkout on main with CLAUDE.md, docs/ and passing tests."""
    repo = ready_project(tmp_path)
    return repo, settings(tmp_path, project_path=repo, docs_dir="docs")


def planner(tmp_path, *answers):
    # A short folder name keeps the transcript path under the Windows 260-character limit.
    return PlanningClaude(tmp_path / "ch", *answers)


def planned(tmp_path, *answers, **options):
    """Plan SMT-56 with these answers: (result, fake planner, repo)."""
    repo, the_settings = project(tmp_path)
    fake = planner(tmp_path, *(answers or (GOOD,)))
    result = plan_story(story(), the_settings, fake, **options)
    return result, fake, repo


def jira_board():
    """The sample story SMT-56 as Jira holds it: SMT-58 already waits for SMT-57."""
    criteria = "Acceptance criteria:\n- It works."
    two = "Acceptance criteria:\n- It works.\n- It is quoted."  # as many as the sample report
    return (
        FakeJira()
        .add("SMT-2", "epic", "Profiles")
        .add("SMT-56", "story", "Export a person's skills", "SMT-2", "Managers want a spreadsheet.")
        .add("SMT-57", "sub-task", "Write the skills CSV formatter", "SMT-56", two)
        .add("SMT-58", "sub-task", "Add the export endpoint", "SMT-56", criteria)
        .add("SMT-59", "sub-task", "Document the export", "SMT-56", criteria)
        .add("SMT-60", "sub-task", "Old spike", "SMT-56", criteria, status="Done", done=True)
        .block("SMT-58", "SMT-57")
    )
