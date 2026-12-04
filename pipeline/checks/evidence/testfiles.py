"""Which files are tests, where the Tester may write, and which changes to tests are allowed.

Pure: no Git, no files, nothing is run. Brigade does not know a project's language, so a test
file is recognised by habit, which Python, Node, Java, Go and most others share: a folder called
tests, test, __tests__ or spec, or a file name such as test_x.py, x_test.go, x.test.js,
x.spec.ts or XTest.java. A task lists the Builder's files too, so what a task lists never makes
a file a test: only habit does. What it lists does decide where a declared removal is allowed.
"""

import re
from collections.abc import Callable, Collection, Iterable
from pathlib import PurePosixPath

from pipeline.checks.evidence.paths import normalize, under

TEST_FOLDER_NAMES = frozenset({"tests", "test", "__tests__", "spec", "specs"})
_TEST_NAME = re.compile(
    r"^test_.+|.+_test\..+|.+\.(test|spec)\..+|.+(?-i:Tests?)\.(java|kt|cs|scala)$",
    re.IGNORECASE,
)
# A command line that runs tests: a test runner by name, or a build tool's test step.
_TEST_COMMAND = re.compile(
    r"\b(pytest|py\.test|unittest|nose2|tox|jest|vitest|mocha|ctest|phpunit|rspec|Invoke-Pester)\b"
    r"|\b(npm|pnpm|yarn|bun)\s+(run\s+)?test\b"
    r"|\bnode(\.exe)?\s+(-[^\s&|;]+\s+)*--test(?![\w-])"
    r"|\b(go|cargo|dotnet|gradle|gradlew|make)(\.bat)?\s+([^\s&|;]+\s+)*?test\b"
    r"|\bmvn(w|\.cmd)?\s+([^\s&|;]+\s+)*?(test|verify)\b",
    re.IGNORECASE,
)

# Files that describe tests and are never run as tests.
DOC_ENDINGS = (".md", ".mdx", ".rst", ".adoc")

# A marker that stops a test from running, or stops the others: adding one hides a failure.
_SKIP = re.compile(
    r"pytest\.mark\.(skip|skipif|xfail)\b|pytest\.(skip|xfail)\("
    r"|unittest\.(skip\w*|expectedFailure)|\.skipTest\("
    r"|\b(it|test|describe)(\.\w+)*\.(skip|only|todo|fixme)\b"
    r"|^\s*(xit|xtest|xdescribe|fit|fdescribe)\s*\(|@(Disabled|Ignore)\b|\bt\.Skip(f|Now)?\("
    r"|#\[ignore\b|\[(Fact|Theory)\([^\]]*Skip\s*=|^\s*(It|Describe|Context)\b[^\n]*\s-Skip\b",
    re.MULTILINE,
)

# What a file must contain to hold a test, not only to be named like one: a bare assert or
# expect( also appears in ordinary code. pytest, unittest, jest, vitest, mocha, JUnit, NUnit
# and xUnit, Go, Rust and Pester.
_HOLDS_A_TEST = re.compile(
    r"^\s*(async\s+)?def\s+test|^\s*class\s+Test|^\s*(it|test|describe)(\.\w+)*\s*\("
    r"|@(Parameterized)?Test\b|func\s+Test\w*\s*\(|#\[test\]|^\s*\[(Fact|Test|TestMethod)\]"
    r"|^\s*(Describe|It)\s+['\"]",
    re.MULTILINE,
)


def runs_tests(command: str) -> bool:
    """Does this command line run a project's tests? Known by the common runners' names."""
    return bool(_TEST_COMMAND.search(command))


def is_test_path(path: str) -> bool:
    """A test file, or a test folder, by its place and its name."""
    parts = normalize(path).split("/")
    if any(part.lower() in TEST_FOLDER_NAMES for part in parts):
        return True
    return bool(_TEST_NAME.match(PurePosixPath(parts[-1]).name))


def listed_test_paths(task_files: Iterable[str]) -> list[str]:
    """The test files and folders the task itself lists."""
    return [normalize(path) for path in task_files if path.strip() and is_test_path(path)]


def writes_outside_tests(changed: Iterable[str]) -> list[str]:
    """What the Tester changed that is not a test location."""
    return sorted(normalize(path) for path in changed if not is_test_path(path))


def holds_a_test(text: str) -> bool:
    """Does this file's text declare at least one test (a name alone proves nothing)."""
    return bool(_HOLDS_A_TEST.search(text))


def test_file_of(name: str) -> str:
    """The file in a test name such as tests/test_a.py::test_one or tests/a.test.js."""
    return normalize(name.split("::", 1)[0].strip())


def named_test_problems(names: Iterable[str], existing: Iterable[str]) -> list[str]:
    """Why a test name the Tester gave cannot be used: not a file in a test place, or not there.

    `existing` is every path in the worktree that the Tester wrote or changed, because a test
    the Tester names must be one it made.
    """
    made = {normalize(path) for path in existing}
    problems = []
    for name in dict.fromkeys(names):
        path = test_file_of(name)
        if not path or path.startswith("/") or ".." in path.split("/") or path.startswith("-"):
            problems.append(f"{name}: not a path inside the project")
        elif not is_test_path(path):
            problems.append(f"{name}: not in a test location")
        elif path not in made:
            problems.append(f"{name}: the Tester did not write this file")
    return problems


def is_guarded_test(path: str) -> bool:
    """A test path that is not a documentation file: changing an existing one is checked."""
    return is_test_path(path) and not normalize(path).lower().endswith(DOC_ENDINGS)


def changes_lines(diff: str) -> bool:
    """Does one file's diff add or remove a line, or change a binary file?"""
    in_hunk = False
    for line in diff.splitlines():
        if line.startswith("Binary files "):
            return True
        if line.startswith("@@"):
            in_hunk = True
        elif in_hunk and line.startswith(("+", "-")):
            return True
    return False


def test_id(name: str) -> str:
    """A test name with its file written one way, so that two spellings of it compare equal."""
    _, separator, rest = name.partition("::")
    return test_file_of(name) + separator + rest.strip()


def _names(text: str, name: str) -> bool:
    """Is `name` written whole on a line of code, not only in a comment or a longer word?"""
    whole = re.compile(rf"(?<!\w){re.escape(name)}(?!\w)")
    return any(
        whole.search(line)
        for line in text.splitlines()
        if not line.lstrip().startswith(("#", "//", "/*", "*"))
    )


def removal_problem(
    test: str,
    replaced_by: str | None,
    task_files: Iterable[str],
    written: Collection[str],
    text_of: Callable[[str], str | None],
    *,
    notes: str,
) -> str | None:
    """Why a declared removal of `test` is not allowed, or None.

    The task must list the test's file and have notes (whether they call for this removal is the
    Reviewer's to judge). `replaced_by` is None when the feature itself is gone; otherwise it
    names another test (file::name) in a test file the Tester wrote.
    """
    path = test_file_of(test)
    if not under(path, [place for place in task_files if place.strip()]):
        return f"{path}: a removal is declared, but the task does not list this file"
    if not notes.strip():
        return f"{path}: a removal is declared, but the plan has no notes that call for it"
    if replaced_by is None:
        return None
    file, separator, name = replaced_by.partition("::")
    file = normalize(file.strip())
    name = name.rsplit("::", 1)[-1].split("[", 1)[0].strip()
    usable = (
        bool(separator and name)
        and test_id(replaced_by) != test_id(test)
        and file in {normalize(entry) for entry in written}
        and is_test_path(file)
    )
    text = text_of(file) if usable else None
    if text is None or not holds_a_test(text) or not _names(text, name):
        return f"{test}: its replacement {replaced_by} is not a test the Tester wrote"
    return None


def change_problems(
    path: str, before: str, after: str | None, *, declared: bool, removable: int | None = 0
) -> list[str]:
    """Why the change to an existing test file is not allowed. `after` is None when deleted.

    `removable` is how many tests the file may lose (None: any number, the file itself is
    declared removed). A deletion needs room for all of them; nothing else is waived.
    """
    had = len(_HOLDS_A_TEST.findall(before))
    if after is None:
        room = removable is None or (removable > 0 and had <= removable)
        return [] if room else [f"{path}: an existing test file was deleted"]
    problems = []
    if not declared:
        problems.append(f"{path}: it was changed without a declaration")
    has = len(_HOLDS_A_TEST.findall(after))
    if removable is not None and had - has > removable:
        problems.append(f"{path}: it declares fewer tests than before ({had} before, {has} now)")
    if len(_SKIP.findall(after)) > len(_SKIP.findall(before)):
        problems.append(f"{path}: a skip or focus marker was added")
    return problems


def builder_test_edits(
    changed: Iterable[str], existed: Collection[str], text_of: Callable[[str], str]
) -> list[str]:
    """The tests among the Builder's changes: an existing one changed or deleted, or a new one
    that declares a test. `existed` holds the changed paths of the starting commit."""
    return sorted(
        path
        for path in changed
        if is_guarded_test(path) and (path in existed or holds_a_test(text_of(path)))
    )
