from pipeline.workspace.vcs import head as h
from tests.pipeline.workspace.repo import git, make_repo

ODD = "web/[id] page.js"


def repo_with(tmp_path, name, text="one\n"):
    repo = make_repo(tmp_path / "r")
    (repo / name).parent.mkdir(parents=True, exist_ok=True)
    (repo / name).write_text(text, encoding="utf-8")
    git(repo, "--literal-pathspecs", "add", name)
    git(repo, "commit", "-q", "-m", "a file")
    return repo


def test_only_files_of_the_starting_commit_are_tracked(tmp_path):
    repo = repo_with(tmp_path, ODD)
    (repo / "new.js").write_text("x", encoding="utf-8")
    assert h.tracked_at_head(repo, [ODD, "new.js"]) == {ODD}
    assert h.tracked_at_head(repo, []) == set()


def test_the_old_and_new_text_of_a_file_are_read(tmp_path):
    repo = repo_with(tmp_path, ODD)
    (repo / ODD).write_text("two\n", encoding="utf-8")
    assert h.text_at_head(repo, ODD) == "one"
    assert h.text_now(repo, ODD) == "two\n"
    (repo / ODD).unlink()
    assert h.text_now(repo, ODD) is None


def test_the_diff_shows_changed_lines_but_not_changed_line_endings(tmp_path):
    repo = repo_with(tmp_path, ODD)
    (repo / ODD).write_bytes(b"one\r\n")
    assert "+one" not in h.diff_against_head(repo, [ODD])
    (repo / ODD).write_bytes(b"two\n")
    assert "+two" in h.diff_against_head(repo, [ODD])
    assert h.diff_against_head(repo, []) == ""
