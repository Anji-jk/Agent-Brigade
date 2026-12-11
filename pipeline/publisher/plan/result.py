"""What publishing did: every step with how it ended, and the note the agent is told."""

from dataclasses import dataclass, field

NOTE_START = "[Brigade system note: created in the tracker after Confirm]"
NOTE_END = "[End of note]"
DONE, NOT_DONE, UNKNOWN = "done", "not done", "unknown"


@dataclass(frozen=True)
class Created:
    kind: str  # "story" or "sub-task"
    key: str
    summary: str
    parent: str


@dataclass
class Step:
    action: str  # "create", "edit", "comment" or "status"
    summary: str
    key: str = ""  # the item written to; a create gets its key when done
    parent: str = ""
    status: str = NOT_DONE  # done | not done | unknown (the tracker may or may not have done it)


@dataclass
class PublishResult:
    created: list[Created] = field(default_factory=list)
    error: str | None = None  # why publishing stopped part-way (or never started)
    mismatches: list[str] = field(default_factory=list)  # read back differently than planned
    steps: list[Step] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.error is None and not self.mismatches

    @property
    def keys(self) -> list[str]:
        return [c.key for c in self.created]

    @property
    def edited(self) -> list[str]:
        return [s.key for s in self.steps if s.action == "edit" and s.status == DONE]

    @property
    def published_anything(self) -> bool:
        """True when the tracker holds, or may hold, something this publish wrote."""
        return bool(self.created) or any(s.status != NOT_DONE for s in self.steps)


def created_note(result: PublishResult, record: int | None = None) -> str:
    """The facts the agent gets before the user's next message, so it never publishes twice."""
    lines = [NOTE_START]
    if record is not None:
        lines.append(f"(publish record {record})")
    for item in result.created:
        lines.append(f"- {item.kind} {item.key} under {item.parent}: {item.summary}")
    lines.extend(f"- edited {key}" for key in result.edited)
    if not result.created and not result.edited:
        lines.append("- nothing was created")
    if result.error:
        lines.append(f"Stopped: {result.error}")
    lines.extend(f"Check: {m}" for m in result.mismatches)
    lines.append(NOTE_END)
    return "\n".join(lines)
