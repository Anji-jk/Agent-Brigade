"""Reading the Jira copies back from a chat, so an old plan is drawn as it looked."""

from dataclasses import replace

from core.trackers.jira.backlog import read_backlog
from pipeline.publisher.plan.guard import parse_plan
from pipeline.publisher.plan.stale import before_of
from pipeline.publisher.tracker_copy.history import before_from, read_copy
from pipeline.publisher.tracker_copy.snapshot import render
from pipeline.publisher.tracker_copy.states import NO_FACTS, Facts
from pipeline.publisher.tracker_copy.view import view_of
from tests.pipeline.publisher.plan.plan_setup import jira, plan, row, update


def seen_view(facts=NO_FACTS):
    return view_of(read_backlog(jira().client(), "SMT"), facts)


def sent(view, memory=None):
    return render(view.items, view.states, view.busy, memory)


def test_a_plan_rebuilt_from_the_copy_shows_what_it_showed_live():
    view = seen_view(Facts(planned=frozenset({"SMT-11"})))
    raw = plan(
        updates=[update()],
        coverage=[row(outcome="update", items=["SMT-10", "SMT-12"], closest="SMT-20")],
    )
    seen: dict = {}
    read_copy(f"My requirement\n\n{sent(view)[0]}", seen)

    rebuilt = before_from(seen, parse_plan(raw).plan.as_dict())

    assert rebuilt == before_of(parse_plan(raw).plan, view)


def test_later_copies_change_and_remove_what_was_read_before():
    view = seen_view()
    first, memory = sent(view)
    renamed = replace(view.items[1], summary="Renamed")
    later = view_of(
        tuple(i for i in (view.items[0], renamed, *view.items[2:]) if i.key != "SMT-20"), Facts()
    )
    seen: dict = {}
    read_copy(first, seen)

    read_copy(sent(later, memory)[0], seen)

    assert seen[renamed.key]["summary"] == "Renamed" and "SMT-20" not in seen


def test_text_without_a_copy_changes_nothing():
    seen = {"SMT-1": {}}
    read_copy("Just a message with ### SMT-9 | story | status: To Do", seen)
    assert seen == {"SMT-1": {}}
