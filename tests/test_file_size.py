"""No code file is longer than 250 lines.

Short files stay readable and keep each folder's purpose clear. A file that is
still too long is listed in ``TOO_LONG`` until it is split; the list may only
shrink: once a file is under the limit the second test fails until it is removed.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MAX_LINES = 250

SOURCE_FOLDERS = {
    "core": ("*.py",),
    "pipeline": ("*.py",),
    "backend": ("*.py",),
    "tests": ("*.py",),
    "frontend": ("*.js", "*.css"),
}

TOO_LONG = {
    "core/trackers/jira/client.py",
    "frontend/css/app.css",
    "frontend/css/planning.css",
    "frontend/js/tabs/orchestrator.js",
    "pipeline/runner/claude_runner.py",
    "pipeline/stages/story_loop.py",
    "tests/backend/test_publisher_api.py",
    "tests/core/trackers/test_jira_client.py",
    "tests/pipeline/runner/test_claude_runner.py",
}


def line_counts() -> dict[str, int]:
    counts: dict[str, int] = {}
    for folder, patterns in SOURCE_FOLDERS.items():
        for pattern in patterns:
            for path in (ROOT / folder).rglob(pattern):
                text = path.read_text(encoding="utf-8", errors="replace")
                counts[path.relative_to(ROOT).as_posix()] = len(text.splitlines())
    return counts


def test_no_file_is_longer_than_the_limit():
    too_long = {
        f"{name} ({lines} lines)"
        for name, lines in line_counts().items()
        if lines > MAX_LINES and name not in TOO_LONG
    }
    assert not too_long, f"split these files, each over {MAX_LINES} lines: {sorted(too_long)}"


def test_files_in_the_exception_list_are_still_too_long():
    counts = line_counts()
    fixed = sorted(name for name in TOO_LONG if counts.get(name, 0) <= MAX_LINES)
    assert not fixed, f"remove these from TOO_LONG, they are short enough now: {fixed}"
