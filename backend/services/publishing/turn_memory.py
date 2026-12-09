"""A chat's memory around one turn: what to send the agent, and what to keep afterwards."""

from dataclasses import replace
from pathlib import Path

from backend.services.publishing import chat_memory
from backend.services.publishing.proposals import plan_key, shown_with
from pipeline.publisher.agent.chat import Turn
from pipeline.publisher.agent.transcript import compactions


def before_turn(data_dir: Path, chat_id: int, transcript: Path | None) -> chat_memory.Memory:
    """What the chat has of the tracker. Once Claude Code has shortened the chat since it was saved,
    the copy may be gone, so what was sent is forgotten; the Epics read are kept."""
    memory = chat_memory.load(data_dir, chat_id)
    count = compactions(transcript) if transcript is not None else 0
    sent = None if count > memory.compactions else memory.sent
    return replace(memory, sent=sent, compactions=count)


def after_turn(data_dir: Path, chat_id: int, turn: Turn, before: chat_memory.Memory) -> None:
    asked = {k for q in turn.plan.questions for k in q.items} if turn.plan else set()
    memory = chat_memory.Memory(
        turn.sent, before.asked | asked, before.compactions, turn.matched, turn.read_epics
    )
    chat_memory.save(data_dir, chat_id, memory)
    if turn.plan is not None:
        chat_memory.keep_shown(data_dir, chat_id, plan_key(turn.plan), shown_with(turn))
