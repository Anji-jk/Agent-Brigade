"""A plan's edits to an existing item, made by the tracker and checked before any write."""

from core.trackers.models import BacklogItem
from pipeline.publisher.plan.apply import edited
from pipeline.publisher.plan.plan_model import Edit
from tests.doubles.jira import FakeJira

TEXT = "Employees join a list.\n\nAcceptance criteria:\n- employees can join"


def story(native=True):
    fake = FakeJira().add("SMT-10", "story", "Course list", description=TEXT if native else "")
    return fake.tracker(), fake.tracker().read_item("SMT-10")


def test_no_edits_change_nothing():
    tracker, item = story()
    assert edited(tracker, item, ()) == (None, [])


def test_every_edit_and_the_new_criteria_go_into_one_prepared_text():
    tracker, item = story()
    prepared, refused = edited(
        tracker, item, [Edit("join a list", "wait in a list")], ("access needs approval",)
    )
    assert refused == []
    assert prepared is not None and "wait in a list" in prepared.text
    assert "- access needs approval" in prepared.text


def test_every_refused_edit_is_listed_and_nothing_is_prepared():
    tracker, item = story()
    edits = [Edit("not here", "x"), Edit("join a list", "wait"), Edit("nor here", "y")]
    prepared, refused = edited(tracker, item, edits)
    assert prepared is None
    assert refused == [
        "SMT-10: 'not here' was not found inside one block of the description.",
        "SMT-10: 'nor here' was not found inside one block of the description.",
    ]


def test_an_item_without_a_description_is_refused_once():
    tracker, item = story(native=False)
    assert isinstance(item, BacklogItem) and item.native is None
    prepared, refused = edited(tracker, item, [Edit("a", "b"), Edit("c", "d")], ("new",))
    assert prepared is None
    assert refused == ["SMT-10: it has no description to edit. Ask the user."]
