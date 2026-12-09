"""The 11 tables of brigade.db and its id counters. Source of truth: docs/database.dbml."""

from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Numeric, String, Text, event
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from core.db.ids import PrefixedId, next_number

# Money: the schema says decimal. asdecimal=False gives plain floats in Python.
Money = Numeric(12, 4, asdecimal=False)


class Base(DeclarativeBase):
    type_annotation_map = {datetime: DateTime(timezone=True)}


@event.listens_for(Base, "before_insert", propagate=True)
def _give_readable_id(mapper, connection, row) -> None:
    key = mapper.primary_key[0]
    if isinstance(key.type, PrefixedId) and getattr(row, key.key) is None:
        setattr(row, key.key, next_number(connection, key.type.prefix))


class IdCounter(Base):
    """The last number given out for each id prefix."""

    __tablename__ = "id_counters"

    prefix: Mapped[str] = mapped_column(String, primary_key=True)
    last: Mapped[int]


# ---------- Project ----------


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(PrefixedId("PRO"), primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)
    repository: Mapped[str | None]  # owner/repo
    local_path: Mapped[str]
    base_branch: Mapped[str]
    # jira | github; empty (a row made before the column) means jira
    tracker: Mapped[str | None] = mapped_column(String, default="jira")
    # the Jira space key or the GitHub key code; item keys are <tracker_key>-<number>
    tracker_key: Mapped[str | None] = mapped_column(String, unique=True, index=True)
    board_number: Mapped[int | None]  # the GitHub Project number; Jira has none
    # empty in any of these: the shared setting applies (core.project_settings)
    docs_dir: Mapped[str | None]
    jira_site_url: Mapped[str | None]
    jira_sync: Mapped[bool | None]
    status_todo: Mapped[str | None]
    status_in_progress: Mapped[str | None]
    status_in_review: Mapped[str | None]
    status_done: Mapped[str | None]
    status_error: Mapped[str | None]
    max_retries: Mapped[int | None]
    max_parallel: Mapped[int | None]
    test_timeout: Mapped[int | None]


# ---------- Board (local copy of the tracker) ----------


class TrackerItem(Base):
    __tablename__ = "tracker_items"

    key: Mapped[str] = mapped_column(String, primary_key=True)  # Jira key or GitHub issue number
    project_id: Mapped[int] = mapped_column(
        PrefixedId("PRO"), ForeignKey("projects.id"), index=True
    )
    type: Mapped[str]  # epic | story | sub-task
    parent_key: Mapped[str | None] = mapped_column(ForeignKey("tracker_items.key"), index=True)
    summary: Mapped[str]
    status: Mapped[str | None]
    synced_at: Mapped[datetime | None]


# ---------- Publisher ----------


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id: Mapped[int] = mapped_column(PrefixedId("PUB"), primary_key=True)
    project_id: Mapped[int] = mapped_column(
        PrefixedId("PRO"), ForeignKey("projects.id"), index=True
    )
    claude_session_id: Mapped[str]
    created_at: Mapped[datetime | None]


class PublishRecord(Base):
    __tablename__ = "publish_records"

    id: Mapped[int] = mapped_column(PrefixedId("REC"), primary_key=True)
    project_id: Mapped[int | None] = mapped_column(
        PrefixedId("PRO"), ForeignKey("projects.id"), index=True
    )
    chat_session_id: Mapped[int] = mapped_column(
        PrefixedId("PUB"), ForeignKey("chat_sessions.id"), index=True
    )
    proposed_items: Mapped[dict | list | None] = mapped_column(JSON)
    confirmed_at: Mapped[datetime | None]
    created_keys: Mapped[str | None]


# ---------- Planning and building ----------


class StoryRun(Base):
    __tablename__ = "story_runs"

    id: Mapped[int] = mapped_column(PrefixedId("RUN"), primary_key=True)
    project_id: Mapped[int] = mapped_column(
        PrefixedId("PRO"), ForeignKey("projects.id"), index=True
    )
    story_key: Mapped[str] = mapped_column(ForeignKey("tracker_items.key"), index=True)
    # the id of the plan run (e.g. SMT-56-20261112-a3f9); the approved one is the story's run
    run_id: Mapped[str | None] = mapped_column(String, unique=True, index=True)
    status: Mapped[str]  # planning | waiting | approved | superseded | failed
    branch: Mapped[str | None]
    plan_file: Mapped[str | None]  # path to plan.json
    error: Mapped[str | None] = mapped_column(Text)  # why a run failed
    budget: Mapped[float | None] = mapped_column(Money)
    cost: Mapped[float | None] = mapped_column(Money)  # what planning cost
    # what planning used; empty for plans made before these were kept (shown as "not recorded")
    plan_input_tokens: Mapped[int | None]
    plan_output_tokens: Mapped[int | None]
    plan_cache_tokens: Mapped[int | None]
    plan_seconds: Mapped[float | None]
    started_at: Mapped[datetime | None]
    ended_at: Mapped[datetime | None]


class SubTask(Base):
    __tablename__ = "sub_tasks"

    id: Mapped[int] = mapped_column(PrefixedId("TSK"), primary_key=True)
    project_id: Mapped[int | None] = mapped_column(
        PrefixedId("PRO"), ForeignKey("projects.id"), index=True
    )
    story_run_id: Mapped[int] = mapped_column(
        PrefixedId("RUN"), ForeignKey("story_runs.id"), index=True
    )
    key: Mapped[str] = mapped_column(ForeignKey("tracker_items.key"), index=True)
    status: Mapped[str]  # queued | running | blocked | stopped | done | error
    depends_on: Mapped[str | None]  # comma separated keys
    size: Mapped[str | None]
    current_stage: Mapped[str | None]


class Attempt(Base):
    __tablename__ = "attempts"

    id: Mapped[int] = mapped_column(PrefixedId("ATT"), primary_key=True)
    project_id: Mapped[int | None] = mapped_column(
        PrefixedId("PRO"), ForeignKey("projects.id"), index=True
    )
    sub_task_id: Mapped[int] = mapped_column(
        PrefixedId("TSK"), ForeignKey("sub_tasks.id"), index=True
    )
    number: Mapped[int]
    branch: Mapped[str | None]  # agent-attempt/<run_id>/<KEY>-<n>
    working_copy: Mapped[str | None]  # git worktree path
    outcome: Mapped[str | None]
    reason: Mapped[str | None]
    commit_sha: Mapped[str | None]  # the commit made when the attempt was judged done
    started_at: Mapped[datetime | None]
    ended_at: Mapped[datetime | None]


class AgentRun(Base):
    __tablename__ = "agent_runs"

    id: Mapped[int] = mapped_column(PrefixedId("AGT"), primary_key=True)
    project_id: Mapped[int | None] = mapped_column(
        PrefixedId("PRO"), ForeignKey("projects.id"), index=True
    )
    attempt_id: Mapped[int] = mapped_column(
        PrefixedId("ATT"), ForeignKey("attempts.id"), index=True
    )
    role: Mapped[str]  # builder | tester | reviewer | planner | documenter
    model_requested: Mapped[str | None]
    model_used: Mapped[str | None]
    effort: Mapped[str | None]
    turns: Mapped[int | None]
    input_tokens: Mapped[int | None]
    output_tokens: Mapped[int | None]
    cache_tokens: Mapped[int | None]
    cost: Mapped[float | None] = mapped_column(Money)
    duration_s: Mapped[int | None]
    exit_reason: Mapped[str | None]
    session_id: Mapped[str | None]  # Claude's session id
    status: Mapped[str | None]  # running | done | error
    started_at: Mapped[datetime | None]
    ended_at: Mapped[datetime | None]


class Check(Base):
    __tablename__ = "checks"

    id: Mapped[int] = mapped_column(PrefixedId("CHK"), primary_key=True)
    project_id: Mapped[int | None] = mapped_column(
        PrefixedId("PRO"), ForeignKey("projects.id"), index=True
    )
    attempt_id: Mapped[int] = mapped_column(
        PrefixedId("ATT"), ForeignKey("attempts.id"), index=True
    )
    kind: Mapped[str]  # changes | protected | tests | scope | verify | verify_after_tests
    passed: Mapped[bool]
    output_tail: Mapped[str | None] = mapped_column(Text)


class Merge(Base):
    __tablename__ = "merges"

    id: Mapped[int] = mapped_column(PrefixedId("MRG"), primary_key=True)
    project_id: Mapped[int | None] = mapped_column(
        PrefixedId("PRO"), ForeignKey("projects.id"), index=True
    )
    attempt_id: Mapped[int] = mapped_column(
        PrefixedId("ATT"), ForeignKey("attempts.id"), index=True
    )
    kind: Mapped[str]  # fast-forward | real
    commit: Mapped[str | None]
    tests_passed: Mapped[bool | None]
    merged_at: Mapped[datetime | None]


class BudgetReservation(Base):
    __tablename__ = "budget_reservations"

    id: Mapped[int] = mapped_column(PrefixedId("BUD"), primary_key=True)
    project_id: Mapped[int | None] = mapped_column(
        PrefixedId("PRO"), ForeignKey("projects.id"), index=True
    )
    story_run_id: Mapped[int] = mapped_column(
        PrefixedId("RUN"), ForeignKey("story_runs.id"), index=True
    )
    agent_run_id: Mapped[int | None] = mapped_column(
        PrefixedId("AGT"), ForeignKey("agent_runs.id"), unique=True
    )
    amount: Mapped[float] = mapped_column(Money)
    released: Mapped[bool] = mapped_column(default=False)
