# Needs attention: every case, and what the popup must show

Status: catalogue of cases found in the code (2026-12-02). No code changed. The popup design
and the plan to build it come after you have read this and corrected it.

## 1. What "Needs attention" means today

The word is used in three places, and they are not the same thing.

| Where | What it is | Source |
|---|---|---|
| Overview and Orchestrator run badge | A run whose loop ended with a task not merged, and no task a person Stopped. State `stopped`. | `pipeline/control/process/state.py` (`_ended`), `overview-model.js`, `orch-model.js` |
| Orchestrator task row | Task status `failed` or `needs_person`, or its newest attempt `needs_review` (shown "needs review") | `orch-model.js` |
| Plan panel banner "Needs your attention" | A plan the Plan Reviewer still objects to, or that was not reviewed | `plan-report.js` |

Two neighbours look alike but have their own badge: **Paused** (`paused`: a task is `stopped`)
and **Interrupted** (the loop process died and left no report).

**Finding that matters for the popup:** a task stopped because an agent hit its turn or budget
limit is saved as `stopped` (`stop_for_limit`, `interrupt.py`), so its run shows **Paused**, the
same badge as a person's Stop. It still needs a decision (raise the limit, then Continue), so
the popup should treat it as a needs-attention case with its own reason.

## 2. The statuses a task can end in

From `pipeline/stages/loop/story_report.py`. The loop sets these; the database decides attempt
outcomes (`built | done | failed | needs_review | error | stopped | cancelled`).

| Task status | Meaning | Final? |
|---|---|---|
| `failed` | Used all attempts (first + `BRIGADE_MAX_RETRIES`), each judged `failed` | yes |
| `needs_person` | The loop will not decide: see section 3.2 | yes |
| `blocked` | A task it depends on is `failed`, `needs_person`, `blocked` or `cancelled` | yes |
| `waiting` | Never started ("could not start; run story again") | no |
| `stopped` | A person's Stop, or a limit | resumable |
| `cancelled` | A person's Cancel | yes |

`blocked` is never a root cause. The popup should group it under the task that blocks it.

## 3. The cases

Each case: trigger, what the user must decide, suggested fixes. "Claude" marks a fix an agent
can attempt from the user's message; "Person" marks one only a person can do.

### 3.1 Failed: every attempt was judged a defect (`failed`)

Reasons come from `pipeline/checks/verdict/decide.py` (`problems`). The reasons list is already
text, one line per finding.

| # | Reason | Fix |
|---|---|---|
| F1 | The Builder changed no files | Claude: new attempt with the person's hint. Person: the task may already be done, mark it so |
| F2 | A protected path was changed | Claude: new attempt told to leave it. Person: allow that path in the plan |
| F3 | The Builder changed tests (only the Tester may) | Claude: new attempt |
| F4 | A check line failed or timed out, and passed before the Builder | Claude: new attempt with the output tail. Person: raise `BRIGADE_TEST_TIMEOUT` if it timed out |
| F5 | The Tester wrote outside the test folders / named no tests / named unusable tests / left a criterion with no test and no reason | Claude: new attempt, Tester retold |
| F6 | The Tester suspects a defect in the Builder's code | Claude: new attempt. Person: judge whether the suspicion is right |
| F7 | The Tester's change to an existing test is not allowed, or the Reviewer rejected it | Person: decide whether the old test or the new behaviour is right |
| F8 | The Reviewer's verdict is fail, or a criterion is not met (with evidence) | Claude: new attempt. Person: edit the criterion in Jira if it is wrong |
| F9 | The attempt was Done but could not be merged: merge conflict, or the checks fail after merging | Claude: new attempt on the current story branch (merge feedback already exists). Person: resolve by hand |

### 3.2 Needs a person (`needs_person`)

The loop sets it in `loop_steps.py` when a retry cannot settle the problem.

| # | Trigger | Detail text today | Fix |
|---|---|---|---|
| N1 | Attempt outcome `needs_review`: the Tester did not finish | `The Tester did not finish: <error>` | Claude: retry the stage. Person: see N8 for limits |
| N2 | The Reviewer did not finish, or its report was unusable (bad JSON, a criterion skipped, a test file not judged) | `The Reviewer did not finish: <error>` | Claude: run the Reviewer again |
| N3 | The changed tests are too large to review whole | `…too large to review whole (n characters, limit …)` | Person: review them by hand, or split the task |
| N4 | The Tester could not decide about a test (`blocked_tests`) | `Blocked test: <test>: <reason>` | Person: decide. Then Claude continues |
| N5 | The run ended before every check produced a result | `The run ended before every check produced a result.` | Claude: judge again |
| N6 | Every check passed, but the commit failed | `Every check passed, but the commit failed: <git error>` | Person: look at the worktree (often a hook or a lock). Claude: retry the commit |
| N7 | The Builder errored: agent crash, setup failed in the attempt worktree, or the project's own folder changed while it ran (a rule breach) | `setup failed in the attempt worktree…` / `The project's own folder changed…` | Person: fix setup, or inspect the project folder. Claude: retry |
| N8 | An agent hit its turn or budget limit | `The <agent> agent stopped: it reached its limit of N turns / its spending limit of $X` | Person: raise the limit. Then Continue |
| N9 | The merge was refused (an exception, not a conflict): the story worktree has uncommitted changes, the worktree is missing, the merge lock is held, the attempt was already merged | `merge refused: <message>` | Person: clean the story worktree. Claude: cannot help |
| N10 | The task thread crashed with any other exception | `<ExceptionName>: <message>` | Person: read the log; this is a platform bug |
| N11 | The newest attempt is in a state the loop cannot continue from (`built`, `error`, other) | `attempt N is <state>` | Person: clean and rebuild |
| N12 | Documentation task: the Documenter or the Doc Reviewer did not finish, or two reviews failed | `The Documenter did not finish: …` / `…Reviewer did not finish…` | Claude: run the Documenter again with the person's hint |

### 3.3 Blocked and waiting

| # | Trigger | Fix |
|---|---|---|
| B1 | A dependency is final-failed: `<A> did not finish, and <B> depends on it` | Fix A; B resumes. The popup links B to A |
| B2 | Waiting: the task never started | Person: Start or Continue the run |

### 3.4 Run level

| # | Trigger | Fix |
|---|---|---|
| R1 | Interrupted: the loop process is gone and left no report (crash, restart). Its half-done tasks are marked `stopped` at their last checkpoint | Person: Continue |
| R2 | Start refused (`PrepareError`): project path empty; plan not approved; the plan names another branch; the base commit is gone; the run was prepared before (its worktrees exist); the setup commands fail | Person, every case. Most need a settings or Git action |
| R3 | A person's Stop (Paused). Not an attention case, but the popup should say who stopped it | Continue or Cancel |

R2 is unverified: I did not trace how a refused start appears on the dashboard (it may show as
"not started" with an error, not as "Needs attention").

### 3.5 Before a run: planning

These live in the Plan panel and already have their own banner. They are the same decision
shape, so the popup can reuse the layout.

| # | Trigger | Fix |
|---|---|---|
| P1 | Readiness failed: the story has no sub-tasks; every sub-task is Done; an open sub-task lacks acceptance criteria; the text forbids the work; blocked-by links loop; the project folder is not set, not a Git repository, has uncommitted changes, is not on the base branch, or the base branch is missing | Person: edit Jira or the checkout. Claude can propose the Jira text, but only the Publisher edits Jira |
| P2 | The Plan Reviewer still objects after the maximum revisions, or its revision could not be used | Claude: re-plan with the person's idea (`/runs/{id}/replan` exists). Person: approve as it is |
| P3 | Not reviewed: a reviewer agent failed | Re-plan, or approve unreviewed |
| P4 | Planner errors: budget missing or not above $0, invalid plan, a plan for this run already exists | Person |
| P5 | Jira stopped the approval (what was written is kept in the plan) | Person: fix Jira, approve again |

### 3.6 Jira mirror problems

`pipeline/jira_sync/mirror.py` collects `problems` (a status Jira's workflow does not allow, an
item not found, a comment that failed) and tries again next time. They never block a run: the
database decides every status. List them as a note under the case, not as a case of their own.

## 4. What the code lacks for the popup

1. **No structured reason.** Reasons are free text in `story-report.json` (`detail`), the judge
   report (`reasons`), the merge report, the attempt row (`reason`) and the control file. The
   popup needs one classifier that turns them into `{kind, task, stage, reasons, evidence}`.
   Matching on the text above is fragile; the better move is a `kind` written where each case
   is decided (`decide.py`, `loop_steps.stop`, `interrupt.py`).
2. **No endpoint for the detail.** `backend/api/orchestrator.py` has progress, log, events and
   per-stage reports, but nothing that answers "why does this need attention".
3. **Few actions exist.** The backend has start, stop, cancel, continue, replan and approve
   (`run_control.py`, `planning.py`). "Clean and build it again" is CLI only
   (`python -m pipeline.stages clean`). There is no "retry with this note" and no way to go past
   `BRIGADE_MAX_RETRIES` (`next_attempt_number` refuses).
4. **The message box has one natural home.** The Builder already receives feedback from the
   previous attempt (`previous_feedback`, `resume_note`). The person's message can be added to
   that. Cases marked "Person only" must not show the box, or it promises something Claude
   cannot do.

## 5. Questions for you before the plan

1. Should a limit stop (N8, today "Paused") move to Needs attention?
2. When the person's message asks for a fix past the retry limit, should it grant one extra
   attempt, or should a person raise `BRIGADE_MAX_RETRIES` first?
3. Should the popup cover planning cases (3.5) too, or only runs?
