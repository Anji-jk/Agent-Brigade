# Design: a systematic Planner with a Plan Reviewer

Date: 2026-11-26. Status: approved 2026-11-26.
Replaces `2026-11-26-planner-context-report-design.md`, which assumed one kind of project.

## Intent

The Planner is the main brain of Agent Brigade. Stories can be vague, and the Publisher sees
Jira only, so work that exists in a project without a ticket is unknown until planning. The
Planner must find that work, say how far each requirement is already done, and plan only what
remains. A second agent checks it. A person sees the evidence and decides.

It started with Skill Matrix story SM-12: the plan proposed a new `course_batches` table and
said no batch tables existed, although `training_batches` did. The Planner had not read the
documents that describe it, its file list was cut at 8,000 characters, and nothing checked the
claim.

## Goals

- One method for gathering context that works on any kind of project.
- Each acceptance criterion is marked done, partly done or not done, with evidence.
- Each sub-task says what it will reuse, extend or create, and why.
- A Plan Reviewer searches independently for missed work and wrong claims.
- The Planning screen shows all of this per sub-task.
- No person is needed while planning.

## Non-goals

- Changing the Publisher, Builder, Tester, code Reviewer or Documenter.
- Changing which sub-tasks Jira holds. The Planner reports a finished or duplicate sub-task; a
  person decides.
- Changing Approve or Re-plan.
- Changing any target project, including Skill Matrix's `CLAUDE.md`.

## Anti-goals

- Code or prompt wording that knows a language, framework, database, folder name or file name
  of a project. The one fixed name is `CLAUDE.md`, which Brigade already uses.
- Connecting a new project must need no change to Agent Brigade (goal G9).

## Where knowledge lives

| Place | Holds |
|---|---|
| The project's `CLAUDE.md` | Everything about that project |
| `.claude/agents/planner.md`, `plan-reviewer.md` | The method |
| Brigade code | Checks that hold for every project, saving and showing |

## Constraints

From Agent Brigade's `CLAUDE.md`: agent wording lives in `.claude/agents/*.md`; every code file
has unit tests with Claude Code and Jira replaced by doubles; imports point down (`core`,
`pipeline`, `backend`); the frontend is plain JavaScript with no build step. Both agents are
read-only (Read, Grep, Glob).

## Approaches

| Approach | Trade-off |
|---|---|
| A. Method only | Cheapest. Skipped steps go unnoticed. |
| B. Method and generic code checks | Proves files were opened and nothing is left blank. Cannot judge what is missing. |
| **C. B and a Plan Reviewer agent (chosen)** | A second look for missed work. More cost and time, and it can also miss things. |

## Design

### 1. Uncut input

Remove the five length limits in `planner_prompt.py`, including the uncommitted 16,000 edit.
`tracked_files` lists every tracked file.

### 2. The Planner's method (`planner.md`)

1. **Orient.** Read the project's `CLAUDE.md`. Note important information it lacks.
2. **Understand.** Restate the requirement. List assumptions and other names the same idea may
   go by.
3. **Find existing work.** Follow `CLAUDE.md` to documents, then code, then stored data. Search
   by meaning and by every other name.
4. **Trace** how what you found works.
5. **Measure coverage** of each acceptance criterion, with evidence.
6. **Decide:** reuse, then extend, then create new.
7. **Plan only what remains,** then re-check each claim.

The file also lists warning signs, in the manner of a skill: "a search found nothing, so it does
not exist"; "the name differs, so it is something else"; "a match was cut off and I did not open
it"; "the ticket did not mention it"; "I have enough" before steps 3 and 4 are done.

If a change would break a project rule or destroy data or behaviour, the plan says so in its
summary for the person to decide.

### 3. The context report

The Planner's answer gains:

```json
"context_report": {
  "understanding": {"summary": "", "assumptions": [], "other_names": []},
  "guide_gaps": [],
  "read": ["CLAUDE.md"],
  "tasks": [
    {
      "key": "ABC-1",
      "criteria": [
        {"number": 1, "status": "partly", "remaining": "",
         "evidence": [{"path": "", "name": ""}]}
      ],
      "actions": [
        {"decision": "new", "what": "", "why": "", "files": [],
         "existing": [{"path": "", "name": "", "why_not": ""}]}
      ]
    }
  ]
}
```

`status` is `done`, `partly` or `not_done`. `decision` is `reuse`, `extend` or `new`. `number`
counts the sub-task's acceptance criteria from 1, in the order the prompt gives them. The prompt
numbers them.

### 4. Checks in code

All hold for any project. All problems go back to the same Planner session in one message, up to
two times; a still-invalid first plan is not saved.

| # | The answer is refused when |
|---|---|
| 1 | The report is missing or badly formed |
| 2 | An open sub-task has no report entry, or a criterion is not listed exactly once |
| 3 | `done` or `partly` has no evidence, or `partly` or `not_done` says nothing under `remaining` |
| 4 | A sub-task with unfinished criteria has no action |
| 5 | An action has no `why`; `reuse` or `extend` names nothing existing; an item under `new` has no `why_not` |
| 6 | A file a sub-task will create is in none of its actions |
| 7 | A path is outside the project, missing or secret (`.env`, `.agent-brigade/`), or a file does not contain the cited `name` |
| 8 | A file in `read` was not opened with Read in this session, or a cited path is not in `read` |
| 9 | `CLAUDE.md` exists but is not in `read`, or an existing file in a task's `files` or `read_first` is not |

`new` may list nothing existing; `why` then says nothing similar was found.

For check 8 the Planner runs with an event stream, kept under Brigade's data folder in
`planning/<run_id>/`. Only a Read call that returned without an error counts. Reading part of a
file counts. A search result does not.

A project with no `CLAUDE.md` still plans, as today; the screen says it is missing.

### 5. The Plan Reviewer

New agent `.claude/agents/plan-reviewer.md` (Opus, medium effort). Each review is a new session,
so it does not inherit the Planner's view. It receives the story, the numbered criteria, the
plan and report, the file list and, after a revision, its earlier objections with the Planner's
answers.

It restates the requirement itself, searches under other names, tries to disprove each "not done"
and "new", and verifies cited evidence. It objects only to what would change what gets built:
missed existing work, a false claim, an uncovered criterion, a wrong reuse or create choice, or a
broken project rule.

```json
{
  "summary": "",
  "read": [],
  "reviews": [
    {"key": "ABC-1", "objections": [
      {"finding": "", "suggestion": "", "evidence": [{"path": "", "name": ""}]}
    ]}
  ],
  "plan_objections": [],
  "guide_gaps": []
}
```

Every open sub-task has a review; an empty `objections` list means confirmed. Code checks the
shape, and applies checks 7 and 8 to the reviewer's evidence, with one retry.

### 6. The loop

```
Planner → code checks → Reviewer
                          ├─ no objection → saved: Agreed
                          └─ objections → Planner revises → code checks → new review
                                after 2 revisions → saved: Needs your attention
```

The revised answer is a full answer plus `responses`: for each objection, `changed` or
`disputed`, with an explanation.

| If | Then |
|---|---|
| The reviewer fails, runs out of time or money, or answers badly twice | The valid plan is saved as **Not reviewed**, with the reason |
| A revision fails the code checks or the Planner fails during it | The last valid plan is saved with its open objections |
| Either agent changes the project's Git state | Nothing is saved, as today |

`plan.json` gains `context_report`, `review` (`status`: `agreed`, `objections` or
`not_reviewed`; `reason`; `revisions`; `reviews`; `plan_objections`; `responses`) and
`plan_reviewer` metrics. The story run's cost, tokens and time include both agents.

Both agents share the planning limit in `[planner]` of `profiles.toml` ($5, lowered by a story
budget). A new `[plan_reviewer]` table sets the reviewer's turns and time (100, 1800 seconds).

### 7. The Planning screen

| Place | Shows |
|---|---|
| Top of the plan | Agreed, Needs your attention (number of objections) or Not reviewed (reason) |
| Below the header | Requirement as understood, assumptions, gaps in `CLAUDE.md`, plan-level objections |
| Each sub-task card | Criteria with status, evidence and remaining work; actions with why, existing work and why not; the reviewer's verdict and the Planner's response |

Cards with an objection are highlighted. Long details collapse. All report text is shown as text,
never as HTML. Approve and Re-plan are unchanged, and a disputed plan can be approved. A
Re-plan gives the Planner the earlier report and objections. Plans saved before this change
show as they do now. The text view shows the same information.

### 8. Documentation

`docs/technical-document.md`: the agents table (new Plan Reviewer), planning flow, `plan.json`,
and what helps in a project's `CLAUDE.md`: structure, where documents and stored data are
defined, a map from features to files, terms that mean the same thing, rules and commands.

## Testing

- Each check passing and failing; each row of the failure table; both loop endings.
- Sample projects that differ: no `CLAUDE.md`, no documents, another language, non-code files.
- The Claude double writes the event stream for the files it claims to read.
- Existing planner, planning API and view tests updated; older plans load.
- No JavaScript tests exist, so the screen is checked by hand.
- `python -m pytest -q`, `python -m ruff check .`, `python -m ruff format --check .`.

## Done when

- A plan shows, per sub-task, coverage, actions, reasons, evidence and a review result.
- A claim to have read an unopened file is refused.
- No code or agent wording names anything belonging to one project.
- Tests and lint pass.

Whether the real agents find missed work can only be judged by real planning runs, which cost
money and need the owner's permission.

## Known limits

- Opening a file does not prove it was understood.
- Neither agent is certain to find existing work. A thin `CLAUDE.md` makes it less likely.
- The reviewer is the same kind of model and may share the Planner's blind spots.
- Planning costs more and takes longer. Recorded planner runs cost $0.27 to $0.68; the new cost
  is not measured.
- A very large project's complete file list may exceed what the model accepts. The run then
  fails with an error; nothing is silently left out.
- A sub-task already fully done still exists in Jira. If approved unchanged, the build may fail
  for having nothing to change.

## Left to the builder

Module layout, message wording, path normalization, screen styling.
