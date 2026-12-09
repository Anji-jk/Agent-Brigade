"""Publishing changes to existing work: order, out-of-date plans and every kind of failure."""

import pytest

from core.trackers.jira.adf import adf_to_text
from pipeline.publisher.plan.guard import check_plan
from pipeline.publisher.plan.publish import publish
from pipeline.publisher.plan.result import created_note
from pipeline.publisher.plan.stale import basis_of
from pipeline.publisher.tracker_copy.states import NO_FACTS, Facts
from tests.pipeline.publisher.plan.plan_setup import jira, plan, row, story, update, view


@pytest.fixture
def fake():
    return jira()


def proposed(fake, raw=None):
    """A checked plan and the record of the tracker it was made from."""
    seen = view(fake)
    check = check_plan(raw or plan(updates=[update()]), seen, fake.tracker(), "SMT")
    assert check.ok, check.problems
    return check.plan, basis_of(check.plan, seen)


def run(fake, made, facts=NO_FACTS, asked=frozenset()):
    return publish(made[0], fake.tracker(), "SMT", made[1], facts, asked)


def writes(fake):
    return [
        (method, path.split("/rest/api/3")[1])
        for method, path, _ in fake.requests
        if method in ("POST", "PUT") and not path.endswith("/search/jql")
    ]


def text(fake, key):
    return adf_to_text(fake.issues[key]["fields"]["description"])


def test_sub_tasks_are_written_before_the_story_describes_them(fake):
    result = run(fake, proposed(fake))

    assert result.ok, (result.error, result.mismatches)
    assert writes(fake) == [
        ("POST", "/issue"),
        ("POST", "/issue"),
        ("PUT", "/issue/SMT-11"),
        ("PUT", "/issue/SMT-10"),
        ("POST", "/issue/SMT-10/comment"),
    ]
    assert result.keys == ["SMT-100", "SMT-101"] and result.edited == ["SMT-11", "SMT-10"]
    assert [s.status for s in result.steps] == ["done"] * 5
    assert "send an email" in text(fake, "SMT-10")
    assert "- access starts after approval" in text(fake, "SMT-10")
    assert "Email them." in text(fake, "SMT-11")
    key, comment = fake.comments[0]
    assert key == "SMT-10" and "access starts after approval" in comment
    assert fake.issues["SMT-10"]["fields"]["status"]["name"] == "In Review"  # never moved


def test_updates_are_published_before_new_stories(fake):
    raw = plan(
        story(points=["R2"]),
        updates=[update()],
        coverage=[row("R1", "update"), row("R2", "new")],
    )
    result = run(fake, proposed(fake, raw))
    assert [(c.kind, c.parent) for c in result.created][:3] == [
        ("sub-task", "SMT-10"),
        ("sub-task", "SMT-10"),
        ("story", "SMT-2"),
    ]


@pytest.mark.parametrize(
    "meanwhile, reason",
    [
        (lambda f: f.add("SMT-30", "story", "New one", "SMT-2"), "added: SMT-30"),
        (lambda f: f.issues.pop("SMT-20"), "removed: SMT-20"),
        (lambda f: f.add("SMT-20", "story", "Renamed", "SMT-2"), "changed: SMT-20"),
        (
            lambda f: f.issues["SMT-10"]["fields"]["status"].update(name="Done"),
            "status or work state changed: SMT-10",
        ),
    ],
)
def test_an_out_of_date_plan_writes_nothing(fake, meanwhile, reason):
    made = proposed(fake)
    meanwhile(fake)
    result = run(fake, made)
    assert result.error is not None and result.error.startswith("Nothing was published.")
    assert reason in result.error and writes(fake) == [] and not result.published_anything


def test_work_that_started_since_the_plan_makes_it_out_of_date(fake):
    result = run(fake, proposed(fake), Facts(planned=frozenset({"SMT-11"})))
    assert "work state changed: SMT-11" in result.error and writes(fake) == []


def test_a_status_change_on_an_item_the_plan_does_not_name_is_ignored(fake):
    fake.add("SMT-40", "story", "Unrelated", "SMT-2")
    made = proposed(fake)
    fake.issues["SMT-40"]["fields"]["status"]["name"] = "Done"
    assert run(fake, made).ok


def test_a_proposal_without_a_record_of_the_tracker_is_not_published(fake):
    made = proposed(fake)
    result = run(fake, (made[0], None))
    assert "Ask the Publisher again" in result.error and writes(fake) == []


@pytest.mark.parametrize(
    "setup, statuses",
    [
        ({"fail_create_at": 2}, ["done", "not done", "not done", "not done", "not done"]),
        ({"fail_edit_at": 1}, ["done", "done", "not done", "not done", "not done"]),
        ({"fail_edit_at": 2}, ["done", "done", "done", "not done", "not done"]),
        ({"drop_connection_at_edit": 2}, ["done", "done", "done", "unknown", "not done"]),
        ({"fail_comments": True}, ["done", "done", "done", "done", "not done"]),
    ],
)
def test_the_first_failure_stops_and_every_step_is_reported(fake, setup, statuses):
    made = proposed(fake)
    for name, value in setup.items():
        setattr(fake, name, value)

    result = run(fake, made)

    assert not result.ok and result.published_anything
    assert [s.status for s in result.steps] == statuses
    assert "Stopped" in result.error and "Nothing was deleted" in result.error
    assert not any(method == "DELETE" for method, _, _ in fake.requests)


def test_an_item_edited_by_someone_during_publishing_is_not_overwritten(fake, monkeypatch):
    made = proposed(fake)
    real = fake._create

    def create_and_edit(fields):
        fake.add("SMT-11", "sub-task", "Theirs", "SMT-10", "their text")
        return real(fields)

    monkeypatch.setattr(fake, "_create", create_and_edit)
    result = run(fake, made)

    assert "SMT-11 changed in the tracker while publishing" in result.error
    assert text(fake, "SMT-11").strip() == "their text"


def test_an_edit_jira_does_not_keep_is_reported(fake, monkeypatch):
    made = proposed(fake)
    monkeypatch.setattr(fake, "_edit", lambda _key, _changes: __import__("httpx").Response(204))
    result = run(fake, made)
    assert "SMT-10 reads back with a different description than planned." in result.mismatches


def test_the_note_for_the_agent_lists_edits_too(fake):
    note = created_note(run(fake, proposed(fake)), record=7)
    assert "- sub-task SMT-100 under SMT-10: Approval step" in note
    assert "- edited SMT-10" in note and "(publish record 7)" in note
