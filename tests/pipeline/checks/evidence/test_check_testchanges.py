import pytest

from pipeline.checks.evidence import testfiles as t

ONE = "def test_a():\n    assert 1\n"


def test_changed_lines_are_seen_in_hunks_and_binary_files():
    head = "diff --git a/t b/t\n--- a/t\n+++ b/t\n"
    assert t.changes_lines(head + "@@ -1 +1 @@\n-old\n+new\n")
    assert t.changes_lines(head + "@@ -1,0 +2 @@\n+new\n")
    assert not t.changes_lines(head) and not t.changes_lines("")
    assert t.changes_lines("diff --git a/s b/s\nBinary files a/s and b/s differ\n")


def problems(after, declared=False, before=ONE):
    return t.change_problems("tests/a.py", before, after, declared=declared)


def test_a_declared_rewrite_and_a_declared_addition_pass():
    assert problems(ONE.replace("1", "2"), declared=True) == []
    assert problems(ONE + "def test_b():\n    assert 2\n", declared=True) == []


def test_each_violation_names_the_file():
    assert problems(None, declared=True) == ["tests/a.py: an existing test file was deleted"]
    assert problems(ONE + "    return\n") == ["tests/a.py: it was changed without a declaration"]
    assert problems("x = 1\n", declared=True) == [
        "tests/a.py: it declares fewer tests than before (1 before, 0 now)"
    ]


@pytest.mark.parametrize(
    "added",
    [
        "@pytest.mark.skip\n", "@pytest.mark.skipif(True, reason='x')\n",
        "@pytest.mark.xfail\n", "    pytest.skip('x')\n", "@unittest.skip('x')\n",
        "it.skip('a', () => {})\n", "describe.only('a', () => {})\n", "xit('a', () => {})\n",
        "xdescribe('a', () => {})\n", "it.todo('a')\n", "@Disabled\n", "@Ignore\n",
        "    t.Skip()\n", "#[ignore]\n",
    ],
)  # fmt: skip
def test_an_added_skip_or_focus_marker_is_a_violation(added):
    assert problems(ONE + added, declared=True) == ["tests/a.py: a skip or focus marker was added"]


def test_a_method_called_fit_and_an_old_skip_are_not_new_markers():
    assert problems(ONE + "    model.fit(x)\n", declared=True) == []
    skipped = "@pytest.mark.skip\n" + ONE
    assert problems(skipped.replace("1", "2"), declared=True, before=skipped) == []


def test_the_builder_may_not_change_a_test_or_create_one():
    texts = {"tests/test_new.py": "def test_x():\n    pass\n", "tests/out.log": "ran\n"}
    changed = ["src/a.py", "tests/test_old.py", "tests/test_new.py", "tests/out.log",
               "docs/specs/a.md"]  # fmt: skip
    existed = {"tests/test_old.py", "docs/specs/a.md"}
    assert t.builder_test_edits(changed, existed, lambda p: texts.get(p, "")) == [
        "tests/test_new.py", "tests/test_old.py"
    ]  # fmt: skip


NEW = "def test_b():\n    assert 2\n"


def why(test="tests/a.py::t", by: str | None = "tests/b.py::test_b", listed=("tests/a.py",),
        written=("tests/b.py",), text=NEW, notes="Remove it."):  # fmt: skip
    return t.removal_problem(test, by, listed, written, lambda _path: text, notes=notes)


def test_a_planned_removal_with_a_written_replacement_is_allowed():
    assert why() is None
    assert why(by=None, written=()) is None  # the feature is gone
    assert why(test=".\\tests\\a.py::t") is None
    assert why(listed=("tests",)) is None
    assert why(by="tests/b.py::test_b[x]") is None


def test_a_removal_the_plan_has_no_notes_for_is_refused():
    for notes in ("", "  \n"):
        assert why(notes=notes) == (
            "tests/a.py: a removal is declared, but the plan has no notes that call for it"
        )


def test_a_removal_from_an_unlisted_file_is_refused():
    assert why(listed=("src/a.py",)) == (
        "tests/a.py: a removal is declared, but the task does not list this file"
    )
    assert why(listed=()) is not None


@pytest.mark.parametrize(
    "change",
    [
        {"by": "tests/b.py"},  # no test named
        {"by": "tests/a.py::t", "written": ("tests/a.py",), "text": "def t():\n    pass\n"},
        {"written": ()},  # the Tester did not write it
        {"by": "src/b.py::test_b", "written": ("src/b.py",)},  # not a test place
        {"text": None},  # the file is gone
        {"text": "x = 1\n"},  # holds no test
        {"by": "tests/b.py::test_missing"},
        {"by": "tests/b.py::test"},  # only part of a name
        {"by": "tests/b.py::test_gone", "text": "# test_gone\ndef test_b():\n    pass\n"},
        {"test": "tests/b.py::test_b", "by": "./tests/b.py::test_b", "listed": ("tests",)},
    ],
)
def test_a_replacement_that_is_not_a_written_test_is_refused(change):
    assert "replacement" in (why(**change) or "")


def test_only_an_allowed_removal_may_lose_tests_and_a_skip_never_passes():
    two = "def test_a():\n    pass\n\ndef test_b():\n    pass\n"
    one = "def test_a():\n    pass\n"
    skipped = "@pytest.mark.skip\ndef test_a():\n    pass\n"

    def check(after, removable, before=two):
        return t.change_problems("tests/a.py", before, after, declared=True, removable=removable)

    assert check(one, 1) == [] and check(None, 2) == [] and check(None, None) == []
    assert check(one, 0) and check(None, 0) and check(None, 1)
    assert check("x = 1\n", 1) == [
        "tests/a.py: it declares fewer tests than before (2 before, 0 now)"
    ]
    assert check("x = 1\n", None) == []
    helper = "x = 1\n"  # a file in a test folder that declares no test
    assert check(None, 0, before=helper) and check(None, None, before=helper) == []
    assert check(skipped, None) == ["tests/a.py: a skip or focus marker was added"]
