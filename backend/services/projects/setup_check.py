"""Check a project's tracker setup: what the Projects page's Check setup button shows.

The tracker is built from the project's own settings and asked for its setup report; it only
reads. A tracker that cannot even be built (no token, no repository) is reported as one check
that names what is missing, not as an error.
"""

from sqlalchemy import Engine

from backend.schemas.project import SetupCheckOut, SetupReportOut
from backend.services.common.planning_types import NotFound
from core.db import get_session
from core.project_settings import UnknownProject, find_project, settings_for
from core.settings import Settings
from core.trackers.contract import SetupCheck, SetupReport
from core.trackers.errors import TrackerError
from core.trackers.factory import TrackerFactory, tracker_for

SETTINGS_FIX = "Fix it on the Projects page, or the token in .env, then check again."


class SetupCheckService:
    def __init__(
        self, base: Settings, engine: Engine, tracker_factory: TrackerFactory = tracker_for
    ) -> None:
        self._base, self._engine, self._factory = base, engine, tracker_factory

    def report(self, project_id: int) -> SetupReportOut:
        with get_session(self._engine) as session:
            try:
                project = find_project(session, self._base, project_id)
            except UnknownProject as exc:
                raise NotFound(str(exc)) from None
            settings = settings_for(self._base, project)
            label = project.tracker or "jira"  # only names the report when no adapter is built
        return _out(self._check(settings, label))

    def _check(self, settings: Settings, label: str) -> SetupReport:
        try:
            tracker = self._factory(settings)
        except TrackerError as exc:
            return SetupReport(label, (SetupCheck(False, str(exc), SETTINGS_FIX),))
        try:
            return tracker.check_setup()
        except TrackerError as exc:
            return SetupReport(tracker.name, (SetupCheck(False, str(exc), SETTINGS_FIX),))
        finally:
            tracker.close()


def _out(report: SetupReport) -> SetupReportOut:
    checks = [SetupCheckOut(ok=c.ok, what=c.what, fix=c.fix, url=c.url) for c in report.checks]
    return SetupReportOut(tracker=report.tracker, ready=report.ready, checks=checks)
