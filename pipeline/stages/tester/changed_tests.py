"""The existing test files an attempt's worktree changed, measured against its starting commit.

changed_existing_tests   the existing test files that differ from HEAD
tester_changes           of those the Tester wrote: what is not allowed, and which are reviewed

The rules themselves are in pipeline/checks/testfiles.py. A change of line endings alone is not
a change.
"""

from collections.abc import Iterable
from pathlib import Path

from pipeline.checks.evidence.paths import normalize
from pipeline.checks.evidence.testfiles import (
    change_problems,
    changes_lines,
    is_guarded_test,
    removal_problem,
    test_file_of,
    test_id,
)
from pipeline.workspace.vcs.git import changed_paths
from pipeline.workspace.vcs.head import diff_against_head, text_at_head, text_now, tracked_at_head


def changed_existing_tests(worktree: Path) -> list[str]:
    guarded = [path for path in changed_paths(worktree) if is_guarded_test(path)]
    existed = tracked_at_head(worktree, guarded)
    return [
        path
        for path in guarded
        if path in existed
        and (
            text_now(worktree, path) is None
            or changes_lines(diff_against_head(worktree, [path], context=0))
        )
    ]


def tester_changes(
    worktree: Path,
    declared: Iterable[str],
    written: Iterable[str],
    *,
    removals: Iterable[tuple[str, str | None]] = (),
    task_files: Iterable[str] = (),
    task_notes: str = "",
) -> tuple[list[str], list[str]]:
    """(violations, reviewed files). `declared` holds the files the Tester says it changed,
    `written` those measured as written while it worked: a check command that rewrote a file
    before the Tester started is not the Tester's change. `removals` holds each declared
    removal as (test, replaced_by); a file may lose as many tests as have an allowed removal,
    or any number when the file itself (no ::name) has one."""
    mine = {normalize(path) for path in written}
    changed = [path for path in changed_existing_tests(worktree) if path in mine]
    said = {normalize(path) for path in declared}
    listed = list(task_files)
    violations: list[str] = []
    whole_files: set[str] = set()
    allowed: dict[str, set[str]] = {}  # file -> the tests of it that may go
    for test, replaced_by in removals:
        problem = removal_problem(
            test, replaced_by, listed, mine,
            lambda path: text_now(worktree, path), notes=task_notes,
        )  # fmt: skip
        if problem:
            violations.append(problem)
        elif "::" in test:
            allowed.setdefault(test_file_of(test), set()).add(test_id(test))
        else:
            whole_files.add(test_file_of(test))
    for path in changed:
        violations += change_problems(
            path,
            text_at_head(worktree, path),
            text_now(worktree, path),
            declared=path in said,
            removable=None if path in whole_files else len(allowed.get(path, ())),
        )
    violations += [
        f"{path}: declared as updated, but it is not an existing test file that changed"
        for path in sorted(said - set(changed))
    ]
    return violations, changed
