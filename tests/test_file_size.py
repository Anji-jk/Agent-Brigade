"""No code file is longer than 250 lines.

Short files stay readable and keep each folder's purpose clear. When a file grows past the
limit, split it by what it does instead of raising the limit.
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


def line_counts() -> dict[str, int]:
    counts: dict[str, int] = {}
    for folder, patterns in SOURCE_FOLDERS.items():
        for pattern in patterns:
            for path in (ROOT / folder).rglob(pattern):
                text = path.read_text(encoding="utf-8", errors="replace")
                counts[path.relative_to(ROOT).as_posix()] = len(text.splitlines())
    return counts


def test_no_file_is_longer_than_the_limit():
    too_long = {f"{name} ({n} lines)" for name, n in line_counts().items() if n > MAX_LINES}
    assert not too_long, f"split these files, each over {MAX_LINES} lines: {sorted(too_long)}"
