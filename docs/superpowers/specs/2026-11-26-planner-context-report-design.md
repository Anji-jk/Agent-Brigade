# Design: the Planner reports what it read and reuses, and Brigade checks it (plan B)

Date: 2026-11-26. Status: superseded by `2026-11-26-planner-main-brain-design.md`. Do not build.

## Why

Planning story SM-12 of Skill Matrix, the Planner proposed a new table `course_batches` and said
no batch tables existed. `training_batches` already existed. From the run's transcript:

- A search matched the `training_batches` definition, but the result showed only line numbers
  (`[Omitted long matching line]`). The Planner did not open the file.
- The Planner never read the database README, the ER diagram or the training feature's README.
- The tracked file list in its prompt was cut at 8,000 characters, which dropped 207 of 402
  files, among them the whole training feature folder.
- The checks on its answer look at the form of the plan only, so the plan passed.

The transcript holds no reasoning text, so why the Planner skipped these is not known.

## Goals

- The Planner gets its input uncut.
- It reads in a set order: the project's `CLAUDE.md`, then the related docs, then the connected
  code and tables.
- The plan says what it will reuse, extend or create, and why.
- Brigade checks that report in code and sends gaps back without a person.
- A person reviewing a plan sees the report and can re-plan.

## Non-goals

- Checking the report against the files the Planner actually opened (approach C).
- Judging whether a reason is correct. That stays with plan review.
- Changing plan approval, Re-plan or Approve.
- Changing the Builder, Tester, Reviewer or Documenter.
- Changing the Skill Matrix project, including its existing `course_batches` table and code.

## Anti-goals

- A new step that needs a person.
- Rules written for one project. Brigade must keep working on any project.

## Constraints

From Agent Brigade's `CLAUDE.md`: wording an agent sees lives in `.claude/agents/*.md`; every
code file has unit tests, with Claude Code and Jira replaced by test doubles; imports point down
(`core`, `pipeline`, `backend`); the frontend is plain JavaScript with no build step.

The Planner stays read-only (Read, Grep, Glob). Its limits in `profiles.toml` ($5, 100 turns,
1800 seconds) stay as they are.

## Approaches

| Approach | What it does | Trade-off |
|---|---|---|
| A. Instructions only | Ordered reading steps in `planner.md` | Smallest. Nothing notices a skipped step. |
| **B. Report and check (chosen)** | A, plus a context report that code checks | Automatic and visible in review. The report is self-reported. |
| C. Verify reads | B, plus compare the report with the run's tool calls | Proves files were opened. More code. |

B was chosen by the person who owns this change. C was recommended and can be added on top of B
later, because it checks the same `read` list.

## Design

### 1. Uncut input

- `planner_prompt.py`: remove `MAX_STORY_CHARS`, `MAX_ITEM_CHARS`, `MAX_FILES_CHARS`,
  `MAX_PREVIOUS_CHARS`, `MAX_CHANGES_CHARS` and `_cut`. An empty description still shows
  "(no description)". Removing lines that imitate Brigade's markers stays.
- `workspace/git.py`: `tracked_files` lists every tracked file. `planner.py` is its caller.
- There is an uncommitted edit raising `MAX_FILES_CHARS` to 16,000. This design replaces it.

The prompt is passed on stdin, so the command line puts no limit on it.

### 2. Reading order (`.claude/agents/planner.md`)

Replace "Read in this order, and only as much as you need" with:

1. Read the whole of the project's `CLAUDE.md`.
2. Read the docs it points to that relate to the story. Include features that do the same thing
   under another name.
3. Follow those docs to the connected code and tables, and trace how they work.
4. Before proposing anything new, decide in this order: reuse, extend, create new.

Also:

- Open every search match that is omitted or cut short. Read a large file in parts.
- Do not say something does not exist without searching for it and reading the matches.
- If only a destructive change would work, follow the project's rule on it and say so in
  `summary`, so the reviewer decides.

The answer format gains `context_report`.

### 3. The context report

```json
"context_report": {
  "read": ["CLAUDE.md", "database/README.md", "database/ddl_v2.sql"],
  "existing": [
    {
      "need": "course batches",
      "kind": "table",
      "decision": "new",
      "new_name": "course_batches",
      "reason": "why this decision",
      "files": ["database/migrations/002_add_course_batches.sql"],
      "candidates": [
        {"path": "database/ddl_v2.sql", "name": "training_batches", "why_not": "..."}
      ]
    }
  ]
}
```

| Field | Rule |
|---|---|
| `read` | Project paths the Planner opened |
| `need` | What the story needs, in a few words |
| `kind` | `table` or `code` |
| `decision` | `reuse`, `extend` or `new` |
| `new_name` | Required when `decision` is `new` |
| `reason` | Always required |
| `files` | Task files this decision covers; may be empty for `reuse` |
| `candidates` | At least one for `reuse` and `extend`. For `new`, each needs `why_not`; the list may be empty only if nothing similar exists, and `reason` says so |

An example report is illustrative; `why_not` and `reason` are the Planner's own words.

### 4. The checks (new file `pipeline/planning/context_report.py`)

`check_context_report(raw, tasks, root)` returns the normalized report, or raises
`PlanValidationError` naming every problem at once.

| # | Check | Rejected when |
|---|---|---|
| 1 | Shape | The report is missing or breaks a field rule above |
| 2 | Project guide | `CLAUDE.md` is not in `read` |
| 3 | Real paths | A path is outside the project, missing, a `.env` file or under `.agent-brigade/`. Applies to `read` and candidate paths |
| 4 | Planned files | An existing file in a task's `files` or `context.read_first` is not in `read` |
| 5 | Database reading | A task creates a file under a `migrations/` folder, and a `.md` or `.sql` file directly in that folder's parent is not in `read`, or `existing` is empty |
| 6 | Real candidates | A candidate's path is not in `read`, or the file does not contain its `name` |
| 7 | Similar tables | For `kind: table` and `decision: new`: the name already exists, or an existing table shares a word with it and is not a candidate with `why_not` |
| 8 | New items explained | A task creates a file that no entry's `files` lists. Tests and Markdown docs are excluded |

For check 7, table names come from `CREATE TABLE` statements in the `.sql` files in the
`migrations/` folder and its parent. Names are split into words on underscores and capital
letters, and words are compared exactly, ignoring case.

For SM-12, `course_batches` would have to answer for `training_batches`, `course_lessons` and
`course_quizzes`.

### 5. Where the checks run

`checked_answer` in `planner_session.py` gains a third check beside the task and command checks,
so all problems go back to the Planner in one message. `FIX_ROUNDS` goes from 1 to 2; the final
error message says how many answers were refused. If the last answer is refused, no plan is
saved.

`plan_record` in `planner.py` stores `context_report` in `plan.json`. On a re-plan,
`_previous_plan` includes the earlier report. Plans saved before this change have no report and
must still load.

### 6. What a person sees

Planning screen (`frontend/js/components/plan-view.js`, styles in `frontend/css/plan.css`): a
"Context report" section between the plan header and the tasks.

```
Context report
  Files read:  CLAUDE.md, database/README.md, ...
  ┌ course batches                                  [CREATE NEW]
  │ New:       course_batches
  │ Reason:    ...
  │ Existing:  training_batches (database/ddl_v2.sql)
  │ Why not:   ...
  └ Files:     database/migrations/002_add_course_batches.sql
```

- Reuse the screen's existing rows and file badges.
- Show report text as text, never as HTML.
- Hide the section when a plan has no report.
- No new buttons and no API change: the API already sends the whole of `plan.json`.
- A refused plan shows its reason through the existing failed-run message.

The text view (`pipeline/planning/plan_view.py`) shows the same information.

### 7. Documentation

Update the Planner row and the `plan.json` description in `docs/technical-document.md`.

## Testing

- New tests for `context_report.py`: each check passing and failing, including SM-12's case, a
  new `course_batches` with `training_batches` left out.
- Update `test_planner_prompt.py` and `test_git.py`, which expect cutting.
- Update the sample Planner answer and its project so it passes the checks, and the tests that
  expect "refused twice" (`test_planner.py`, `test_planning_cli.py`, `test_replan.py`).
- Tests for the report in `plan.json`, in a re-plan prompt, in the text view and in loading an
  older plan.
- No JavaScript test setup was found, so the screen is checked by hand in a browser.
- `python -m pytest -q`, `python -m ruff check .`, `python -m ruff format --check .`, then
  `graphify update .`.

## Done when

- A planning prompt holds the full story, sub-tasks and file list.
- An answer breaking any check is sent back with that problem named.
- A valid plan shows its report on the Planning screen, and Re-plan works from it.
- The tests and lint above pass.

## Known limits

- `read` is self-reported: a file can be listed without being opened.
- A reason can be wrong. Only plan review catches that.
- Check 7 compares words. It does not connect `course_nominations` with `employee_trainings`,
  or `batch` with `batches`. A common word such as `course` makes the Planner answer for several
  unrelated tables.
- A new table inside a listed migration is checked only if the Planner names it.
- No check requires a related feature doc, such as the training README, unless a task or a
  candidate points to it. That rests on the reading order in `planner.md`.
- The reading order and checks 4 and 5 make the Planner read more, so planning costs more and
  takes longer. The SM-12 run cost $0.43 of its $5 limit before this change.
- B does not guarantee reuse. It makes the choice visible.

## Open, not part of this design

Whether Skill Matrix's `CLAUDE.md` should say that a course batch is a training batch and must
use `training_batches`. Not decided.

## Left to the builder

Function layout inside `context_report.py`, how paths are normalized before comparing, how
test files are recognized for check 8, the screen's exact styling and the wording of messages.
