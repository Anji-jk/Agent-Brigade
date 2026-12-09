# Agent Brigade: the whole workflow

This document follows one requirement from the first chat message to code on a story branch. For
every step it says what happens, what goes in, what comes out, what is checked, what is stored,
how it can fail and how it continues.

It describes what the code does. The design and the reasons behind it are in
[technical-document.md](technical-document.md). The tables are in [database.dbml](database.dbml).

## Contents

1. [The big picture](#1-the-big-picture)
2. [Words used here](#2-words-used-here)
3. [Where everything is stored](#3-where-everything-is-stored)
4. [Startup](#4-startup)
5. [Publisher: from a requirement to the tracker](#5-publisher-from-a-requirement-to-the-tracker)
6. [Planning a story](#6-planning-a-story)
7. [Start and prepare](#7-start-and-prepare)
8. [The story loop](#8-the-story-loop)
9. [One attempt: Builder, checks, Tester, Reviewer](#9-one-attempt-builder-checks-tester-reviewer)
10. [Merge](#10-merge)
11. [The documentation task](#11-the-documentation-task)
12. [After the story finishes](#12-after-the-story-finishes)
13. [Stop, retry and recovery](#13-stop-retry-and-recovery)
14. [How the tracker is kept in step](#14-how-the-tracker-is-kept-in-step)
15. [Agents and their limits](#15-agents-and-their-limits)
16. [Failure index](#16-failure-index)
17. [Known gaps](#17-known-gaps)
18. [Command line and HTTP API](#18-command-line-and-http-api)

---

## 1. The big picture

```mermaid
flowchart TD
    A[Chat a requirement] --> B[Publisher proposes a plan]
    B --> C{Person presses Confirm}
    C --> D[Epics, Stories, Sub-tasks in the tracker]
    D --> E[Sync from the tracker, pick a Story]
    E --> F[Readiness checks]
    F --> G[Planner, then Plan Reviewer]
    G --> H{Person approves the plan}
    H --> I[Start: story branch and baseline]
    I --> J[Story loop picks sub-tasks]
    J --> K[Builder]
    K --> L[Brigade checks]
    L --> M[Tester]
    M --> N[Brigade checks again]
    N --> O[Reviewer]
    O --> P{Verdict, decided by code}
    P -- failed, attempts left --> J
    P -- needs a person --> Q[Person resumes]
    Q --> J
    P -- done --> R[Commit, then merge into the story branch]
    R --> J
    R --> S[All merged: the story to In Review]
```

Three rules hold everywhere:

- **The database decides every status.** The tracker and the page only mirror it.
- **A claim never beats a measured fact.** What an agent says is checked against Git and against
  the project's own commands.
- **A person decides what leaves the machine.** Brigade writes to the tracker, but it never pushes,
  opens a pull request or merges into your base branch.

## 2. Words used here

| Word | Meaning |
| --- | --- |
| Run | One plan of one Story, and everything built from it. Id: `<STORY>-<YYYYMMDD>-<4 hex>`, for example `SM-8-20261127-3287`. |
| Task | One open Sub-task of the tracker inside a run. |
| Attempt | One try at a task. It has its own Git worktree and branch. |
| Story branch | `agent/<run_id>`. Passing attempts are merged here. |
| Attempt branch | `agent-attempt/<run_id>/<KEY>-<n>`. |
| Baseline | The project's own checks, run once before any agent touches the code. |
| Verify lines | The commands the plan lists to check one task. |
| Project checks | The commands the plan lists for the whole project. |
| Story loop | The separate process that builds all tasks of a run. |

## 3. Where everything is stored

### 3.1 The central database

`<data dir>/brigade.db` (SQLite, WAL mode, foreign keys on). The data dir is
`BRIGADE_DATA_DIR`, or `~/.agent-brigade`.

| Table | Holds |
| --- | --- |
| `projects` | Each project: name, folder, base branch, tracker (`jira` or `github`), key code, GitHub Project number, and its own Jira site, status names, limits and docs folder (empty uses the shared default) |
| `tracker_items` | The copy of the tracker: key, type, parent, summary, status, when synced |
| `chat_sessions` | Publisher chats and their Claude session ids |
| `publish_records` | What was proposed, when it was confirmed, which keys were created |
| `story_runs` | One row per planning run: status, branch, plan file, error, budget, planning cost |
| `sub_tasks` | Status, dependencies, size and current stage of each task |
| `attempts` | Number, branch, worktree, outcome, reason, commit |
| `agent_runs` | Role, model, effort, turns, tokens, cost, seconds, session id, status |
| `checks` | Result and last output of every check |
| `merges` | Kind (fast-forward or real), commit, whether checks passed |
| `budget_reservations` | Defined, but nothing writes to it yet |

Every table except `projects` carries a `project_id`. Ids are readable and never reused: `PRO-1`
(project), `PUB-1` (chat), `REC-1`, `RUN-1`, `TSK-1`, `ATT-1`, `AGT-1`, `CHK-1`, `MRG-1`,
`BUD-1`; `id_counters` keeps the next numbers. The page and the API use the number alone. Item
keys such as `SMT-12` come from the tracker: its project key (Jira) or the project's key code and the issue number (GitHub).

Statuses:

- `story_runs.status`: `planning`, `waiting`, `approved`, `superseded`, `failed`
- `sub_tasks.status`: `queued`, `running`, `blocked`, `stopped`, `done`, `error`
- `attempts.outcome`: empty (running), `built`, `done`, `failed`, `needs_review`, `stopped`, `error`

### 3.2 Inside the target project

`<project>/.agent-brigade/` contains a `.gitignore` of `*`, so Git never sees it.

```
.agent-brigade/runs/<run_id>/
  plan.json                the approved plan, never overwritten
  launch.json              process id of the story loop
  loop.log                 what the loop printed
  story.lock  merge.lock   one loop per run, one merge at a time
  story.beat               heartbeat of the loop
  story-events.jsonl       what the loop did, in order
  story-report.json        how the loop ended
  jira-sync.jsonl          what was sent to the tracker
  build/prepare.json       setup and baseline results
  build/<KEY>-<n>.json     Builder report
  checks/<KEY>-<n>.json    measured checks
  test/<KEY>-<n>.json      Tester report and its measurements
  judge/<KEY>-<n>.json     verdict, reasons, feedback
  merge/<KEY>-<n>.json     merge result
  docs/                    documentation facts and reports
  attempts/<KEY>-<n>/      agent event streams, checkpoint.json, tester.before.json
  control/<KEY>.*          Stop, Cancel, Continue, extra attempts, your instruction
```

### 3.3 In the data dir

```
brigade.db
uploads/PUB-000001/                files attached in a chat
publisher/<chat>.json              what of the tracker the Publisher has been shown
publisher/<chat>.shown.json
planning/<run_id>/*.events.jsonl   Planner and Plan Reviewer streams
worktrees/<key code>/<run_id>/story    (or under BRIGADE_WORKTREE_ROOT)
worktrees/<key code>/<run_id>/<KEY>-<n>
```

A run made before projects had their own folder keeps `worktrees/<run_id>`.

Chat transcripts belong to Claude Code (`~/.claude/projects/...`). Claude Code removes old ones
after about 30 days. After that the page shows only the publish record of that chat.

## 4. Startup

```powershell
python -m uvicorn backend.main:create_app --factory --port 8000
```

1. Settings are read from `.env` by `core/settings.py`. A bad value stops the start with
   "Brigade cannot start. Fix these settings in .env".
2. The data folders and the database are created. A newer version **adds** columns. A database
   with the old number ids is converted once, after a copy is saved as `brigade-before-ids.db`.
3. Projects are added and edited on the Projects page. An older `.env` that still names a project
   folder creates the first one when there is none: its name is `BRIGADE_PROJECT_NAME`, else the
   repository name, the folder name or the key code. `.env` never overwrites a saved project.
4. **Recovery:** any run still marked `planning` is marked `failed` with "Brigade stopped while
   this run was planning. Plan the story again."
5. The API is served under `/api` and the page at `/`.

Story loops are separate processes. Restarting the server does not stop them.

## 5. Publisher: from a requirement to the tracker

![Publisher](screens/01-publisher.png)

### 5.1 Sending a message

**Goes in:** your text (up to 200,000 characters) and up to 5 files (`.txt`, `.md`, `.docx`,
`.pdf`; 10 MB and 150,000 characters each).

**Steps:**

1. Only one message or Confirm runs at a time per chat.
2. Files are read to text. Encrypted or scanned PDFs are refused. Lines that imitate Brigade's
   own markers are removed.
3. An open, unconfirmed proposal is withdrawn.
4. Brigade collects facts: which Stories are planned, which are being built, which are protected.
   If a plan file cannot be read, its Story is treated as protected.
5. Brigade reads the **whole** tracker project. It never sends a partial copy by accident.
6. The first message gets a full copy, later ones only the changes. If Claude Code compacted the
   chat, the full copy is sent again.
7. If the space is larger than `BRIGADE_PUBLISHER_JIRA_MAX_CHARS` (or the setting says
   `matched_epics`), the agent first gets the list of Epics and picks some (at most 3 rounds). If
   it is still too big, nothing is sent and you are told.

**Goes out to Claude:** your message, the files, the tracker copy, the work facts, and what the last
Confirm created. The agent's only commands are read-only:
`python -m pipeline.publisher.cli epics | epic --key | search --text`.

**Comes back:** a reply, and when it proposes work, a plan block (JSON).

**Checks on the plan block (all by code):**

- Valid JSON. Every requirement point is listed and has coverage: `covered`, `update`, `new` or
  `question`.
- At most 15 stories, 20 sub-tasks each. Summary on one line, at most 255 characters.
  Description at most 20,000 characters with "Acceptance criteria:". Labels are one word.
  Priority is valid.
- Each story ends with exactly one `Documentation:` sub-task labelled `documentation`.
- No story is updated twice.
- Against the tracker: every key exists, the Epic is an Epic of this space, no duplicate story title,
  an updated Story is not being built, the text to edit is really there, no acceptance criterion
  is lost, new criteria are accounted for, a Done sub-task is never edited, a protected item is
  changed only after asking you, and nothing the agent did not read is touched.

A plan that fails gets **one** correction round.

**Stored:** `chat_sessions`, the uploaded files, the "what was shown" files, and the proposal in
`publish_records`. A chat whose first message fails leaves nothing behind.

**Can fail:**

| Failure | What you see | What to do |
| --- | --- | --- |
| Bad file or too large | 400 with the reason | Fix the file and send again |
| Another request on this chat is running | 409 | Wait |
| The tracker or Claude Code unreachable | 502 | Send again |
| Plan still wrong after the correction | The reply explains it, nothing to confirm | Ask again, more precisely |

### 5.2 Confirm

1. There must be an open proposal and no open question.
2. The proposal is marked confirmed first, so a double click cannot publish twice.
3. The tracker is read again. If anything changed since the plan was made, or a check now fails, nothing
   is written.
4. All writes are listed first. Updates go first (new sub-tasks, sub-task edits, story edit,
   comment), then new Stories with their Sub-tasks. Each item is read again just before it is
   edited.
5. **It stops at the first failure.** Each step is reported as `done`, `not done` or `unknown`
   (a server error means the write may or may not have happened).
6. Everything written is read back and differences are listed.

**Nothing is undone or deleted.** If nothing was written, the proposal is dropped. Otherwise the
created keys and the result are stored. If it stopped halfway, look at the tracker, then send a new
message: the Publisher sees what now exists and proposes only the rest.

## 6. Planning a story

![Stories](screens/02-planning-stories.png)

### 6.1 Sync from the tracker

`POST /api/tracker/sync?project=<n>` reads the whole space of the chosen project and replaces `tracker_items` in one transaction.
A space with more than 5,000 items is refused and nothing changes. An item that is gone from the tracker
is removed, unless a run uses it: then it stays, marked "Removed from the tracker".

### 6.2 Readiness checks

`POST /api/stories/{key}/checks`. These also run again at the start of planning.

| Group | Must be true |
| --- | --- |
| Story | It has sub-tasks, at least one open; each open one has acceptance criteria; its text does not forbid the work; no "blocked by" loop |
| Checkout | It is a Git repository, the base branch exists, the folder is on it and clean |
| Project (warnings only) | `CLAUDE.md` has structure, commands and rules sections; a docs folder exists |

### 6.3 Planning

![Plan](screens/03-planning-plan.png)

`POST /api/stories/{key}/plan` answers at once (202). The work runs in the background (two
plannings at a time, one per story). A `story_runs` row is created with status `planning`.

**Goes in:** the Story read live from the tracker, its sub-tasks (at most 30 open), their links, numbered
acceptance criteria, the finished sub-tasks, and the list of tracked files.

**The Planner** is read-only (Read, Grep, Glob). It cannot read `.env` or `.agent-brigade`.

**Checks on its plan** (problems are returned together; two correction rounds):

- Every open sub-task is planned exactly once.
- The tracker's "blocked by" links are kept. A new dependency needs a reason.
- The documentation target is inside the docs folder.
- Setup and project check commands (at most 10 each) are written in `CLAUDE.md` or in a `.md`
  file it names. **Brigade never runs a command the project does not document.**
- The context report covers every sub-task and criterion. Cited files exist, contain the cited
  name, and were really opened by the agent.
- No dependency cycles or duplicates.
- A task may run in parallel only if it lists its files and they do not overlap another task's.
- The project's Git state is unchanged. If it changed, nothing is saved.

**The Plan Reviewer** then challenges the plan in a new session (one correction round for its own
answer). Its objections go back to the Planner, at most twice. The result is `agreed`,
`objections` (shown to you) or `not_reviewed`. A valid plan is never thrown away.

**Stored:** `plan.json` (source, story, config with base commit and branch, summary, commands,
tasks, skipped sub-tasks, notes, approval, context report, review, cost). The row becomes
`waiting` with cost, tokens and time, or `failed` with the error.

**Can fail:** unreadable tracker, a failed readiness check, more than 30 open sub-tasks, the agent
hitting its limit (100 turns, 30 minutes, $20 or your smaller budget), or a plan still invalid
after correction. Every one ends in a `failed` row with the reason. **To recover:** fix the cause
and press Plan again. This makes a new run.

### 6.4 Re-plan

Only for a `waiting` plan, and it needs your text saying what to change. It creates a new run; the
old one becomes `superseded`. The budget carries over unless you give a new one.

### 6.5 Approve

1. Only a `waiting` plan. Its links must still join open sub-tasks, else plan again.
2. Each new "is blocked by" link is written to the tracker, then a comment. Progress is saved after each.
3. The tracker is read back, then the run becomes `approved`. An earlier approved run of the same Story
   becomes `superseded`.

Git is not touched. **If the tracker fails halfway** (502), press Approve again: it carries on from
where it stopped.

## 7. Start and prepare

![Orchestrator](screens/04-orchestrator.png)

`POST /api/runs/{id}/start`

**Checks:** the run and its plan are approved, and it was never started.

**What happens:** the server starts a detached process
`python -m pipeline.stages loop <run_id>`, writes `launch.json` and sends its output to
`loop.log`.

**Prepare** (only when the story worktree does not exist yet):

1. The plan's base commit must still exist.
2. The story branch is created at that commit, and the story worktree.
3. Setup lines run; the first failure stops everything.
4. Project checks run once: the **baseline**. A failing line is only a warning. It tells later
   steps what was already broken.
5. Results are saved to `build/prepare.json`.

Commands run through the shell; the last 4,000 characters of output are kept; a timeout
(the project's Command timeout) kills the whole process tree.

The base commit is the one recorded **at planning time**. Commits added to your base branch later
are not in the story branch.

**Can fail:** a failed setup line, a missing base commit, an existing story branch. The reason is
in `loop.log`. See [Known gaps](#17-known-gaps) for how to get out of a failed setup.

**Run states** are worked out from the process and the files, never saved:

| State | Meaning | Page offers |
| --- | --- | --- |
| `not_started` | No loop was ever launched | Start |
| `running` | The loop process is alive (heartbeat every 5 s) | Running |
| `finished` | Loop ended, every task merged | Done |
| `stopped` | Loop ended, something not merged | Continue |
| `paused` | Loop ended, a task was stopped | Continue |
| `interrupted` | Loop is gone and left no report | Continue |

## 8. The story loop

One loop per run (`story.lock`). It goes over the tasks again and again until nothing runs and
nothing can move.

For each task, in this order:

1. A Stop that was taken back is released.
2. Skip it if it is final, stopped or running.
3. Git says it is merged: mark it merged.
4. A person's Stop or Cancel is applied.
5. A task it depends on failed, needs a person, is blocked or cancelled: **Blocked**.
6. A Continue request: resume the same attempt.
7. Newest attempt is `done`: merge it.
8. Newest attempt is `failed`: start a new attempt while attempts are left
   (1 + the project's Retries + any you added), else **Failed**.
9. Any other finished outcome: **Needs a person**. It is not retried automatically.
10. Never built: start it.

**A task starts only when:** a parallel slot is free (the project's Tasks at once), its dependencies
are merged, no running or not yet merged task may touch the same files, and, if it is not
parallel-safe, nothing else is running.

Agent work runs in worker threads. Merges, decisions and the event log run in the main thread, so
two tasks never merge at once. A crash in one task does not end the others: that task becomes
Needs a person.

**Task results:** `merged`, `failed`, `needs_person`, `blocked`, `waiting`, `stopped`,
`cancelled`. When a task needs attention, the report names the cause and a suggested fix:

| Cause | Meaning |
| --- | --- |
| `setup` | The worktree or branch could not be prepared |
| `crash` | An unexpected error |
| `merge` | The merge was refused |
| `code` | Built and checked, but needs your review |
| `unfinished` | The attempt did not reach a verdict |
| `dependency` | A task it depends on did not finish |
| `exhausted` | It failed every allowed attempt |

## 9. One attempt: Builder, checks, Tester, Reviewer

Stages run in this order. Each one writes its own report. After Builder, checks and Tester a
**checkpoint** is saved, so Continue does not pay for finished work again. Stop and Cancel are
looked for before every stage.

### 9.1 Builder

**Before it starts:** the run is approved; dependencies are merged; a new worktree and branch are
made from the current story tip and the setup lines run in it.

**Goes in:** description, acceptance criteria, expected outcome, files expected to change, files
to read first, notes, the check commands that do not run tests, and the feedback of the previous
failed attempt (plus your instruction, if you gave one). It does not get other tasks' text.

**May do:** Read, Edit, Write, Glob, Grep, Bash, PowerShell, inside its worktree only. It may run
only the exact approved command lines, and none that runs tests. It cannot read or edit `.env`
files or `.agent-brigade`.

**Comes out:** changed files (measured by Git, not committed) and a short report.

**Stored:** `attempts`, `agent_runs`, `build/<KEY>-<n>.json`, the agent's event stream.

**Can fail:**

| Failure | Result |
| --- | --- |
| Setup fails in the attempt worktree | Outcome `error`, no agent is started |
| Claude Code error or crash | Outcome `error` |
| The project's own folder changed during the run | Outcome `error` |
| Turn, time, money or usage limit | Automatic Stop with the reason; use Continue |

**An `error` outcome is for manual intervention.** The task Needs a person and is resumed by hand,
not from the page: Resume, Continue and Retry once more refuse it, even though the suggested fix on
the page says to Resume. Fix the cause, run a new attempt with the next free number, then run the
loop, which merges it if it is `done`:

```powershell
python -m pipeline.stages task <run_id> <KEY> --number 2
```

```powershell
python -m pipeline.stages loop <run_id>
```

### 9.2 Brigade checks after the Builder

No agent. Measured in the attempt worktree.

| Check | Fails when | Effect |
| --- | --- | --- |
| `changes` | No file changed | **Blocking** |
| `protected` | A `.env` file (except `.example`, `.sample`, `.template`), anything under `.agent-brigade/` or `.claude/`, or a `CLAUDE.md` the task does not list | **Blocking**, and no command is run |
| `tests` | The Builder changed or created a test | **Blocking** |
| `scope` | A file outside the task's list changed | A note for the Reviewer |
| `verify` | A Verify line fails | Judged later against the baseline |

A blocking failure skips the Tester and the Reviewer and goes straight to the verdict.

**Stored:** `checks` rows and `checks/<KEY>-<n>.json`.

### 9.3 Tester

**Skipped when:** a blocking check failed, or there is no place for tests (the task lists no test
file and the project has no file that really declares a test).

**Goes in:** numbered acceptance criteria, outcome, plan notes, listed files, the Builder's
changed files and report, the test commands, earlier feedback, and test files already changed by
an earlier session.

**May do:** edit files and run the approved commands. It is told to write only tests; what it
actually wrote is **measured** by fingerprinting the worktree before and after.

**Comes out:** JSON: which tests cover which criterion, why a criterion has none, updated or
removed tests with reasons, blocked tests, suspected defects. An unusable answer gets one more
try.

**Measured by code:**

- Files it wrote that are not tests.
- Changes to existing tests that are not allowed: a deleted test file without an allowed removal,
  an undeclared change, fewer tests than before, an added skip or focus, a declared change that
  did not happen. A removal is allowed only when the task lists the file and the plan notes say
  so; a replacement must be a test the Tester wrote.
- Named tests that cannot be used, criteria with neither a test nor a reason, no tests at all.

Then Brigade runs the project checks and Verify lines **again**, now including the new tests
(`verify_after_tests`).

**Can fail:** a crash, timeout, unusable answer or a changed project folder. The verdict then
becomes `needs_review`.

**Stored:** `agent_runs`, `checks`, `test/<KEY>-<n>.json`.

### 9.4 Reviewer

**Not asked when** its answer could not change the outcome: a blocking check failed, the Tester
did not finish, a test is blocked, or the changed tests are too large to review (20,000
characters per review, 40,000 for one file, at most 3 reviews).

**Goes in:** criteria, outcome, plan notes, changed files, files outside the list, every check
with its output (and the baseline output if it already failed), what the Tester did, changed
tests, the Builder's report and the diff (cut at 40,000 characters; it can then read the files).

**May do:** Read, Grep, Glob only. If anything changed in the worktree or project, its answer is
rejected.

**Comes out:** a verdict, each criterion met or not with evidence, each changed test file accepted
or rejected, problems and notes. It still runs when a normal check failed, so the retry hears
every problem at once.

### 9.5 Verdict (code decides)

How a failing command is read:

| Baseline | Now | Meaning |
| --- | --- | --- |
| Passed, or not run | Fails | **Defect.** No agent can override it |
| Any | Times out | **Defect** |
| Failed | Fails | The Reviewer judges it |

Order of decision:

1. The judging could not be completed (Tester or Reviewer did not finish, tests too large,
   Reviewer budget used up) → **`needs_review`**
2. A test is blocked → **`needs_review`**
3. Any problem: disallowed test change, rejected test change, Tester wrote non-test files, no or
   invalid tests, a criterion with no test and no reason, suspected defects, Reviewer fail,
   criterion not met, Reviewer problem, no changes, protected path, Builder changed tests, new
   command failure → **`failed`**
4. The evidence is incomplete → **`needs_review`**
5. Otherwise → **`done`**

**If done:** only the Builder's changed files and the Tester's written files are committed, as
"Agent Brigade", message `<KEY>: <title>` with the criteria. Files left behind by a test run are
reported, not committed. If the commit fails, the outcome is `needs_review`.

**If not done:** nothing is committed, the worktree stays, and feedback of at most 4,000
characters (up to 12 reasons and the end of failing outputs) is saved for the next attempt.

**Stored:** `attempts.outcome`, `reason`, `commit_sha`, and `judge/<KEY>-<n>.json`.

## 10. Merge

No agent, no cost. Only a `done` attempt with a commit is merged.

1. Take `merge.lock`.
2. The story worktree must have no uncommitted tracked changes.
3. If the story tip has not moved since the attempt started: **fast-forward**. The checks already
   ran on exactly this code.
4. Otherwise start a real merge without committing, and run project checks and Verify lines on the
   combined code. Lines that also failed at baseline do not block.
5. Pass → commit `Merge <KEY>: <title>`. Conflict or failure → abort.

The story branch only ever moves to a checked state. Your project folder and current branch are
never touched.

**If it fails:** the attempt becomes `failed` with merge feedback, and the next attempt starts
fresh from the new story tip (if attempts are left). If the merge is **refused** (dirty story
worktree, held lock), the task Needs a person; fix it and Resume to merge again.

**Stored:** `merges` and `merge/<KEY>-<n>.json`.

## 11. The documentation task

A task whose title starts with `Documentation:` uses two other agents.

1. **Facts** are collected by code from the database, Git and the plan.
2. **Documenter** (Read, Edit, Write, Glob, Grep; no commands) writes only the files the task
   lists. What it wrote is measured.
3. **Checks** run as for any task. There is no Tester.
4. **Documentation Reviewer** (read-only) marks every claim supported, unsupported or
   contradicted, with file and line, and judges every criterion.

| Situation | Outcome |
| --- | --- |
| Documenter did not finish | `needs_review` |
| A check failed | `failed` |
| Reviewer did not finish | `needs_review` |
| Problems found, first round | The Documenter rewrites once in the same worktree |
| Problems found, second round | `needs_review` |
| No problems | `done`, committed and merged |

## 12. After the story finishes

The loop writes `story-report.json`. When every task is merged, the work is on `agent/<run_id>`
and the Story moves to In Review in the tracker.

Brigade stops here. You review and take the branch yourself:

```powershell
git -C <project> log --oneline main..agent/<run_id>
```

```powershell
git -C <project> merge agent/<run_id>
```

Worktrees and attempt branches stay until you remove them:

```powershell
python -m pipeline.stages clean <run_id>
```

## 13. Stop, retry and recovery

### 13.1 Automatic retry

A `failed` attempt is not repaired in place. The next one is a fresh worktree from the story tip,
told why the last one failed. Retries 2, the default, means three attempts in total.
`needs_review` is **not** retried automatically.

### 13.2 The buttons

| Action | Use it for | What happens | Refused when |
| --- | --- | --- | --- |
| **Stop** | A running task | The agent is killed within about a second; the task is stopped at its stage | Merged, cancelled, already stopped, no loop |
| **Stop all** | Every running task | Same, for all | No task is running |
| **Cancel** | Give up on a task | Final. Dependent tasks are Blocked. Worktree and branch are kept | Merged, or already cancelled |
| **Continue** | A stopped task | Same attempt, from the first unfinished stage | Merged, cancelled, still stopping, not stopped, budget spent, worktree or branch gone |
| **Continue all** | All stopped tasks | Same; also starts a loop to retry Failed tasks that have attempts again | Nothing to continue |
| **Resume** | A task that Needs a person | See below | Loop still running, budget spent |
| **Retry once more** | A Failed task with no attempts left | Adds one fresh attempt, with your instruction | Attempts remain, loop still running |

A Stop that arrives after the verdict is `done` is too late. A Cancel before the merge wins.

### 13.3 What Resume does

| State of the newest attempt | Resume does |
| --- | --- |
| No attempt | Starts a new loop, which creates one |
| `done` (merge was refused) | Tries the merge again |
| `needs_review` | Same worktree, again from the Builder |
| Unfinished, `built`, `stopped` | Same attempt from the first unfinished stage; with an instruction, from the Builder |
| `error` | Refused: resume [by hand](#91-builder) |
| `failed` | Refused |

**Write an instruction when you resume a `needs_review` task.** The Builder gets your instruction
(at most 2,000 characters) and a note that earlier work is in the worktree. The Reviewer's
findings of that same attempt are not passed on automatically.

### 13.4 When the loop dies

A crash, a power cut or a killed process leaves no report. The next time the run is read, Brigade:

1. kills a leftover agent, only if its command line has the recorded session id;
2. marks each unfinished attempt `stopped` at its last checkpoint;
3. lets you press Continue. A stale `story.lock` is removed.

A `merge.lock` left by a crash is **not** removed automatically. The error names the file and
process; delete the file once that process is gone.

### 13.5 Starting a run over

```powershell
python -m pipeline.stages clean <run_id> --discard
```

```powershell
git -C <project> branch -D agent/<run_id>
```

```powershell
python -m pipeline.stages reset <run_id>
```

`--discard` drops uncommitted work. Delete every attempt branch too; `reset` lists the branches
that remain. It removes the build rows and report folders and keeps `plan.json`. Then Start
again.

## 14. How the tracker is kept in step

Only when the project has Update the tracker during builds on (Jira and GitHub alike) and its tracker is set up. It runs in a background thread and
**never stops a build**.

| In Brigade | In the tracker |
| --- | --- |
| Task running | Sub-task In Progress, comment "Attempt n started" |
| Task merged | Done, comment with cost |
| Task failed | Error |
| Stopped, cancelled or needs a person | In Progress, label `brigade-stopped` |
| Blocked | To Do, label `brigade-blocked` |
| Story building | In Progress |
| Every task merged | Story In Review, label `brigade-unmerged`, report comment |
| Any task failed | Story In Review, label `brigade-error` |
| Epic | Moved only from To Do to In Progress |

Status names come from the project's settings. A missing status is noted once. On GitHub a status
is the Status of the item's card on the Project board: Done also closes the issue, any other
status opens it again, and the labels and comments are the issue's own. Brigade never deletes
anything in the tracker. If the tracker was unreachable, catch up with:

```powershell
python -m pipeline.stages jira-mirror <run_id>
```

## 15. Agents and their limits

| Agent | File | Model | Tools |
| --- | --- | --- | --- |
| Publisher | `publisher.md` | Sonnet, medium | Bash (read-only tracker commands) |
| Planner | `planner.md` | Opus, medium | Read, Grep, Glob |
| Plan Reviewer | `plan-reviewer.md` | Opus, medium | Read, Grep, Glob |
| Builder | `builder.md` | By task size | Read, Edit, Write, Glob, Grep, Bash, PowerShell |
| Tester | `tester.md` | By task size | Same as Builder |
| Reviewer | `reviewer.md` | By task size | Read, Grep, Glob |
| Documenter | `documenter.md` | Sonnet, low | Read, Edit, Write, Glob, Grep |
| Documentation Reviewer | `doc-reviewer.md` | Sonnet, low | Read, Grep, Glob |

Limits come from `pipeline/planning/profiles.toml`. The Planner labels each task:

| Size | Model, effort | Turns (Builder / Tester / Reviewer) | Time per agent | Money (Builder / Tester / Reviewer) |
| --- | --- | --- | --- | --- |
| small | Sonnet, low | 100 / 60 / 40 | 10 min | $0.60 / $0.25 / $0.15 |
| medium | Sonnet, medium | 200 / 120 / 80 | 20 min | $1.80 / $0.75 / $0.45 |
| large | Sonnet, high | 300 / 180 / 120 | 40 min | $6.00 / $2.50 / $1.50 |

These limits are per attempt, so retries add cost. Planning: 100 turns, 30 minutes, $20 (the
Plan Reviewer spends what is left). Documentation: 30 turns, 10 minutes, $0.50 and $0.40.

Every agent is started by one file, `pipeline/runner/claude_runner.py`, as `claude -p` with only
its listed tools, the project settings and no MCP servers.

## 16. Failure index

| You see | Cause | What to do |
| --- | --- | --- |
| Brigade cannot start | Bad setting in `.env` | Fix the named setting |
| "Brigade stopped while this run was planning" | Server restarted during planning | Plan again |
| Confirm refused | The tracker changed after the proposal | Send a message to get a new proposal |
| Confirm stopped halfway | A tracker write failed | Check the tracker, then ask for the rest |
| Readiness fails on checkout | Dirty or wrong branch | Commit or stash, switch to the base branch |
| Approve returns 502 | The tracker failed | Approve again |
| Setup failed on Start | A setup command | [Known gaps](#17-known-gaps), item 2 |
| Task stopped with a limit | Turns, time, money or usage | Continue |
| Needs a person: `code` | `needs_review` | Read the findings, Resume with an instruction |
| Needs a person: `unfinished` (`error`) | Builder error | Fix the cause, then resume [by hand](#91-builder) |
| Needs a person: `merge` | Merge refused | Clean the story worktree, Resume |
| Failed: `exhausted` | No attempts left | Retry once more, with an instruction |
| Blocked | A dependency did not finish | Resume or retry that task; the new loop then starts the blocked ones. A cancelled dependency stays blocking |
| "Another merge holds the lock" | Stale `merge.lock` | Delete it once the process is gone |
| Run is `interrupted` and Continue refuses | No task was mid-stage | [Known gaps](#17-known-gaps), item 3 |
| Tracker not updated | Sync failed | `jira-mirror` |

Page errors use these codes: 400 bad input, 404 not found, 409 not allowed in the current state,
502 the tracker or an agent failed.

## 17. Known gaps

Found by reading the code. They have **not** been reproduced by running a build, and nothing was
changed.

1. **The story budget does not limit a build.** It lowers the planning limit, and is checked only
   by Continue, Resume and Retry once more. Start and the story loop do not check it. The refusal
   says "raise it", but there is no way to raise the budget of an approved run.
2. **A failed story setup cannot be restarted from the page.** Start refuses because the run was
   launched before, and Continue finds nothing. The message says to run `clean`, but the story
   branch also remains. Follow all of [Starting a run over](#135-starting-a-run-over).
3. **A loop that dies between stages of different tasks cannot be continued from the page**, for
   example after an attempt is `done` but not merged. No task is marked stopped, so Continue
   refuses. Running the loop by hand resumes it:

   ```powershell
   python -m pipeline.stages loop <run_id>
   ```

Also: the CI workflow runs `ruff format .` before `ruff format --check .`, so its format check
cannot fail.

Not built: pushing and pull requests. A GitHub tracker is built (technical document, section
12.2).

## 18. Command line and HTTP API

### Command line

| Command | Does | Costs money |
| --- | --- | --- |
| `python -m pipeline.planning plan \| replan \| approve \| show` | Planning | plan, replan |
| `python -m pipeline.planning.ready.readiness <KEY>` | Readiness checks | No |
| `python -m pipeline.planning.profiles` | Show the limits | No |
| `python -m pipeline.stages prepare <run_id>` | Branch, setup, baseline | No |
| `... attempt <run_id> <KEY>` | Only the attempt worktree | No |
| `... build \| test \| judge <run_id> <KEY>` | One stage | Yes |
| `... check <run_id> <KEY>` | Measure and run Verify lines | No |
| `... task <run_id> <KEY>` | Build, check, test, judge | Yes |
| `... ready <run_id> <KEY>` | May it start? | No |
| `... merge <run_id> <KEY>` | Merge a Done attempt | No |
| `... retry <run_id> <KEY>` | Next attempt of a Failed task | Yes |
| `... story \| loop <run_id>` | The story loop (`loop` prepares first) | Yes |
| `... rows <run_id>` | Show database rows | No |
| `... jira-mirror <run_id>` | Update the tracker (the command keeps its old name) | No |
| `... clean <run_id> [--discard]` | Remove worktrees | No |
| `... reset <run_id>` | Forget the builds, keep the plan | No |
| `python -m pipeline.documenting kind \| facts \| review` | Documentation steps | review |

Exit codes of `pipeline.stages`: 0 done, 1 refused, 2 something failed.

A command with a run id or a story key works in that project. `python -m core.trackers.jira check` and
`sync` take the project number from `BRIGADE_PROJECT_ID` when there are several.

### HTTP API (all under `/api`)

| Area | Endpoints |
| --- | --- |
| General | `GET /health` |
| Projects | `GET\|POST /projects`, `PUT /projects/{id}`, `GET /projects/branches?folder=`, `GET /projects/defaults` |
| Publisher | `GET\|POST /publisher/sessions`, `GET /publisher/sessions/{id}`, `POST .../messages`, `POST .../confirm`, `GET .../files/{name}` |
| Planning | `POST /tracker/sync`, `GET /tracker/tree`, `POST /stories/{key}/checks`, `POST /stories/{key}/plan`, `GET /stories/{key}/runs`, `GET /runs/{id}`, `POST /runs/{id}/replan`, `POST /runs/{id}/approve` |
| Run control | `POST /runs/{id}/start \| stop \| continue`, `POST /runs/{id}/tasks/{key}/stop \| cancel \| continue \| resume \| retry` |
| Watching | `GET /orchestrator/stories`, `GET /orchestrator/overview`, `GET /orchestrator/overview/runs`, `GET /runs/{id}/progress`, `GET /runs/{id}/log`, `GET /runs/{id}/tasks/{key}/attempts/{n}/events`, `GET .../report/{stage}` |

Lists take `?project=<n>` (new chat, chats, sync, tree, orchestrator stories and overview). It may
be left out while there is one project. A story key or a run id names its own project.

Secrets are masked in what the page shows (`core/masking.py`).
