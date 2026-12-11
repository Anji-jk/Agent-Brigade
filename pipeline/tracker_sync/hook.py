"""The story loop's link to the tracker: after each step, make the board show where the build is.

update() never raises and never waits long: a tracker that is down, slow or refusing costs the
build nothing, and the next update catches the board up.
"""

from pathlib import Path

from sqlalchemy import Engine

from core.db import get_session
from core.db.repositories.jira_facts import cost_by_task
from core.settings import Settings
from core.trackers.contract import Tracker
from core.trackers.errors import TrackerError
from core.trackers.factory import tracker_for
from core.trackers.names import StatusNames
from pipeline.stages.loop.story_report import StoryResult
from pipeline.tracker_sync.journal import Journal
from pipeline.tracker_sync.mirror import mirror
from pipeline.tracker_sync.wanted import StoryFacts, TaskFacts, Wanted, wanted_for


class StorySync:
    def __init__(
        self,
        tracker: Tracker,
        names: StatusNames,
        run_dir: Path,
        run_id: str,
        story_key: str,
        branch: str,
        engine: Engine,
        round: int = 1,
    ) -> None:
        self.tracker, self.names, self.run_id = tracker, names, run_id
        self.round = round
        self.story_key, self.branch, self.engine = story_key, branch, engine
        self.space = story_key.rsplit("-", 1)[0]
        self.journal = Journal(run_dir)
        self.epic: str | None = None
        self.epic_looked_up = False
        self.last: dict[str, Wanted] | None = None

    def epic_key(self) -> str | None:
        """The epic above the story (the story's parent in the tracker), looked up once."""
        if not self.epic_looked_up:
            try:
                story = self.tracker.get_item(self.story_key)
                self.epic = story.parent_key if story else None
                self.epic_looked_up = True
            except TrackerError:
                return None  # try again at the next update
        return self.epic

    def facts(self, result: StoryResult, running: set[str], finished: bool) -> StoryFacts:
        with get_session(self.engine) as session:
            costs = cost_by_task(session, self.run_id)
        tasks = [
            TaskFacts(k, t.status, t.attempts, k in running, t.detail, costs.get(k, 0.0))
            for k, t in result.tasks.items()
        ]
        return StoryFacts(
            self.story_key,
            self.epic_key(),
            self.branch,
            tasks,
            finished,
            result.text(),
            self.round,
        )

    def update(self, result: StoryResult, running: set[str], finished: bool = False) -> list[str]:
        """Correct the board; returns what could not be done, as text (the loop ignores it)."""
        try:
            wanted = wanted_for(self.facts(result, running, finished))
            if wanted == self.last:
                return []  # nothing changed since the board was last made right
            problems = mirror(self.tracker, self.names, self.space, wanted, self.journal)
            self.last = None if problems else wanted  # a problem is tried again next time
            return problems
        except Exception as exc:  # noqa: BLE001 - tracker trouble must never stop a build
            text = f"{type(exc).__name__}: {exc}"
            self.journal.log(self.story_key, "update", False, text)
            return [text]


def make_sync(
    settings: Settings,
    run_dir: Path,
    run_id: str,
    plan: dict,
    engine: Engine,
    tracker: Tracker | None = None,
) -> StorySync | None:
    """The sync for this run, or None when it is switched off or the tracker is not set up."""
    if not settings.jira_sync:
        return None
    try:
        tracker = tracker or tracker_for(settings)
    except TrackerError:
        return None
    story = str((plan.get("source") or {}).get("key") or "")
    branch = str((plan.get("config") or {}).get("branch") or "")
    if not story:
        return None
    names = StatusNames.from_settings(settings)
    rounds = 1 + len(plan.get("additions") or [])
    return StorySync(tracker, names, run_dir, run_id, story, branch, engine, rounds)
