from types import SimpleNamespace

from core.trackers.names import MANAGED_LABELS, MEANINGS, StatusNames


def names() -> StatusNames:
    return StatusNames("To Do", "In Progress", "Needs review", "Done", "Error")


def test_names_are_read_from_the_jira_status_settings():
    settings = SimpleNamespace(
        jira_status_todo="To Do",
        jira_status_in_progress="In Progress",
        jira_status_in_review="Needs review",
        jira_status_done="Done",
        jira_status_error="Error",
    )
    assert StatusNames.from_settings(settings) == names()


def test_every_meaning_has_a_name_and_a_name_has_a_meaning():
    assert names().all() == ["To Do", "In Progress", "Needs review", "Done", "Error"]
    assert [names().meaning_of(n) for n in names().all()] == list(MEANINGS)


def test_a_status_is_matched_without_regard_to_case_or_spaces():
    assert names().meaning_of("  needs REVIEW ") == "in_review"
    assert names().meaning_of("Blocked") is None and names().meaning_of(None) is None


def test_brigades_own_labels_are_listed():
    assert "brigade-merged" in MANAGED_LABELS
