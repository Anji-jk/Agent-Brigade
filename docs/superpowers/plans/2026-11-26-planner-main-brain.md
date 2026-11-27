# Planner and Plan Reviewer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans. Execution is Native (inline), test first.

**Goal:** A Planner that gathers context by one method and reports evidence, a Plan Reviewer that challenges it, and a Planning screen that shows both.

**Architecture:** The Planner's JSON answer gains a `context_report`, checked by project-independent code, including that files listed as read were opened with Read (from the run's event stream). A second read-only agent reviews it; objections go back to the Planner at most twice. Both are saved in `plan.json`.

**Tech Stack:** Python 3.12+, pytest, ruff (line 100, complexity 12), plain JavaScript and CSS.

**Spec:** `docs/superpowers/specs/2026-11-26-planner-main-brain-design.md`

## Global Constraints

- No code or agent wording names a language, framework, database, folder or file of one project. `CLAUDE.md` is the one fixed name.
- Agent wording lives in `.claude/agents/*.md`. Imports point down: `core`, `pipeline`, `backend`.
- Every code file has unit tests; Claude Code and Jira are test doubles.
- Reviewer: `model: opus`, `effort: medium`, tools `Read, Grep, Glob`, 100 turns, 1800 seconds, sharing the `[planner]` $5.
- `FIX_ROUNDS = 2` for the Planner, 1 for the Reviewer, `MAX_REVISIONS = 2`.
- No commit, push or merge. No real planning run (it costs money).

## Review Focus

1. Paths in `read` with backslashes, `./` or other letter case on Windows match the opened file.
2. A task that touches a binary file is not required to "read" it (it could never pass).
3. A project with no `CLAUDE.md` and no docs folder still plans.
4. Malformed agent JSON (wrong types anywhere) gives named problems, never a crash.
5. A reviewer or revision failure never loses a valid plan; a changed Git state always does.

## Tasks

### Task 1: Uncut input, numbered criteria
- Modify `planner_prompt.py`, `workspace/git.py`, `planner.py`; tests `test_planner_prompt.py`, `test_git.py`.
- `tracked_files(root: Path) -> str`. Each sub-task block lists `Acceptance criteria, numbered:` with `1.`, `2.` from `criteria_list`. A re-plan includes the earlier `context_report` and `review`.

### Task 2: Report shape and coverage (checks 1-6)
- Create `context_report.py` (`parse_report(raw) -> dict`, `normal_path`), `context_checks.py` (`coverage_problems(report, tasks, criteria: dict[str, int], root) -> list[str]`).
- Tests `test_context_report.py`, `test_context_checks.py`.

### Task 3: Evidence and reads (checks 7-9)
- Create `context_evidence.py`: `opened_files(events: Path, root: Path) -> set[str]`; `read_problems(read, cited, root, opened) -> list[str]`; `cited_problems(items, root) -> list[str]`; `required_problems(read, tasks, root) -> list[str]`; `check_context_report(raw, tasks, criteria, root, opened) -> dict` (adds `guide_found`).
- Binary (a NUL byte in the first 8 KB), missing, secret and folder paths are never required.
- Test `test_context_evidence.py`.

### Task 4: Wire the Planner
- Create `agent_conversation.py`: `Purse(total)` (`left()`), `Conversation(runner, root, purse, make_request, events, rounds)` with `ask(prompt, check) -> checked`, `.metrics()`; raises `PlanningError`, or `ProjectChanged(PlanningError)` when Git state changes.
- Modify `planner_session.py` (`checked_answer(story, answer, root, docs_dir, opened, objections=())`), `planner.py`, `planner.md`.
- `tests/doubles/claude.py` writes the event stream for claimed reads; `planning_setup.planner` answers the reviewer by default; `story_samples.ANSWER` gets a report.

### Task 5: Plan Reviewer and loop
- Create `.claude/agents/plan-reviewer.md`, `review_session.py` (prompt, `checked_review(story, answer, root, opened)`; objection ids `O1`...), `review_loop.py` (`plan_and_review(...) -> (checked, review, planner_metrics, reviewer_metrics)`).
- Add `[plan_reviewer]` to `profiles.toml`, `reviewer_limits()` to `planner_limits.py`.
- A revised answer needs `responses` (`id`, `action` changed|disputed, `explanation`) for every open objection.
- `plan.json`: `review {status, reason, revisions, reviews, plan_objections, responses, guide_gaps, summary, read}`, `plan_reviewer`.
- Tests `test_review_session.py`, `test_review_loop.py`.

### Task 6: Totals
- `planning_jobs.py` adds both agents' cost, tokens and seconds. Update `test_planner_usage.py`.

### Task 7: Text view
- `plan_view.py` (report lines in `context_view.py`): review status, understanding, gaps, per task coverage, actions, objections, responses; budget counts both agents. Older plans unchanged.

### Task 8: Planning screen
- Create `frontend/js/components/plan-report.js`; modify `plan-view.js`, `plan-task.js`, `index.html`, `plan.css`. Text only, `<details>` for evidence, objected cards highlighted. Check by hand with a sample plan.

### Task 9: Documentation and verification
- `docs/technical-document.md`. Full `pytest -q`, `ruff check .`, `ruff format --check .`, `graphify update .` if available.
