"""An issue body as Brigade writes it: hidden lines around the text, and edits of the text.

Brigade's hidden lines are HTML comments, which GitHub does not show: the marker
`<!-- brigade item: <digest> -->` on the first line of every issue Brigade creates, and
`<!-- brigade priority: <name> -->` on the last when a priority was given (GitHub has none).
They are never part of an item's text: reading leaves them out, and an edit keeps them byte for
byte. The digest is of the item's kind, parent and summary, so creating the same item again
finds the issue made the first time.

Acceptance criteria are a `### Acceptance criteria` checklist; criteria are added to its end.
"""

import hashlib
import re
from collections.abc import Sequence

from core.trackers.criteria import line_label
from core.trackers.errors import NO_DESCRIPTION, EditRefused

HEADING = "### Acceptance criteria"
CRITERIA = "acceptance criteria"
_HIDDEN = re.compile(r"<!-- brigade (?:item|priority): [^\n]*-->")
_SECTION = re.compile(r"^\s*#{1,6}\s")
_BULLET = re.compile(r"^[-*+]\s+(?:\[[ xX]\]\s+)?")


def digest(kind: str, parent: str | None, summary: str) -> str:
    """A short digest that names one item: its kind, its parent's key and its summary."""
    seed = "\n".join([kind, (parent or "").strip().upper(), summary.strip()])
    return hashlib.sha256(seed.encode("utf-8")).hexdigest()[:16]


def marker(item_digest: str) -> str:
    return f"<!-- brigade item: {item_digest} -->"


def _hidden_value(value: str) -> str:
    """`value` as one line that cannot end the HTML comment it sits in."""
    return " ".join(value.replace("-->", " ").split())


def new_body(item_digest: str, text: str, priority: str | None = None) -> str:
    """The body of a new issue: the marker, the text, and the priority when there is one."""
    body = f"{marker(item_digest)}\n{text}"
    if priority and _hidden_value(priority):
        body += f"\n\n<!-- brigade priority: {_hidden_value(priority)} -->"
    return body


def has_marker(body: str | None, item_digest: str) -> bool:
    """The body has the marker of `item_digest` as a line of its own."""
    wanted = marker(item_digest)
    return any(line.strip() == wanted for line in (body or "").splitlines())


def _split(body: str) -> tuple[str, str, str]:
    """(the hidden lines before the text, the text, the hidden lines after it), as written."""
    lines = body.splitlines(keepends=True)
    start, end = 0, len(lines)
    while start < end and _HIDDEN.fullmatch(lines[start].strip()):
        start += 1
    while end > start and _HIDDEN.fullmatch(lines[end - 1].strip()):
        end -= 1
    return "".join(lines[:start]), "".join(lines[start:end]), "".join(lines[end:])


def visible(body: str) -> str:
    """The text of a body: no hidden lines, plain line ends, no space around it."""
    return _split(body)[1].replace("\r\n", "\n").strip()


def _replace(text: str, find: str, replace: str) -> str:
    if not find.strip():
        raise EditRefused("the text to find is empty.")
    found = text.count(find)
    if found == 0:
        raise EditRefused(f"'{find}' was not found in the description.")
    if found > 1:
        raise EditRefused(f"'{find}' occurs more than once; quote a longer piece of text.")
    return text.replace(find, replace, 1)


def _add_criteria(text: str, criteria: Sequence[str]) -> str:
    """`text` with `criteria` at the end of its checklist; the heading is added when absent.

    A criterion's own bullet (`-`, `*` or `+`) and checkbox are dropped: each gets one `- [ ]`."""
    added = [f"- [ ] {_BULLET.sub('', c.strip()).strip()}" for c in criteria if c.strip()]
    lines = text.split("\n")
    start = next((n for n, line in enumerate(lines) if line_label(line)[0] == CRITERIA), None)
    if start is None:
        return "\n".join([text.rstrip(), "", HEADING, *added])
    stop = next(
        (
            n
            for n in range(start + 1, len(lines))
            if line_label(lines[n])[0] is not None or _SECTION.match(lines[n])
        ),
        len(lines),
    )
    while stop > start + 1 and not lines[stop - 1].strip():
        stop -= 1
    lines[stop:stop] = added
    return "\n".join(lines)


def edited(
    body: str | None, replacements: Sequence[tuple[str, str]], criteria: Sequence[str]
) -> tuple[str, str]:
    """(the new text, the new body) after the edits; the hidden lines stay as they are.

    Each text to replace must occur exactly once; else EditRefused, as for a body with no text.
    """
    before, text, after = _split(body or "")
    text = text.replace("\r\n", "\n").strip()
    if not text:
        raise EditRefused(NO_DESCRIPTION)
    for find, replace in replacements:
        text = _replace(text, find, replace)
    if criteria:
        text = _add_criteria(text, criteria)
    text = text.strip()
    if before and not before.endswith("\n"):
        before += "\n"
    return text, before + text + (f"\n\n{after}" if after else "")
