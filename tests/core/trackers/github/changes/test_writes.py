"""The GitHub adapter's creates and text edits, over the fake GitHub."""

import pytest

from core.trackers.errors import EditRefused, TrackerError
from core.trackers.github import body
from core.trackers.github.changes.writes import WRITE_GAP
from tests.doubles.github import FakeGitHub

STORY = "Sign in with email.\n\n### Acceptance criteria\n- [ ] a user can sign in"


def board() -> FakeGitHub:
    return (
        FakeGitHub()
        .add(1, "epic", "Accounts", body="All about accounts.")
        .add(2, "story", "Sign in", parent=1, body=STORY)
    )


def created(fake: FakeGitHub) -> list[int]:
    return sorted(n for n in fake.issues if n > 2)


def test_create_item_makes_issue_sub_issue_and_card():
    fake = board()
    key = fake.tracker().create_item("sub-task", "Form", "Build the form.", parent="SMT-2")
    assert key == "SMT-3"
    issue = fake.issues[3]
    assert (issue["title"], issue["type"]["name"]) == ("Form", "Sub-task")
    assert issue["body"].startswith("<!-- brigade item: ")
    assert fake.parents[3] == 2
    assert 3 in fake.cards


def test_create_adds_the_type_of_the_kind():
    fake = board().add(9, "sub-task", "Old", parent=2, type_name="Subtask")
    fake.types = {"Epic", "Story", "Subtask"}  # the owner spells it Subtask
    tracker = fake.tracker()
    epic = tracker.create_item("epic", "Billing", "Pay.")
    story = tracker.create_item("story", "Invoice", "Send.", parent=epic)
    sub = tracker.create_item("sub-task", "PDF", "Print.", parent=story)
    names = [fake.issues[int(k.split("-")[1])]["type"]["name"] for k in (epic, story, sub)]
    assert names == ["Epic", "Story", "Subtask"]
    assert [item.kind for item in map(tracker.read_item, (epic, story, sub))] == [
        "epic",
        "story",
        "sub-task",
    ]


def test_create_again_after_crash_does_not_duplicate():
    fake = board()
    fake.fail_once("POST", "/sub_issues")
    with pytest.raises(TrackerError):
        fake.tracker().create_item("sub-task", "Form", "Build.", parent="SMT-2")
    assert created(fake) == [3] and 3 not in fake.parents and 3 not in fake.cards

    key = fake.tracker().create_item("sub-task", "Form", "Build.", parent="SMT-2")

    assert key == "SMT-3" and created(fake) == [3]
    assert fake.parents[3] == 2 and 3 in fake.cards


def test_create_again_of_a_finished_item_writes_nothing_new():
    fake = board()
    first = fake.tracker().create_item("story", "Pay", "Pay.", parent="SMT-1")
    writes = len([r for r in fake.requests if r[0] != "GET"])
    again = fake.tracker().create_item("story", "Pay", "Pay.", parent="SMT-1")
    assert again == first and created(fake) == [3]
    new = [r for r in fake.requests if r[0] != "GET"][writes:]
    assert [method for method, _url in new] == ["POST"]  # only the board card, a 422


def test_epic_created_again_is_found_among_the_open_issues():
    fake = board()
    fake.fail_once("POST", "/items")
    with pytest.raises(TrackerError):
        fake.tracker().create_item("epic", "Billing", "Pay.")
    assert fake.tracker().create_item("epic", "Billing", "Pay.") == "SMT-3"
    assert created(fake) == [3] and 3 in fake.cards


def test_the_marker_never_matches_a_pull_request():
    fake = board()
    key = fake.tracker().create_item("epic", "Billing", "Pay.")
    marker_body = fake.issues[3]["body"]
    fake.add(4, None, "PR", body=marker_body, pull_request=True)
    del fake.issues[3]
    fake.cards.pop(3)
    assert fake.tracker().create_item("epic", "Billing", "Pay.") == "SMT-5"
    assert key == "SMT-3"


def test_card_already_on_board_422_uses_the_existing_card():
    fake = board()
    fake.card_on_create = True  # a board rule puts the new issue on the board at once
    key = fake.tracker().create_item("sub-task", "Form", "Build.", parent="SMT-2")
    assert key == "SMT-3" and 3 in fake.cards
    posts = [url for method, url in fake.requests if method == "POST" and url.endswith("/items")]
    assert len(posts) == 1


def test_the_text_reads_back_without_the_marker_or_the_priority():
    fake = board()
    tracker = fake.tracker()
    key = tracker.create_item("story", "Pay", "Hello", parent="SMT-1", priority="High")
    assert "<!-- brigade priority: High -->" in fake.issues[3]["body"]
    assert tracker.read_item(key).text == "Hello"
    assert tracker.get_item(key).description == "Hello"
    assert tracker.search("brigade") == []


def test_labels_are_set_at_creation():
    fake = board()
    fake.tracker().create_item("story", "Pay", "Pay.", parent="SMT-1", labels=["brigade", "ui"])
    assert [label["name"] for label in fake.issues[3]["labels"]] == ["brigade", "ui"]


def test_writes_are_spaced_a_second_apart():
    fake = board()
    tracker = fake.tracker()
    tracker.create_item("sub-task", "Form", "Build.", parent="SMT-2")
    assert len(fake.sleeps) == 2  # create, link and card: two gaps
    assert all(0 < wait <= WRITE_GAP for wait in fake.sleeps)


def test_a_full_parent_is_refused_before_anything_is_created():
    fake = FakeGitHub().add(1, "story", "Big")
    for number in range(2, 102):
        fake.add(number, "sub-task", f"T{number}", parent=1, status=None)
    with pytest.raises(TrackerError, match="100 sub-issues"):
        fake.tracker().create_item("sub-task", "One more", "x", parent="SMT-1")
    assert 102 not in fake.issues


def test_a_missing_issue_type_names_it_and_the_settings_page():
    fake = board()
    fake.types.discard("Epic")
    with pytest.raises(TrackerError) as info:
        fake.tracker().create_item("epic", "Billing", "Pay.")
    assert "Epic" in str(info.value) and "github.com/settings/issue-types" in str(info.value)
    assert info.value.status == 422


@pytest.mark.parametrize("status", [403, 404])
def test_a_refused_create_says_what_to_check_without_the_token(status):
    fake = board()
    fake.fail_once("POST", "/issues", status)
    with pytest.raises(TrackerError) as info:
        fake.tracker().create_item("epic", "Billing", "Pay.")
    message = str(info.value)
    assert "token" in message.lower() and "owner/app" in message
    assert "BRIGADE_GITHUB_TOKEN" in message and "Bearer" not in message
    assert info.value.status == status


def test_prepare_edit_refuses_missing_text():
    tracker = board().tracker()
    item = tracker.read_item("SMT-2")
    with pytest.raises(EditRefused, match="not found"):
        tracker.prepare_edit(item, [("passkey", "x")])
    with pytest.raises(EditRefused, match="no description"):
        tracker.prepare_edit(board().add(5, "story").tracker().read_item("SMT-5"), [("a", "b")])


def test_add_criteria_appends_to_the_checklist():
    tracker = board().tracker()
    prepared = tracker.prepare_edit(tracker.read_item("SMT-2"), [], ["- it is fast"])
    assert prepared.text.endswith("- [ ] a user can sign in\n- [ ] it is fast")
    epic = tracker.prepare_edit(tracker.read_item("SMT-1"), [], ["it is paid"])
    assert epic.text == "All about accounts.\n\n### Acceptance criteria\n- [ ] it is paid"


def test_apply_edit_keeps_the_marker():
    fake = board()
    tracker = fake.tracker()
    key = tracker.create_item("story", "Pay", "Pay by card.", parent="SMT-1", priority="Low")
    marker = fake.issues[3]["body"].split("\n")[0]
    prepared = tracker.prepare_edit(tracker.read_item(key), [("card", "cash")], ["it is paid"])
    tracker.apply_edit(key, "Pay now", prepared)
    body = fake.issues[3]["body"]
    assert body.split("\n")[0] == marker
    assert body.endswith("<!-- brigade priority: Low -->")
    after = tracker.read_item(key)
    assert after.summary == "Pay now" and after.text == prepared.text
    assert after.text == "Pay by cash.\n\n### Acceptance criteria\n- [ ] it is paid"


def test_apply_edit_with_nothing_to_change_writes_nothing():
    fake = board()
    fake.tracker().apply_edit("SMT-2", None, None)
    assert [r for r in fake.requests if r[0] != "GET"] == []


def test_an_unknown_kind_is_refused_before_any_write():
    fake = board()
    with pytest.raises(ValueError, match="kind"):
        fake.tracker().create_item("task", "X", "Y")
    assert [r for r in fake.requests if r[0] != "GET"] == []


def test_writes_are_spaced_across_two_creates_too():
    fake = board()
    tracker = fake.tracker()
    tracker.create_item("epic", "Billing", "Pay.")
    before = len(fake.sleeps)
    tracker.create_item("epic", "Travel", "Go.")
    assert len(fake.sleeps) == before + 2  # the first write of the second create waits too


def test_a_closed_sub_issue_with_the_marker_is_not_adopted():
    fake = board()
    old = body.new_body(body.digest("sub-task", "SMT-2", "Form"), "Old.")
    fake.add(3, "sub-task", "Form", parent=2, body=old, state="closed")
    assert fake.tracker().create_item("sub-task", "Form", "Build.", parent="SMT-2") == "SMT-4"
    assert fake.parents[4] == 2
