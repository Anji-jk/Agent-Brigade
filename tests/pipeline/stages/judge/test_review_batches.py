import pytest

from pipeline.stages.judge import review_batches as rb
from pipeline.stages.judge.reviewer_prompt import MAX_TEST_DIFF, changed_tests_text


def diffs(sizes):
    """A diff_of for files whose diff is that many characters."""
    return lambda paths: "".join(name.ljust(sizes[name], "x") for name in paths)


def declared(name, kind="broken_test", reason="wrong expectation", **more):
    return {"test": name, "kind": kind, "reason": reason, **more}


def files_of(batches):
    return [list(batch.files) for batch in batches]


def test_changes_that_fit_are_one_review_with_every_explanation_as_before():
    declarations = [declared("tests/a.py::test_a", reason="why a"), declared("tests/b.py")]
    sizes = {"tests/a.py": 3000, "tests/b.py": 3000}
    (batch,) = rb.split_test_changes(list(sizes), declarations, diffs(sizes))
    assert batch.files == ("tests/a.py", "tests/b.py")
    assert batch.text == changed_tests_text(list(sizes), declarations, diffs(sizes)(list(sizes)))


def test_no_changed_test_is_no_review_of_test_changes():
    assert rb.split_test_changes([], [], diffs({})) == []


def test_larger_changes_are_split_by_whole_file_in_the_listed_order():
    sizes = {"tests/a.py": 8000, "tests/b.py": 8000, "tests/c.py": 8000}
    batches = rb.split_test_changes(list(sizes), [], diffs(sizes))
    assert files_of(batches) == [["tests/a.py", "tests/b.py"], ["tests/c.py"]]
    assert all(len(batch.text) <= MAX_TEST_DIFF for batch in batches)
    assert "Judge each file: tests/c.py\n" in batches[1].text
    assert "tests/a.py" not in batches[1].text


def test_a_batch_gets_its_own_explanations_in_full_and_one_line_for_the_others():
    declarations = [
        declared("tests/a.py::test_a", reason="REASON-A"),
        declared("tests/b.py::test_b", "removed", "REASON-B", replaced_by="tests/n.py::test_n"),
    ]
    sizes = {"tests/a.py": 15000, "tests/b.py": 15000}
    first, second = rb.split_test_changes(list(sizes), declarations, diffs(sizes))
    assert "REASON-A" in first.text and "REASON-B" not in first.text
    assert "judged in another review" in first.text
    assert "- tests/b.py::test_b (removed, replaced by tests/n.py::test_n)" in first.text
    assert "REASON-B" in second.text and "REASON-A" not in second.text
    assert "- tests/a.py::test_a (broken_test)" in second.text


def test_an_explanation_of_no_changed_file_is_given_to_the_first_review():
    sizes = {"tests/a.py": 15000, "tests/b.py": 15000}
    declarations = [declared("tests/gone.py", reason="REASON-GONE")]
    first, second = rb.split_test_changes(list(sizes), declarations, diffs(sizes))
    assert "REASON-GONE" in first.text and "REASON-GONE" not in second.text


def test_one_large_file_is_reviewed_alone():
    sizes = {"tests/a.py": 100, "tests/big.py": 30_000, "tests/c.py": 100}
    batches = rb.split_test_changes(list(sizes), [], diffs(sizes))
    assert files_of(batches) == [["tests/a.py"], ["tests/big.py"], ["tests/c.py"]]


def test_a_file_over_the_lone_file_limit_cannot_be_reviewed():
    sizes = {"tests/big.py": rb.MAX_LONE_TEST_DIFF}  # the headings take it over
    with pytest.raises(rb.TooLarge, match="tests/big.py"):
        rb.split_test_changes(list(sizes), [], diffs(sizes))


def test_changes_that_need_more_than_three_reviews_cannot_be_reviewed():
    sizes = {f"tests/{n}.py": 15_000 for n in "abcd"}
    with pytest.raises(rb.TooLarge, match="4 reviews"):
        rb.split_test_changes(list(sizes), [], diffs(sizes))
    del sizes["tests/d.py"]
    assert len(rb.split_test_changes(list(sizes), [], diffs(sizes))) == rb.MAX_REVIEWS
