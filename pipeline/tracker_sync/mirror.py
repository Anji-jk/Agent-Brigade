"""Make the tracker show what wanted_for() says: correct only the difference, never stop a build.

Each step of each issue stands alone: a failed comment does not stop the status move after
it, and a failure is logged and returned as text. The next run catches the board up.
"""

from collections.abc import Callable

from core.trackers.contract import Tracker
from core.trackers.errors import TrackerError
from core.trackers.names import IN_PROGRESS, MANAGED_LABELS, TODO, StatusNames
from pipeline.tracker_sync.journal import Journal
from pipeline.tracker_sync.wanted import Wanted


class _Mirror:
    def __init__(self, tracker: Tracker, names: StatusNames, journal: Journal) -> None:
        self.tracker, self.names, self.journal = tracker, names, journal
        self.problems: list[str] = []

    def step(
        self, key: str, action: str, call: Callable[[], object], detail: str, cid: str | None = None
    ) -> bool:
        try:
            call()
        except TrackerError as exc:
            self.journal.log(key, action, False, f"{detail}: {exc}", cid)
            self.problems.append(f"{key}: {exc}")
            return False
        self.journal.log(key, action, True, detail, cid)
        return True

    def missing(self, space: str) -> set[str] | None:
        """Configured names the tracker lacks (lower case); None: the tracker cannot be reached."""
        try:
            known = {n.lower() for n in self.tracker.known_statuses()}
        except TrackerError as exc:
            self.journal.log(space, "status-names", False, str(exc))
            self.problems.append(str(exc))
            return None
        # an empty list is not available: try each move and see
        return {n.lower() for n in self.names.all()} - known if known else set()

    def move(self, key: str, current: str, w: Wanted, gone: set[str], space: str) -> None:
        target = self.names.name(w.status)
        if target.lower() == current.lower():
            return
        if target.lower() in gone:
            said = (
                f"The tracker's board for {space} has no status named '{target}', so {key} "
                f"cannot move there. Brigade uses these statuses: {', '.join(self.names.all())}."
            )
            if not self.journal.has_note(said):
                self.journal.log(key, "note", False, said)
                self.problems.append(said)
            return
        self.step(
            key,
            "status",
            lambda: self.tracker.move(key, w.status, current=current, via=IN_PROGRESS),
            f"{current} -> {target}",
        )

    def labels(self, key: str, have: set[str], w: Wanted) -> None:
        add = [name for name in w.labels if name not in have]
        remove = sorted(name for name in have & MANAGED_LABELS if name not in w.labels)
        if add or remove:
            self.step(
                key,
                "labels",
                lambda: self.tracker.edit_labels(key, add, remove),
                f"add {add} remove {remove}",
            )

    def comments(self, key: str, w: Wanted) -> None:
        for cid, text in w.comments:
            if not self.journal.has_comment(cid):
                self.step(
                    key, "comment", lambda t=text: self.tracker.add_comment(key, t), text, cid
                )

    def issue(self, key: str, w: Wanted, gone: set[str], space: str) -> None:
        try:
            state = self.tracker.read_state(key)
        except TrackerError as exc:
            self.journal.log(key, "read", False, str(exc))
            self.problems.append(f"{key}: {exc}")
            return
        if state is None:
            self.journal.log(key, "read", False, "not found")
            self.problems.append(f"{key} was not found in the tracker, so it was left alone.")
            return
        current = state.status
        # a card with no Status (GitHub, as create leaves it) counts as To Do
        not_todo = current.strip() and self.names.meaning_of(current) != TODO
        if not (w.only_from_todo and not_todo):
            self.move(key, current, w, gone, space)
        self.labels(key, set(state.labels), w)
        self.comments(key, w)


def mirror(
    tracker: Tracker, names: StatusNames, space: str, wanted: dict[str, Wanted], journal: Journal
) -> list[str]:
    """Correct the tracker to `wanted` (keys in order). Returns what could not be done, as text."""
    run = _Mirror(tracker, names, journal)
    gone = run.missing(space)
    if gone is None:
        return run.problems
    for key, w in wanted.items():
        run.issue(key, w, gone, space)
    return run.problems
