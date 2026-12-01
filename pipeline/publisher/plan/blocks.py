"""The blocks in a Publisher reply: the ```plan at the end, and ```epics to read."""

import json
import re

PLAN_BLOCK = re.compile(r"```plan[ \t]*\r?\n(.*?)\r?\n[ \t]*```", re.DOTALL)


EPICS_BLOCK = re.compile(r"```epics[ \t]*\r?\n(.*?)\r?\n[ \t]*```", re.DOTALL)


def find_epics_block(reply: str) -> dict[str, str] | None:
    """{Epic key: why} from the last ```epics block; None if there is none, {} if unreadable."""
    blocks = EPICS_BLOCK.findall(reply)
    if not blocks:
        return None
    try:
        listed = json.loads(blocks[-1])["epics"]
        return {str(e["key"]).strip().upper(): str(e.get("reason") or "").strip() for e in listed}
    except (ValueError, KeyError, TypeError, AttributeError):
        return {}


def find_plan_block(reply: str) -> str | None:
    """The JSON inside the last ```plan block of the reply, or None if there is none."""
    blocks = PLAN_BLOCK.findall(reply)
    return blocks[-1].strip() if blocks else None


def without_plan_block(reply: str) -> str:
    """The reply as the user reads it: the plan is drawn from the checked plan instead."""
    return EPICS_BLOCK.sub("", PLAN_BLOCK.sub("", reply)).strip()
