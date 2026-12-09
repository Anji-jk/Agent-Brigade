"""Reading a repository's issues: pages, parents, sub-issues; pull requests never count."""

import urllib.error

import pytest

from core.trackers.errors import TrackerError
from core.trackers.github import reads
from core.trackers.github.clients.issues import IssuesClient
from tests.doubles.github import API, REPO, FakeGitHub

STORY = "Sign in.\n\n### Acceptance criteria\n- [ ] a user can sign in\n- [x] it is fast"


def board() -> FakeGitHub:
    return (
        FakeGitHub()
        .add(1, "epic", "Accounts")
        .add(2, "story", "Sign in", parent=1, body=STORY)
        .add(3, "sub-task", "Form", parent=2, body="Build.\n\n### Acceptance criteria\n- [ ] shows")
        .add(4, "sub-task", "Check", parent=2)
    )


def test_pull_requests_are_not_backlog_items():
    fake = board().add(5, None, "Fix typo", pull_request=True)
    keys = [item.key for item in fake.tracker().read_backlog()]
    assert keys == ["SMT-1", "SMT-2", "SMT-3", "SMT-4"]
    assert fake.tracker().read_item("SMT-5") is None
    assert fake.tracker().get_item("SMT-5") is None


def test_pull_requests_are_not_sub_issues():
    fake = board().add(5, None, "Fix", parent=2, pull_request=True)
    assert [n["number"] for n in reads.sub_issues(fake.issues_client(), 2)] == [3, 4]


def test_epic_with_more_than_100_sub_issues_is_refused():
    fake = FakeGitHub().add(1, "epic", "Big")
    for number in range(2, 103):
        fake.add(number, "story", f"S{number}", parent=1, status=None)
    with pytest.raises(TrackerError, match="more than 100"):
        fake.tracker().children("SMT-1")


def test_epic_with_exactly_100_sub_issues_is_read():
    fake = FakeGitHub().add(1, "epic", "Big")
    for number in range(2, 102):
        fake.add(number, "story", f"S{number}", parent=1, status=None)
    assert len(fake.tracker().children("SMT-1")) == 100
    fake.add(102, "story", "One more", parent=1, status=None)
    with pytest.raises(TrackerError, match="more than 100"):
        fake.tracker().children("SMT-1")


def test_read_story_gives_epic_and_subtasks():
    story = board().tracker().read_story("SMT-2")
    assert (story.story.key, story.story.summary, story.story.type) == ("SMT-2", "Sign in", "Story")
    assert story.story.url == f"https://github.com/{REPO}/issues/2"
    assert story.epic is not None and (story.epic.key, story.epic.summary) == ("SMT-1", "Accounts")
    assert [(sub.key, sub.summary) for sub in story.subtasks] == [
        ("SMT-3", "Form"),
        ("SMT-4", "Check"),
    ]
    assert story.subtasks[0].status == "To Do" and not story.subtasks[0].done
    assert story.subtasks[1].acceptance_criteria is None


def test_acceptance_criteria_read_from_the_checklist():
    story = board().tracker().read_story("SMT-2")
    assert story.story.acceptance_criteria == "- a user can sign in\n- it is fast"
    assert story.subtasks[0].acceptance_criteria == "- shows"


def test_find_issue_of_an_unknown_number_is_none():
    assert reads.find_issue(board().issues_client(), 99) is None


def test_find_issue_raises_on_other_refusals():
    def refuse(request, timeout=None):
        raise urllib.error.HTTPError(request.full_url, 403, "Forbidden", {}, None)

    with pytest.raises(TrackerError) as info:
        reads.find_issue(IssuesClient(REPO, token="t", opener=refuse), 1)
    assert info.value.status == 403


def test_parent_comes_from_the_parent_url_without_another_request():
    fake = board()
    client = fake.issues_client()
    issue = reads.find_issue(client, 3)
    before = len(fake.requests)
    assert reads.parent_number(client, issue) == 2
    assert len(fake.requests) == before


def test_parent_is_asked_for_when_the_issue_has_no_parent_url():
    fake = board()
    client = fake.issues_client()
    issue = dict(reads.find_issue(client, 3))
    del issue["parent_issue_url"]
    assert reads.parent_number(client, issue) == 2
    assert fake.requests[-1][1].endswith("/issues/3/parent")
    assert reads.parent_number(client, {"number": 1}) is None  # the epic has no parent


def test_a_parent_in_another_repository_is_not_a_parent():
    issue = {"number": 3, "parent_issue_url": f"{API}/repos/someone/else/issues/2"}
    assert reads.parent_number(board().issues_client(), issue) is None


def test_all_issues_are_read_page_by_page_in_number_order():
    fake = FakeGitHub()
    for number in range(1, 206):
        fake.add(number, "story", status=None)
    found = reads.all_issues(fake.issues_client())
    assert [issue["number"] for issue in found] == list(range(1, 206))
    assert sum("page=" in url for _method, url in fake.requests) == 3


def test_all_issues_over_the_limit_are_refused_not_cut():
    fake = FakeGitHub()
    for number in range(1, 5):
        fake.add(number, "story", status=None)
    with pytest.raises(TrackerError, match="more than 3"):
        reads.all_issues(fake.issues_client(), limit=3)


def test_blocked_by_is_this_repositorys_issues_in_githubs_order():
    fake = board().add(5, None, "PR", pull_request=True)
    fake.blocked[4] = [3, 1, 5]
    client = fake.issues_client()
    original = client.list_blocked_by

    def with_a_stranger(number):
        found = original(number)
        stranger = {"number": 2, "repository_url": f"{API}/repos/someone/else"}
        return [*found, stranger]

    client.list_blocked_by = with_a_stranger
    assert reads.blocked_by(client, 4) == [3, 1]
    assert reads.blocked_by(client, 3) == []
