"""The Jira adapter: what is Jira's own (types, transitions, ADF, refused lists)."""

import httpx
import pytest

from core.trackers.contract import PreparedEdit
from core.trackers.errors import NO_DESCRIPTION, EditRefused, TrackerError
from core.trackers.jira.adapter import JiraTracker
from core.trackers.jira.adf import text_to_adf
from core.trackers.jira.errors import JiraError
from core.trackers.jira.moves import NoPath
from core.trackers.models import BacklogItem
from core.trackers.names import DONE, IN_PROGRESS, IN_REVIEW, StatusNames
from tests.core.trackers.jira_client_setup import body, make
from tests.doubles.jira import FakeJira

NAMES = StatusNames("To Do", "Doing", "Needs review", "Done", "Error")


def board():
    return FakeJira().add("SMT-1", "epic").add("SMT-2", "story", parent="SMT-1")


def test_move_uses_the_spaces_names_for_the_meanings():
    jira = board()
    jira.statuses = NAMES.all()
    jira.add("SMT-3", "sub-task", parent="SMT-2")
    jira.tracker(names=NAMES).move("SMT-3", IN_REVIEW)
    assert jira.moves == [("SMT-3", "Needs review")]


def test_move_goes_through_via_when_there_is_no_direct_way():
    jira = board()
    jira.workflow = {"To Do": ["In Progress"], "In Progress": ["Done"]}
    jira.tracker().move("SMT-2", DONE, current="To Do", via=IN_PROGRESS)
    assert jira.moves == [("SMT-2", "In Progress"), ("SMT-2", "Done")]


def test_move_without_a_way_raises_a_tracker_error():
    jira = board()
    jira.workflow = {"To Do": []}
    with pytest.raises(NoPath) as error:
        jira.tracker().move("SMT-2", DONE)
    assert isinstance(error.value, TrackerError)


def test_known_statuses_lists_the_spaces_statuses():
    assert board().tracker().known_statuses() == {
        "To Do",
        "In Progress",
        "In Review",
        "Done",
        "Error",
    }


def test_known_statuses_is_empty_when_jira_refuses_the_list():
    def handler(_request):
        return httpx.Response(403, json={})

    assert JiraTracker(make(handler), "SMT", NAMES).known_statuses() == set()


def test_known_statuses_raises_when_jira_cannot_be_reached():
    jira = board()
    jira.down = True
    with pytest.raises(JiraError):
        jira.tracker().known_statuses()


def test_create_item_uses_the_spaces_type_names():
    jira = board()
    jira.issue_types[2]["name"] = "Sub-task"
    tracker = jira.tracker()
    tracker.create_item("epic", "E", "text")
    tracker.create_item("story", "S", "text", parent="SMT-1", priority="High")
    tracker.create_item("sub-task", "T", "text", parent="SMT-2")
    sent = [b["fields"] for m, p, b in jira.requests if m == "POST" and p.endswith("/issue")]
    assert [f["issuetype"]["name"] for f in sent] == ["Epic", "Story", "Sub-task"]
    assert sent[1]["priority"] == {"name": "High"}
    assert sent[0]["description"] == text_to_adf("text")


def test_create_item_of_an_unknown_kind_is_refused():
    with pytest.raises(ValueError):
        board().tracker().create_item("bug", "B", "text")


def test_work_types_without_a_sub_task_type_is_a_tracker_error():
    jira = board()
    jira.issue_types = [t for t in jira.issue_types if t["hierarchyLevel"] != -1]
    with pytest.raises(TrackerError):
        jira.tracker().work_types()


def test_prepare_edit_of_an_item_without_a_description_is_refused():
    item = BacklogItem("SMT-2", "story", "S")
    with pytest.raises(EditRefused):
        board().tracker().prepare_edit(item, [("a", "b")])


def test_prepare_edit_refuses_text_in_formatting_it_does_not_rewrite():
    styled = {"type": "text", "text": "bold words", "marks": [{"type": "strong"}]}
    document = {"type": "doc", "content": [{"type": "paragraph", "content": [styled]}]}
    item = BacklogItem("SMT-2", "story", "S", text="bold words", native=document)
    with pytest.raises(EditRefused):
        board().tracker().prepare_edit(item, [("bold", "plain")])


def test_prepare_edit_keeps_the_document_and_sends_it_on_apply():
    jira = board()
    tracker = jira.tracker()
    item = BacklogItem("SMT-2", "story", "S", text="old", native=text_to_adf("old words"))
    prepared = tracker.prepare_edit(item, [("old", "new")])
    assert prepared == PreparedEdit("new words", None)
    assert item.native == text_to_adf("old words")
    tracker.apply_edit("SMT-2", None, prepared)
    assert jira.issues["SMT-2"]["fields"]["description"] == text_to_adf("new words")
    assert jira.requests[-1][2] == {"fields": {"description": text_to_adf("new words")}}


def test_add_blocked_by_puts_the_blocker_inward():
    jira = board().add("SMT-3", "sub-task", parent="SMT-2")
    jira.tracker().add_blocked_by("SMT-2", "SMT-3")
    link = jira.requests[-1][2]
    assert (link["inwardIssue"]["key"], link["outwardIssue"]["key"]) == ("SMT-2", "SMT-3")


def test_search_asks_jira_for_the_text_in_the_space():
    seen = []

    def handler(_request):
        return httpx.Response(200, json={"issues": [], "isLast": True})

    assert JiraTracker(make(handler, seen), "SMT", NAMES).search("log in") == []
    assert body(seen[0])["jql"] == 'project = "SMT" AND text ~ "log in" ORDER BY key ASC'


def test_board_items_of_a_project_without_a_space_is_refused():
    with pytest.raises(TrackerError):
        FakeJira().tracker(space="").board_items()


def test_close_and_browse_url():
    tracker = board().tracker()
    assert tracker.browse_url("SMT-2") == "https://x.atlassian.net/browse/SMT-2"
    tracker.close()


def test_children_ask_jira_for_the_items_under_the_key():
    seen = []

    def handler(_request):
        return httpx.Response(200, json={"issues": [], "isLast": True})

    assert JiraTracker(make(handler, seen), "SMT", NAMES).children("SMT-4") == []
    assert body(seen[0])["jql"] == 'project = "SMT" AND parent = SMT-4 ORDER BY key ASC'


def test_children_of_a_key_that_is_not_a_key_is_refused():
    with pytest.raises(TrackerError):
        board().tracker().children("SMT-1 OR project = X")


def test_expected_text_is_the_text_as_jira_keeps_it():
    assert board().tracker().expected_text("a\n\n\n\nb  \n") == "a\n\nb"


def test_a_missing_description_is_refused_with_the_words_the_agent_knows():
    item = BacklogItem("SMT-2", "story", "S")
    with pytest.raises(EditRefused) as error:
        board().tracker().prepare_edit(item, [("a", "b")])
    assert str(error.value) == NO_DESCRIPTION
