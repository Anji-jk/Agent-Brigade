"""What a worktree's files were in its starting commit (HEAD), and how they differ now.

Read-only. Paths are always literal: a name with brackets or stars names that one file.
"""

from pathlib import Path

from pipeline.workspace.vcs.git import run_git


def tracked_at_head(worktree: Path, paths: list[str]) -> set[str]:
    """Which of `paths` are files of HEAD."""
    if not paths:
        return set()
    out = run_git(
        worktree, "--literal-pathspecs", "ls-tree", "-r", "--name-only", "-z", "HEAD", "--", *paths
    )
    return {name for name in out.split("\0") if name}


def text_at_head(worktree: Path, path: str) -> str:
    """The file's text in HEAD, without its last line break. GitError when HEAD has no such file."""
    return run_git(worktree, "show", f"HEAD:{path}")


def text_now(worktree: Path, path: str) -> str | None:
    """The file's text in the worktree, or None when there is no file to read."""
    file = Path(worktree) / path
    try:
        return file.read_text(encoding="utf-8", errors="replace") if file.is_file() else None
    except OSError:
        return None


def diff_against_head(worktree: Path, paths: list[str], *, context: int = 3) -> str:
    """How `paths` differ from HEAD. A change of line endings alone does not show."""
    if not paths:
        return ""
    return run_git(
        worktree, "--literal-pathspecs", "diff", "HEAD", "--no-renames", "--no-color",
        "--no-ext-diff", "--ignore-cr-at-eol", f"-U{context}", "--", *paths,
    )  # fmt: skip
