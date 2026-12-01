"""Large projects: the Publisher sees the Epic list, picks Epics, and reads only those in full."""

import json

import pytest

from pipeline.publisher.agent.chat import SYSTEM_MARKER, ChatError
from pipeline.publisher.agent.transcript import parse_transcript
from tests.pipeline.publisher.agent.test_chat import FakeRunner, make_chat
from tests.pipeline.publisher.plan.plan_setup import CRITERIA, jira, plan, row, story, update

LIMIT = 3500  # the whole space is over it; the Epic list with one Epic is under it


def space(extra=3000):
    return (
        jira()
        .add("SMT-3", "epic", "Notifications", description="Mail. " + "n" * 900)
        .add("SMT-40", "story", "Batch mail", "SMT-3", "m" * extra + "\n" + CRITERIA)
        .add("SMT-50", "story", "Loose story", None, CRITERIA)
    )


def pick(*keys):
    epics = [{"key": k, "reason": f"{k} is about this"} for k in keys]
    return f"```epics\n{json.dumps({'epics': epics})}\n```"


def planned(raw):
    return f"Here it is.\n\n```plan\n{raw}\n```"


def chat(fake, *answers, **settings):
    runner = FakeRunner(*answers)
    settings.setdefault("publisher_jira_max_chars", LIMIT)
    return make_chat(fake, runner, **settings), runner


def prompts(runner):
    return [r.prompt for r in runner.requests]


def test_a_space_that_fits_is_still_sent_whole():
    talk, runner = chat(space(), "Hi", publisher_jira_max_chars=400_000)
    turn = talk.send("Add")
    assert "FULL COPY" in prompts(runner)[0] and "### SMT-40 " in prompts(runner)[0]
    assert turn.scope is None and not turn.matched


def test_a_large_space_sends_the_epic_list_then_only_the_picked_epics():
    talk, runner = chat(space(), pick("SMT-2"), planned(plan(updates=[update()])))

    turn = talk.send("Change the waiting list")

    first, second = prompts(runner)
    assert "LARGE PROJECT" in first and "### SMT-2 " in first and "### SMT-3 " in first
    assert "### SMT-10 " not in first and "n" * 600 not in first  # Epic text is shortened
    assert second.startswith(SYSTEM_MARKER) and "enrol everyone" in second
    assert "### SMT-10 " in second and "### SMT-11 " in second
    assert "### SMT-40 " not in first + second and "### SMT-50 " not in first + second
    assert runner.requests[1].resume is True
    assert turn.problems == () and turn.plan is not None and turn.matched
    assert turn.scope == [{"key": "SMT-2", "summary": "Learning", "reason": "SMT-2 is about this"}]


def test_matched_epics_can_be_chosen_in_the_settings_even_when_all_would_fit():
    talk, runner = chat(
        space(), "Which?", publisher_jira_max_chars=400_000, publisher_jira_read="matched_epics"
    )
    turn = talk.send("Add")
    assert "LARGE PROJECT" in prompts(runner)[0] and turn.matched
    assert turn.reply == "Which?" and turn.scope == []


@pytest.mark.parametrize(
    "raw, key",
    [
        (plan(updates=[update(story="SMT-40")]), "SMT-40"),
        (plan(coverage=[row(outcome="covered", items=["SMT-40"])]), "SMT-40"),
        (plan(story(epic="SMT-3", closest=None)), "SMT-3"),
    ],
)
def test_nothing_unread_may_be_named_covered_edited_or_built_on(raw, key):
    talk, _ = chat(space(), pick("SMT-2"), planned(raw), planned(raw))
    turn = talk.send("Change")
    assert turn.plan is None
    assert any(f"{key} was not read in full" in p for p in turn.problems), turn.problems


def test_a_refused_plan_may_be_fixed_by_asking_for_the_missing_epic():
    covered = planned(plan(coverage=[row(outcome="covered", items=["SMT-40"], closest=None)]))
    talk, runner = chat(
        space(100),
        pick("SMT-2"),
        covered,
        pick("SMT-3"),
        covered,
        publisher_jira_max_chars=9000,
        publisher_jira_read="matched_epics",
    )
    turn = talk.send("Mail on batch")
    assert turn.problems == () and [e["key"] for e in turn.scope] == ["SMT-2", "SMT-3"]
    assert "### SMT-40 " in prompts(runner)[3]


def test_a_missed_epic_can_be_added_by_a_later_message():
    talk, runner = chat(
        space(100),
        pick("SMT-2"),
        "Done.",
        pick("SMT-3"),
        "Now read.",
        publisher_jira_max_chars=9000,
        publisher_jira_read="matched_epics",
    )
    first = talk.send("Start")

    second = talk.send(
        "You missed Notifications",
        first.session_id,
        memory=first.sent,
        matched=first.matched,
        read_epics=first.read_epics,
    )

    asked, content = prompts(runner)[2:]
    assert "No changes since the last copy." in asked
    assert "### SMT-40 " in content and "### SMT-10 " not in content
    assert sorted(second.read_epics) == ["SMT-2", "SMT-3"]


def test_epics_too_big_to_read_stop_the_turn_and_are_named():
    talk, _ = chat(space(), pick("SMT-3"))
    with pytest.raises(ChatError, match=r"selected Epics \(SMT-3\).*over the limit of 3500"):
        talk.send("Mail")


def test_an_epic_list_too_big_stops_before_the_agent_runs():
    big = space().add("SMT-4", "epic", "More", description="x" * 900)
    talk, runner = chat(big, publisher_jira_max_chars=1000)
    with pytest.raises(ChatError, match="list of Epics"):
        talk.send("Mail")
    assert runner.requests == []


def test_a_key_that_is_not_an_epic_is_sent_back():
    talk, runner = chat(space(), pick("SMT-10"), "Sorry, which?")
    turn = talk.send("Change")
    assert "SMT-10 is not an Epic" in prompts(runner)[1] and turn.reply == "Sorry, which?"
    assert turn.read_epics == {} and turn.scope == []  # never listed as an Epic read


def test_an_agent_that_only_keeps_asking_is_stopped():
    talk, runner = chat(space(), *[pick("SMT-2")] * 6)
    turn = talk.send("Change")
    assert len(runner.requests) <= 5 and turn.plan is None
    assert any("kept asking for Epics" in p for p in turn.problems)
    assert "```epics" not in turn.reply


def test_a_title_used_by_an_unread_story_is_still_refused():
    same = planned(plan(story("Batch mail", closest=None)))
    talk, _ = chat(space(), pick("SMT-2"), same, same)
    turn = talk.send("Add")
    assert any("already exists under SMT-3 as SMT-40" in p for p in turn.problems)


def message(role, text, identity):
    content = [{"type": "text", "text": text}] if role == "assistant" else text
    return json.dumps({"type": role, "message": {"role": role, "id": identity, "content": content}})


def test_picking_epics_is_not_shown_in_the_chat_history():
    talk, runner = chat(space(), pick("SMT-2"), "The answer.")
    talk.send("Change it")
    lines = [
        message("user", prompts(runner)[0], "u1"),
        message("assistant", pick("SMT-2"), "a1"),
        message("user", prompts(runner)[1], "u2"),
        message("assistant", "The answer.", "a2"),
    ]
    assert [(b.role, b.text) for b in parse_transcript(lines)] == [
        ("user", "Change it"),
        ("publisher", "The answer."),
    ]
