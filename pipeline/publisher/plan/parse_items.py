"""The work items of a plan: new Stories, new Sub-tasks and changes to existing Stories."""

from pipeline.publisher.plan.plan_model import (
    Covered,
    Edit,
    PlannedStory,
    PlannedSubtask,
    SubtaskEdit,
    Update,
)
from pipeline.publisher.plan.reader import MAX_DESCRIPTION_CHARS, Reader, norm

MAX_SUBTASKS_PER_STORY = 20
DOC_LABEL = "documentation"
DOC_PREFIX = "documentation:"


def subtasks(read: Reader, item: dict, field: str, where: str) -> tuple[PlannedSubtask, ...]:
    listed = item.get(field, [])
    if not isinstance(listed, list):
        read.problems.append(f"{where}: '{field}' must be a list.")
        return ()
    if len(listed) > MAX_SUBTASKS_PER_STORY:
        read.problems.append(f"{where}: more than {MAX_SUBTASKS_PER_STORY} sub-tasks.")
    planned: list[PlannedSubtask] = []
    seen: set[str] = set()
    for m, subtask in enumerate(listed, 1):
        sub_where = f"{where}, sub-task {m}"
        if not isinstance(subtask, dict):
            read.problems.append(f"{sub_where} is not an object.")
            continue
        summary = read.summary(subtask, sub_where)
        if summary and norm(summary) in seen:
            read.problems.append(f"{sub_where}: '{summary}' appears twice under this story.")
        seen.add(norm(summary))
        planned.append(
            PlannedSubtask(
                summary=summary,
                description=read.description(subtask, sub_where),
                labels=read.labels(subtask, sub_where),
                priority=read.priority(subtask, sub_where),
                ref=str(subtask.get("ref") or ""),
            )
        )
    return tuple(planned)


def is_documentation(summary: str, labels: tuple[str, ...]) -> bool:
    """A documentation sub-task: titled 'Documentation: ...' and labelled 'documentation'."""
    return summary.casefold().startswith(DOC_PREFIX) and DOC_LABEL in {
        label.casefold() for label in labels
    }


def documentation_rule(read: Reader, planned: tuple[PlannedSubtask, ...], where: str) -> None:
    """The new Sub-tasks hold exactly one documentation sub-task, and it is the last."""
    marked = [n for n, s in enumerate(planned) if is_documentation(s.summary, s.labels)]
    if not marked:
        read.problems.append(
            f"{where}: it has no documentation sub-task. Add a last sub-task titled "
            f"'Documentation: ...' with the label '{DOC_LABEL}'."
        )
    elif len(marked) > 1 or marked[0] != len(planned) - 1:
        read.problems.append(
            f"{where}: there must be exactly one documentation sub-task, and it must be the last."
        )


def new_story(read: Reader, story: dict, n: int) -> PlannedStory:
    where = f"Story {n}"
    summary = read.summary(story, where)
    if summary:
        where = f"Story {n} '{summary}'"
    epic = str(story.get("epic") or "").strip().upper()
    if not epic:
        read.problems.append(f"{where}: 'epic' is missing.")
    planned = subtasks(read, story, "subtasks", where)
    documentation_rule(read, planned, where)
    return PlannedStory(
        ref=str(story.get("ref") or f"S{n}"),
        epic=epic,
        summary=summary,
        description=read.description(story, where),
        labels=read.labels(story, where),
        priority=read.priority(story, where),
        subtasks=planned,
        points=read.words(story, "points", where),
        closest=read.key(story.get("closest")),
        why_not=read.text(story, "why_not", where, MAX_DESCRIPTION_CHARS),
    )


def _edits(read: Reader, item: dict, where: str) -> tuple[Edit, ...]:
    found = []
    for edit in read.objects(item, "edits", where):
        find, replace = edit.get("find"), edit.get("replace")
        if not isinstance(find, str) or not find.strip() or not isinstance(replace, str):
            read.problems.append(f"{where}: each edit needs 'find' text and 'replace' text.")
            continue
        if len(replace) > MAX_DESCRIPTION_CHARS:
            read.problems.append(f"{where}: a 'replace' text is too long.")
        found.append(Edit(find, replace))
    return tuple(found)


def _subtask_edit(read: Reader, item: dict, where: str) -> SubtaskEdit:
    key = read.key(item.get("key")) or ""
    if not key:
        read.problems.append(f"{where}: a Sub-task edit has no 'key'.")
    return SubtaskEdit(key, read.new_summary(item, f"{where}, {key}"), _edits(read, item, where))


def update(read: Reader, item: dict, n: int) -> Update:
    story = read.key(item.get("story")) or ""
    where = f"Update of {story}" if story else f"Update {n}"
    if not story:
        read.problems.append(f"{where}: 'story' is missing.")
    covered = tuple(
        Covered(
            read.text(entry, "criterion", where, MAX_DESCRIPTION_CHARS),
            read.words(entry, "by", where),
        )
        for entry in read.objects(item, "criteria_covered", where)
    )
    planned = subtasks(read, item, "new_subtasks", where)
    refs = [s.ref for s in planned]
    if any(not r for r in refs) or len(set(refs)) != len(refs):
        read.problems.append(f"{where}: every new sub-task needs its own 'ref'.")
    found = Update(
        story=story,
        points=read.words(item, "points", where),
        new_summary=read.new_summary(item, where),
        edits=_edits(read, item, where),
        add_criteria=read.words(item, "add_criteria", where),
        criteria_covered=covered,
        subtask_edits=tuple(
            _subtask_edit(read, e, where) for e in read.objects(item, "subtask_edits", where)
        ),
        new_subtasks=planned,
    )
    changes = (found.new_summary, found.edits, found.add_criteria, found.subtask_edits, planned)
    if not any(changes):
        read.problems.append(f"{where}: it changes nothing.")
    return found
