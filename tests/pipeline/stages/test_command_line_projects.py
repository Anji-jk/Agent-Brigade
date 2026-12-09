"""With two projects every command works in the project of its run id or story key."""

from datetime import datetime
from types import SimpleNamespace

import pytest

from core.db import get_session, init_db, make_engine
from core.db.models import StoryRun, TrackerItem
from core.project_settings import seed_env_project
from core.trackers.contract import SetupCheck, SetupReport
from core.trackers.jira import __main__ as jira_cli
from pipeline.documenting import __main__ as documenting_cli
from pipeline.planning import __main__ as planning_cli
from pipeline.planning.ready import readiness
from pipeline.stages import __main__ as stages_cli
from tests.doubles.projects import add_project
from tests.pipeline.planning.ready.test_readiness import settings

RUN_B = "BB-2-20260101-bbbb"


@pytest.fixture
def world(tmp_path):
    folder_a, folder_b = tmp_path / "a", tmp_path / "b"
    folder_a.mkdir()
    folder_b.mkdir()
    base = settings(tmp_path, project_path=folder_a, jira_project_key="SMT")
    engine = init_db(make_engine(base.db_path))
    with get_session(engine) as session:
        seed_env_project(session, base)
        b = add_project(session, "B", folder_b, "BB").id
        session.add(TrackerItem(key="BB-2", project_id=b, type="story", summary="S"))
        session.flush()
        session.add(StoryRun(project_id=b, story_key="BB-2", run_id=RUN_B, status="approved"))
    engine.dispose()
    return SimpleNamespace(base=base, folder_b=folder_b, b=b)


def use(monkeypatch, module, base):
    monkeypatch.setattr(module, "get_settings", lambda: base)


def test_the_loop_of_a_run_of_b_builds_in_bs_folder(world, monkeypatch):
    seen = []
    story = SimpleNamespace(ok=True, text=lambda: "done")

    def started(own, run_id, runner):
        seen.append(own)
        return SimpleNamespace(warnings=[], story=story)

    use(monkeypatch, stages_cli, world.base)
    monkeypatch.setattr(stages_cli, "start_loop", started)
    assert stages_cli.main(["loop", RUN_B], runner=object()) == 0
    assert seen[0].project_path == world.folder_b
    assert seen[0].worktrees_dir.name == "BB"


@pytest.mark.parametrize(
    ("command", "arguments"),
    [("plan", ["BB-2"]), ("replan", [RUN_B, "--changes", "x"]), ("show", [RUN_B])],
)
def test_planning_commands_use_the_project_of_their_key_or_run(
    world, monkeypatch, command, arguments
):
    seen = []
    use(monkeypatch, planning_cli, world.base)
    monkeypatch.setattr(planning_cli, command, lambda args, own, *_: seen.append(own) or 0)
    assert planning_cli.main([command, *arguments], runner=object()) == 0
    assert seen[0].project_path == world.folder_b and seen[0].jira_project_key == "BB"


def test_a_key_of_no_project_is_refused(world, monkeypatch, capsys):
    use(monkeypatch, planning_cli, world.base)
    assert planning_cli.main(["plan", "ZZ-1"], runner=object()) == 1
    assert "belongs to no project" in capsys.readouterr().err


def test_the_readiness_checks_look_at_the_storys_project(world, monkeypatch):
    seen = []
    use(monkeypatch, readiness, world.base)
    ready = SetupReport("jira", (SetupCheck(True, "Signed in"),))
    tracker = SimpleNamespace(
        read_story=lambda _: object(), check_setup=lambda: ready, close=lambda: None
    )
    monkeypatch.setattr(readiness, "tracker_for", lambda _: tracker)
    monkeypatch.setattr(
        readiness,
        "run_checks",
        lambda _, own, setup: seen.append((own, setup)) or SimpleNamespace(ready=True),
    )
    monkeypatch.setattr(readiness, "format_checks", lambda _: "")
    assert readiness.main(["BB-2"]) == 0
    assert seen[0][0].project_path == world.folder_b
    assert seen[0][1] is ready


def test_the_documentation_review_uses_the_runs_project(world, monkeypatch):
    seen = []
    use(monkeypatch, documenting_cli, world.base)
    monkeypatch.setattr(documenting_cli, "init_db", lambda _: None)
    monkeypatch.setattr(
        documenting_cli,
        "review_only",
        lambda own, *_, **__: seen.append(own) or SimpleNamespace(text="", status="done"),
    )
    assert documenting_cli.main(["review", RUN_B, "BB-3"], runner=object()) == 0
    assert seen[0].project_path == world.folder_b


def test_jira_sync_copies_the_board_of_the_project_it_is_told(world, monkeypatch):
    seen = []
    result = SimpleNamespace(describe=lambda: "ok", synced_at=datetime(1, 1, 1))
    monkeypatch.setattr(jira_cli, "board_items", lambda *_: [])
    monkeypatch.setattr(
        jira_cli,
        "sync_board",
        lambda _, project_id, __, key: seen.append((project_id, key)) or result,
    )
    jira_cli.sync(object(), world.base.model_copy(update={"project_id": world.b}))
    assert seen == [(world.b, "BB")]
