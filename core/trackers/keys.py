"""Story keys, and how a story is printed. The same for every tracker."""

import re

from core.trackers.errors import TrackerError
from core.trackers.models import Story

STORY_KEY = re.compile(r"[A-Z][A-Z0-9_]{0,9}-[1-9][0-9]{0,9}")


class StoryError(TrackerError):
    """The key does not name a story that can be read. The message says why."""


def check_story_key(key: str, space: str | None = None) -> str:
    """A key such as SMT-9, upper case, in the given Jira space."""
    key = (key or "").strip().upper()
    if not STORY_KEY.fullmatch(key):
        raise StoryError(f"{key or '(empty)'} is not a Jira key such as SMT-9.")
    if space and key.split("-")[0] != space.upper():
        raise StoryError(
            f"{key} is not in the Jira space {space.upper()} (the project's Jira key)."
        )
    return key


def format_story(story: Story) -> str:
    """The story as the `story` command prints it."""
    item = story.story
    details = " · ".join(
        part
        for part in (
            item.status,
            item.priority,
            f"labels {', '.join(item.labels)}" if item.labels else "",
        )
        if part
    )
    lines = [f"Story:   {item.key}  {item.summary}", f"         {details}", f"         {item.url}"]
    lines.append(
        f"Epic:    {story.epic.key}  {story.epic.summary}" if story.epic else "Epic:    (none)"
    )
    lines.append(f"Sub-tasks: {len(story.subtasks)} ({len(story.open_subtasks())} open)")
    for sub in story.subtasks:
        parts = [sub.status, *([sub.priority] if sub.priority else [])]
        if sub.labels:
            parts.append("labels " + ", ".join(sub.labels))
        lines.append(f"  {sub.key}  {sub.summary}")
        lines.append(f"      {' · '.join(parts)}")
        lines.append(f"      blocked by {', '.join(sub.blocked_by) or 'nothing'}")
        if sub.acceptance_criteria:
            lines.append("      acceptance criteria:")
            lines += [
                f"        {line}" for line in sub.acceptance_criteria.splitlines() if line.strip()
            ]
        else:
            lines.append("      acceptance criteria: NONE FOUND")
    missing = [sub.key for sub in story.open_subtasks() if not sub.acceptance_criteria]
    if not story.subtasks:
        lines.append("\nThe story has no sub-tasks.")
    elif missing:
        lines.append(
            f"\nNo acceptance criteria found in: {', '.join(missing)}. "
            'Add an "Acceptance criteria:" part to their descriptions in Jira.'
        )
    return "\n".join(lines)
