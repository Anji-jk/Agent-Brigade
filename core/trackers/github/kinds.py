"""GitHub issue types as Brigade's three kinds: epic, story and sub-task.

GitHub keeps an issue's type on the issue (`type: {name: ...}`). Names are matched without
regard to case; Sub-task and Subtask are both a sub-task, and Bug counts as a story. Any other
type, or none, is refused by name, because the database and the Publisher need exactly these
three kinds and GitHub does not say at which level another type sits. Listings skip such
issues (they are not Brigade items); asking for one by its key raises.
"""

from collections.abc import Iterable
from typing import Any

from core.trackers.errors import TrackerError

TYPES_URL = "https://github.com/settings/issue-types"
KINDS = {
    "epic": "epic",
    "story": "story",
    "bug": "story",
    "sub-task": "sub-task",
    "subtask": "sub-task",
}
DEFAULT_STORY, DEFAULT_SUB_TASK = "Story", "Sub-task"


def type_name(issue: dict[str, Any]) -> str | None:
    """The name of the issue's type, or None when it has none."""
    kind = issue.get("type")
    name = kind.get("name") if isinstance(kind, dict) else None
    return str(name) if name else None


def kind_of_type(type_name: str | None, number: int | None = None) -> str:
    """epic | story | sub-task for a GitHub issue type; raises TrackerError for any other."""
    kind = KINDS.get((type_name or "").strip().lower())
    if kind is None:
        which = f"Issue #{number}" if number is not None else "An issue"
        has = f"type {type_name}" if type_name else "no type"
        raise TrackerError(
            f"{which} has no usable issue type (it has {has}). Give it one of the types "
            f"Epic, Story, Sub-task or Bug; a personal account creates them at {TYPES_URL}."
        )
    return kind


def has_usable_type(issue: dict[str, Any]) -> bool:
    """The issue's type is one of Brigade's (Epic, Story, Bug, Sub-task)."""
    return (type_name(issue) or "").strip().lower() in KINDS


def untyped_count(issues: Iterable[dict[str, Any]]) -> int:
    """How many of `issues` have no type, or a type Brigade does not use."""
    return sum(1 for issue in issues if not has_usable_type(issue))


def kind_of_issue(issue: dict[str, Any]) -> str:
    return kind_of_type(type_name(issue), issue.get("number"))


def enabled_type_names(types: Iterable[dict[str, Any]]) -> list[str]:
    """The names of the account's issue types (`GET /user/issue-types`) that are turned on."""
    return [
        str(kind["name"]).strip()
        for kind in types
        if kind.get("name") and kind.get("is_enabled") is not False
    ]


def work_type_names(issues: Iterable[dict[str, Any]]) -> tuple[str, str]:
    """The story and sub-task type names as `issues` spell them, else Story and Sub-task."""
    return work_type_names_of(type_name(issue) for issue in issues)


def work_type_names_of(names: Iterable[str | None]) -> tuple[str, str]:
    """The story and sub-task type names as `names` spell them, else Story and Sub-task."""
    story, sub_task = DEFAULT_STORY, DEFAULT_SUB_TASK
    found_story = found_sub_task = False
    for name in names:
        wanted = (name or "").strip().lower()
        if not found_story and wanted == "story":
            story, found_story = str(name).strip(), True
        if not found_sub_task and KINDS.get(wanted) == "sub-task":
            sub_task, found_sub_task = str(name).strip(), True
    return story, sub_task
