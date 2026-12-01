"""What the Publisher is sent about Jira, and what of it a person sees again."""

import json

import pytest

from core.trackers.errors import TrackerError
from pipeline.publisher.agent.chat import ChatError
from pipeline.publisher.agent.transcript import compactions, parse_transcript
from pipeline.publisher.jira_copy.snapshot import JIRA_END, JIRA_START
from pipeline.publisher.jira_copy.states import Facts
from tests.pipeline.publisher.agent.test_chat import FakeRunner, make_chat, plan_reply
from tests.pipeline.publisher.plan.plan_setup import jira, plan, update


def test_a_first_message_carries_every_item_after_the_requirement():
    runner = FakeRunner("Which epic?")
    turn = make_chat(jira(), runner).send("Add a reminder")
    prompt = runner.requests[0].prompt

    assert prompt.startswith(f"Add a reminder\n\n{JIRA_START}") and prompt.endswith(JIRA_END)
    assert "FULL COPY" in prompt and "| When HR creates a batch, enrol everyone." in prompt
    assert sorted(turn.sent) == ["SMT-10", "SMT-11", "SMT-12", "SMT-2", "SMT-20"]


def test_a_later_message_carries_only_changes_unless_the_chat_has_no_memory():
    fake, runner = jira(), FakeRunner("one", "two", "three")
    chat = make_chat(fake, runner)
    first = chat.send("Start")
    fake.add("SMT-30", "story", "New", "SMT-2")

    chat.send("More", first.session_id, memory=first.sent)
    chat.send("Again", first.session_id, memory=None)

    assert "CHANGES SINCE" in runner.requests[1].prompt
    assert "### SMT-30 " in runner.requests[1].prompt
    assert "### SMT-10 " not in runner.requests[1].prompt
    assert "FULL COPY" in runner.requests[2].prompt


def test_the_facts_reach_the_copy_and_the_checks():
    reply = f"```plan\n{plan(updates=[update()])}\n```"
    runner = FakeRunner(reply, reply)
    turn = make_chat(jira(), runner).send("Change it", facts=Facts(planned=frozenset({"SMT-11"})))

    assert "### SMT-11 | sub-task | under SMT-10 | status: To Do | protected" in (
        runner.requests[0].prompt
    )
    assert turn.plan is None and any("SMT-11 is planned or started" in p for p in turn.problems)


def test_a_checked_plan_comes_with_the_jira_it_was_made_from():
    reply = f"```plan\n{plan(updates=[update()])}\n```"
    turn = make_chat(jira(), FakeRunner(reply)).send("Change it")
    assert turn.plan is not None and turn.basis is not None
    assert "SMT-10" in turn.basis["named"] and "SMT-20" in turn.basis["text"]


def test_a_copy_over_the_limit_stops_before_the_agent_runs():
    fake = jira().add("SMT-50", "story", "Big", "SMT-2", "x" * 2000)
    runner = FakeRunner()
    with pytest.raises(ChatError, match="BRIGADE_PUBLISHER_JIRA_MAX_CHARS"):
        make_chat(fake, runner, publisher_jira_max_chars=1000).send("Add")
    assert runner.requests == []


def test_jira_down_stops_before_the_agent_runs():
    fake = jira()
    fake.down = True
    runner = FakeRunner(plan_reply())
    with pytest.raises(TrackerError):
        make_chat(fake, runner).send("Add a reminder")
    assert runner.requests == []


def line(kind, content, **extra):
    return json.dumps({"type": kind, "message": {"role": kind, "content": content}, **extra})


def test_the_jira_copy_and_a_compaction_summary_are_not_shown_as_messages():
    sent = f"My requirement\n\n{JIRA_START}\n\n### SMT-1 | story\n\n{JIRA_END}"
    lines = [line("user", sent), line("user", "Summary of earlier talk", isCompactSummary=True)]
    assert [b.text for b in parse_transcript(lines)] == ["My requirement"]


def test_compactions_are_counted_from_the_transcript(tmp_path):
    boundary = json.dumps({"type": "system", "subtype": "compact_boundary"})
    path = tmp_path / "s.jsonl"
    path.write_text(f"{line('user', 'compact_boundary')}\n{boundary}\nhalf", encoding="utf-8")
    assert compactions(path) == 1
