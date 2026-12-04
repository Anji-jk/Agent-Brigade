"""Steps and readings shared by the Judge stage tests."""

from core.db import get_session
from core.db.models import AgentRun, Attempt, SubTask
from pipeline.stages.judge import judge_run as j
from pipeline.stages.tester import tester_report as tr
from pipeline.stages.tester import tester_run as t
from tests.pipeline.stages.stage_setup import RUN
from tests.pipeline.stages.team_setup import built_and_checked


def judge(repo, config, engine, runner):
    """The stages in order, as `task` runs them. Returns the decision."""
    built_and_checked(repo, config, engine, runner)
    tested = t.run_tester(config, RUN, "SMT-62", runner, engine=engine)
    tr.write_tester_result(repo, tested)
    return j.judge_attempt(config, RUN, "SMT-62", runner, engine=engine)


def worktree(tmp_path):
    return tmp_path / "bw" / RUN / "SMT-62-1"


def rows(engine):
    with get_session(engine) as session:
        attempt = session.query(Attempt).one()
        sub = session.query(SubTask).one()
        roles = [r.role for r in session.query(AgentRun).order_by(AgentRun.id)]
        return attempt.outcome, attempt.commit_sha, sub.status, sub.current_stage, roles


def said(accepted):
    return [{"file": "tests/test_old.py", "accepted": accepted, "why": "because"}]
