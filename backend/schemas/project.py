from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProjectIn(BaseModel):
    """A project as the Projects tab sends it. Empty optional values use the shared setting."""

    name: str = Field(min_length=1, max_length=80)
    local_path: str = Field(min_length=1)
    base_branch: str = Field(min_length=1)
    tracker: Literal["jira", "github"] = "jira"  # left out on an edit: kept as it is
    tracker_key: str = Field(min_length=1)
    board_number: int | None = Field(None, ge=1)  # GitHub's board; Jira has none; kept if left out
    repository: str | None = None  # left out on an edit: kept as it is
    docs_dir: str | None = None
    jira_site_url: str | None = None
    jira_sync: bool | None = None
    status_todo: str | None = None
    status_in_progress: str | None = None
    status_in_review: str | None = None
    status_done: str | None = None
    status_error: str | None = None
    max_retries: int | None = Field(None, ge=0, le=5)
    max_parallel: int | None = Field(None, ge=1, le=8)
    test_timeout: int | None = Field(None, ge=60, le=86400)


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    repository: str | None
    local_path: str
    base_branch: str
    tracker: str
    tracker_key: str | None
    board_number: int | None
    docs_dir: str | None
    jira_site_url: str | None
    jira_sync: bool | None
    status_todo: str | None
    status_in_progress: str | None
    status_in_review: str | None
    status_done: str | None
    status_error: str | None
    max_retries: int | None
    max_parallel: int | None
    test_timeout: int | None
    # an item's page, `{key}` or `{number}` to fill in; "" when the settings do not tell
    browse_template: str = ""

    @field_validator("tracker", mode="before")
    @classmethod
    def _jira_when_empty(cls, value: object) -> object:
        return value or "jira"  # a row made before the column was added


class ProjectDefaultsOut(BaseModel):
    """What an empty value on the form means (from .env). No secrets."""

    trackers: list[str]  # the trackers a project can use
    docs_dir: str
    jira_site_url: str
    jira_sync: bool
    status_todo: str
    status_in_progress: str
    status_in_review: str
    status_done: str
    status_error: str
    max_retries: int
    max_parallel: int
    test_timeout: int


class FolderIn(BaseModel):
    start: str = ""  # where the window opens: what the field holds


class FolderOut(BaseModel):
    folder: str | None  # None when the window was closed without a choice


class BranchesOut(BaseModel):
    branches: list[str]


class HealthOut(BaseModel):
    status: str
    project: str | None  # name of the project Brigade works on, from .env
    jira_site_url: str
    jira_configured: bool
    user_initials: str


class SetupCheckOut(BaseModel):
    """One thing the tracker's setup needs. ok: True fine, False missing, None cannot be told."""

    ok: bool | None
    what: str
    fix: str
    url: str


class SetupReportOut(BaseModel):
    """What a project's tracker still lacks; `ready` when nothing is missing."""

    tracker: str
    ready: bool
    checks: list[SetupCheckOut]
