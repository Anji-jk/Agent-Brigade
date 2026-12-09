"""Project endpoints, for the Projects tab and the project dropdown."""

from collections.abc import Callable
from typing import TypeVar

from fastapi import APIRouter, HTTPException, Request

from backend.schemas.project import (
    BranchesOut,
    FolderIn,
    FolderOut,
    ProjectDefaultsOut,
    ProjectIn,
    ProjectOut,
    SetupReportOut,
)
from backend.services.common.planning_types import PlanningServiceError
from backend.services.projects.folder_picker import pick_folder
from backend.services.projects.projects import ProjectService
from backend.services.projects.setup_check import SetupCheckService
from core.db.models import Project
from pipeline.workspace.vcs.git import GitError

router = APIRouter()
T = TypeVar("T")


def service(request: Request) -> ProjectService:
    return request.app.state.projects


def run(action: Callable[[], T]) -> T:
    try:
        return action()
    except PlanningServiceError as exc:
        raise HTTPException(exc.status, str(exc)) from None
    except GitError as exc:
        raise HTTPException(400, str(exc)) from None


def project_out(request: Request, row: Project) -> ProjectOut:
    out = ProjectOut.model_validate(row)
    return out.model_copy(update={"browse_template": service(request).browse_template(row)})


@router.get("/projects")
def list_projects(request: Request) -> list[ProjectOut]:
    return [project_out(request, p) for p in service(request).projects()]


@router.post("/projects", status_code=201)
def add_project(data: ProjectIn, request: Request) -> ProjectOut:
    return project_out(request, run(lambda: service(request).add(data)))


@router.put("/projects/{project_id}")
def edit_project(project_id: int, data: ProjectIn, request: Request) -> ProjectOut:
    return project_out(request, run(lambda: service(request).update(project_id, data)))


@router.post("/projects/folder")
def choose_folder(data: FolderIn) -> FolderOut:
    """Opens the computer's folder window and waits for the choice."""
    return FolderOut(folder=run(lambda: pick_folder(data.start)))


@router.get("/projects/branches")
def branches(folder: str, request: Request) -> BranchesOut:
    return BranchesOut(branches=run(lambda: service(request).branches(folder)))


@router.get("/projects/defaults")
def defaults(request: Request) -> ProjectDefaultsOut:
    return service(request).defaults()


@router.get("/projects/{project_id}/setup-check")
def setup_check(project_id: int, request: Request) -> SetupReportOut:
    """What the project's tracker still lacks. Reads the tracker; writes nothing."""
    checks: SetupCheckService = request.app.state.setup_check
    return run(lambda: checks.report(project_id))
