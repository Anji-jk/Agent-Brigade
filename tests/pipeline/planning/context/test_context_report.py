import pytest

from pipeline.planning.context.context_report import normal_path, parse_report
from pipeline.planning.plan.plan_fields import PlanValidationError
from tests.pipeline.planning.report_samples import action, criterion, entry, report


def refused(raw):
    with pytest.raises(PlanValidationError) as caught:
        parse_report(raw)
    return str(caught.value)


def test_a_good_report_is_returned_as_given():
    assert parse_report(report()) == report()


def test_paths_are_written_one_way():
    assert normal_path(" .\\docs\\a.md ") == "docs/a.md" and normal_path("./a") == "a"
    found = parse_report(report(entry(actions=[action(files=[".\\src\\x.rb"])]), read=["./a.md"]))
    assert found["read"] == ["a.md"]
    assert found["tasks"][0]["actions"][0]["files"] == ["src/x.rb"]


def test_a_missing_report_is_said():
    assert "context_report is missing" in refused(None)


@pytest.mark.parametrize(
    "change, problem",
    [
        ({"understanding": {"summary": " "}}, "understanding.summary"),
        ({"understanding": "x"}, "understanding"),
        ({"read": "CLAUDE.md"}, "context_report.read"),
        ({"guide_gaps": [1]}, "guide_gaps"),
        ({"tasks": {}}, "context_report.tasks"),
        ({"tasks": ["x"]}, "tasks[0]"),
        ({"tasks": [entry(key="")]}, "key"),
        ({"tasks": [entry(criteria=[criterion(number="1")])]}, "number"),
        ({"tasks": [entry(criteria=[criterion(number=True)])]}, "number"),
        ({"tasks": [entry(criteria=[criterion(status="half")])]}, "done, partly, not_done"),
        ({"tasks": [entry(criteria=[criterion(evidence=[{"path": "a"}])])]}, "name"),
        ({"tasks": [entry(actions=[action(decision="copy")])]}, "reuse, extend, new"),
        ({"tasks": [entry(actions=[action(why="")])]}, "why"),
        ({"tasks": [entry(actions=[action(what=None)])]}, "what"),
        ({"tasks": [entry(actions=[action(files="a")])]}, "files"),
        ({"tasks": [entry(actions=[action(existing=[None])])]}, "existing[0]"),
        ({"tasks": [entry(actions=None) | {"criteria": 5}]}, "criteria"),
    ],
)
def test_a_badly_formed_report_names_the_field(change, problem):
    assert problem in refused(report() | change)


def test_every_problem_is_named_at_once():
    found = refused(report(entry(actions=[action(why="", what="")])))
    assert "why" in found and "what" in found
