"""The contract's own values: a setup report is ready unless a check is missing."""

from core.trackers.contract import PreparedEdit, SetupCheck, SetupReport, Tracker


def test_warnings_do_not_stop_a_setup():
    report = SetupReport("jira", (SetupCheck(True, "a"), SetupCheck(None, "b")))
    assert report.ready


def test_a_missing_check_stops_a_setup():
    report = SetupReport("jira", (SetupCheck(True, "a"), SetupCheck(False, "b", "fix it")))
    assert not report.ready


def test_prepared_edits_compare_by_text_and_hash_without_the_document():
    one = PreparedEdit("text", {"type": "doc"})
    assert one == PreparedEdit("text", None)
    assert hash(one) == hash(PreparedEdit("text", []))


def test_an_object_without_the_methods_is_not_a_tracker():
    assert not isinstance(object(), Tracker)
