"""The message the Reviewer receives: the criteria, the plan's notes and everything code
measured, then the diff.

Every rule the Reviewer follows is in .claude/agents/reviewer.md. Here the facts are put into one
message: the numbered criteria, the files that changed, each check command with the end of its
output (and the output it had before the Builder, when it already failed then), what the Tester
did, the diff and the Builder's own report. The Reviewer cannot run anything, so it is told
what was measured, and it is told the diff may be cut.
"""

from typing import Any

from pipeline.checks.verdict.decide import OUTPUT_CHARS, VerifyResult
from pipeline.stages.tester.tester_report import removal_note

MAX_DIFF = 40_000
MAX_TEST_DIFF = 20_000  # of the test changes in one review; over it they are split, never cut
MAX_REPORT = 4_000
MAX_NOTES = 4_000
SHOWN_FILES = 60


def _tail(text: str, limit: int = OUTPUT_CHARS) -> str:
    text = (text or "").strip()
    return ("…" + text[-(limit - 1) :].lstrip()) if len(text) > limit else text or "(no output)"


def _how(result: VerifyResult) -> str:
    if result.passed:
        return "passed"
    return "did not finish in time" if result.timed_out else f"failed (exit {result.exit_code})"


def _verify_lines(results: list[VerifyResult], baseline_tails: dict[str, str]) -> list[str]:
    if not results:
        return ["(the task lists no check commands, or none was run)"]
    out: list[str] = []
    for r in results:
        out.append(f"### `{r.line}`: {_how(r)}")
        if r.baseline_failed:
            out.append("It also failed before the Builder changed anything. Output after:")
        elif not r.passed and r.baseline_failed is False:
            out.append("It PASSED before the Builder: this failure is new. Output after:")
        out += ["```", _tail(r.output_tail), "```"]
        if r.baseline_failed and r.line in baseline_tails:
            out += ["Output before the Builder:", "```", _tail(baseline_tails[r.line]), "```"]
    return out


def _declared(entry: dict[str, Any]) -> str:
    """One declaration of the Tester, without its reason."""
    criterion = entry.get("criterion")
    about = entry["kind"] + (f", criterion {criterion}" if criterion else "")
    note = removal_note(entry)
    about += f", {note}" if note else ""
    return f"- {entry['test']} ({about})"


def changed_tests_text(
    files: list[str],
    declarations: list[dict[str, Any]],
    diff: str,
    elsewhere: list[dict[str, Any]] | None = None,
) -> str:
    """The changed existing tests: the files to judge, what the Tester declared, and their diff.

    `elsewhere` holds the declarations of files another review judges: they are named only."""
    lines = [f"Judge each file: {', '.join(files)}", "", "Declared by the Tester:"]
    lines += [f"{_declared(entry)}: {entry['reason']}" for entry in declarations]
    if not declarations:
        lines.append("- (nothing)")
    if elsewhere:
        lines += ["", "Changed in other test files, judged in another review (do not judge them):"]
        lines += [_declared(entry) for entry in elsewhere]
    return "\n".join([*lines, "", "```diff", diff or "(empty)", "```"])


def _criteria_lines(task: dict[str, Any]) -> list[str]:
    criteria = [f"{n}. {text}" for n, text in enumerate(task["acceptance_criteria"], start=1)]
    return criteria or ["(none)"]


def _planned_lines(task: dict[str, Any]) -> list[str]:
    """The plan's notes as a section, empty when there are none."""
    notes = ((task.get("context") or {}).get("notes") or "").strip()
    if len(notes) > MAX_NOTES:
        notes = notes[:MAX_NOTES] + "\n... (cut short)"
    return ["## The plan's notes", notes, ""] if notes else []


def _file_lines(changed: list[str]) -> list[str]:
    files = [f"- {name}" for name in changed[:SHOWN_FILES]] or ["- (none)"]
    if len(changed) > SHOWN_FILES:
        files.append(f"- ... and {len(changed) - SHOWN_FILES} more")
    return files


def only_tests_prompt(task: dict[str, Any], *, changed: list[str], test_changes: str) -> str:
    """The message of a later review of one task: only changes to existing tests are judged."""
    return "\n".join(
        [
            f"# {task.get('jira_key') or task['id']}: {task['title']}",
            "",
            "## Test-only review",
            "Judge only the changes to existing tests listed below.",
            "",
            "## Acceptance criteria (for context; do not judge them)",
            *_criteria_lines(task),
            "",
            *_planned_lines(task),
            "## Files changed (measured by Git)",
            *_file_lines(changed),
            "",
            "## Changes to existing tests (judge each file)",
            test_changes,
        ]
    )


def reviewer_prompt(
    task: dict[str, Any], *, changed: list[str], extra: list[str], verify: list[VerifyResult],
    baseline_tails: dict[str, str], tester_lines: list[str], diff: str, builder_report: str,
    test_changes: str = "",
) -> str:  # fmt: skip
    """The first message of a Reviewer session for `task` (an entry of the plan)."""
    cut = len(diff) > MAX_DIFF
    shown = diff[:MAX_DIFF] + (
        f"\n... (diff cut at {MAX_DIFF} characters; Read the files)" if cut else ""
    )
    report = (builder_report or "").strip()[:MAX_REPORT] or "(no report)"
    return "\n".join(
        [
            f"# {task.get('jira_key') or task['id']}: {task['title']}",
            "",
            "## Acceptance criteria (judge each one, by number)",
            *_criteria_lines(task),
            "",
            "## Outcome",
            (task.get("expected_outcome") or "").strip() or "(none)",
            "",
            *_planned_lines(task),
            "## Files changed (measured by Git)",
            *_file_lines(changed),
            *(
                ["", "Not in the task's Files list: " + ", ".join(extra[:SHOWN_FILES])]
                if extra
                else []
            ),
            "",
            "## Check commands (measured by Brigade, not claimed)",
            *_verify_lines(verify, baseline_tails),
            "",
            "## Tests",
            *(tester_lines or ["No Tester ran for this task."]),
            "",
            *(
                ["## Changes to existing tests (judge each file)", test_changes, ""]
                if test_changes
                else []
            ),
            "## The Builder's report (what it says it did; not proof)",
            report,
            "",
            "## The diff",
            "```diff",
            shown or "(empty)",
            "```",
        ]
    )
