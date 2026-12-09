"""The only place that reads .env and the environment.

Everything else asks get_settings(). Projects are kept in the projects table; the project .env
names becomes the first one. core.project_settings lays a project's row over these values.
"""

import os
import re
from collections.abc import Mapping
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_DATA_DIR = Path.home() / ".agent-brigade"
ENV_FILE = Path(__file__).resolve().parents[1] / ".env"  # the repo folder, wherever you start from


def relative_docs_folder(value: str) -> str:
    """A docs folder as a path inside the project ("" = none)."""
    folder = value.strip().replace("\\", "/").strip("/")
    parts = folder.split("/") if folder else []
    if folder.startswith("~") or ":" in folder or ".." in parts:
        raise ValueError("must be a folder inside the project, such as docs")
    return folder


def child_environment(extra: Mapping[str, str]) -> dict[str, str]:
    """This process's environment with `extra` added, for a program Brigade starts."""
    return {**os.environ, **extra}


ROW_ONLY = ("tracker_key", "github_project_number")  # never read from .env or the environment


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        env_ignore_empty=True,  # "KEY=" in .env means "not set", so the default applies
        extra="ignore",
        populate_by_name=True,
    )

    @classmethod
    def settings_customise_sources(
        cls, settings_cls, init_settings, env_settings, dotenv_settings, file_secret_settings
    ):
        """The usual sources, except that the environment and .env leave out the row-only fields."""

        def without_row_fields(source):
            return lambda: {k: v for k, v in source().items() if k not in ROW_ONLY}

        return (
            init_settings,
            without_row_fields(env_settings),
            without_row_fields(dotenv_settings),
            file_secret_settings,
        )

    # Credentials
    jira_email: str = Field("", validation_alias="JIRA_EMAIL")
    jira_api_token: SecretStr = Field(SecretStr(""), validation_alias="JIRA_API_TOKEN")
    github_token: SecretStr = Field(SecretStr(""), validation_alias="BRIGADE_GITHUB_TOKEN")
    # Classic token with only the project scope; empty means the issue token is tried
    github_project_token: SecretStr = Field(
        SecretStr(""), validation_alias="BRIGADE_GITHUB_PROJECT_TOKEN"
    )

    # Jira site
    jira_site_url: str = Field("", validation_alias="JIRA_SITE_URL")

    # Jira status names. The five meanings are fixed in code; a space that calls In Review
    # "Needs review" only changes its name here.
    jira_status_todo: str = Field("To Do", validation_alias="JIRA_STATUS_TODO")
    jira_status_in_progress: str = Field("In Progress", validation_alias="JIRA_STATUS_IN_PROGRESS")
    jira_status_in_review: str = Field("In Review", validation_alias="JIRA_STATUS_IN_REVIEW")
    jira_status_done: str = Field("Done", validation_alias="JIRA_STATUS_DONE")
    jira_status_error: str = Field("Error", validation_alias="JIRA_STATUS_ERROR")
    # False: the build never writes to Jira (no status moves, labels or comments).
    jira_sync: bool = Field(True, validation_alias="BRIGADE_JIRA_SYNC")

    # The project this copy of the settings is for; set for the agents Brigade starts
    project_id: int | None = Field(None, validation_alias="BRIGADE_PROJECT_ID")
    # The first project (read once, into the projects table)
    tracker: Literal["jira", "github"] = Field("jira", validation_alias="BRIGADE_TRACKER")
    jira_project_key: str = Field("", validation_alias="JIRA_PROJECT_KEY")
    # Set only from a project's row (core.project_settings): its key code and board number
    tracker_key: str = ""
    github_project_number: int | None = None
    repository: str = Field("", validation_alias="BRIGADE_REPOSITORY")  # owner/name
    project_path: Path | None = Field(None, validation_alias="BRIGADE_PROJECT_PATH")
    base_branch: str = Field("main", validation_alias="BRIGADE_BASE_BRANCH")
    # Optional. Empty = name the project from the repository, else from its folder.
    project_name: str = Field("", validation_alias="BRIGADE_PROJECT_NAME")
    # The project's docs folder, relative to its root (e.g. docs). Empty = it has none.
    docs_dir: str = Field("docs", validation_alias="BRIGADE_DOCS_DIR")

    # The largest copy of Jira the Publisher is sent. Over it, Brigade stops: never a part.
    publisher_jira_max_chars: int = Field(
        400_000, ge=1000, validation_alias="BRIGADE_PUBLISHER_JIRA_MAX_CHARS"
    )

    # How the Publisher reads Jira. auto: all of it while it fits, else the Epics it picks.
    # matched_epics: always the Epics it picks.
    publisher_jira_read: Literal["auto", "matched_epics"] = Field(
        "auto", validation_alias="BRIGADE_PUBLISHER_JIRA_READ"
    )

    # Where things live
    data_dir: Path = Field(DEFAULT_DATA_DIR, validation_alias="BRIGADE_DATA_DIR")
    worktree_root: Path | None = Field(None, validation_alias="BRIGADE_WORKTREE_ROOT")

    # Limits
    max_retries: int = Field(2, ge=0, le=5, validation_alias="BRIGADE_MAX_RETRIES")
    max_parallel: int = Field(3, ge=1, le=8, validation_alias="BRIGADE_MAX_PARALLEL")
    test_timeout: int = Field(1200, ge=60, le=86400, validation_alias="BRIGADE_TEST_TIMEOUT")

    @field_validator("jira_site_url")
    @classmethod
    def _strip_trailing_slash(cls, value: str) -> str:
        return value.strip().rstrip("/")

    @field_validator("docs_dir")
    @classmethod
    def _relative_folder(cls, value: str) -> str:
        return relative_docs_folder(value)

    @field_validator(
        "jira_status_todo",
        "jira_status_in_progress",
        "jira_status_in_review",
        "jira_status_done",
        "jira_status_error",
    )
    @classmethod
    def _status_name(cls, value: str) -> str:
        return value.strip()

    @field_validator("jira_project_key")
    @classmethod
    def _upper_key(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("data_dir", "worktree_root", "project_path", mode="before")
    @classmethod
    def _reject_escape_characters(cls, value: object) -> object:
        # "C:\Users\anjishnu" in double quotes turns \a into a hidden control character.
        if isinstance(value, str) and any(ord(char) < 32 for char in value):
            raise ValueError(
                "the path contains a hidden control character, usually from a backslash escape "
                "such as \\a or \\t. In .env write Windows paths without quotes, in single quotes, "
                "or with forward slashes"
            )
        return value

    @field_validator("data_dir", "worktree_root", "project_path")
    @classmethod
    def _expand(cls, value: Path | None) -> Path | None:
        return value.expanduser() if value is not None else None

    @property
    def resolved_project_name(self) -> str:
        """Name shown in the project selector: explicit name, repository, folder, Jira key."""
        if self.project_name.strip():
            return self.project_name.strip()
        if self.repository.strip():
            return self.repository.strip().rstrip("/").split("/")[-1]
        if self.project_path is not None and self.project_path.name:
            return self.project_path.name
        return self.jira_project_key

    @property
    def user_initials(self) -> str:
        """Two letters for the avatar, from the Jira email (anjishnu.kumbhakar@x -> AK)."""
        parts = [p for p in re.split(r"[._\-+]", self.jira_email.split("@")[0]) if p]
        return "".join(p[0] for p in parts[:2]).upper() or "?"

    @property
    def agent_env(self) -> tuple[tuple[str, str], ...]:
        """What the commands an agent runs need to find this project again."""
        return () if self.project_id is None else (("BRIGADE_PROJECT_ID", str(self.project_id)),)

    @property
    def db_path(self) -> Path:
        return self.data_dir / "brigade.db"

    @property
    def worktrees_dir(self) -> Path:
        return self.worktree_root or self.data_dir / "worktrees"

    @property
    def jira_configured(self) -> bool:
        return bool(
            self.jira_site_url and self.jira_email and self.jira_api_token.get_secret_value()
        )

    def ensure_dirs(self) -> None:
        """Create the data and worktree folders. Call once at start-up, not at import."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.worktrees_dir.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # BaseSettings loads omitted fields from env/defaults.
