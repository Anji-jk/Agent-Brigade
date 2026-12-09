"""Readiness and the tracker's setup check: a tracker that is not set up stops planning."""

from core.trackers.contract import SetupCheck, SetupReport
from pipeline.planning.ready import readiness as r
from tests.doubles.jira import FakeJira
from tests.pipeline.planning.ready.test_readiness import item, ready_project, settings, story

URL = "https://github.com/users/owner/projects/3"


def tracker_checks(result):
    return [check for check in result.checks if check.group == "Tracker"]


def test_readiness_refuses_when_setup_is_not_ready(tmp_path):
    config = settings(tmp_path, project_path=ready_project(tmp_path))
    setup = SetupReport(
        "github",
        (
            SetupCheck(True, "Repository owner/app can be read"),
            SetupCheck(
                False, "The board's Status field has no option for Error.", "Add Error.", URL
            ),
            SetupCheck(None, "Issue type Epic cannot be confirmed.", "Make sure it exists."),
        ),
    )
    result = r.run_checks(story(item("SMT-11")), config, setup)
    assert not result.ready
    failed, warned = tracker_checks(result)
    assert (failed.status, failed.what) == (r.FAILED, setup.checks[1].what)
    assert "Add Error." in failed.detail and URL in failed.detail
    assert (warned.status, warned.what) == (r.WARNING, setup.checks[2].what)
    text = r.format_checks(result)
    assert "\nTracker\n" in text and "Add Error." in text


def test_a_ready_setup_adds_one_ok_line(tmp_path):
    config = settings(tmp_path, project_path=ready_project(tmp_path))
    setup = SetupReport("jira", (SetupCheck(True, "Signed in"), SetupCheck(True, "Space SMT")))
    result = r.run_checks(story(item("SMT-11")), config, setup)
    assert result.ready
    assert [(c.status, c.what) for c in tracker_checks(result)] == [
        (r.OK, "The jira tracker is set up")
    ]


def test_without_a_setup_report_nothing_is_said_about_the_tracker(tmp_path):
    config = settings(tmp_path, project_path=ready_project(tmp_path))
    assert tracker_checks(r.run_checks(story(item("SMT-11")), config)) == []


def test_main_checks_the_trackers_setup(tmp_path, monkeypatch, capsys):
    jira = (
        FakeJira()
        .add("SMT-10", "story", "Export", "SMT-2")
        .add("SMT-11", "sub-task", "Formatter", "SMT-10", "Acceptance criteria:\n- works")
    )
    jira.issue_types = [t for t in jira.issue_types if t["hierarchyLevel"] != -1]
    config = settings(tmp_path, project_path=ready_project(tmp_path), jira_project_key="SMT")
    monkeypatch.setattr(r, "get_settings", lambda: config)
    monkeypatch.setattr(r, "tracker_for", lambda _s: jira.tracker())
    assert r.main(["SMT-10"]) == 2
    out = capsys.readouterr().out
    assert "no Story or no Sub-task work type" in out
    assert "Add the work type in the space's settings." in out
