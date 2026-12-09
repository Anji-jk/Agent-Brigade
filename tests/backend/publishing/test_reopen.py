"""A reopened chat shows its plans as they looked: titles, statuses and Stories included."""

from tests.backend.publishing.publisher_setup import start
from tests.backend.publishing.test_update_flow import existing, reply, send
from tests.pipeline.publisher.plan.plan_setup import plan, row


def covered(items):
    return reply(plan(coverage=[row(outcome="covered", items=items, closest=None)]))


def test_a_plan_with_nothing_to_publish_keeps_its_titles_when_reopened(world):
    client, claude, jira = world
    existing(jira)
    claude.say(covered(["SMT-12"]), covered(["SMT-11"]))
    chat = start(client)["chat_id"]
    send(client, chat, "And this?")
    jira.add("SMT-10", "story", "Renamed later", "SMT-2")  # the history shows what was seen

    opened = client.get(f"/api/publisher/sessions/{chat}").json()

    plans = [b["plan"] for b in opened["bubbles"] if b["plan"]]
    assert [p["before"]["SMT-10"]["summary"] for p in plans] == ["Course waiting list"] * 2
    assert plans[0]["before"]["SMT-12"]["parent"] == "SMT-10"
    assert "SMT-11" in plans[1]["before"] and "SMT-11" not in plans[0]["before"]


def test_a_chat_without_saved_views_gets_its_titles_from_the_jira_copies(world):
    client, claude, jira = world
    existing(jira)
    claude.say(covered(["SMT-12"]))
    chat = start(client)["chat_id"]
    (client.app.state.publisher._settings.data_dir / "publisher" / f"{chat}.shown.json").unlink()

    opened = client.get(f"/api/publisher/sessions/{chat}").json()

    before = opened["bubbles"][1]["plan"]["before"]  # read back from the tracker copy
    assert before["SMT-10"]["summary"] == "Course waiting list"
    assert before["SMT-12"]["parent"] == "SMT-10"
