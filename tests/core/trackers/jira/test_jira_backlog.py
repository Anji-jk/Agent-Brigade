"""Reading all of a space for the Publisher: full text, every page, never a silent part."""

import httpx
import pytest

from core.trackers.errors import TrackerError
from core.trackers.jira.backlog import BacklogTooLarge, read_backlog
from core.trackers.jira.client import JiraClient
from tests.doubles.jira import SITE, FakeJira


def space():
    return (
        FakeJira()
        .add("SMT-2", "epic", "Learning", description="Epic text " + "e" * 3000)
        .add("SMT-10", "story", "Courses", "SMT-2", "Acceptance criteria:\n- list courses")
        .add("SMT-11", "sub-task", "API", "SMT-10", "Do it", status="Done", done=True)
        .add("OTHER-1", "story", "Elsewhere")
    )


def test_every_item_comes_with_its_whole_description():
    items = {i.key: i for i in read_backlog(space().client(), "SMT")}

    assert sorted(items) == ["SMT-10", "SMT-11", "SMT-2"]
    assert len(items["SMT-2"].description) > 3000  # nothing is cut
    story = items["SMT-10"]
    assert (story.kind, story.parent, story.status_category) == ("story", "SMT-2", "new")
    assert story.description == "Acceptance criteria:\n- list courses"
    assert story.native["type"] == "doc"
    assert story.text == story.description == "Acceptance criteria:\n- list courses"
    assert items["SMT-11"].status_category == "done"


def test_links_are_kept_as_readable_text():
    jira = space().add("SMT-12", "sub-task", "Page", "SMT-10").block("SMT-12", "SMT-11")
    items = {i.key: i for i in read_backlog(jira.client(), "SMT")}
    assert items["SMT-12"].links == ("is blocked by SMT-11",)


def test_a_space_over_the_limit_stops_instead_of_giving_a_part():
    with pytest.raises(BacklogTooLarge, match="more than 2 work items"):
        read_backlog(space().client(), "SMT", limit=2)


def test_every_page_is_read():
    first, second = space().issues["SMT-10"], space().issues["SMT-11"]
    pages = [
        {"issues": [first], "nextPageToken": "t2", "isLast": False},
        {"issues": [second], "isLast": True},
    ]
    client = JiraClient(
        SITE,
        "a@b.c",
        "t",
        transport=httpx.MockTransport(lambda _r: httpx.Response(200, json=pages.pop(0))),
    )
    assert [i.key for i in read_backlog(client, "SMT")] == ["SMT-10", "SMT-11"]


def test_a_failed_read_is_raised():
    jira = space()
    jira.down = True
    with pytest.raises(TrackerError):
        read_backlog(jira.client(), "SMT")
