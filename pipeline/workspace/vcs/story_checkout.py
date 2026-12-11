"""A checkout of a run's story branch to read, without touching the project's own folder."""

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from pipeline.workspace.vcs import layout, worktrees


@contextmanager
def story_checkout(root: Path, worktrees_dir: Path, run_id: str) -> Iterator[Path]:
    """The run's story worktree. One that is not there is made for the reading and removed after,
    so that the next build prepares it properly (with the setup lines run in it)."""
    path = layout.story_worktree(worktrees_dir, run_id)
    resolved = path.resolve()
    if any(info.path.resolve() == resolved for info in worktrees.list_worktrees(root)):
        yield path
        return
    worktrees.add_story_worktree(root, path, layout.story_branch(run_id))
    try:
        yield path
    finally:
        worktrees.remove_worktree(root, path, discard_changes=True)
