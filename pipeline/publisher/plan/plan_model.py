"""A plan the Publisher proposes, and the result of checking it."""

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class PlannedSubtask:
    summary: str
    description: str
    labels: tuple[str, ...] = ()
    priority: str | None = None
    ref: str = ""  # how an update's criteria name it, e.g. N1


@dataclass(frozen=True)
class PlannedStory:
    ref: str
    epic: str
    summary: str
    description: str
    labels: tuple[str, ...] = ()
    priority: str | None = None
    subtasks: tuple[PlannedSubtask, ...] = ()
    points: tuple[str, ...] = ()
    closest: str | None = None  # the closest existing item, if any is close
    why_not: str = ""  # why existing work does not cover this


@dataclass(frozen=True)
class Point:
    id: str
    text: str


@dataclass(frozen=True)
class Coverage:
    point: str
    outcome: str  # covered | update | new | question
    reason: str
    items: tuple[str, ...] = ()
    closest: str | None = None


@dataclass(frozen=True)
class Edit:
    find: str
    replace: str


@dataclass(frozen=True)
class SubtaskEdit:
    key: str
    new_summary: str | None = None
    edits: tuple[Edit, ...] = ()


@dataclass(frozen=True)
class Covered:
    criterion: str
    by: tuple[str, ...] = ()  # refs of new Sub-tasks, or keys of edited ones


@dataclass(frozen=True)
class Update:
    """Changes to one existing Story."""

    story: str
    points: tuple[str, ...] = ()
    new_summary: str | None = None
    edits: tuple[Edit, ...] = ()
    add_criteria: tuple[str, ...] = ()
    criteria_covered: tuple[Covered, ...] = ()
    subtask_edits: tuple[SubtaskEdit, ...] = ()
    new_subtasks: tuple[PlannedSubtask, ...] = ()


@dataclass(frozen=True)
class Question:
    id: str
    text: str
    points: tuple[str, ...] = ()
    items: tuple[str, ...] = ()


@dataclass(frozen=True)
class Plan:
    stories: tuple[PlannedStory, ...] = ()
    points: tuple[Point, ...] = ()
    coverage: tuple[Coverage, ...] = ()
    updates: tuple[Update, ...] = ()
    questions: tuple[Question, ...] = ()

    @property
    def has_changes(self) -> bool:
        return bool(self.stories or self.updates)

    def as_dict(self) -> dict:
        return asdict(self)

    def counts(self) -> dict[str, int]:
        counts = {
            "stories": len(self.stories),
            "subtasks": sum(len(s.subtasks) for s in self.stories),
        }
        if self.updates:
            counts["updated_stories"] = len(self.updates)
            counts["added_subtasks"] = sum(len(u.new_subtasks) for u in self.updates)
            counts["edited_subtasks"] = sum(len(u.subtask_edits) for u in self.updates)
        return counts


@dataclass(frozen=True)
class PlanCheck:
    plan: Plan | None
    problems: tuple[str, ...]
    fixable: bool = True  # False when the problem is not one the agent can fix

    @property
    def ok(self) -> bool:
        return self.plan is not None and not self.problems
