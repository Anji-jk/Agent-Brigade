from pipeline.stages.tester import changed_tests as c
from pipeline.workspace.vcs.git import changed_paths
from tests.pipeline.workspace.repo import git, make_repo

ODD = "web/__tests__/[id] page.test.js"
OLD = "def test_a():\n    assert 1\n"
UNDECLARED = "tests/test_a.py: it was changed without a declaration"


def repo_with(tmp_path, files):
    repo = make_repo(tmp_path / "r")
    for name, text in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_bytes(text.encode())
        git(repo, "--literal-pathspecs", "add", name)
    git(repo, "commit", "-q", "-m", "tests")
    return repo


def measured(repo, declared):
    """The measurement when the Tester wrote every file that differs."""
    return c.tester_changes(repo, declared, changed_paths(repo))


def write(repo, name, text):
    (repo / name).write_bytes(text.encode())


def test_an_undeclared_rewrite_is_a_violation_and_is_reviewed(tmp_path):
    repo = repo_with(tmp_path, {"tests/test_a.py": OLD})
    write(repo, "tests/test_a.py", OLD.replace("1", "2"))
    assert measured(repo, []) == ([UNDECLARED], ["tests/test_a.py"])


def test_new_files_need_nothing_but_added_lines_need_a_declaration(tmp_path):
    repo = repo_with(tmp_path, {"tests/test_a.py": OLD})
    write(repo, "tests/test_new.py", OLD)
    assert measured(repo, []) == ([], [])
    write(repo, "tests/test_a.py", OLD + "def test_b():\n    assert 2\n")
    assert measured(repo, []) == ([UNDECLARED], ["tests/test_a.py"])
    assert measured(repo, ["tests/test_a.py"]) == ([], ["tests/test_a.py"])


def test_a_deleted_test_is_a_violation_even_when_declared(tmp_path):
    repo = repo_with(tmp_path, {"tests/test_a.py": OLD})
    (repo / "tests/test_a.py").unlink()
    violations, reviewed = measured(repo, ["tests/test_a.py"])
    assert violations == ["tests/test_a.py: an existing test file was deleted"]
    assert reviewed == ["tests/test_a.py"]


def test_a_declaration_for_a_file_that_did_not_change_is_a_violation(tmp_path):
    repo = repo_with(tmp_path, {"tests/test_a.py": OLD})
    assert measured(repo, ["tests/test_a.py"]) == (
        ["tests/test_a.py: declared as updated, but it is not an existing test file that changed"],
        [],
    )


def test_only_line_endings_changing_is_not_a_change(tmp_path):
    repo = repo_with(tmp_path, {"tests/test_a.py": OLD})
    write(repo, "tests/test_a.py", OLD.replace("\n", "\r\n"))
    assert measured(repo, []) == ([], [])


def test_a_path_with_brackets_and_spaces_is_read_literally(tmp_path):
    repo = repo_with(tmp_path, {ODD: "it('a', () => expect(1).toBe(1))\n"})
    write(repo, ODD, "it('a', () => expect(2).toBe(2))\n")
    assert measured(repo, [ODD]) == ([], [ODD])


def test_a_file_someone_else_rewrote_is_not_the_testers_change(tmp_path):
    repo = repo_with(tmp_path, {"tests/test_a.py": OLD})
    write(repo, "tests/test_a.py", OLD.replace("1", "2"))
    assert c.tester_changes(repo, [], []) == ([], [])


def test_a_planned_removal_passes_and_an_unlisted_one_does_not(tmp_path):
    repo = repo_with(tmp_path, {"tests/test_a.py": OLD})
    (repo / "tests/test_a.py").unlink()
    write(repo, "tests/test_new.py", "def test_b():\n    assert 2\n")
    removals = [("tests/test_a.py::test_a", "tests/test_new.py::test_b")]

    def run(task_files):
        return c.tester_changes(
            repo, ["tests/test_a.py"], changed_paths(repo),
            removals=removals, task_files=task_files, task_notes="Remove test_a.",
        )  # fmt: skip

    assert run(["tests/test_a.py"]) == ([], ["tests/test_a.py"])
    violations, _ = run([])
    assert violations == [
        "tests/test_a.py: a removal is declared, but the task does not list this file",
        "tests/test_a.py: an existing test file was deleted",
    ]


def test_one_declared_removal_does_not_let_a_file_lose_more_tests(tmp_path):
    three = "".join(f"def test_{n}():\n    assert 1\n" for n in ("a", "b", "c"))
    repo = repo_with(tmp_path, {"tests/test_a.py": three})
    write(repo, "tests/test_a.py", "def test_c():\n    assert 1\n")
    write(repo, "tests/test_new.py", "def test_new():\n    assert 2\n")

    def run(*names):
        removals = [(name, "tests/test_new.py::test_new") for name in names]
        return c.tester_changes(
            repo, ["tests/test_a.py"], changed_paths(repo),
            removals=removals, task_files=["tests/test_a.py"], task_notes="Remove them.",
        )[0]  # fmt: skip

    lost = ["tests/test_a.py: it declares fewer tests than before (3 before, 1 now)"]
    assert run("tests/test_a.py::test_a") == lost
    assert run("tests/test_a.py::test_a", "./tests/test_a.py::test_a") == lost
    assert run("tests/test_a.py::test_a", "tests/test_a.py::test_b") == []
    assert run("tests/test_a.py") == []  # the file itself is declared
