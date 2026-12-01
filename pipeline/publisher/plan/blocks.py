"""The ```plan block at the end of a Publisher reply."""

import re

PLAN_BLOCK = re.compile(r"```plan[ \t]*\r?\n(.*?)\r?\n[ \t]*```", re.DOTALL)


def find_plan_block(reply: str) -> str | None:
    """The JSON inside the last ```plan block of the reply, or None if there is none."""
    blocks = PLAN_BLOCK.findall(reply)
    return blocks[-1].strip() if blocks else None


def without_plan_block(reply: str) -> str:
    """The reply as the user reads it: the plan is drawn from the checked plan instead."""
    return PLAN_BLOCK.sub("", reply).strip()
