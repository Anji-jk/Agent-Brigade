"""What one Publisher turn is given of the tracker: all of it, or the Epics it picks.

In a large project the agent first gets the Epic list, answers with an ```epics block, and is
sent those Epics whole. Nothing is ever cut to fit: over the limit, the turn stops.
"""

from collections.abc import Mapping
from dataclasses import replace

from pipeline.publisher.tracker_copy.scope import header, readable_keys, visible
from pipeline.publisher.tracker_copy.snapshot import render
from pipeline.publisher.tracker_copy.view import JiraView

SYSTEM_MARKER = "[Message from the Brigade system, not from the user]"  # hidden in previous chats
MAX_EPIC_ROUNDS = 3  # times one turn may be sent Epics, or a correction about them
_SETTING = "BRIGADE_PUBLISHER_JIRA_MAX_CHARS in .env"


class ChatError(Exception):
    """The message cannot be sent (empty, too long, settings missing, the tracker too big)."""


class Reading:
    def __init__(
        self,
        view: JiraView,
        limit: int,
        mode: str,
        was_matched: bool,
        read: Mapping[str, str],
        memory: Mapping[str, str] | None,
    ) -> None:
        """`mode`: the setting, "auto" or "matched_epics". `read`: Epic key -> why it was
        picked, from earlier turns. `memory`: what the chat already has; None: nothing."""
        self.view, self.limit = view, limit
        self.matched = was_matched or mode == "matched_epics" or self._whole_size() > limit
        epics = {i.key for i in view.items if i.kind == "epic"}
        self.read = {k: v for k, v in read.items() if k in epics} if self.matched else {}
        # A chat that had the whole of the tracker and now reads Epics starts its memory again.
        self.sent = None if self.matched and not was_matched else memory

    def _whole_size(self) -> int:
        return len(render(self.view.items, self.view.states, self.view.busy, None)[0])

    def copy(self) -> str:
        """The next copy to send: everything in view, or what changed since the last one."""
        items = visible(self.view.items, self.read) if self.matched else self.view.items
        head = header(self.read) if self.matched else None
        full, sent = render(items, self.view.states, self.view.busy, None, head)
        if len(full) > self.limit:
            raise ChatError(self._too_big(len(full)))
        if self.sent is not None:
            full, sent = render(items, self.view.states, self.view.busy, self.sent)
        self.sent = sent
        return full

    def _too_big(self, size: int) -> str:
        over = f"{size} characters, over the limit of {self.limit} ({_SETTING})"
        if not self.matched:
            return f"The copy of the tracker is {over}. Nothing was sent."
        if not self.read:
            return f"The list of Epics alone is {over}. Nothing was sent."
        picked = ", ".join(sorted(self.read))
        return (
            f"The selected Epics ({picked}) need {over}. No plan was made and nothing was cut. "
            "Raise the limit, or split the requirement."
        )

    def answer(self, requested: Mapping[str, str]) -> str:
        """The reply to an ```epics block: the new Epics whole, or why there are none."""
        epics = {i.key for i in self.view.items if i.kind == "epic"}
        notes = [f"{k} is not an Epic in the tracker." for k in sorted(set(requested) - epics)]
        new = {k: v for k, v in requested.items() if k in epics and k not in self.read}
        if not new:
            notes = notes or ["Every Epic you asked for has already been sent whole."]
            said = " ".join(notes)
            return f"{SYSTEM_MARKER}\n{said} Reply with your plan, or ask the user."
        self.read.update(new)
        said = " ".join([*notes, "Here are the Epics you asked for."])
        return (
            f"{SYSTEM_MARKER}\n{said} Reply with your plan or a question. Send another epics "
            f"block only for an Epic you have not been sent.\n\n{self.copy()}"
        )

    def checked_view(self) -> JiraView:
        """The view a plan is checked against: in a large project, only what was read."""
        if not self.matched:
            return self.view
        return replace(self.view, readable=readable_keys(self.view.items, self.read))

    def scope(self) -> list[dict[str, str]] | None:
        """The Epics read, for the person reviewing the plan; None when all of the tracker was."""
        if not self.matched:
            return None
        titles = {i.key: i.summary for i in self.view.items}
        return [
            {"key": key, "summary": titles[key], "reason": reason}
            for key, reason in sorted(self.read.items())
        ]
