import pytest

from pipeline.stages import __main__ as cli
from pipeline.stages.errors import BuildError
from pipeline.stages.loop import story_loop as s
from pipeline.tracker_sync.catch_up import catch_up
from tests.pipeline.stages.loop.test_story_loop import StoryRunner, project
from tests.pipeline.stages.stage_setup import RUN
from tests.pipeline.tracker_sync.test_story_sync import board, status


def test_a_board_that_missed_the_whole_run_is_caught_up_from_the_report(tmp_path):
    jira = board()
    jira.down = True
    _, config, engine = project(tmp_path)
    s.run_story(config, RUN, StoryRunner(), engine=engine, tracker=jira.tracker())
    assert status(jira, "SMT-62") == "To Do"
    jira.down = False
    assert catch_up(config, RUN, engine, jira.tracker()) == []
    assert [status(jira, k) for k in ("SMT-62", "SMT-63", "SMT-56")] == [
        "Done",
        "Done",
        "In Review",
    ]


def test_a_run_without_a_report_is_refused(tmp_path):
    _, config, engine = project(tmp_path)
    with pytest.raises(BuildError, match="no story report"):
        catch_up(config, RUN, engine, board().tracker())


def test_without_a_tracker_set_up_it_says_so(tmp_path):
    _, config, engine = project(tmp_path)
    s.run_story(config, RUN, StoryRunner(), engine=engine)
    with pytest.raises(BuildError, match="tracker is not set up"):
        catch_up(config, RUN, engine)


def test_the_command_exits_1_with_the_reason(tmp_path, monkeypatch, capsys):
    _, config, _ = project(tmp_path)
    monkeypatch.setattr(cli, "get_settings", lambda: config)
    assert cli.main(["jira-mirror", RUN]) == 1
    assert "no story report" in capsys.readouterr().err
