"""Read the Tester's and the Reviewer's answers. Ported from Agent Lab (execution/agents.py).

An answer is a claim, so it is read strictly: one JSON object, every field the right type, and
every acceptance criterion accounted for. An answer that is not like that is unusable, and
nothing is guessed from it. Pure: no I/O.
"""

import json
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

from pipeline.checks.evidence.paths import normalize

MAX_TEXT_FIELD = 600
MAX_LIST_ITEMS = 40
# Declarations are never cut: a dropped one would read as an undeclared change.
MAX_DECLARATIONS = 200
TEST_CHANGE_KINDS = ("behaviour_changed", "broken_test", "tests_added", "removed")


class ReportError(ValueError):
    """An agent's final message was not the JSON report it was asked for."""


@dataclass(frozen=True, slots=True)
class UpdatedTest:
    """A change to an existing test file, as the Tester declares it."""

    test: str  # the file, optionally followed by ::name
    kind: str  # one of TEST_CHANGE_KINDS
    criterion: int | None
    reason: str
    replaced_by: str | None = None  # for "removed": the test that checks the new behaviour
    feature_removed: bool = False  # for "removed": there is nothing left to test


@dataclass(frozen=True, slots=True)
class BlockedTest:
    """A test the Tester could not decide about: a person must."""

    test: str
    reason: str


@dataclass(frozen=True, slots=True)
class TestJudgement:
    """The Reviewer's answer about one changed test file."""

    __test__ = False  # not a test case, whatever its name says to pytest

    accepted: bool
    why: str


@dataclass(frozen=True, slots=True)
class TesterReport:
    summary: str
    coverage: dict[int, list[str]]  # criterion number -> the tests that cover it
    uncovered: dict[int, str]  # criterion number -> why no test covers it
    suspected_defects: list[str]
    notes: list[str] = field(default_factory=list)
    updated_tests: list[UpdatedTest] = field(default_factory=list)
    blocked_tests: list[BlockedTest] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class ReviewerReport:
    verdict: str  # "pass" or "fail"
    met: dict[int, bool]
    evidence: dict[int, str]
    problems: list[str]  # blocking
    notes: list[str] = field(default_factory=list)  # recorded, never fail
    test_changes: dict[str, TestJudgement] = field(default_factory=dict)  # file -> judgement


def extract_json(text: object) -> dict[str, Any]:
    """The last top-level JSON object in `text` (code fences and prose around it are fine)."""
    if not isinstance(text, str) or not text.strip():
        raise ReportError("The agent returned no text.")
    decoder = json.JSONDecoder()
    found: dict[str, Any] | None = None
    index = 0
    while True:
        start = text.find("{", index)
        if start < 0:
            break
        try:
            value, end = decoder.raw_decode(text, start)
        except json.JSONDecodeError:
            index = start + 1
            continue
        if isinstance(value, dict):
            found = value
        index = end
    if found is None:
        raise ReportError("No JSON report found in the agent's reply.")
    return found


def _text(value: Any, name: str) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ReportError(f"{name} must be text.")
    return value[:MAX_TEXT_FIELD]


def _text_list(value: Any, name: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ReportError(f"{name} must be a list of text.")
    return [item[:MAX_TEXT_FIELD] for item in value[:MAX_LIST_ITEMS]]


def _number(value: Any, count: int, name: str) -> int:
    """A 1-based criterion number inside 1..count."""
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= count:
        raise ReportError(f"{name} must be a criterion number from 1 to {count}.")
    return value


def _entries(data: dict[str, Any], key: str) -> list[dict[str, Any]]:
    items = data.get(key) or []
    if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
        raise ReportError(f"Each {key} entry must be an object.")
    return items


def _required(item: dict[str, Any], name: str) -> str:
    text = _text(item.get(name), name).strip()
    if not text:
        raise ReportError(f"{name} must not be empty.")
    return text


def _declarations(data: dict[str, Any], key: str) -> list[dict[str, Any]]:
    items = _entries(data, key)
    if len(items) > MAX_DECLARATIONS:
        raise ReportError(f"{key} may hold at most {MAX_DECLARATIONS} entries.")
    return items


def _updated(item: dict[str, Any], criteria_count: int) -> UpdatedTest:
    kind = item.get("kind")
    if kind not in TEST_CHANGE_KINDS:
        raise ReportError("kind must be one of: " + ", ".join(TEST_CHANGE_KINDS) + ".")
    criterion = item.get("criterion")
    if criterion is not None or kind == "behaviour_changed":
        criterion = _number(criterion, criteria_count, "updated_tests criterion")
    test, reason = _required(item, "test"), _required(item, "reason")
    if kind != "removed":
        return UpdatedTest(test, kind, criterion, reason)
    gone = item.get("feature_removed", False)
    if gone is not None and not isinstance(gone, bool):
        raise ReportError("feature_removed must be true or false.")
    replaced_by = _text(item.get("replaced_by"), "replaced_by").strip() or None
    if bool(replaced_by) == bool(gone):
        raise ReportError(
            "A removed test needs either replaced_by or feature_removed: true, not both."
        )
    return UpdatedTest(test, kind, criterion, reason, replaced_by, bool(gone))


def _judgements(data: dict[str, Any], test_files: Sequence[str]) -> dict[str, TestJudgement]:
    """The judgement of every file in `test_files`, each exactly once. Others are ignored."""
    wanted = {normalize(path) for path in test_files}
    if not wanted:
        return {}
    found: dict[str, TestJudgement] = {}
    for item in _declarations(data, "test_changes"):
        name = normalize(_required(item, "file"))
        if name not in wanted:
            continue
        if not isinstance(item.get("accepted"), bool):
            raise ReportError("accepted must be true or false.")
        if name in found:
            raise ReportError(f"The reviewer judged {name} more than once.")
        found[name] = TestJudgement(item["accepted"], _text(item.get("why"), "why"))
    skipped = sorted(wanted - set(found))
    if skipped:
        raise ReportError("The reviewer did not judge test changes: " + ", ".join(skipped))
    return found


def parse_tester(text: object, criteria_count: int) -> TesterReport:
    """The Tester's JSON: which tests cover which criterion, why some have none, and which
    existing tests it changed or could not decide about."""
    data = extract_json(text)
    coverage: dict[int, list[str]] = {}
    for item in _entries(data, "coverage"):
        number = _number(item.get("criterion"), criteria_count, "coverage criterion")
        coverage.setdefault(number, []).extend(_text_list(item.get("tests"), "tests"))
    uncovered = {
        _number(item.get("criterion"), criteria_count, "uncovered criterion"): _text(
            item.get("reason"), "reason"
        )
        for item in _entries(data, "uncovered")
    }
    return TesterReport(
        summary=_text(data.get("summary"), "summary"),
        coverage=coverage,
        uncovered=uncovered,
        suspected_defects=_text_list(data.get("suspected_defects"), "suspected_defects"),
        notes=_text_list(data.get("notes"), "notes"),
        updated_tests=[
            _updated(item, criteria_count) for item in _declarations(data, "updated_tests")
        ],
        blocked_tests=[
            BlockedTest(_required(item, "test"), _required(item, "reason"))
            for item in _declarations(data, "blocked_tests")
        ],
    )


def parse_reviewer(
    text: object, criteria_count: int, test_files: Sequence[str] = ()
) -> ReviewerReport:
    """The Reviewer's JSON. Every criterion, and every file of `test_files`, must be judged
    exactly once, or it is unusable."""
    data = extract_json(text)
    verdict = data.get("verdict")
    if verdict not in ("pass", "fail"):
        raise ReportError('verdict must be "pass" or "fail".')
    met: dict[int, bool] = {}
    evidence: dict[int, str] = {}
    for item in _entries(data, "criteria"):
        number = _number(item.get("criterion"), criteria_count, "criterion")
        if not isinstance(item.get("met"), bool):
            raise ReportError("met must be true or false.")
        if number in met:
            raise ReportError(f"The reviewer judged criterion {number} more than once.")
        met[number] = item["met"]
        evidence[number] = _text(item.get("evidence"), "evidence")
    # A reviewer that skips a criterion has not reviewed the task: silence is not "met".
    skipped = [n for n in range(1, criteria_count + 1) if n not in met]
    if skipped:
        raise ReportError(
            "The reviewer did not judge criteria: " + ", ".join(str(n) for n in skipped)
        )
    return ReviewerReport(
        verdict,
        met,
        evidence,
        _text_list(data.get("problems"), "problems"),
        _text_list(data.get("notes"), "notes"),
        _judgements(data, test_files),
    )
