"""Read back the tracker copies a chat was sent (snapshot.py writes them).

A chat from before Brigade saved what each plan showed still holds every copy in its Claude
transcript, so a reopened plan can show the titles, statuses and Stories it showed live.
"""

import re
from typing import Any

from pipeline.publisher.tracker_copy.snapshot import COPY_END, COPY_START
from pipeline.publisher.tracker_copy.states import PROTECTED

Seen = dict[str, dict[str, Any]]
_REMOVED = "Removed from the tracker: "


def _item(block: str) -> tuple[str, dict[str, Any]]:
    lines = block.splitlines()
    head = lines[0][4:].split(" | ")
    found: dict[str, Any] = {"kind": head[1], "parent": None, "status": "", "state": ""}
    for part in head[2:]:
        if part.startswith("under "):
            found["parent"] = part[6:]
        elif part.startswith("status: "):
            found["status"] = part[8:]
        elif not part.startswith("BUSY"):
            found["state"] = part
    found["summary"] = next((x[7:] for x in lines if x.startswith("title: ")), "")
    found["description"] = "\n".join(x[2:] for x in lines if x.startswith("|")).strip()
    return head[0], found


def read_copy(message: str, seen: Seen) -> None:
    """Add what the message's tracker copy says to `seen`, replacing and removing as it does."""
    start = message.find(COPY_START)
    if start < 0:
        return
    end = message.find(COPY_END, start)
    body = message[start : end if end >= 0 else len(message)]
    # Every description line starts with "|", so a block can only begin where Brigade began it.
    for part in re.split(r"\n\n(?=### |Removed from the tracker: )", body)[1:]:
        if part.startswith(_REMOVED):
            for key in part[len(_REMOVED) :].strip().split(", "):
                seen.pop(key, None)
        elif part.startswith("### "):
            key, item = _item(part.strip())
            seen[key] = item


def _named(plan: dict) -> set[str]:
    named: set = set()
    for row in plan.get("coverage") or []:
        named |= {*(row.get("items") or []), row.get("closest")}
    for question in plan.get("questions") or []:
        named |= set(question.get("items") or [])
    for story in plan.get("stories") or []:
        named |= {story.get("epic"), story.get("closest")}
    for change in plan.get("updates") or []:
        named |= {change.get("story"), *(e.get("key") for e in change.get("subtask_edits") or [])}
    return {str(key).upper() for key in named if key}


def before_from(seen: Seen, plan: dict) -> Seen:
    """The existing items `plan` names, in the shape the page is given while the chat is live."""
    named = _named(plan) & set(seen)
    named |= {
        seen[k]["parent"]
        for k in named
        if seen[k]["kind"] == "sub-task" and seen[k]["parent"] in seen
    }
    planned = {i["parent"] for i in seen.values() if i["state"] == PROTECTED}
    return {key: {**seen[key], "planned": key in planned} for key in sorted(named)}
