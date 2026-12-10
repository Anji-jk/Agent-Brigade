"""Publisher chats that change existing work, through the API."""

import json

from core.db import get_session
from core.db.models import StoryRun, TrackerItem
from tests.backend.publishing.publisher_setup import start
from tests.pipeline.publisher.plan.plan_setup import STORY_TEXT, plan, row, update


def existing(jira):
    jira.add("SMT-10", "story", "Course waiting list", "SMT-2", STORY_TEXT, status="In Review").add(
        "SMT-11",
        "sub-task",
        "Enrol on batch",
        "SMT-10",
        "Enrol everyone.\nContext.\nAcceptance criteria:\n- it works",
    ).add("SMT-12", "sub-task", "Join list", "SMT-10", "Acceptance criteria:\n- x")


def reply(raw):
    return f"Here is the plan.\n\n```plan\n{raw}\n```"


def change(**extra):
    return reply(plan(updates=[update(**extra)]))


def question(items=("SMT-11",)):
    asked = {"id": "Q1", "points": ["R1"], "items": list(items), "text": "Rewrite it?"}
    return reply(plan(coverage=[row(outcome="question")], questions=[asked]))


def send(client, chat, text="Yes"):
    return client.post(f"/api/publisher/sessions/{chat}/messages", data={"text": text}).json()


def test_confirm_publishes_an_update_and_reports_every_step(world):
    client, claude, jira = world
    existing(jira)
    claude.say(change(), "Noted.")
    body = start(client)
    assert body["problems"] == [] and body["counts"]["updated_stories"] == 1

    done = client.post(f"/api/publisher/sessions/{body['chat_id']}/confirm").json()

    assert done["ok"] is True, done
    assert [s["status"] for s in done["steps"]] == ["done"] * 6
    assert [s["action"] for s in done["steps"]][-1] == "status"  # SMT-10 was in review
    assert jira.issues["SMT-10"]["fields"]["status"]["name"] == "In Progress"
    assert [c["key"] for c in done["created"]] == ["SMT-100", "SMT-101"]
    opened = client.get(f"/api/publisher/sessions/{body['chat_id']}").json()
    record = opened["records"][0]
    assert record["created_keys"] == ["SMT-100", "SMT-101"]
    assert [s["status"] for s in record["plan"]["result"]["steps"]] == ["done"] * 6
    assert record["plan"]["before"]["SMT-10"]["description"] == STORY_TEXT


def test_the_proposal_shows_the_old_text_before_confirm(world):
    client, claude, jira = world
    existing(jira)
    claude.say(change())
    body = start(client)
    before = body["plan"]["before"]
    assert before["SMT-10"]["status"] == "In Review"
    assert before["SMT-10"]["description"] == STORY_TEXT and "SMT-11" in before
    assert "basis" not in body["plan"]


def test_open_questions_block_confirm_on_the_server(world):
    client, claude, jira = world
    existing(jira)
    claude.say(question())
    body = start(client)
    assert body["proposal_id"] is not None

    refused = client.post(f"/api/publisher/sessions/{body['chat_id']}/confirm")
    assert refused.status_code == 409 and "open question" in refused.json()["detail"]
    assert jira.creates == 0 and jira.edits == 0


def test_a_plan_with_nothing_to_publish_has_no_proposal(world):
    client, claude, jira = world
    existing(jira)
    jira.add("SMT-20", "story", "Upload", "SMT-2")
    claude.say(reply(plan()))
    body = start(client)
    assert body["plan"]["coverage"][0]["outcome"] == "covered" and body["proposal_id"] is None


def test_jira_edited_during_review_publishes_nothing(world):
    client, claude, jira = world
    existing(jira)
    claude.say(change())
    chat = start(client)["chat_id"]
    jira.add("SMT-30", "story", "Meanwhile", "SMT-2")

    done = client.post(f"/api/publisher/sessions/{chat}/confirm").json()

    assert done["ok"] is False and "added: SMT-30" in done["error"]
    assert done["record_id"] is None and jira.creates == 0 and jira.edits == 0


def test_a_confirm_that_only_edits_is_kept_and_told_to_the_agent_once(world):
    client, claude, jira = world
    existing(jira)
    title_only = reply(
        plan(
            updates=[
                {"story": "SMT-10", "points": ["R1"], "new_summary": "Course waiting and batches"}
            ]
        )
    )
    claude.say(title_only, "Noted.", "Bye.")
    chat = start(client)["chat_id"]
    done = client.post(f"/api/publisher/sessions/{chat}/confirm").json()
    assert done["ok"] is True and done["record_id"] is not None and done["created"] == []

    send(client, chat, "Thanks")
    send(client, chat, "Again")

    assert "- edited SMT-10" in claude.requests[1].prompt
    assert "- edited SMT-10" not in claude.requests[2].prompt


def planned(client, key="SMT-10"):
    """A story run being planned, as the Planning tab would leave it."""
    with get_session(client.app.state.engine) as session:
        project = client.app.state.publisher._of_project(None).project_id
        session.add(
            TrackerItem(key=key, project_id=project, type="story", summary="Course waiting list")
        )
        session.flush()
        session.add(StoryRun(project_id=project, story_key=key, run_id="r1", status="planning"))


def test_a_story_being_planned_is_marked_busy_and_not_changed(world):
    client, claude, jira = world
    existing(jira)
    claude.say("Hello")
    chat = start(client)["chat_id"]
    planned(client)
    claude.say(change(), change())

    body = send(client, chat, "Change it")

    assert any("being planned or built" in p for p in body["problems"])
    assert "BUSY" in claude.requests[1].prompt


def plan_file(project, tasks, run="SMT-10-20261201-abcd"):
    folder = project / ".agent-brigade" / "runs" / run
    folder.mkdir(parents=True)
    (folder / "plan.json").write_text(tasks, encoding="utf-8")


def test_a_command_line_plan_that_cannot_be_read_protects_the_whole_story(world):
    client, claude, jira = world
    existing(jira)
    plan_file(client.app.state.publisher._settings.project_path, "{broken")
    claude.say(change(), change())

    body = start(client)

    assert any("SMT-11 is planned or started" in p for p in body["problems"])


def test_a_protected_sub_task_may_be_edited_only_after_it_was_asked_about(world):
    client, claude, jira = world
    existing(jira)
    plan_file(client.app.state.publisher._settings.project_path, "{broken")
    claude.say(question(), change())
    chat = start(client)["chat_id"]

    body = send(client, chat, "Yes, edit it")

    assert body["problems"] == [] and body["proposal_id"] is not None
    assert body["plan"]["before"]["SMT-11"]["state"] == "protected"


def test_only_changes_are_sent_until_the_chat_is_shortened(world):
    client, claude, jira = world
    existing(jira)
    claude.say("One", "Two", "Three")
    chat = start(client)["chat_id"]
    send(client, chat)
    assert "No changes since the last copy." in claude.requests[1].prompt

    with claude.transcript(claude.requests[0]).open("a", encoding="utf-8") as out:
        print(json.dumps({"type": "system", "subtype": "compact_boundary"}), file=out)
    send(client, chat)

    assert "FULL COPY" in claude.requests[2].prompt


def test_a_lost_memory_sends_the_full_copy_again(world):
    client, claude, jira = world
    existing(jira)
    claude.say("One", "Two")
    chat = start(client)["chat_id"]
    (client.app.state.publisher._settings.data_dir / "publisher" / f"{chat}.json").unlink()
    send(client, chat)
    assert "FULL COPY" in claude.requests[1].prompt
