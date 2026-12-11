"""GitHub issue types as Brigade's three kinds."""

import pytest

from core.trackers.errors import TrackerError
from core.trackers.github.kinds import (
    enabled_type_names,
    has_usable_type,
    kind_of_issue,
    kind_of_type,
    untyped_count,
    work_type_names,
)


@pytest.mark.parametrize(
    ("name", "kind"),
    [
        ("Epic", "epic"),
        ("EPIC", "epic"),
        ("Story", "story"),
        ("story", "story"),
        ("Bug", "story"),
        ("Sub-task", "sub-task"),
        ("Subtask", "sub-task"),
        ("SUBTASK", "sub-task"),
        (" Sub-Task ", "sub-task"),
    ],
)
def test_kind_of_type_maps_names_case_insensitively(name, kind):
    assert kind_of_type(name) == kind


def test_kind_of_type_none_names_the_issue():
    with pytest.raises(TrackerError, match="Issue #7 has no usable issue type") as info:
        kind_of_type(None, 7)
    message = str(info.value)
    assert all(name in message for name in ("Epic", "Story", "Sub-task", "Bug"))
    assert "https://github.com/settings/issue-types" in message


def test_kind_of_type_refuses_a_type_brigade_does_not_use():
    with pytest.raises(TrackerError, match="Feature"):
        kind_of_type("Feature", 3)


def test_kind_of_issue_reads_the_issue_type():
    assert kind_of_issue({"number": 1, "type": {"name": "Epic"}}) == "epic"
    with pytest.raises(TrackerError, match="#2"):
        kind_of_issue({"number": 2, "type": None})


def test_work_type_names_use_the_spelling_the_issues_use():
    issues = [{"type": {"name": "Subtask"}}, {"type": None}, {"type": {"name": "story"}}]
    assert work_type_names(issues) == ("story", "Subtask")


def test_work_type_names_default_without_typed_issues():
    assert work_type_names([{"type": {"name": "Feature"}}]) == ("Story", "Sub-task")


def test_has_usable_type_and_untyped_count():
    issues = [
        {"type": {"name": "Epic"}},
        {"type": {"name": "bug"}},
        {"type": None},
        {"type": {"name": "Task"}},
        {},
    ]
    assert [has_usable_type(issue) for issue in issues] == [True, True, False, False, False]
    assert untyped_count(issues) == 3


def test_enabled_type_names_skip_turned_off_and_unnamed_types():
    types = [
        {"name": " Epic ", "is_enabled": True},
        {"name": "Task", "is_enabled": False},
        {"name": "Story"},
        {"name": ""},
    ]
    assert enabled_type_names(types) == ["Epic", "Story"]
