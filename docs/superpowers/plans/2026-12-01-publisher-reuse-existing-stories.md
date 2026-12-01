# Publisher reuses existing Stories: implementation plan

> Executed natively in one session. No commits: the repo owner has not asked for any, so every
> "commit" step is replaced by "run the tests". The split-before-change order still applies.

**Goal:** the Publisher receives all Jira work, updates existing Stories where work belongs there,
creates new Stories only for unrelated work, and writes nothing before Confirm.

**Architecture:** `core` reads Jira and edits ADF; `pipeline/publisher` renders the Jira copy,
checks plans and publishes; `backend` supplies what needs the database (planned and busy work,
per-chat memory); the page shows the new plan.

**Spec:** `docs/superpowers/specs/2026-12-01-publisher-reuse-existing-stories-design.md`

## Global constraints

- Imports go `core` <- `pipeline` <- `backend`. No code file over 250 lines.
- Wording the agent sees is in `.claude/agents/publisher.md`, apart from fixed data markers.
- Settings only through `core.settings`. Tests use doubles; no real Jira or Claude.
- Never partial: over a limit or a failed read stops the turn.
- Jira copy limit `BRIGADE_PUBLISHER_JIRA_MAX_CHARS`, default 400000. Read limit 5000 items.
- Nothing is deleted in Jira.

## Review Focus

1. Jira text that contains Brigade's own markers must not break hiding or the "already told" check.
2. An edit whose `find` also appears elsewhere in the description is refused, not applied twice.
3. A criteria edit that makes `acceptance_criteria()` lose an untouched line is refused.
4. A stored record or open chat from before this change must still open.
5. A network failure during a write is reported "unknown", not "not done".

## Tasks

### 1. Split without behaviour change
- `plan/guard.py` -> `plan/blocks.py` (find/strip plan block), `plan/reader.py` (`Reader`),
  `plan/guard.py` (rules; re-exports the block functions).
- `backend/services/publishing/publisher.py` -> chat listing and viewing to `publisher_views.py`.
- Check: existing Publisher tests pass unchanged.

### 2. Read all of Jira: `core/trackers/jira/backlog.py`
- `BacklogItem(key, kind, summary, status, status_category, parent, labels, links, adf)`, with
  `.description`. `read_backlog(client, space, limit=5000) -> tuple[BacklogItem, ...]`;
  `BacklogTooLarge(TrackerError)`.
- Tests: full descriptions, over limit raises, more than one page is read.

### 3. Safe edits: `core/trackers/jira/adf_edit.py`, `writes.edit_issue`
- `replace_text(adf, find, replace) -> adf`; `add_criteria(adf, lines) -> adf`; `EditRefused`.
- `edit_issue(key, summary=None, description=None)` (description is ADF) -> PUT `fields`.
- Tests: other blocks identical; rich block, two matches, no match, spanning blocks refused;
  criteria added to a bullet list or a plain paragraph list; input not mutated.

### 4. The Jira copy: `pipeline/publisher/jira_copy/`
- `states.py`: `Facts(planned, planning_stories, busy_stories)`,
  `states(items, facts) -> dict[key, "unstarted"|"protected"|"done"]`, `busy(items, facts)`.
- `snapshot.py`: `JIRA_START`, `JIRA_END`, `text_print(item)`, `full_print(item, state, busy)`,
  `render(items, states, busy, sent) -> (text, sent_now)`; `sent=None` means full copy.
- Tests: each state rule; full, changed, removed, unchanged; markers inside Jira text defused.

### 5. Plan format and checks: `pipeline/publisher/plan/`
- `plan_model.py` adds `Point, Coverage, Edit, SubtaskEdit, Covered, Update, Question`;
  `Plan(stories, points, coverage, updates, questions)`; `Plan.has_changes`.
- `parse_updates.py`, `coverage.py` (shape and coverage rules).
- `apply.py`: `edited_story(item, update) -> (adf, problems)`, `edited_subtask(item, edit)`.
- `against_jira.py`: `check_against(plan, items, states, busy, asked, space) -> list[str]`.
- `guard.check_plan(raw, items, states, busy, asked, space)`.
- Tests: every refusal in spec 6.5 and every row of 6.6.

### 6. Chat and instructions
- `PublisherChat.send(message, session_id, facts, memory, asked)` reads Jira once, appends the
  copy after the message, stops over the limit; `Turn` gains `sent`, `basis`.
- `transcript.py` hides the copy and compaction summaries; `compactions(path_text) -> int`
  counts `type=system, subtype=compact_boundary` (verified in a real log).
- Rewrite `.claude/agents/publisher.md` for spec 6.3, 6.4, 6.6.

### 7. Publish: `pipeline/publisher/plan/`
- `result.py` (`Created`, `Step`, `PublishResult`, `created_note`); `stale.py`
  (`basis_of(items, states, busy, plan)`, `out_of_date(basis, items, states, busy) -> str|None`);
  `updates.py` (one update); `publish.py` (`publish(plan, client, space, basis, facts)`).
- Order: new Sub-tasks, Sub-task edits, Story edit, comment; then new Stories.
- Tests: order; stale writes nothing; each failure point; reread before edit; read back.

### 8. Backend
- `work_facts.py`: `work_facts(session, project_id, project_path) -> Facts` from `story_runs`,
  `sub_tasks` and plan files (an unreadable plan protects the whole Story).
- `chat_memory.py`: `<data_dir>/publisher/<chat>.json`: `sent`, `asked`, `compactions`.
- `publisher.py`: full copy after compaction or lost memory; Confirm refuses open questions and
  nothing-to-change; result steps stored in `proposed_items["result"]`; note after edit-only.
- Schema: `ConfirmOut.steps`. Records in the old format open.

### 9. Page
- `plan-changes.js` (points, questions, updates old/new), `plan-tree.js`, `thread.js`,
  `publisher.js`, CSS. Button "Confirm and publish to Jira"; disabled with questions.
- Check in the browser with a fake plan.

### 10. Verify
- `ruff check .`, `ruff format --check .`; review the diff.
- Not covered here (needs the owner's approval): Jira edit permission, a real Jira round trip,
  live Publisher runs.
