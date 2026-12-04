"""The step shared by the Tester stage tests."""

from pipeline.stages.tester import tester_run as t
from tests.pipeline.stages.stage_setup import RUN
from tests.pipeline.stages.team_setup import built_and_checked


def run(repo, config, engine, runner):
    built_and_checked(repo, config, engine, runner)
    return t.run_tester(config, RUN, "SMT-62", runner, engine=engine)
