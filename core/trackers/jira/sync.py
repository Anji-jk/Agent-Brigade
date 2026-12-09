"""Read a Jira space's epics, stories and sub-tasks as rows for tracker_items.

Only the board's shape is read: key, type, parent, summary and status. Descriptions,
acceptance criteria and links are read live from Jira when a story is checked or planned
(core/trackers/jira/story.py), so a fix made in Jira is seen without another sync.
"""

from core.db.repositories.tracker_items import BoardItem
from core.trackers.jira.client import JiraClient
from core.trackers.jira.jql import quote_jql
from core.trackers.models import Issue
from core.trackers.sync import SyncError

SYNC_FIELDS = ["summary", "issuetype", "parent", "status"]
MAX_ITEMS = 5000


def board_items(client: JiraClient, space: str) -> list[BoardItem]:
    """Every work item of the space, read from Jira, as rows for tracker_items."""
    if not space:
        raise SyncError("This project has no Jira key: no Jira space to sync.")
    jql = f"project = {quote_jql(space)} ORDER BY key ASC"
    issues = client.search(jql, limit=MAX_ITEMS + 1, fields=SYNC_FIELDS)
    if len(issues) > MAX_ITEMS:
        # Stopping is safer than a partial copy: items past the limit would look deleted.
        raise SyncError(
            f"Jira space {space} has more than {MAX_ITEMS} work items; "
            "sync stopped and nothing was changed."
        )
    return [_board_item(issue) for issue in issues]


def _board_item(issue: Issue) -> BoardItem:
    return BoardItem(issue.key, issue.kind, issue.summary, issue.status, issue.parent_key)
