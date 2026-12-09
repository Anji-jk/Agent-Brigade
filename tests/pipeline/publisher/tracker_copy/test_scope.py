"""Large projects: every Epic, shortened unless picked, and all of each picked Epic."""

from core.trackers.models import BacklogItem
from pipeline.publisher.tracker_copy.scope import PREVIEW_CHARS, header, readable_keys, visible

ITEMS = (
    BacklogItem("SMT-1", "epic", "Picked", text="p" * 900),
    BacklogItem("SMT-2", "epic", "Other", text="o" * 900),
    BacklogItem("SMT-3", "story", "Under picked", parent="SMT-1"),
    BacklogItem("SMT-4", "sub-task", "Its task", parent="SMT-3"),
    BacklogItem("SMT-5", "story", "Under other", parent="SMT-2"),
)


def test_a_picked_epic_brings_its_stories_and_their_sub_tasks():
    assert readable_keys(ITEMS, {"SMT-1"}) == {"SMT-1", "SMT-3", "SMT-4"}


def test_other_epics_are_shown_shortened_as_plain_text_and_their_work_is_left_out():
    shown = {item.key: item for item in visible(ITEMS, {"SMT-1"})}
    assert sorted(shown) == ["SMT-1", "SMT-2", "SMT-3", "SMT-4"]
    assert shown["SMT-1"].text == "p" * 900
    other = shown["SMT-2"]
    assert other.text == "o" * PREVIEW_CHARS + " … (shortened)" and other.native is None


def test_the_header_names_the_picked_epics():
    assert "SMT-1, SMT-2" in header({"SMT-2", "SMT-1"})
    assert "none yet" in header(set())
