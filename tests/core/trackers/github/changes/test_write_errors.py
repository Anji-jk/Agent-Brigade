"""What a refused or broken create of a GitHub issue says, and how a rerun finishes it."""

import pytest

from core.trackers.errors import TrackerError
from tests.doubles.github import FakeGitHub


def board() -> FakeGitHub:
    return FakeGitHub().add(1, "epic", "Accounts").add(2, "story", "Sign in", parent=1)


def test_a_refused_sub_issue_link_says_what_to_check():
    fake = board()
    fake.fail_once("POST", "/sub_issues", 422)
    with pytest.raises(TrackerError) as info:
        fake.tracker().create_item("sub-task", "Form", "Build.", parent="SMT-2")
    message = str(info.value)
    assert "#3" in message and "#2" in message
    assert "another parent" in message and "100 sub-issues" in message
    assert info.value.status == 422 and "Bearer" not in message


def test_a_missing_parent_is_named_not_the_repository():
    fake = board()
    with pytest.raises(TrackerError) as info:
        fake.tracker().create_item("sub-task", "Form", "Build.", parent="SMT-9")
    message = str(info.value)
    assert "#9" in message and "repository name" not in message
    assert info.value.status == 404
    assert fake.issues.keys() == {1, 2}  # nothing was created


def test_a_crash_after_the_link_and_before_the_card_is_finished_by_a_rerun():
    fake = board()
    fake.fail_once("POST", "/items")
    with pytest.raises(TrackerError):
        fake.tracker().create_item("sub-task", "Form", "Build.", parent="SMT-2")
    assert fake.parents[3] == 2 and 3 not in fake.cards

    assert fake.tracker().create_item("sub-task", "Form", "Build.", parent="SMT-2") == "SMT-3"

    assert sorted(fake.issues) == [1, 2, 3] and 3 in fake.cards
    links = [
        url for method, url in fake.requests if url.endswith("/sub_issues") and method == "POST"
    ]
    assert len(links) == 1
