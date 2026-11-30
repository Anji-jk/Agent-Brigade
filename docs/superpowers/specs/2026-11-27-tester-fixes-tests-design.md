# Design: the Tester fixes faulty tests, and every change is checked

Date: 2026-11-27. Status: approved on 2026-11-27. Nothing is built.

Size: a project. It changes three agent files, the checks, the Tester and judge stages, the
feedback, the Orchestrator report and the technical document.

## Why

In run `SM-46-20261126-7b12`, sub-task SM-49 changed a screen on purpose. All four attempts
failed on the same check, and SM-50 and SM-51 could not start.

- Existing tests still expected the old screen (attempts 3 and 4: 9 failures).
- The Builder may not write or edit tests (`.claude/agents/builder.md`, rule 4).
- The Tester may add tests but may not remove or rewrite an existing test or assertion
  (`.claude/agents/tester.md`), and code flags it if it does (`files_that_lost_tests`).
- The Reviewer is read-only. It asked, from attempt 1 on, for the assertions to be updated.
- Only the Builder receives the feedback of a failed attempt. The Tester learned of the old
  tests only from the Builder's report.

So no agent was allowed to make the one change that was needed, and each retry repeated it.

## Goals

- A test that is outdated or broken is fixed by the Tester, in the attempt where the Tester
  sees it fail.
- Wrong logic is fixed by the Builder, in the next attempt, from the feedback.
- The Tester receives the feedback of the failed attempt, as the Builder does.
- Every change to an existing test is declared, checked by code and judged by the Reviewer.
- A case the Tester cannot decide stops for a person instead of using up the retries.

## Non-goals

- Fixing code inside the same attempt. There is no loop from the Tester or Reviewer back to the
  Builder.
- A second Tester or Reviewer run inside an attempt.
- A person approving test changes before they are accepted.
- Sending earlier feedback to the Reviewer.
- Changing how documentation sub-tasks run.
- Changing the Planner, or any target project.
- Repairing run SM-46 automatically.

## Anti-goals

- The Builder changing tests, so that it changes the checks on its own code.
- A test made to pass by deleting it, skipping it or expecting less.
- Rules for one project or one test framework. Brigade must keep working on any project.

## Constraints

- Brigade does not know a project's language or test framework. It recognises test files by
  folder and name, and test declarations by pattern.
- The database decides every status. No schema change is needed.
- Wording an agent sees lives in `.claude/agents/*.md`.
- Imports point down: `core`, `pipeline`, `backend`.
- Approved plans must keep working without a re-plan, and reports written before this change
  must stay readable.

## Approaches

| Approach | Trade-off |
|---|---|
| **A. The Tester fixes faulty tests in its own step; the Reviewer approves (picked)** | No extra agent runs and the smallest change. A wrong test change is caught only after it is made |
| B. The Reviewer labels failures first; a second Tester run fixes the marked files; the Reviewer verifies | Stronger control. Two extra runs when tests are faulty, and a new step in the attempt |
| C. Stop and ask a person whenever existing tests block a task | Safest and smallest. Every intended behaviour change needs manual work |

A was picked: it is simpler and costs no extra runs, and the Reviewer still rejects bad
changes. If the Reviewer proves too lenient, B or a person's approval can be added later.

Letting the Builder edit tests was ruled out. Having the Planner list the tests that may change
was dropped, because it must predict what a build will break and cannot help approved plans.

## Workflow of one attempt

```
1. PREPARE   Clean worktree from the story branch   <-------------+
2. BUILDER   Writes the code; on a retry fixes it from feedback   |
3. CHECK     Brigade measures changes and runs the check commands |
             Nothing changed, protected file, or a test changed   |
             --> FAILED (Tester and Reviewer do not run)          |
4. TESTER    Writes tests, runs them, fixes faulty ones,          |
             declares changes, reports defects and blocked tests  |
5. VERIFY    Brigade measures the Tester's changes, reruns checks |
             Anything blocked --> NEEDS REVIEW                    |
6. REVIEWER  Judges the code and each changed existing test       |
             Defect, violation, new failure or rejection          |
             --> FAILED                                           |
7. COMMIT    DONE                                                 |
8. MERGE     Checks on the combined code; new failure --> FAILED  |
                                                                  |
FAILED       Feedback written; attempts left? --------------------+
             none left --> the task failed; dependents blocked
```

## The parts

### Words used below

An **existing test file** is a file that is in the attempt's starting commit and is a test path
(`is_test_path`), except documentation files (`.md`, `.mdx`, `.rst`, `.adoc`). The exception
stops folders such as `docs/specs/` from counting as tests. Helpers, stubs, fixtures and
snapshots in test folders count as existing test files.

### Builder and its check

The Builder keeps its ban on writing and editing tests, and the code now enforces it. The check
stage adds a blocking check, beside "changes" and "protected". It fails the attempt when the
Builder:

- changed or deleted an existing test file, or
- created a test path that declares a test.

A new file in a test folder that declares no test, such as output a check run wrote, does not
fail the attempt.

`builder.md` changes: it names the existing tests it expects to be affected and why, under "Not
done". Its sentence about Brigade rejecting test files then matches the code. When feedback
names a test problem, it leaves the test to the Tester.

### What the Tester receives

As today, plus the feedback of the previous attempt, from the same source the Builder uses (the
merge report first, then the judge report), under its own heading. A continued Tester is also
told which existing test files are already changed in the worktree.

### What the Tester does

For each failing test, by the rules in `tester.md`:

| Cause | Action |
|---|---|
| An acceptance criterion changed the behaviour | Change the test; declare it |
| The test itself is broken | Fix it; declare it |
| A test file the Tester created in this attempt is wrong | Fix it; nothing to declare |
| Tests or lines are added to an existing test file | Declare it |
| The code is wrong | Leave the test; report a suspected defect |
| It failed before this task and is unrelated | Leave it; add a note |
| Unsure, flaky, unclear criteria, or the test would have to be deleted, renamed, split or skipped | Leave it; report it as blocked |

It changes test files only. It never deletes or skips a test and never expects less than the
criterion states.

### The Tester's report

Two new fields. Both are empty lists when absent.

```json
"updated_tests": [{"test": "tests/test_x.py::test_name",
                   "kind": "behaviour_changed",
                   "criterion": 1,
                   "reason": "why the old expectation is wrong"}],
"blocked_tests": [{"test": "tests/test_y.py::test_name", "reason": "why"}]
```

`kind` is `behaviour_changed`, `broken_test` or `tests_added`. `criterion` is required for
`behaviour_changed`. A wrong shape, an unknown `kind` or a criterion number out of range makes
the report unusable: the Tester is asked once more, then the attempt needs review.

### What Brigade measures after the Tester

Existing test files are compared with the starting commit, without rename detection. Builder
changes to them cannot be present, because the check stage would have failed the attempt. Each
of these is a violation and fails the attempt:

- any change to the file, added lines included, with no declaration for that file;
- a deleted existing test file, declared or not;
- fewer test declarations in a file than before;
- a skip or focus marker added to an existing test file;
- a declaration for a file that is not an existing test file or did not change.

Only files measured as written while the Tester worked count, so a file a check command rewrote
before it is not its change. A change of line endings alone is not a change. New files need no declaration. Skip and focus markers cover the frameworks
`testfiles.py` already knows, for example `pytest.mark.skip`, `skipif`, `xfail`,
`pytest.skip(`, `unittest.skip`, `.skip(`, `.only(`, `xit(`, `xdescribe(`, `it.todo`,
`@Disabled`, `@Ignore`, `t.Skip` and `#[ignore]`.

Violations are listed in the existing `weakened` field, so older reports and the page keep one
meaning for it. The rule that the Tester writes only test files stays. The task's check commands
are run again, as today.

Declarations are matched by **file**. Whether each change inside a declared file is justified is
the Reviewer's job.

### Blocked tests

If `blocked_tests` is not empty, the attempt is **needs review**, even when there are also code
defects or violations; all of them are recorded as reasons. The Reviewer is not run. The task is
not retried on its own.

A person then fixes the test or the plan and retries. A test fixed on the story branch is in the
next attempt's worktree. The blocked attempt counts toward the attempt limit.

### Reviewer

A **reviewed test file** is an existing test file that changed in any way. When there is one, the Reviewer's message has its own section with the Tester's
declarations and the diff of those files, apart from the main diff. If that section is over
20,000 characters, the attempt needs review; it is never cut.

The Reviewer's report gains one field, with every reviewed test file exactly once:

```json
"test_changes": [{"file": "tests/test_x.py", "accepted": false, "why": "..."}]
```

A missing or repeated file makes the report unusable. A rejected file fails the attempt, even if
the verdict says `pass`. `reviewer.md` says to reject a change that no criterion or fault in the
test justifies, that checks less than before, or that makes a test pass over wrong code.

### Decision order

| First condition that holds | Outcome |
|---|---|
| The check stage's blocking check failed | Failed |
| The Tester or Reviewer did not finish, or the test section is too large | Needs review |
| Any blocked test | Needs review |
| A defect, violation, new check failure, rejected test change or `fail` verdict | Failed |
| The Reviewer passed and every stage has a result | Done |

### Feedback

- Written for **failed and needs review** outcomes. Today it is written only for failed ones, so
  a manual retry after a review starts with none.
- Still the previous attempt only, within 4,000 characters, and goes to the Builder and Tester.
- Order: blocked tests, test violations and rejections, suspected defects, Reviewer problems,
  check failures.
- Reasons and the closing sentence are placed first. Long reasons are shortened so that all fit.
  Check output fills only the room left. Today the end of the text is cut.
- It is still written by Brigade from its own measurements and both agents' reports.

### Stop and Continue

A stopped Tester runs again in the same worktree, as today. From reading the code, the list of
files the Tester wrote then covers only the second session, so tests from the first could be
rejected as unwritten or left out of the commit. The first Tester run of an attempt therefore
saves its starting snapshot in the attempt folder, and a continued run compares against it.

### Page and records

The Tester report on the Orchestrator tab shows updated and blocked tests, and the Reviewer's
report shows its judgement of each changed file, as readable lines rather than raw JSON. The new
blocking check is recorded in the checks table like the others.

## Cases

| Case | Result |
|---|---|
| Builder changes nothing or a protected file | Failed; Tester and Reviewer skipped |
| Builder changes a test | Failed; the next Builder is told |
| No place for tests | Tester skipped, as today; failing checks still count |
| Code and test faults together | Tester fixes the tests and reports the defect; the attempt fails; the next attempt starts clean, so the Tester fixes the tests again |
| Tester changes a test to match a bug | The Reviewer must reject it. This is the main remaining risk |
| Tester wrongly blames the code | The attempt fails; the next Builder can explain; the next Tester decides again |
| Tester adds lines to an existing test file, such as an early return that bypasses assertions | Undeclared, it fails the attempt. Declared, the Reviewer must judge it |
| Two parallel tasks change one test file | A merge conflict fails the later one; its retry starts with the merged work |
| Old test outside the task's check commands | It may first fail at merge on a project check, and the retry's Tester gets that feedback. If no command runs it, it is not noticed |
| Last attempt fails | The task failed; dependents blocked; independent tasks continue |
| Extra Tester work hits a turn or cost limit | Needs review; the limit may need raising |
| Documentation sub-task | Unchanged |

## Files

| File | Change |
|---|---|
| `.claude/agents/tester.md`, `builder.md`, `reviewer.md` | The rules and report fields above |
| `pipeline/checks/testfiles.py` | Existing test files, violations, skip markers (pure) |
| `pipeline/checks/measure.py`, `pipeline/stages/check_run.py`, `check_report.py` | The Builder test check |
| `pipeline/checks/agent_reports.py` | Parse the new fields |
| `pipeline/checks/decide.py` | Decision order, reasons, feedback fitting |
| `pipeline/stages/tester_prompt.py`, `tester_run.py`, `tester_report.py` | Feedback, snapshot, measurements, new fields |
| `pipeline/stages/judge_findings.py`, `reviewer_prompt.py`, `judge_run.py`, `judge_report.py` | Test section, judgements, feedback for needs review |
| `pipeline/feed/reports.py`, `frontend/js/components/orch-report.js` | Show the new fields |
| `docs/technical-document.md` | Sections 8.3, 8.4 and 9; today they say the Builder writes unit tests |
| `tests/` | Mirrors each changed file |

## Tests that must exist

- The Builder check: changed, deleted and new test; a new non-test file; a documentation file in
  a `specs` folder.
- Each violation, including an undeclared addition, and a declared change that passes.
- Report parsing: new fields present, absent and malformed.
- Decision order, including blocked tests with a code defect.
- A rejected test change with a `pass` verdict.
- Feedback reaches the Tester; it is written for needs review; long reasons still fit.
- A continued Tester keeps the first session's files.
- The SM-49 case with test doubles: an intended change, outdated assertions, a declared update,
  Done.

## Rollout

1. Apply while no run is active. Agent files and code must change together.
2. Work on a new branch from `planner-main-brain`.
3. To resume SM-46: raise `BRIGADE_MAX_RETRIES` from 3 to 4, restart the server and start the
   story. SM-49 attempt 5 should receive attempt 4's feedback. This sequence is untried and does
   not guarantee a pass.

## Left to the builder

- Function names and how the work splits between the files listed.
- The exact wording in the agent files and in reasons.
- The form of the saved starting snapshot.
- How the page lays out the new lines.
