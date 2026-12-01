"""Which Sub-tasks may be edited: unstarted, protected (planned or started) or done."""

from core.trackers.jira.backlog import BacklogItem
from pipeline.publisher.jira_copy.states import Facts, busy_stories, states


def sub(key, category="new", parent="SMT-10"):
    return BacklogItem(key, "sub-task", key, status_category=category, parent=parent)


ITEMS = (
    BacklogItem("SMT-10", "story", "Courses"),
    sub("SMT-11"),
    sub("SMT-12", "indeterminate"),
    sub("SMT-13", "done"),
    BacklogItem("SMT-20", "story", "Batches"),
    sub("SMT-21", parent="SMT-20"),
)


def test_only_sub_tasks_have_a_state_and_jira_alone_decides_done_and_started():
    assert states(ITEMS, Facts()) == {
        "SMT-11": "unstarted",
        "SMT-12": "protected",
        "SMT-13": "done",
        "SMT-21": "unstarted",
    }


def test_a_sub_task_brigade_planned_or_ran_is_protected_but_done_stays_done():
    found = states(ITEMS, Facts(planned=frozenset({"SMT-11", "SMT-13"})))
    assert found["SMT-11"] == "protected" and found["SMT-13"] == "done"


def test_every_open_sub_task_of_a_protected_story_is_protected():
    found = states(ITEMS, Facts(protected_stories=frozenset({"SMT-20"})))
    assert found["SMT-21"] == "protected" and found["SMT-11"] == "unstarted"


def test_busy_stories_are_the_ones_named_that_exist():
    facts = Facts(busy_stories=frozenset({"SMT-20", "SMT-99"}))
    assert busy_stories(ITEMS, facts) == frozenset({"SMT-20"})
