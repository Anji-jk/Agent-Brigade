"""Split the changed existing tests into reviews small enough to send. No agent runs.

split_test_changes   one review when everything fits in MAX_TEST_DIFF characters; else whole
                     files, in the order listed, as many to a review as fit. A file too large
                     for a review of its own size goes alone, up to MAX_LONE_TEST_DIFF. Nothing
                     is ever cut: changes that need more than MAX_REVIEWS reviews, or hold a
                     larger file, are refused (TooLarge), and a person reviews them.

Each review gets the Tester's reasons for its own files and one line for every other change, so
that it still sees where a replacement test is.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from pipeline.checks.evidence.paths import normalize
from pipeline.checks.evidence.testfiles import test_file_of
from pipeline.stages.judge.reviewer_prompt import MAX_TEST_DIFF, changed_tests_text

MAX_LONE_TEST_DIFF = 40_000  # of a review that holds a single file
MAX_REVIEWS = 3


class TooLarge(ValueError):
    """The changes cannot be reviewed whole within the limits."""


@dataclass(frozen=True)
class Batch:
    files: tuple[str, ...]  # the files this review judges
    text: str  # its "Changes to existing tests" section


def split_test_changes(
    files: list[str],
    declarations: list[dict[str, Any]],
    diff_of: Callable[[list[str]], str],
) -> list[Batch]:
    """The reviews that cover `files`, none when no existing test changed. `diff_of` gives the
    diff of the files named."""
    if not files:
        return []
    whole = changed_tests_text(files, declarations, diff_of(files))
    if len(whole) <= MAX_TEST_DIFF:
        return [Batch(tuple(files), whole)]
    known = {normalize(name) for name in files}

    def text_of(names: list[str], first: bool) -> str:
        mine = {normalize(name) for name in names}
        if first:  # a declaration of no changed file must still be seen, once
            mine |= {test_file_of(entry["test"]) for entry in declarations} - known
        own, other = [], []
        for entry in declarations:
            (own if test_file_of(entry["test"]) in mine else other).append(entry)
        return changed_tests_text(names, own, diff_of(names), other)

    batches: list[Batch] = []
    names: list[str] = []
    text = ""
    for name in files:
        if names:
            longer = text_of([*names, name], not batches)
            if len(longer) <= MAX_TEST_DIFF:
                names, text = [*names, name], longer
                continue
            batches.append(Batch(tuple(names), text))
        names, text = [name], text_of([name], not batches)
        if len(text) > MAX_LONE_TEST_DIFF:
            raise TooLarge(
                f"the changes to {name} are {len(text)} characters, "
                f"limit {MAX_LONE_TEST_DIFF} for one file"
            )
    batches.append(Batch(tuple(names), text))
    if len(batches) > MAX_REVIEWS:
        raise TooLarge(f"they would need {len(batches)} reviews, limit {MAX_REVIEWS}")
    return batches
