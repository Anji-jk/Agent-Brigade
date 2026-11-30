import pytest

from pipeline.planning.context.context_checks import coverage_problems
from pipeline.planning.context.context_report import parse_report
from tests.pipeline.planning.report_samples import action, cited, criterion, entry, report, task


def problems(tmp_path, *entries, criteria=None, tasks=None):
    found = coverage_problems(
        parse_report(report(*entries)),
        [task()] if tasks is None else tasks,
        criteria or {"ABC-1": 1},
        tmp_path,
    )
    return " ".join(found)


def test_a_complete_report_has_no_problem(tmp_path):
    assert problems(tmp_path, entry()) == ""


def test_every_subtask_needs_an_entry(tmp_path):
    found = problems(tmp_path, entry(), criteria={"ABC-1": 1, "ABC-2": 1})
    assert "ABC-2 has no entry" in found


def test_an_unknown_or_repeated_entry_is_named(tmp_path):
    assert "XYZ-9 is not an open sub-task" in problems(tmp_path, entry(), entry("XYZ-9"))
    assert "ABC-1 is reported twice" in problems(tmp_path, entry(), entry())


@pytest.mark.parametrize(
    "numbers, problem",
    [
        ([1], "criterion 2 is not listed"),
        ([1, 2, 2], "criterion 2 is listed twice"),
        ([1, 2, 3], "has no criterion 3"),
    ],
)
def test_every_criterion_is_listed_exactly_once(tmp_path, numbers, problem):
    listed = entry(criteria=[criterion(number) for number in numbers])
    assert problem in problems(tmp_path, listed, criteria={"ABC-1": 2})


@pytest.mark.parametrize("status", ["done", "partly"])
def test_work_said_to_exist_needs_evidence(tmp_path, status):
    bare = entry(criteria=[criterion(status=status, evidence=[])])
    assert "needs evidence" in problems(tmp_path, bare)


@pytest.mark.parametrize("status", ["partly", "not_done"])
def test_unfinished_work_says_what_remains(tmp_path, status):
    silent = entry(criteria=[criterion(status=status, remaining="")])
    assert "say what remains" in problems(tmp_path, silent)


def test_unfinished_work_needs_an_action_but_finished_work_does_not(tmp_path):
    assert "needs at least one action" in problems(tmp_path, entry(actions=[]))
    finished = entry(criteria=[criterion(status="done")], actions=[])
    assert problems(tmp_path, finished, tasks=[task(files=[])]) == ""


@pytest.mark.parametrize("decision", ["reuse", "extend"])
def test_reuse_and_extend_name_what_exists(tmp_path, decision):
    nothing = entry(actions=[action(decision, existing=[])])
    assert "names nothing existing" in problems(tmp_path, nothing)


def test_new_says_why_not_for_each_existing_item(tmp_path):
    silent = entry(actions=[action(existing=[cited()])])
    assert "say why place_order is not used" in problems(tmp_path, silent)
    said = entry(actions=[action(existing=[cited(why_not="Places, does not export.")])])
    assert problems(tmp_path, said) == ""


def test_every_file_to_be_created_is_in_an_action(tmp_path):
    (tmp_path / "old.rb").write_text("x", encoding="utf-8")
    tasks = [task(files=["old.rb", "src/export.rb", ".\\notes\\new.txt", "spec/export_spec.rb"])]
    found = problems(tmp_path, entry(), tasks=tasks)
    assert "notes/new.txt" in found and "spec/export_spec.rb" in found
    assert "old.rb" not in found and "src/export.rb is in no action" not in found


@pytest.mark.parametrize("tasks", [None, "x", [None, {"key": ["a"], "files": 3}]])
def test_malformed_tasks_do_not_crash_the_check(tmp_path, tasks):
    coverage_problems(parse_report(report()), tasks, {"ABC-1": 1}, tmp_path)
