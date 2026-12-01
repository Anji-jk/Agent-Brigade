"""What the Jira client writes: create an issue, link, move, label and comment.

Nothing here deletes work items. JiraWrites is the second half of JiraClient (client.py): it
sends its requests through the client's ``request``.
"""

from typing import Any

from core.trackers.jira.adf import text_to_adf
from core.trackers.jira.errors import JiraError

MAX_SUMMARY_CHARS = 255  # Jira rejects longer summaries


class JiraWrites:
    """The write calls; `self` is the client."""

    def create_issue(
        self,
        project: str,
        issue_type: str,
        summary: str,
        description: str,
        parent: str | None = None,
        labels: list[str] | None = None,
        priority: str | None = None,
    ) -> str:
        """Create one issue (under `parent`, if given) and return its key."""
        fields: dict[str, Any] = {
            "project": {"key": project},
            "issuetype": {"name": issue_type},
            "summary": summary[:MAX_SUMMARY_CHARS],
            "description": text_to_adf(description or summary),
        }
        if parent:
            fields["parent"] = {"key": parent}
        if labels:
            fields["labels"] = labels
        if priority:
            fields["priority"] = {"name": priority}
        created = self.request("POST", "/issue", {"fields": fields})
        key = created.get("key") if isinstance(created, dict) else None
        if not key:
            raise JiraError(f"Jira did not return a key for '{summary}'.")
        return str(key)

    def edit_issue(
        self, key: str, summary: str | None = None, description: dict | None = None
    ) -> None:
        """Change a title and/or description. `description` is Jira's own document, so the
        parts the caller did not touch keep their formatting."""
        fields: dict[str, Any] = {}
        if summary is not None:
            fields["summary"] = summary[:MAX_SUMMARY_CHARS]
        if description is not None:
            fields["description"] = description
        if not fields:
            raise ValueError("edit_issue needs a summary or a description.")
        self.request("PUT", f"/issue/{key}", {"fields": fields})

    def add_blocks_link(self, blocker: str, blocked: str) -> None:
        """Make `blocked` "is blocked by" `blocker`.

        Jira's names are the wrong way round for this: the issue that *blocks* goes in
        ``inwardIssue``. The caller reads the link back afterwards to be sure.
        """
        self.request(
            "POST",
            "/issueLink",
            {
                "type": {"name": "Blocks"},
                "inwardIssue": {"key": blocker},
                "outwardIssue": {"key": blocked},
            },
        )

    def transition(self, key: str, transition_id: str) -> None:
        """Move `key` by one of the ids that transitions() gave."""
        self.request("POST", f"/issue/{key}/transitions", {"transition": {"id": transition_id}})

    def edit_labels(self, key: str, add: list[str], remove: list[str]) -> None:
        """Add and remove labels without touching the others."""
        edits = [{"add": name} for name in add] + [{"remove": name} for name in remove]
        self.request("PUT", f"/issue/{key}", {"update": {"labels": edits}})

    def add_comment(self, key: str, text: str) -> None:
        """A comment on `key`. (A comment sent with a link lands on the blocker instead.)"""
        self.request("POST", f"/issue/{key}/comment", {"body": text_to_adf(text)})
