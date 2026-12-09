"""GitHub item keys: the project's key code and the issue number, such as SMT-12 for issue #12.

The key code is the project's `tracker_key`; it keeps keys path-safe and lets
`project_for_key` find the project from the part before the dash, as with Jira keys.
"""

import re

from core.trackers.errors import TrackerError

_KEY = re.compile(r"(?P<code>[A-Z][A-Z0-9_]{0,9})-(?P<number>[1-9][0-9]{0,9})")


def make_key(code: str, number: int) -> str:
    """The key of issue `number` in the project whose key code is `code`."""
    return f"{code}-{number}"


def number_of(key: str, code: str) -> int:
    """The issue number in `key`; raises TrackerError for a key of another code or no key."""
    wanted = (key or "").strip().upper()
    match = _KEY.fullmatch(wanted)
    if not match:
        raise TrackerError(f"{key or '(empty)'} is not a key such as {code}-12.")
    if match["code"] != code.upper():
        raise TrackerError(f"{wanted} is not an item of this project; its keys start {code}-.")
    return int(match["number"])
