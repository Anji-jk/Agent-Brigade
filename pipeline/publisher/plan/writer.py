"""The writes of one publish, in order, each with the step that reports how it ended.

Every step is listed before the first write, so after a failure the result says what was
done, what was not, and what is unknown (the tracker may have done it before the connection failed).
Nothing is undone or deleted.
"""

from collections.abc import Callable
from dataclasses import dataclass

from core.trackers.contract import PreparedEdit, Tracker, WorkTypes
from core.trackers.errors import TrackerError
from core.trackers.models import BacklogItem
from core.trackers.names import DONE as STATUS_DONE
from core.trackers.names import IN_PROGRESS, IN_REVIEW, StatusNames
from pipeline.publisher.plan.apply import edited
from pipeline.publisher.plan.plan_model import Plan, PlannedStory, PlannedSubtask, Update
from pipeline.publisher.plan.result import DONE, NOT_DONE, UNKNOWN, Created, PublishResult, Step
from pipeline.publisher.tracker_copy.snapshot import text_print
from pipeline.publisher.tracker_copy.view import JiraView


@dataclass
class Expected:
    """What an item should read back as."""

    summary: str
    description: str


class Writer:
    def __init__(
        self, tracker: Tracker, types: WorkTypes, names: StatusNames | None = None
    ) -> None:
        """`types`: read before the first write, so a project without them writes nothing.
        `names`: with them, a Story in review or done that gets new Sub-tasks is reopened."""
        self.tracker, self.types, self.names = tracker, types, names
        self.result = PublishResult()
        self.expected: dict[str, Expected] = {}
        self._queue: list[tuple[Step, Callable[[Step], None]]] = []

    def _add(self, step: Step, action: Callable[[Step], None]) -> Step:
        self.result.steps.append(step)
        self._queue.append((step, action))
        return step

    def queue(self, plan: Plan, view: JiraView) -> None:
        """Updates first, then new Stories: a Story never describes work that is missing."""
        for change in plan.updates:
            self._queue_update(change, view)
        for story in plan.stories:
            made = self._create_step(story, "story", lambda s=story: s.epic)
            for subtask in story.subtasks:
                self._create_step(subtask, "sub-task", lambda m=made: m.key)

    def _create_step(self, item, kind: str, parent: Callable[[], str]) -> Step:
        return self._add(
            Step("create", item.summary), lambda step: self._create(step, item, kind, parent())
        )

    def _create(
        self, step: Step, item: PlannedStory | PlannedSubtask, kind: str, parent: str
    ) -> None:
        step.parent = parent
        step.key = self.tracker.create_item(
            kind,
            item.summary,
            item.description,
            parent=parent,
            labels=list(item.labels),
            priority=item.priority,
        )
        self.result.created.append(Created(kind, step.key, item.summary, parent))
        wanted = self.tracker.expected_text(item.description)
        self.expected[step.key] = Expected(item.summary, wanted)

    def _queue_update(self, change: Update, view: JiraView) -> None:
        for subtask in change.new_subtasks:
            self._create_step(subtask, "sub-task", lambda c=change: c.story)
        for edit in change.subtask_edits:
            item = view.by_key[edit.key]
            prepared, _ = edited(self.tracker, item, edit.edits)
            self._queue_edit(item, edit.new_summary, prepared)
        story = view.by_key[change.story]
        prepared, _ = edited(self.tracker, story, change.edits, change.add_criteria)
        if prepared is not None or change.new_summary:
            self._queue_edit(story, change.new_summary, prepared)
        text = _comment(change)
        self._add(
            Step("comment", "what changed", story.key),
            lambda _step: self.tracker.add_comment(change.story, text),
        )
        if change.new_subtasks and self.names is not None:
            self._queue_reopen(story)

    def _queue_reopen(self, story: BacklogItem) -> None:
        """A Story in review or done that got new Sub-tasks is work in progress again."""
        names = self.names
        assert names is not None
        target = names.in_progress

        def reopen(_step: Step) -> None:
            state = self.tracker.read_state(story.key)
            current = state.status if state is not None else ""
            if names.meaning_of(current) in (IN_REVIEW, STATUS_DONE):
                self.tracker.move(story.key, IN_PROGRESS, current=current)

        self._add(Step("status", f"back to {target}", story.key), reopen)

    def _queue_edit(
        self, item: BacklogItem, summary: str | None, prepared: PreparedEdit | None
    ) -> None:
        def write(_step: Step) -> None:
            self._unchanged(item)
            self.tracker.apply_edit(item.key, summary, prepared)
            wanted = prepared.text if prepared is not None else item.description
            self.expected[item.key] = Expected(summary or item.summary, wanted)

        self._add(Step("edit", summary or item.summary, item.key, item.parent or ""), write)

    def _unchanged(self, item: BacklogItem) -> None:
        """Read the item again just before editing it, so nobody's change is overwritten."""
        now = self.tracker.read_item(item.key)
        if now is None or text_print(now) != text_print(item):
            raise _ChangedMeanwhile(f"{item.key} changed in the tracker while publishing.")

    def run(self) -> None:
        for step, action in self._queue:
            try:
                action(step)
            except (TrackerError, _ChangedMeanwhile) as exc:
                step.status = _status_after(exc)
                self._stopped(step, exc)
                return
            step.status = DONE

    def _stopped(self, step: Step, exc: Exception) -> None:
        done = [s.key for s in self.result.steps if s.status == DONE]
        self.result.error = (
            f"Stopped at {step.action} '{step.summary}' ({step.status}): {exc} "
            f"Done before the stop: {', '.join(done) or 'nothing'}. Nothing was deleted or "
            "undone. For an unknown step, look in the tracker before asking again."
        )


class _ChangedMeanwhile(Exception):
    pass


def _status_after(exc: Exception) -> str:
    if isinstance(exc, _ChangedMeanwhile):
        return NOT_DONE
    status = getattr(exc, "status", None)
    return NOT_DONE if status is not None and status < 500 else UNKNOWN


def _comment(change: Update) -> str:
    lines = [f"Agent Brigade Publisher changed this Story for: {', '.join(change.points)}."]
    lines += [f"Replaced '{e.find}' with '{e.replace}'." for e in change.edits]
    lines += [f"Added criterion: {c}" for c in change.add_criteria]
    lines += [f"Edited Sub-task {e.key}." for e in change.subtask_edits]
    lines += [f"New Sub-task: {s.summary}" for s in change.new_subtasks]
    return "\n".join(lines)


def verify(tracker: Tracker, writer: Writer) -> list[str]:
    """Every created and edited item read back from the tracker and compared with the plan."""
    problems = []
    kinds = {c.key: c for c in writer.result.created}
    for key, wanted in writer.expected.items():
        try:
            found = tracker.get_item(key)
        except TrackerError as exc:
            problems.append(f"{key} could not be read back: {exc}")
            continue
        if found is None:
            problems.append(f"{key} was written but cannot be found.")
            continue
        made = kinds.get(key)
        if made and found.kind != made.kind:
            problems.append(f"{key} is a {found.kind}, planned as a {made.kind}.")
        elif made and found.parent_key != made.parent:
            problems.append(f"{key} has parent {found.parent_key}, planned {made.parent}.")
        if found.summary != wanted.summary:
            problems.append(f"{key} reads back with a different title than planned.")
        if found.description != wanted.description:
            problems.append(f"{key} reads back with a different description than planned.")
    return problems
