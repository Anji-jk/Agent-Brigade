"""The `tracker` fixture: every adapter, each over a fake seeded with the same small board.

The board: epic SMT-1, story SMT-2 under it, sub-tasks SMT-3 and SMT-4 under the story, all
in the first status. Every builder uses NAMES for the five statuses.
"""

import pytest

from core.trackers.names import StatusNames
from tests.doubles.jira import FakeJira

NAMES = StatusNames("To Do", "In Progress", "In Review", "Done", "Error")
STORY_TEXT = "Users sign in with email.\n\nAcceptance criteria:\n- a user can sign in"
SUBTASK_TEXT = "Build the form.\n\nAcceptance criteria:\n- the form shows"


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


BUILDERS = {"jira": jira_tracker}


@pytest.fixture(params=sorted(BUILDERS))
def tracker(request):
    built = BUILDERS[request.param]()
    yield built
    built.close()
