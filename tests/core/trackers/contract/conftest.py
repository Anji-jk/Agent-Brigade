"""The `tracker` fixture: every adapter, each over a fake seeded with the same small board.

The board: epic SMT-1, story SMT-2 under it, sub-tasks SMT-3 and SMT-4 under the story, all
in the first status. Every builder uses NAMES for the five statuses. Jira keeps acceptance
criteria under an "Acceptance criteria:" label, GitHub as a `### Acceptance criteria` checklist;
both read back the same.
"""

import pytest

from core.trackers.names import StatusNames
from tests.doubles.github import FakeGitHub
from tests.doubles.jira import FakeJira

NAMES = StatusNames("To Do", "In Progress", "In Review", "Done", "Error")
STORY_TEXT = "Users sign in with email.\n\nAcceptance criteria:\n- a user can sign in"
SUBTASK_TEXT = "Build the form.\n\nAcceptance criteria:\n- the form shows"
GITHUB_STORY = "Users sign in with email.\n\n### Acceptance criteria\n- [ ] a user can sign in"
GITHUB_SUBTASK = "Build the form.\n\n### Acceptance criteria\n- [ ] the form shows"

# The tasks whose writes each tracker has; it skips the write tests of the others.
WRITERS = {"jira": {"Task 12", "Task 13", "Task 14"}, "github": {"Task 12", "Task 13", "Task 14"}}


def jira_tracker():
    fake = (
        FakeJira()
        .add("SMT-1", "epic", "Accounts", description="All about accounts.")
        .add("SMT-2", "story", "Sign in", parent="SMT-1", description=STORY_TEXT)
        .add("SMT-3", "sub-task", "Form", parent="SMT-2", description=SUBTASK_TEXT)
        .add("SMT-4", "sub-task", "Check", parent="SMT-2", description=SUBTASK_TEXT)
    )
    fake.next_number = 5
    return fake.tracker(names=NAMES)


def github_tracker():
    fake = (
        FakeGitHub()
        .add(1, "epic", "Accounts", body="All about accounts.")
        .add(2, "story", "Sign in", parent=1, body=GITHUB_STORY)
        .add(3, "sub-task", "Form", parent=2, body=GITHUB_SUBTASK)
        .add(4, "sub-task", "Check", parent=2, body=GITHUB_SUBTASK)
    )
    return fake.tracker("SMT", names=NAMES)


BUILDERS = {"jira": jira_tracker, "github": github_tracker}


def needs_writes(tracker, task: str) -> None:
    """Skip a test of writes for a tracker whose writes are not built yet."""
    if task not in WRITERS.get(tracker.name, set()):
        pytest.skip(f"the {tracker.name} adapter's writes and setup check come in {task}")


@pytest.fixture(params=sorted(BUILDERS))
def tracker(request):
    built = BUILDERS[request.param]()
    yield built
    built.close()
