"""The Status of each card on the project's board."""

import pytest

from core.trackers.errors import TrackerError
from core.trackers.github.board import card_statuses, status_of_card
from tests.doubles.github import STATUS_FIELD, FakeGitHub


def test_card_statuses_map_issue_ids_to_their_status():
    fake = FakeGitHub().add(1, "epic", status="Done").add(2, "story").add(3, "story", status=None)
    fake.add(4, "story", status=None)
    fake.cards[4] = None  # on the board with no Status set; #3 has no card at all
    assert card_statuses(fake.project_client()) == {1001: "Done", 1002: "To Do"}
    asked = [url for _method, url in fake.requests if "/items" in url]
    assert asked and all(f"fields={STATUS_FIELD}" in url for url in asked)


def test_a_board_without_a_status_field_is_refused():
    fake = FakeGitHub().add(1, "epic")
    fake.status_field = False
    with pytest.raises(TrackerError, match="Status"):
        card_statuses(fake.project_client())


def test_status_value_as_plain_text_is_read_too():
    card = {"content": {"id": 5}, "fields": [{"id": 11, "name": "Status", "value": "Todo"}]}
    assert status_of_card(card, 11) == "Todo"
    card["fields"][0]["value"] = {"name": "Done"}
    assert status_of_card(card, 11) == "Done"
    assert status_of_card({"content": {"id": 5}, "fields": []}, 11) is None
