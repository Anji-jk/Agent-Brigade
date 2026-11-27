# Planner Context Report Implementation Plan

> **SUPERSEDED. Do not execute.** See `docs/superpowers/specs/2026-11-26-planner-main-brain-design.md`.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The Planner gets uncut input, reports what it read and what it will reuse, extend or create, and Brigade checks that report before saving a plan.

**Architecture:** A new `context_report` block in the Planner's JSON answer is checked by plain code at the point where tasks and commands are already checked (`checked_answer`). A refused answer goes back to the same session. The report is saved in `plan.json` and shown on the Planning screen and in the text view.

**Tech Stack:** Python 3.12+, pytest, ruff (line length 100, max complexity 12), plain JavaScript and CSS with no build step.

**Spec:** `docs/superpowers/specs/2026-11-26-planner-context-report-design.md`

## Global Constraints

- Run everything from the Agent Brigade folder with its `.venv`: `.venv\Scripts\python.exe -m pytest -q`, `... -m ruff check .`, `... -m ruff format --check .`.
- Wording an agent sees lives in `.claude/agents/*.md`, not in Python strings.
- Every code file has unit tests. Claude Code and Jira are replaced by test doubles.
- Imports point down: `core`, then `pipeline`, then `backend`.
- Comments say what the code does, not when it was written.
- Nothing is written for one project: no Skill Matrix names or paths outside tests.
- The Planner keeps tools `Read`, `Grep`, `Glob`. `profiles.toml` limits are not changed.
- No new step that needs a person. Approve and Re-plan stay as they are.
- Do not commit, push or merge unless the person has authorized it. If they have, branch from `main` first; otherwise skip each commit step.
- `pipeline/planning/planner_prompt.py` has an uncommitted edit (`MAX_FILES_CHARS = 16_000`). Task 1 removes that line; no other uncommitted work is expected.
- Baseline on 2026-11-26: `tests/pipeline/planning`, `tests/pipeline/workspace/test_git.py` and `tests/backend/test_planning_api.py` gave 265 passed in about 5 minutes.

## File Structure

| File | Responsibility |
|---|---|
| `pipeline/planning/context_report.py` (new) | The report's shape and `check_context_report`, which runs every check |
| `pipeline/planning/context_files.py` (new) | Checks about files: guide, real paths, planned files, candidates, new files |
| `pipeline/planning/context_schema.py` (new) | Checks about the database: docs read before a migration, similar tables |
| `pipeline/planning/planner_prompt.py`, `pipeline/workspace/git.py` | Uncut prompt and file list |
| `pipeline/planning/planner_session.py`, `planner.py` | Run the check, retry, save the report |
| `.claude/agents/planner.md` | Reading order and report format |
| `pipeline/planning/plan_view.py` | Report in the text view |
| `frontend/js/components/plan-view.js`, `plan-task.js`, `frontend/css/plan.css` | Report on the screen |

## Review Focus

1. A path written as `.\database\README.md` or `./README.md` counts as the same file as `database/README.md` or `README.md` (Task 3).
2. A malformed `tasks` value in the answer gives named problems, never a crash (Task 3).
3. A new table declared while no task creates a migration is still compared with existing tables (Task 4).
4. Commented-out, quoted and schema-qualified `CREATE TABLE` statements are read correctly (Task 4).
5. A plan saved before this change still loads, shows and can be re-planned (Task 6).

---

### Task 1: Uncut input

**Files:**
- Modify: `pipeline/planning/planner_prompt.py`, `pipeline/workspace/git.py` (`tracked_files`), `pipeline/planning/planner.py` (import and call)
- Test: `tests/pipeline/planning/test_planner_prompt.py`, `tests/pipeline/workspace/test_git.py`

**Interfaces:**
- Produces: `tracked_files(root: Path) -> str`: every tracked path, one per line, or `"(no tracked files)"`.

- [ ] **Step 1: Replace the cutting tests with these**

In `test_planner_prompt.py`, replace `test_no_docs_folder_and_long_text_are_said_plainly` and `test_a_long_idea_is_cut`:

```python
def test_no_docs_folder_is_said_and_long_text_is_kept_whole():
    long = work_item("SMT-57", "Big", description="x" * 50_000)
    text = prompt(story(long), docs_dir="")
    assert "Docs folder: (none: the project has no docs folder)" in text
    assert "x" * 50_000 in text and "cut short" not in text
    assert "(none)" in text  # nothing done


def test_a_long_idea_and_a_long_previous_plan_are_kept_whole(tmp_path):
    old = previous(tmp_path)
    old["summary"] = "s" * 50_000
    text = replan_text("x" * 50_000, old)
    assert "x" * 50_000 in text and "s" * 50_000 in text
    assert "cut short" not in text and "... (cut)" not in text


def test_an_empty_description_is_said():
    assert "(no description)" in prompt(story(work_item("SMT-57", "a", description="  ")))
```

In `test_git.py`, replace `test_tracked_files_are_listed_and_cut_with_a_note`:

```python
def test_tracked_files_are_all_listed(tmp_path):
    repo = make_repo(tmp_path / "r")
    names = [f"file_{number:04}.py" for number in range(900)]  # well past the old limit
    for name in names:
        (repo / name).write_text("x", encoding="utf-8")
    git(repo, "add", ".")
    assert g.tracked_files(repo).splitlines() == ["README.md", *names]
```

- [ ] **Step 2: Run and see them fail**

Run: `.venv\Scripts\python.exe -m pytest -q tests/pipeline/planning/test_planner_prompt.py tests/pipeline/workspace/test_git.py`
Expected: FAIL (cut text in the prompt; `tracked_files` missing argument `limit`)

- [ ] **Step 3: Remove the limits**

In `planner_prompt.py`, delete the five `MAX_*_CHARS` constants and `_cut`. Add `_said(text: str) -> str` returning the stripped text or `"(no description)"`, and use it for the story, each sub-task and the cleaned changes. `_clean` keeps removing marker lines. `_previous_plan` returns the whole JSON.
Change `tracked_files` to the signature above and call `tracked_files(root)` in `planner.py`.

- [ ] **Step 4: Run and see them pass**

Run: same command. Expected: PASS

- [ ] **Step 5: Commit (only if authorized)** — `Planner input is no longer cut`

---

### Task 2: The report's shape

**Files:**
- Create: `pipeline/planning/context_report.py`
- Test: `tests/pipeline/planning/test_context_report.py`

**Interfaces:**
- Consumes: `PlanValidationError` from `pipeline.planning.plan_fields`.
- Produces:
  - `KINDS = ("table", "code")`, `DECISIONS = ("reuse", "extend", "new")`
  - `normal_path(value: str) -> str`: backslashes to `/`, leading `./` removed.
  - `parse_report(raw: object) -> dict[str, Any]` returning `{"read": [str], "existing": [{"need", "kind", "decision", "new_name", "reason", "files": [str], "candidates": [{"path", "name", "why_not"}]}]}`. All paths pass through `normal_path`; absent `new_name` and `why_not` become `""`; text is trimmed.
  - `check_context_report(raw: object, tasks: object, root: Path) -> dict[str, Any]`: in this task, returns `parse_report(raw)`.

- [ ] **Step 1: Write the failing tests**

```python
import copy

import pytest

from pipeline.planning.context_report import parse_report
from pipeline.planning.plan_fields import PlanValidationError

CANDIDATE = {"path": "db/ddl.sql", "name": "training_batches", "why_not": "No course link."}
ENTRY = {
    "need": "course batches", "kind": "table", "decision": "new", "new_name": "course_batches",
    "reason": "Batches of a course.", "files": ["db/migrations/002.sql"], "candidates": [CANDIDATE],
}
REPORT = {"read": [".\\CLAUDE.md", "./db/ddl.sql"], "existing": [ENTRY]}


def with_entry(**changes):
    report = copy.deepcopy(REPORT)
    report["existing"][0].update(changes)
    return report


def test_a_good_report_is_returned_with_plain_paths():
    found = parse_report(REPORT)
    assert found["read"] == ["CLAUDE.md", "db/ddl.sql"]
    assert found["existing"][0] == ENTRY


@pytest.mark.parametrize(
    "raw, problem",
    [
        (None, "context_report is missing"),
        ({"existing": []}, "context_report.read"),
        ({"read": ["CLAUDE.md"]}, "context_report.existing"),
        (with_entry(need=" "), "need"),
        (with_entry(reason=""), "reason"),
        (with_entry(kind="screen"), "kind must be one of: table, code"),
        (with_entry(decision="copy"), "decision must be one of: reuse, extend, new"),
        (with_entry(new_name=""), "new_name"),
        (with_entry(files=[]), "files"),
        (with_entry(decision="extend", files=[]), "files"),
        (with_entry(decision="reuse", candidates=[]), "candidates"),
        (with_entry(candidates=[{**CANDIDATE, "why_not": ""}]), "why_not"),
        (with_entry(candidates=[{"path": "db/ddl.sql"}]), "name"),
    ],
)
def test_a_broken_report_names_the_field(raw, problem):
    with pytest.raises(PlanValidationError, match=problem):
        parse_report(raw)


def test_reuse_may_cover_no_file_and_need_no_why_not():
    entry = with_entry(
        decision="reuse", new_name=None, files=[], candidates=[{**CANDIDATE, "why_not": None}]
    )
    assert parse_report(entry)["existing"][0]["files"] == []


def test_new_may_have_no_candidate():
    assert parse_report(with_entry(candidates=[]))["existing"][0]["candidates"] == []


def test_every_broken_field_is_named_at_once():
    with pytest.raises(PlanValidationError) as caught:
        parse_report(with_entry(need="", reason=""))
    assert "need" in str(caught.value) and "reason" in str(caught.value)
```

- [ ] **Step 2: Run and see them fail**

Run: `.venv\Scripts\python.exe -m pytest -q tests/pipeline/planning/test_context_report.py`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement the three functions and two constants** in `context_report.py`. Collect every problem and raise one `PlanValidationError` joined by spaces; label entries `context_report.existing[N]`. Keep each function within the complexity limit of 12.

- [ ] **Step 4: Run and see them pass.** Expected: PASS

- [ ] **Step 5: Commit (only if authorized)** — `Add the Planner's context report shape`

---

### Task 3: File checks (spec checks 2, 3, 4, 6, 8)

**Files:**
- Create: `pipeline/planning/context_files.py`
- Modify: `pipeline/planning/context_report.py` (`check_context_report`)
- Test: `tests/pipeline/planning/test_context_files.py`

**Interfaces:**
- Consumes: the parsed report; `normal_path`; `relative_path` from `plan_fields`.
- Produces, in `context_files.py`:
  - `task_paths(tasks: object, name: str) -> list[str]`: normalized paths from every task's `"files"` or `"read_first"` (the latter under `"context"`); anything malformed is skipped; no duplicates.
  - `read_problems(report, root: Path) -> list[str]` (checks 2, 3)
  - `planned_problems(report, tasks, root: Path) -> list[str]` (check 4)
  - `candidate_problems(report, root: Path) -> list[str]` (check 6)
  - `uncovered_problems(report, tasks, root: Path) -> list[str]` (check 8)
- `check_context_report` parses, concatenates all problem lists and raises one `PlanValidationError`, else returns the parsed report.

Rules:
- A path is refused (check 3) if `relative_path` rejects it, it resolves outside `root`, it is not a file, its name is `.env` or starts `.env.`, or any part is `.agent-brigade`.
- Check 4 covers existing files only; folders, missing files and the secret names above are skipped.
- Check 6 compares `name` ignoring case; read with `errors="replace"`.
- Check 8 covers task files that do not exist yet. Excluded: names ending `.md`; any folder named `tests`, `test` or `__tests__`; names starting `test_`; stems ending `_test`; names containing `.test.` or `.spec.`.
- An entry's `files` need not appear in a task.

- [ ] **Step 1: Write the failing tests**

```python
import pytest

from pipeline.planning.context_report import check_context_report
from pipeline.planning.plan_fields import PlanValidationError


def project(tmp_path):
    for name, text in {
        "CLAUDE.md": "guide", "database/README.md": "tables", "app/batches.py": "def open_batch(): ...",
        ".env": "SECRET=1",
    }.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return tmp_path


def report(read=("CLAUDE.md",), existing=()):
    return {"read": list(read), "existing": list(existing)}


def entry(**more):
    return {
        "need": "batches", "kind": "code", "decision": "extend", "reason": "Same idea.",
        "files": ["app/batches.py"],
        "candidates": [{"path": "app/batches.py", "name": "open_batch"}], **more,
    }


def task(files=(), read_first=()):
    return {"files": list(files), "context": {"read_first": list(read_first)}}


def refused(tmp_path, the_report, tasks=()):
    with pytest.raises(PlanValidationError) as caught:
        check_context_report(the_report, list(tasks), project(tmp_path))
    return str(caught.value)


def test_a_report_that_covers_the_plan_passes(tmp_path):
    good = report(["CLAUDE.md", "app/batches.py"], [entry()])
    tasks = [task(["app/batches.py"], ["CLAUDE.md"])]
    assert check_context_report(good, tasks, project(tmp_path))["read"] == good["read"]


def test_the_guide_must_be_read(tmp_path):
    assert "CLAUDE.md is not in context_report.read" in refused(tmp_path, report(["database/README.md"]))


@pytest.mark.parametrize("bad", ["nope.py", "../outside.py", "/etc/passwd", ".env", "app", ".agent-brigade/x"])
def test_a_read_path_must_be_a_real_project_file(tmp_path, bad):
    assert bad in refused(tmp_path, report(["CLAUDE.md", bad]))


@pytest.mark.parametrize("where", ["files", "read_first"])
def test_an_existing_planned_file_must_be_read(tmp_path, where):
    found = refused(tmp_path, report(), [task(**{where: ["database/README.md"]})])
    assert "database/README.md" in found and "not in context_report.read" in found


def test_other_spellings_of_a_path_are_the_same_file(tmp_path):
    good = report([".\\CLAUDE.md", "./database/README.md"])
    tasks = [task(["database\\README.md"], ["./CLAUDE.md"])]
    check_context_report(good, tasks, project(tmp_path))


def test_missing_and_secret_planned_files_are_not_demanded(tmp_path):
    check_context_report(report(), [task(read_first=["not/yet.md", ".env", "app"])], project(tmp_path))


def test_a_candidate_must_be_read_and_hold_its_name(tmp_path):
    unread = refused(tmp_path, report(existing=[entry()]))
    assert "app/batches.py" in unread
    wrong = entry(candidates=[{"path": "app/batches.py", "name": "close_batch"}])
    assert "does not contain close_batch" in refused(
        tmp_path, report(["CLAUDE.md", "app/batches.py"], [wrong])
    )


def test_a_new_code_file_must_be_explained(tmp_path):
    found = refused(tmp_path, report(), [task(["app/courses.py", "database/migrations/001.sql"])])
    assert "app/courses.py" in found and "database/migrations/001.sql" in found
    assert "no entry" in found


@pytest.mark.parametrize(
    "excluded",
    ["docs/new.md", "tests/a.py", "web/__tests__/a.js", "test_a.py", "a_test.go", "web/a.spec.ts"],
)
def test_new_tests_and_docs_need_no_entry(tmp_path, excluded):
    check_context_report(report(), [task([excluded])], project(tmp_path))


@pytest.mark.parametrize("tasks", [None, "x", [None, "y", {"files": "z", "context": []}]])
def test_malformed_tasks_do_not_crash_the_check(tmp_path, tasks):
    check_context_report(report(), tasks, project(tmp_path))
```

- [ ] **Step 2: Run and see them fail**

Run: `.venv\Scripts\python.exe -m pytest -q tests/pipeline/planning/test_context_files.py`
Expected: FAIL (every refusal test: nothing is raised yet)

- [ ] **Step 3: Implement the five functions** and extend `check_context_report`. Messages contain the path and the phrases the tests match, and say what to do.

- [ ] **Step 4: Run both context test files.** Expected: PASS

- [ ] **Step 5: Commit (only if authorized)** — `Check the files behind the context report`

---

### Task 4: Database checks (spec checks 5, 7)

**Files:**
- Create: `pipeline/planning/context_schema.py`
- Modify: `pipeline/planning/context_report.py`
- Test: `tests/pipeline/planning/test_context_schema.py`

**Interfaces:**
- Consumes: `task_paths`; `tracked_files(root)` from `pipeline.workspace.git`.
- Produces:
  - `table_names(sql: str) -> list[str]`: names from `CREATE TABLE` statements, schema and quotes removed, `--` comments ignored, `TEMP`/`UNLOGGED` and `IF NOT EXISTS` accepted.
  - `words(name: str) -> set[str]`: lower-case words split on `_` and capital letters, after dropping any schema.
  - `database_problems(report, tasks, root: Path) -> list[str]` (check 5)
  - `similar_table_problems(report, root: Path) -> list[str]` (check 7)
- `check_context_report` adds both lists.

Rules:
- Check 5 applies to a task file that does not exist and has a folder named `migrations` above it. Required in `read`: each existing `.md` and `.sql` file directly in the folder that holds `migrations/`. `existing` must not be empty.
- Check 7 reads the tracked `.sql` files inside any `migrations` folder and directly beside one, whether or not the plan creates a migration. It applies to `kind: table`, `decision: new`. Refuse an existing name (ignoring case). Otherwise each table sharing a word must be a candidate `name` (schema ignored) with a `why_not`.

- [ ] **Step 1: Write the failing tests**

```python
import pytest

from pipeline.planning.context_report import check_context_report
from pipeline.planning.context_schema import table_names, words
from pipeline.planning.plan_fields import PlanValidationError
from tests.pipeline.workspace.repo import git, make_repo

DDL = """
-- CREATE TABLE ghost_batches (id int);
CREATE TABLE app.training_batches ( id int );
create table if not exists app."CourseLessons" ( id int );
CREATE TABLE app.employee ( id int );
"""


def project(tmp_path):
    repo = make_repo(tmp_path / "p")
    for name, text in {
        "CLAUDE.md": "guide", "database/README.md": "tables", "database/ddl.sql": DDL,
        "database/migrations/001.sql": "CREATE TABLE app.courses (id int);",
    }.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text, encoding="utf-8")
    git(repo, "add", ".")
    return repo


READ = ["CLAUDE.md", "database/README.md", "database/ddl.sql"]
MIGRATION = "database/migrations/002.sql"


def candidate(name, why_not="Not a course."):
    return {"path": "database/ddl.sql", "name": name, "why_not": why_not}


def entry(*candidates, new_name="course_batches", files=(MIGRATION,)):
    return {
        "need": "course batches", "kind": "table", "decision": "new", "new_name": new_name,
        "reason": "r", "files": list(files), "candidates": list(candidates),
    }


def run(repo, entries, read=READ, files=(MIGRATION,)):
    tasks = [{"files": list(files), "context": {"read_first": []}}]
    return check_context_report({"read": list(read), "existing": entries}, tasks, repo)


def test_table_names_skip_comments_and_drop_schema_and_quotes():
    assert table_names(DDL) == ["training_batches", "CourseLessons", "employee"]


def test_words_split_on_underscores_and_capitals():
    assert words("app.course_batches") == {"course", "batches"}
    assert words("CourseLessons") == {"course", "lessons"}


def test_the_sm_12_case_is_refused(tmp_path):
    with pytest.raises(PlanValidationError) as caught:
        run(project(tmp_path), [entry()])
    found = str(caught.value)
    assert "course_batches: say why training_batches cannot be used" in found
    assert "CourseLessons" in found
    assert "ghost_batches" not in found and "employee" not in found


def test_every_similar_table_answered_passes(tmp_path):
    run(project(tmp_path), [entry(candidate("training_batches"), candidate("CourseLessons"))])


def test_an_existing_table_cannot_be_new(tmp_path):
    with pytest.raises(PlanValidationError, match="training_batches already exists"):
        run(project(tmp_path), [entry(new_name="Training_Batches")])


def test_a_new_table_without_a_migration_is_still_compared(tmp_path):
    repo = project(tmp_path)
    with pytest.raises(PlanValidationError, match="training_batches"):
        run(repo, [entry(files=["database/README.md"])], files=["database/README.md"])


def test_the_database_docs_must_be_read_before_a_migration(tmp_path):
    lone = entry(new_name="invoice", files=[MIGRATION])
    with pytest.raises(PlanValidationError) as caught:
        run(project(tmp_path), [lone], read=["CLAUDE.md"])
    assert "database/README.md" in str(caught.value) and "database/ddl.sql" in str(caught.value)


def test_a_migration_needs_an_entry(tmp_path):
    with pytest.raises(PlanValidationError, match="existing is empty"):
        run(project(tmp_path), [])
```

- [ ] **Step 2: Run and see them fail**

Run: `.venv\Scripts\python.exe -m pytest -q tests/pipeline/planning/test_context_schema.py`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement the four functions** and add both lists to `check_context_report`. Table pattern, applied after removing `--` comments:

```python
_TABLE = re.compile(
    r"\bCREATE\s+(?:(?:GLOBAL|LOCAL|TEMP|TEMPORARY|UNLOGGED)\s+)*TABLE\s+"
    r'(?:IF\s+NOT\s+EXISTS\s+)?([\w."`\[\]]+)',
    re.IGNORECASE,
)
```

`tracked_files` needs a Git repository and the folders in `test_context_files.py` are not one, so call it only when an entry has `kind: table` and `decision: new`.

- [ ] **Step 4: Run the three context test files.** Expected: PASS

- [ ] **Step 5: Commit (only if authorized)** — `Check new tables against existing ones`

---

### Task 5: Put the report into planning

The Python check and the `planner.md` wording ship together: either alone makes every real planning run fail or goes unused.

**Files:**
- Modify: `pipeline/planning/planner_session.py`, `pipeline/planning/planner.py` (`plan_record`), `pipeline/planning/planner_prompt.py` (`_previous_plan`), `.claude/agents/planner.md`
- Test: `tests/pipeline/planning/story_samples.py`, `test_planner.py`, `test_planner_prompt.py`, `test_planning_cli.py`, `test_replan.py`, `tests/backend/test_planning_api.py`

**Interfaces:**
- Consumes: `check_context_report(raw, tasks, root)`.
- Produces: `checked_answer(...)` also returns `"context_report"`; `plan.json` holds `"context_report"`; `FIX_ROUNDS = 2`; final error `The Planner's answer was refused 3 times: <problems>` (number from `FIX_ROUNDS + 1`).

- [ ] **Step 1: Give the sample answer a report.** In `story_samples.py`, add to `ANSWER`:

```python
    "context_report": {
        "read": ["CLAUDE.md", "README.md"],
        "existing": [
            {
                "need": "skills export",
                "kind": "code",
                "decision": "new",
                "new_name": "skills export",
                "reason": "Nothing exports skills yet.",
                "files": ["backend/export/csv.py", "backend/api/export.py"],
                "candidates": [],
            }
        ],
    },
```

- [ ] **Step 2: Write and update the tests**

New in `test_planner.py`:

```python
def test_the_context_report_is_saved_with_the_plan(tmp_path):
    result, _, repo = planned(tmp_path)
    assert load_plan(repo, result.run_id)["context_report"] == ANSWER["context_report"]


def test_a_gap_in_the_report_is_sent_back_then_fixed(tmp_path):
    no_report = json.dumps({k: v for k, v in ANSWER.items() if k != "context_report"})
    result, fake, _ = planned(tmp_path, no_report, GOOD)
    assert "context_report is missing" in fake.requests[1].prompt
    assert result.record["planner"]["rounds"] == 2


def test_task_and_report_problems_go_back_in_one_message(tmp_path):
    both = {**answer(SMT_57={"complexity": "huge"}), "context_report": None}
    _, fake, _ = planned(tmp_path, json.dumps(both), GOOD)
    sent = fake.requests[1].prompt
    assert "complexity must be one of" in sent and "context_report is missing" in sent


def test_the_third_answer_may_still_be_accepted(tmp_path):
    result, _, _ = planned(tmp_path, "no", "no", GOOD)
    assert result.record["planner"]["rounds"] == 3
```

New in `test_planner_prompt.py`:

```python
def test_a_replan_shows_the_earlier_context_report(tmp_path):
    text = replan_text("Reuse it.", previous(tmp_path))
    assert '"context_report"' in text and '"need": "skills export"' in text
```

Existing tests that expect two refusals need three bad answers and the new wording:
- `test_planner.py`: rename `..._refused_twice_...` to `..._refused_three_times_...`; pass `bad` three times; match `"refused 3 times"`.
- `test_replan.py::test_a_refused_replan_leaves_the_old_plan_waiting`: `planner(tmp_path, GOOD, "no", "no", "no")`; same match.
- `test_planning_cli.py::test_plan_reports_a_refused_plan` and `test_planning_api.py::test_a_refused_plan_fails_the_run_with_the_reason`: three `"no"`; same wording.

- [ ] **Step 3: Run and see them fail**

Run: `.venv\Scripts\python.exe -m pytest -q tests/pipeline/planning tests/backend/test_planning_api.py`
Expected: FAIL (no `context_report` saved; refusal wording)

- [ ] **Step 4: Wire the check**
- `checked_answer`: a third `try` calling `check_context_report(answer.get("context_report"), answer.get("tasks"), root)`.
- `ask_planner`: `FIX_ROUNDS = 2`, the new error wording; update the module docstring's "sent back once".
- `plan_record`: add `"context_report": checked["context_report"]`.
- `_previous_plan`: include `record["context_report"]` under the same key when the record has one.

- [ ] **Step 5: Change `planner.md`**

Replace the section "## How to read the project" (up to "## The project's commands") with:

```markdown
## How to read the project

Read in this order. Do not skip a step to save turns.
1. The whole of the project's CLAUDE.md: its structure, commands and rules.
2. The docs it points to that relate to the story, including its database docs when data is involved. Look for features that already do the same thing under another name.
3. The code and tables those docs connect to. Trace how they work: what calls what, and which tables are read and written.
4. The files the sub-tasks touch.

The tracked file list at the end of the message is complete. A search finds text, not meaning, so also read the docs.
- Open every search match that is omitted or cut short. Read a large file in parts.
- Never say something does not exist unless you searched for that exact thing and read the matches.

Before proposing anything new, decide in this order: reuse what exists, extend it, or create new. If only a destructive change would work, follow the project's rule for it and say so in `summary`, so the person reviewing the plan decides.

Give direction, not code: name the files and what changes in each. Do not write the code.

## The context report

`context_report` shows what you read and what you decided. Brigade checks it and sends the answer back when something is missing. A person reads it before approving the plan.

- **read**: every project file you opened, as paths relative to the project folder. List only files you really opened. It must hold CLAUDE.md, every existing file named in any task's `files` or `context.read_first`, and every candidate's file. When a task creates a migration, it must also hold every .md and .sql file in the folder that holds `migrations/`.
- **existing**: one entry for each thing the story needs. Every new file a task creates, other than tests and Markdown docs, is listed in the `files` of an entry. A plan with a migration has at least one entry.
  - **need**: what the story needs, in a few words.
  - **kind**: `table` for a database table, otherwise `code`.
  - **decision**: `reuse`, `extend` or `new`.
  - **new_name**: for `new`, the name of what you create. For a table, its exact name.
  - **reason**: why this decision.
  - **files**: the task files this decision covers. May be empty for `reuse`.
  - **candidates**: what already exists that is closest: `path`, `name` as written in that file, and for `new` a `why_not`. `reuse` and `extend` need at least one. For `new`, give an empty list only when nothing is similar, and say so in `reason`. A new table must answer for every existing table that shares a word with its name.
```

In "## Answer", add after the `tasks` array, inside the JSON object:

```json
  "context_report": {
    "read": ["CLAUDE.md", "docs/data.md", "app/exports.py"],
    "existing": [
      {
        "need": "what the story needs",
        "kind": "code",
        "decision": "extend",
        "new_name": "",
        "reason": "why",
        "files": ["app/exports.py"],
        "candidates": [{"path": "app/exports.py", "name": "export_rows", "why_not": ""}]
      }
    ]
  }
```

- [ ] **Step 6: Run and see them pass.** Same command as Step 3. Expected: PASS

- [ ] **Step 7: Commit (only if authorized)** — `Planner reports what it reuses; Brigade checks it`

---

### Task 6: The text view and older plans

**Files:**
- Modify: `pipeline/planning/plan_view.py`
- Test: `tests/pipeline/planning/test_plan_view.py`, `test_replan.py`

**Interfaces:**
- Consumes: `record.get("context_report")` as saved by Task 5.
- Produces: a block between the header and the tasks. Decision labels: `REUSE`, `EXTEND`, `CREATE NEW`.

- [ ] **Step 1: Write the failing tests**

In `test_plan_view.py`:

```python
def test_the_context_report_comes_before_the_tasks(tmp_path):
    result, _, _ = planned(tmp_path)
    record = {**result.record, "context_report": {"read": ["CLAUDE.md", "db/ddl.sql"], "existing": [
        {"need": "course batches", "kind": "table", "decision": "new",
         "new_name": "course_batches", "reason": "Course only.", "files": ["db/002.sql"],
         "candidates": [{"path": "db/ddl.sql", "name": "training_batches",
                         "why_not": "No course link."}]}]}}
    text = format_plan(record, "p")
    assert (
        "Context report:\n"
        "  Files read:  CLAUDE.md, db/ddl.sql\n"
        "  course batches  [CREATE NEW]\n"
        "      New:      course_batches\n"
        "      Reason:   Course only.\n"
        "      Existing: training_batches (db/ddl.sql)\n"
        "      Why not:  No course link.\n"
        "      Files:    db/002.sql\n"
    ) in text
    assert text.index("Context report:") < text.index("Tasks (3)")


def test_a_plan_saved_without_a_report_shows_none(tmp_path):
    result, _, _ = planned(tmp_path)
    record = {k: v for k, v in result.record.items() if k != "context_report"}
    text = format_plan(record, "p")
    assert "Context report" not in text and "Tasks (3)" in text
```

In `test_replan.py`:

```python
def test_a_plan_saved_without_a_report_loads_and_can_be_replanned(tmp_path):
    repo, settings, fake, first = first_plan(tmp_path)
    stored = json.loads(first.path.read_text(encoding="utf-8"))
    del stored["context_report"]
    first.path.write_text(json.dumps(stored), encoding="utf-8")
    assert "context_report" not in load_plan(repo, first.run_id)
    second = replan_story(story(), settings, fake, first.run_id, "Docs first.")
    assert '"context_report"' not in fake.requests[-1].prompt.split("## Your previous plan")[1].split(
        "## Changes asked for"
    )[0]
    assert second.record["context_report"]["read"]
```

- [ ] **Step 2: Run and see the first fail** (the other two should already pass)

Run: `.venv\Scripts\python.exe -m pytest -q tests/pipeline/planning/test_plan_view.py tests/pipeline/planning/test_replan.py`

- [ ] **Step 3: Add `_context_lines(record: dict[str, Any]) -> list[str]`** and call it in `format_plan` after `_header`. Omit `New:` when empty, `Why not:` when empty, and `Files:` when there are none; an entry with several candidates repeats `Existing:` and `Why not:`.

- [ ] **Step 4: Run and see them pass.** Expected: PASS

- [ ] **Step 5: Commit (only if authorized)** — `Show the context report in the text view`

---

### Task 7: The Planning screen

**Files:**
- Modify: `frontend/js/components/plan-task.js`, `frontend/js/components/plan-view.js`, `frontend/css/plan.css`
- Test: by hand in a browser (the project has no JavaScript tests)

**Interfaces:**
- Consumes: `plan.context_report`.
- Produces: `Brigade.planTask.badges(paths)` exported; `contextReport(plan)` in `plan-view.js` returning a `section.pl-context`, or `null` without a report.

- [ ] **Step 1: Export `badges`** from `plan-task.js` beside `render` and `row`.

- [ ] **Step 2: Add `contextReport(plan)`** and append it between `header(plan, run)` and the tasks title. Content, in order:
  - title `Context report`
  - `row("Files read", badges(report.read))`
  - one card per entry: `need`, a decision tag (`REUSE`, `EXTEND`, `CREATE NEW`), then rows `New`, `Reason`, `Existing` as `name (path)`, `Why not`, `Files` as badges; empty rows are left out
  - all text through `el(tag, class, text)` or `row`; never `innerHTML`

- [ ] **Step 3: Style it** in `plan.css`: `.pl-context` like `.pl-tail` with a solid `var(--line)` border, entry cards like `.pl-task`, `.pl-decision` shaped like `.pl-new`.

- [ ] **Step 4: Check in a browser**

Run: `.venv\Scripts\python.exe -m uvicorn backend.main:create_app --factory --port 8000`
Open `http://localhost:8000`, go to the Planning tab, and in the browser console append a sample:

```javascript
document.querySelector(".pl-plan, body").prepend(Brigade.planView.render({ run_as: {}, plan: {
  source: { key: "SM-12" }, issue: { title: "Sample" }, tasks: [],
  config: { run_id: "x", branch: "b", base_ref: "main", base_commit: "abc", budget_usd: null },
  context_report: { read: ["CLAUDE.md"], existing: [{ need: "course batches", kind: "table",
    decision: "new", new_name: "course_batches", reason: "<b>not bold</b>", files: ["db/002.sql"],
    candidates: [{ path: "db/ddl.sql", name: "training_batches", why_not: "No course link." }] }] } } }));
```

Expected: the section sits above "Tasks (0)"; the tag reads CREATE NEW; `<b>not bold</b>` appears as plain text; nothing overflows in a narrow window; a saved plan without a report shows no section; no console errors. If the Planning tab cannot be reached, report that the screen was not checked.

- [ ] **Step 5: Commit (only if authorized)** — `Show the context report on the Planning screen`

---

### Task 8: Documentation and full verification

**Files:**
- Modify: `docs/technical-document.md` (the Planner row in section 9, the `plan.json` row in section 11.1)

- [ ] **Step 1: Update both rows.** Planner "Produces" adds: `a context report (files read; what is reused, extended or created, and why), checked by code`. `plan.json` adds: `It holds the Planner's context report.` Its "Reads" column stays accurate: `The story and sub-tasks, the complete tracked file list, CLAUDE.md, the related docs and the connected code`.

- [ ] **Step 2: Run the whole suite** (allow over 5 minutes; run it in the background)

Run: `.venv\Scripts\python.exe -m pytest -q`
Expected: all pass. Report the exact counts.

- [ ] **Step 3: Lint and format**

Run: `.venv\Scripts\python.exe -m ruff check .` and `.venv\Scripts\python.exe -m ruff format --check .`
Expected: no errors. Format only files this plan touched.

- [ ] **Step 4: Update the project graph**

Run: `graphify update .`
Expected: success. `graphify` was not found on the PATH on 2026-11-26; if it still is not, report that the graph was not updated.

- [ ] **Step 5: Report** changed files, commands run, results, what was not checked, and that no real planning run was made. A real run costs money, so ask before making one; re-planning SM-16 or planning a new story is the way to see the checks work.

- [ ] **Step 6: Commit (only if authorized)** — `Document the Planner's context report`
