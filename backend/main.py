"""The FastAPI app. Start it from the repo folder:

uvicorn backend.main:create_app --factory --port 8000
"""

import mimetypes
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError

from backend.api import health, orchestrator, planning, projects, publisher, run_control
from backend.services.orchestrator.overview import OverviewService
from backend.services.orchestrator.progress import ProgressService
from backend.services.projects.projects import ProjectService
from backend.services.projects.setup_check import SetupCheckService
from backend.services.publishing.publisher import PublisherService
from backend.services.runs.run_control import Launcher, RunControlService
from backend.services.runs.task_continue import ContinueService
from backend.services.runs.task_control import TaskControlService
from backend.services.runs.task_resume import ResumeService
from backend.services.story_planning.planning import Executor, PlanningService
from core.db import get_session, init_db, make_engine
from core.project_settings import seed_env_project
from core.settings import Settings, get_settings
from core.trackers.factory import TrackerFactory, tracker_for
from pipeline.control.process.launch import launch_loop
from pipeline.control.process.processes import CommandLine, command_line
from pipeline.publisher.agent.transcript import CLAUDE_HOME
from pipeline.runner.agent_types import AgentRunner
from pipeline.runner.claude_runner import ClaudeCliRunner

FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"
# Windows can map .js to text/plain in its registry; browsers then refuse the page's scripts.
mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/css", ".css")


def load_settings() -> Settings:
    """Settings, or a one-line-per-problem message naming each bad variable instead of a trace."""
    try:
        return get_settings()
    except ValidationError as error:
        lines = [
            f"  {'.'.join(str(part) for part in item['loc'])}: {item['msg']}"
            for item in error.errors()
        ]
        raise SystemExit(
            "Brigade cannot start. Fix these settings in .env:\n" + "\n".join(lines)
        ) from None


def create_app(
    settings: Settings | None = None,
    *,
    runner: AgentRunner | None = None,
    tracker_factory: TrackerFactory = tracker_for,
    claude_home: Path = CLAUDE_HOME,
    planning_executor: Executor | None = None,
    loop_launcher: Launcher = launch_loop,
    command_line: CommandLine = command_line,
) -> FastAPI:
    """The app. Tests pass a fake runner, a fake Jira, a temporary Claude folder and an executor
    that plans at once instead of in a worker thread, a launcher that starts no process, and a way
    to look at processes that does not look at the real ones."""
    settings = settings or load_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
        settings.ensure_dirs()
        engine = init_db(make_engine(settings.db_path))
        with get_session(engine) as session:
            seed_env_project(session, settings)
        app.state.engine = engine
        app.state.projects = ProjectService(settings, engine)
        app.state.setup_check = SetupCheckService(settings, engine, tracker_factory)
        agents = runner or ClaudeCliRunner()
        app.state.publisher = PublisherService(
            settings, engine, agents, tracker_factory, claude_home, lines=command_line
        )
        app.state.planning = PlanningService(
            settings, engine, agents, tracker_factory, planning_executor
        )
        app.state.progress = ProgressService(settings, engine, command_line)
        app.state.overview = OverviewService(settings, engine)
        app.state.run_control = RunControlService(settings, engine, loop_launcher, command_line)
        app.state.task_control = TaskControlService(settings, engine, command_line)
        app.state.task_continue = ContinueService(settings, engine, loop_launcher, command_line)
        app.state.task_resume = ResumeService(settings, engine, loop_launcher, command_line)
        app.state.planning.recover()  # runs left planning by the last stop are marked failed
        yield
        app.state.planning.close()
        engine.dispose()

    app = FastAPI(title="Agent Brigade", lifespan=lifespan)
    app.state.settings = settings
    app.include_router(health.router, prefix="/api")
    app.include_router(projects.router, prefix="/api")
    app.include_router(publisher.router, prefix="/api")
    app.include_router(planning.router, prefix="/api")
    app.include_router(orchestrator.router, prefix="/api")
    app.include_router(run_control.router, prefix="/api")
    # Last, so /api/* wins: the page and its files
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
    return app
