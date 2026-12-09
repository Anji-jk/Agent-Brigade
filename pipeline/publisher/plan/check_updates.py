"""One change to an existing Story, checked against the tracker as the Publisher saw it."""

from core.trackers.contract import Tracker
from core.trackers.criteria import acceptance_criteria
from core.trackers.models import BacklogItem
from pipeline.publisher.plan.apply import edited
from pipeline.publisher.plan.parse_items import documentation_rule, is_documentation
from pipeline.publisher.plan.plan_model import SubtaskEdit, Update
from pipeline.publisher.plan.reader import Reader, norm
from pipeline.publisher.tracker_copy.states import DONE, PROTECTED
from pipeline.publisher.tracker_copy.view import JiraView


def _criteria(description: str) -> dict[str, str]:
    """Each readable criterion line without its dash: {normalised: as written}."""
    lines = (acceptance_criteria(description) or "").splitlines()
    cleaned = (line.strip().removeprefix("- ").strip() for line in lines)
    return {norm(line): line for line in cleaned if line}


def _criteria_problems(update: Update, old: str, new: str) -> list[str]:
    before, after = _criteria(old), _criteria(new)
    named = [norm(edit.find) for edit in update.edits]
    covered = {norm(c.criterion.removeprefix("- ")): c.by for c in update.criteria_covered}
    refs = {s.ref for s in update.new_subtasks} | {e.key for e in update.subtask_edits}
    found = [
        f"{update.story}: '{text}' would be lost from the acceptance-criteria list. Only a "
        "criterion that an edit's 'find' quotes may change."
        for key, text in before.items()
        if key not in after and not any(key in find for find in named)
    ]
    for key, text in after.items():
        if key in before:
            continue
        by = covered.get(key)
        if not by:
            found.append(f"{update.story}: '{text}' has no Sub-task in 'criteria_covered'.")
            continue
        found += [
            f"{update.story}: {ref} is not a new or edited Sub-task of this update."
            for ref in by
            if ref not in refs
        ]
    return found


def _subtask_edit(
    change: SubtaskEdit,
    update: Update,
    view: JiraView,
    tracker: Tracker,
    asked: frozenset[str],
) -> list[str]:
    item = view.by_key.get(change.key)
    if item is None or item.kind != "sub-task" or item.parent != update.story:
        return [f"{change.key} is not a Sub-task of {update.story}."]
    state = view.states.get(change.key)
    if state == DONE:
        return [f"{change.key} is Done: never edit it. Add a new Sub-task for the change."]
    if state == PROTECTED and change.key not in asked:
        return [
            f"{change.key} is planned or started: ask the user first, with a question that "
            "lists it in 'items'. It may be edited only after the user answers."
        ]
    prepared, found = edited(tracker, item, change.edits)
    if prepared is not None and acceptance_criteria(prepared.text) is None:
        found.append(f"{change.key} would have no acceptance criteria after this edit.")
    return found


def _documentation(update: Update, view: JiraView) -> list[str]:
    work = update.new_subtasks or update.subtask_edits or update.add_criteria or update.edits
    if not work:
        return []  # only the title changes
    existing = view.by_key
    if any(
        e.key in existing
        and view.states.get(e.key) != DONE
        and is_documentation(existing[e.key].summary, existing[e.key].labels)
        for e in update.subtask_edits
    ) and not any(is_documentation(s.summary, s.labels) for s in update.new_subtasks):
        return []
    found: list[str] = []
    documentation_rule(Reader(found), update.new_subtasks, f"Update of {update.story}")
    return found


def _title_problems(update: Update, story: BacklogItem, view: JiraView) -> list[str]:
    found = []
    if update.new_summary:
        same = next(
            (
                i.key
                for i in view.items
                if i.kind == "story"
                and i.key != story.key
                and norm(i.summary) == norm(update.new_summary)
            ),
            None,
        )
        if same:
            found.append(f"A Story titled '{update.new_summary}' already exists as {same}.")
    titles = {norm(i.summary): i.key for i in view.children(story.key)}
    found += [
        f"{story.key} already has a sub-task '{s.summary}' ({titles[norm(s.summary)]})."
        for s in update.new_subtasks
        if norm(s.summary) in titles
    ]
    return found


def check_update(
    update: Update, view: JiraView, tracker: Tracker, asked: frozenset[str]
) -> list[str]:
    story = view.by_key.get(update.story)
    if story is None:
        return [f"{update.story} does not exist in the tracker."]
    if story.kind != "story":
        return [f"{update.story} is a {story.kind}, not a story."]
    if story.key in view.busy:
        return [
            f"{story.key} is being planned or built: do not change it. Ask the user to wait, "
            "as a question."
        ]
    found = _title_problems(update, story, view)
    prepared, refused = edited(tracker, story, update.edits, update.add_criteria)
    found += refused
    if prepared is not None:
        found += _criteria_problems(update, story.description, prepared.text)
    for change in update.subtask_edits:
        found += _subtask_edit(change, update, view, tracker, asked)
    return found + _documentation(update, view)
