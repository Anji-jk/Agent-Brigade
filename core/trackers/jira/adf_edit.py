"""Change part of a Jira description without damaging the rest of it.

A description is a list of top-level blocks (Atlassian Document Format). Only the block that
holds the text is rebuilt, and only when it is plain: a paragraph without styling, or a bullet
list of such paragraphs. Anything else is refused, so a person edits it in Jira instead. Every
other block is passed back exactly as Jira gave it. The input document is never changed.
"""

import copy
from typing import Any

from core.trackers.jira.adf import adf_to_text
from core.trackers.jira.criteria import line_label

Node = dict[str, Any]
CRITERIA = "acceptance criteria"


class EditRefused(ValueError):
    """The edit cannot be made safely; the message says why."""


def _plain_paragraph(node: Node) -> bool:
    return node.get("type") == "paragraph" and all(
        child.get("type") in ("text", "hardBreak") and not child.get("marks")
        for child in node.get("content") or []
    )


def _plain_bullets(node: Node) -> bool:
    if node.get("type") != "bulletList":
        return False
    return all(
        len(item.get("content") or []) == 1 and _plain_paragraph(item["content"][0])
        for item in node.get("content") or []
    )


def _text_of(paragraph: Node) -> str:
    return "".join(
        "\n" if child["type"] == "hardBreak" else child.get("text", "")
        for child in paragraph.get("content") or []
    )


def _with_text(paragraph: Node, text: str) -> Node:
    content: list[Node] = []
    for index, line in enumerate(text.split("\n")):
        if index:
            content.append({"type": "hardBreak"})
        if line:
            content.append({"type": "text", "text": line})
    return {**paragraph, "content": content}


def _bullet(text: str) -> Node:
    return {"type": "listItem", "content": [_with_text({"type": "paragraph"}, text)]}


def _formatting() -> EditRefused:
    return EditRefused(
        "the text sits in formatting Brigade does not rewrite (styled text, a table, a panel, "
        "a code block or a nested list). Edit it in Jira by hand."
    )


def replace_text(document: Node, find: str, replace: str) -> Node:
    """The document with `find`, which must occur exactly once, replaced by `replace`."""
    if not find.strip():
        raise EditRefused("the text to find is empty.")
    result = copy.deepcopy(document)
    blocks: list[Node] = result.get("content") or []
    counts = [adf_to_text(block).count(find) for block in blocks]
    if sum(counts) == 0:
        raise EditRefused(f"'{find}' was not found inside one block of the description.")
    if sum(counts) > 1:
        raise EditRefused(f"'{find}' occurs more than once; quote a longer piece of text.")
    index = counts.index(1)
    block = blocks[index]
    if _plain_paragraph(block):
        text = _text_of(block).replace(find, replace, 1)
        blocks[index : index + 1] = [_with_text(block, text)] if text.strip() else []
    elif _plain_bullets(block):
        _replace_in_items(block, find, replace)
    else:
        raise _formatting()
    return result


def _replace_in_items(block: Node, find: str, replace: str) -> None:
    texts = [_text_of(item["content"][0]) for item in block["content"]]
    if find.startswith("- ") and not any(find in text for text in texts):
        find, replace = find[2:], replace.removeprefix("- ")  # quoted as Brigade shows it
    for position, item in enumerate(block["content"]):
        text = _text_of(item["content"][0])
        if find not in text:
            continue
        changed = text.replace(find, replace, 1)
        if changed.strip():
            item["content"][0] = _with_text(item["content"][0], changed)
        else:
            del block["content"][position]
        return
    raise _formatting()  # the text runs across list items or includes the list's dashes


def _label_of(line: str) -> str | None:
    return line_label(line)[0]


def _first_label_line(lines: list[str]) -> int | None:
    return next((n for n, line in enumerate(lines) if _label_of(line) is not None), None)


def _criteria_start(blocks: list[Node]) -> tuple[int, int]:
    """(block, line) of the "Acceptance criteria:" label."""
    for index, block in enumerate(blocks):
        for number, line in enumerate(adf_to_text(block).splitlines()):
            if _label_of(line) == CRITERIA:
                return index, number
    raise EditRefused("the description has no acceptance-criteria list to add to.")


def add_criteria(document: Node, criteria: list[str]) -> Node:
    """The document with `criteria` added at the end of its acceptance-criteria list.

    They join the existing list on purpose: the reader stops at the next known label, so a
    second list further down would be missed.
    """
    result = copy.deepcopy(document)
    blocks: list[Node] = result.get("content") or []
    start, label_line = _criteria_start(blocks)
    items = [c.strip().removeprefix("- ").strip() for c in criteria]
    tail = adf_to_text(blocks[start]).splitlines()[label_line + 1 :]
    stop = _first_label_line(tail)
    if stop is not None:  # the next section starts inside the label's own block
        _insert_lines(blocks, start, label_line + 1 + stop, items)
        return result
    last = start
    for index in range(start + 1, len(blocks)):
        if blocks[index].get("type") == "heading":
            break
        lines = adf_to_text(blocks[index]).splitlines()
        stop = _first_label_line(lines)
        if stop == 0:
            break
        last = index
        if stop is not None:
            _insert_lines(blocks, index, stop, items)
            return result
    _append(blocks[last], items)
    return result


def _insert_lines(blocks: list[Node], index: int, before: int, items: list[str]) -> None:
    block = blocks[index]
    if not _plain_paragraph(block):
        raise _formatting()
    lines = _text_of(block).split("\n")
    end = before
    while end > 0 and not lines[end - 1].strip():
        end -= 1
    lines[end:end] = [f"- {item}" for item in items]
    blocks[index] = _with_text(block, "\n".join(lines))


def _append(block: Node, items: list[str]) -> None:
    if _plain_bullets(block):
        block["content"].extend(_bullet(item) for item in items)
    elif _plain_paragraph(block):
        text = "\n".join([_text_of(block).rstrip("\n"), *(f"- {item}" for item in items)])
        block.update(_with_text(block, text))
    else:
        raise _formatting()
