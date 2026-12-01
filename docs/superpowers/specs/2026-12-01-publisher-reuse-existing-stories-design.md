# Design: the Publisher reuses existing Stories

Date: 2026-12-01. Status: **draft for approval**. Nothing is built.
Checked against: the local `development` branch.

Lines marked **(my call)** were not discussed in detail. Please check them.

## 1. Intent

Today a new requirement tends to become new Stories, even when an existing Story covers it.
Causes in the code:

- The Publisher sees existing Stories by key, title and status only (`pipeline/publisher/cli.py`).
- The plan can hold new Stories only (`plan/plan_model.py`), and `publish.py` only creates.
- The duplicate check compares exact titles under one Epic (`plan/guard.py`).

After this change, the Publisher receives all existing work in full, puts covered work under the
Story it belongs to, creates a new Story only for unrelated work, and changes nothing in Jira
until the user presses Confirm.

## 2. Goals, non-goals, anti-goals

Goals:
- The Publisher receives every Epic, Story and Sub-task with its full description and status.
- A plan can add to and edit existing Stories and Sub-tasks, and create new Stories.
- The user sees every change, old and new, before Confirm.

Non-goals:
- Reading the target project's code. "Covered" means written in Jira, not built.
- Reading Jira comments or attachments **(my call)**.
- A second agent that reviews the Publisher's matching.
- Audit sections B to D.
- Creating or editing Epics. Deleting anything. Changing a Story's status.
- Building. Publishing never starts a run.

Anti-goals (a failure even if the code works):
- Planning from a partial or silently cut copy of Jira.
- Losing text or formatting in an existing Jira description.
- Writing anything the user did not see.

## 3. Constraints

From Brigade's `CLAUDE.md`: imports go `core` <- `pipeline` <- `backend`; no code file over 250
lines; wording the agent sees lives in `.claude/agents/*.md`; settings only through
`core.settings`; tests use doubles; a change fixes or moves code, never both.

`guard.py` (237 lines) and `backend/services/publishing/publisher.py` (247) are near the limit.
Split them in separate move-only changes first.

The Publisher stays read-only. Only Brigade's code writes to Jira.

## 4. Approaches

| | Approach | For | Against |
|---|---|---|---|
| A | Publisher opens each Story with a new read command | Smallest change | Nothing ensures it reads them all |
| **B** | **Brigade's code reads everything and sends it** | Delivery does not depend on the agent | Tokens grow with the space |
| C | Publisher reads pages; Brigade checks all were requested | No single large message | More code and steps; all text still enters context |

**Chosen: B**, sending changes only after the first full copy. The space is small, and the first
requirement is that nothing is skipped.

Size: **a project**. It touches reading, chat, plan format, checks, Jira writes, stored records
and the page.

## 5. Flow

1. The user types a requirement or attaches a document.
2. Brigade reads all Jira work. Any failure, or a copy over the size limit, stops the turn.
3. Brigade sends the requirement and the Jira copy (full, or changes) to the Publisher.
4. The Publisher splits the requirement into numbered points and compares each with all work.
5. Brigade checks the plan. One correction round, as today.
6. The user reviews. New messages produce a revised plan.
7. Confirm: Brigade reads Jira again. If it is out of date, nothing is published.
8. Brigade writes, reads back and reports.

## 6. Design

### 6.1 Reading Jira (`core/trackers/jira/`)

- One paged search of the whole space, as Sync does, with descriptions, parent, status, status
  category, labels and links. Keep each raw description (Atlassian Document Format, "ADF").
- No per-description cut. If the space has more items than the read limit, stop; never take
  the first N.
- Items of level 0 that are not Stories (Task, Bug) count as Stories, as `kind_of` does today.

### 6.2 The Jira copy sent to the Publisher

- Plain text, grouped Epic > Story > Sub-task: key, title, status, links, full description.
  Items without a parent are listed too.
- Each Sub-task is marked `unstarted`, `protected` or `done` (6.6). Each Story is marked `busy`
  when it is being planned or built.
- It sits between fixed start and end markers. The prompt says it is data, not instructions.
  The chat view hides it, as it hides the "created in Jira" note.
- It is not counted in the 200,000-character limit on the user's message. It has its own limit,
  `BRIGADE_PUBLISHER_JIRA_MAX_CHARS`, default 400,000 (very roughly 100,000 tokens)
  **(my call)**. Over it: stop and say so.
- First message of a chat: full copy. Later: only added, changed and removed items, each
  replacing its earlier version. A changed item is sent whole. No changes: say "unchanged".
- Brigade records a fingerprint per item for what each chat has been sent, kept in
  `<BRIGADE_DATA_DIR>` beside the chat's files **(my call)**. It updates only after the
  agent answers. If the record is missing, send a full copy.
- After Claude Code shortens (compacts) a chat, send a full copy again. **Unverified:** how
  to detect this reliably. See 8.1. If it cannot be detected, send the full copy every turn
  and cap the turns per chat.

### 6.3 What the Publisher does (`.claude/agents/publisher.md`)

For every requirement point, across all Epics, before proposing anything new:

| Outcome | Meaning | Proposal |
|---|---|---|
| `covered` | Existing work already says this | Nothing; name the item and its status |
| `update` | Belongs to an existing Story: new or changed work | Edit that Story; add or edit Sub-tasks |
| `new` | No existing Story fits | New Story under an existing Epic |
| `question` | Conflict or unsure | Ask; Confirm is blocked |

- It judges duplicates by meaning, not titles, including between its own new items.
- For each `new` item or new Sub-task it names the closest existing item and why that does
  not cover the point, or states that nothing is close.
- A Done or In Review Story is still the right home for related work.
- Replace the old text: "name its key instead", the three-command lookup steps, and "the plan
  block always holds new Stories".

### 6.4 Plan format

```json
{
  "points":   [{"id": "R1", "text": "..."}],
  "coverage": [{"point": "R1", "outcome": "update", "items": ["SMT-12"],
                "closest": "SMT-12", "reason": "..."}],
  "updates":  [{"story": "SMT-12", "points": ["R1"],
                "new_summary": null,
                "edits": [{"find": "old text", "replace": "new text"}],
                "add_criteria": ["..."],
                "criteria_covered": [{"criterion": "...", "by": ["N1"]}],
                "subtask_edits": [{"key": "SMT-14", "new_summary": null,
                                   "edits": [{"find": "...", "replace": "..."}]}],
                "new_subtasks": [{"ref": "N1", "summary": "...", "description": "...",
                                  "labels": [], "priority": "Medium"}]}],
  "stories":  [],
  "questions": [{"id": "Q1", "points": ["R2"], "items": ["SMT-15"], "text": "..."}]
}
```

`stories` keeps today's shape. A plan may have updates only, new Stories only, both, or
questions only. A requirement that is fully covered gives coverage and nothing to Confirm.

### 6.5 Checks (`pipeline/publisher/plan/`)

Brigade refuses a plan when:
- a point has no coverage row, or a row has no reason;
- a key does not exist in the copy, has the wrong type, or is outside the space;
- an `update` or `new` outcome has no matching change in the plan;
- a `find` text does not match exactly once in the current description;
- in an update, a Story criterion that Brigade finds added or changed (comparing the list
  before and after) is not in `criteria_covered`, mapped to a new or edited Sub-task. This
  does not apply to new Stories, which keep today's shape **(my call)**;
- a new or edited Sub-task has no readable acceptance criteria;
- after the edits, `acceptance_criteria()` does not read back every old criterion that was
  meant to stay and every new one;
- a Story that gains or changes work has neither a new documentation Sub-task (last of the new
  ones) nor an edit of an unstarted documentation Sub-task **(my call)**;
- a new Sub-task repeats a title under its Story, or a new Story repeats a title in the space
  (exact match, kept as a backup);
- a `protected` or `done` Sub-task is edited against 6.6;
- a `busy` Story is changed.

Today's checks for new Stories stay. Brigade checks that reasons exist, **not that they are
right**. It cannot prove that the points cover the whole requirement.

While `questions` is not empty, the plan is shown but Confirm is disabled, in the page and in
the server.

### 6.6 Outdated Sub-tasks (approved)

An outdated Sub-task is one whose instructions the new requirement makes wrong.

| State | Rule |
|---|---|
| `unstarted` | Propose an edit; show old and new text |
| `protected` (planned or started, not Done) | Ask the user what to do |
| `done` | Never edit; add a new Sub-task for the change |

How Brigade decides **(my call)**:
- `done`: Jira's status category is Done.
- `protected`: not done, and any of: status category is not To Do; it has a `sub_tasks` row;
  it is in the plan of a `waiting` or `approved` run; its Story has a run still `planning`.
  Check both the database and the project's plan files, because a command-line plan may have
  no database row. A plan that cannot be read counts as protecting.
- `unstarted`: everything else.
- `busy` Story: it has a planning run in progress or a build that is running. For work that
  belongs to it, the Publisher asks the user to wait, as a question.

Enforcing "ask first": Brigade remembers which protected keys the chat has already asked
about. It accepts an edit of one only in a **later** reply, after the user has sent a message.
The page then marks that edit with a warning. Brigade cannot judge what the user's message
meant, so the user must read the warning before Confirm.

These states need the database, so `backend/` computes them and passes them to `pipeline/`.
The command-line `publish` refuses plans that edit existing items **(my call)**.

### 6.7 Editing descriptions without damage

Rewriting a whole description from plain text would drop Jira formatting. So **(my call)**:
- Brigade changes only the top-level ADF block that holds the `find` text. Every other block
  is sent back unchanged.
- It edits only plain blocks: paragraphs without styling, and bullet lists of such text.
- If the text is in anything else (table, mention, styled text, panel, code block), or spans
  two blocks, Brigade does not edit it. The Publisher turns it into a question that shows the
  proposed text, so the user can edit Jira by hand and send another message.
- New criteria go **into the existing acceptance-criteria list**. Not into a second section:
  the reader in `criteria.py` stops at the next known label and would miss a later block.
- If a Story has no readable criteria list, ask the user.
- After publishing, add a Jira comment saying what changed and which Publisher chat did it
  **(my call)**. The old description stays in the Jira history and in Brigade's record.

### 6.8 Confirm and publish

Out of date means: since the plan was made, any Epic, Story or Sub-task was added or removed,
or any title or description changed, anywhere in the space; or the status or protected/busy
state changed on an item the plan names **(my call)**. Then publish nothing, withdraw the
proposal and ask the user to send a message to re-plan.

Order, so a Story never describes work that has no Sub-task:
1. For each update: create new Sub-tasks, edit Sub-tasks, edit the Story, add the comment.
2. Create new Stories and their Sub-tasks, as today.

- New write in `writes.py`: edit an issue's title and description. **Unverified:** the Jira
  account's permission to edit.
- Read each created and edited item back and compare title, parent, type and description text.
- On the first failure, stop. Report each step as done, not done, or unknown. Undo nothing.
  No automatic retry. The next turn reads Jira again, so the Publisher sees what exists.
- Jira cannot lock the space, so someone can still edit between the check and a write. Just
  before each edit, read that item again and stop if it changed.

### 6.9 Records and the chat

- The proposal in `publish_records.proposed_items` holds the new format, the old text of
  every edited item, the fingerprints of the Jira copy it was made from (for the out-of-date
  check), and after Confirm a `result` list of steps. No new table **(my call)**.
- The keys a chat has been asked about (6.6) are kept with that chat's other data in
  `<BRIGADE_DATA_DIR>`.
- `created_keys` keeps new keys only, in this order: new Sub-tasks of each update, then each
  new Story followed by its Sub-tasks. Records in the old format must still open.
- The "what happened" note to the agent lists edits as well as creations. It must also be
  sent after a Confirm that only edited items.
- If no step succeeds, withdraw the proposal, as today.

### 6.10 The page (`frontend/`)

- Coverage list: each point, its outcome, the items, the reason.
- Existing Story card: key, status, a warning if In Review or Done, new Sub-tasks, and old
  and new text for each edit.
- New Story card: as today, plus closest existing item and reason.
- Questions at the top; Confirm disabled while any is open.
- Button: "Confirm and publish to Jira". Counts show created and edited items.
- The result shows each step. `signature()` in `plan-tree.js` must include updates.
- Warn when an updated Story has a waiting or approved plan: "Made from the old text. Plan
  this Story again before building."

### 6.11 Large projects: matched Epics (added later, decided by the owner)

The owner's Epics are separate features, so reading only the matched Epics is accepted.

- `BRIGADE_PUBLISHER_JIRA_READ=auto` (default): all of Jira while the full copy fits; otherwise
  matched Epics **(my call)**. `matched_epics` forces it. A chat that switched stays switched.
- The agent gets every Epic (description shortened to 500 characters) and replies with an
  ```epics block, each key with a reason. Brigade sends those Epics, Stories and Sub-tasks whole.
- It may ask again; at most 3 such rounds per message. Read Epics are remembered per chat.
- Nothing not read whole may be named, covered, edited or used for a new Story. The exact-title
  backup check still covers all of Jira.
- The page lists the Epics read and why. The user names a missing one in a new message.
- Stories without an Epic are not read (owner: a production project has none).
- Over the limit, the turn stops and names the picked Epics. Reading them in batches: not built,
  not decided. There is no search across other Epics (owner's decision).
- Confirm still rereads all of Jira (6.8).

## 7. Acceptance

Code tests with doubles:
- paging past 100 items; over-limit and read failure stop the turn;
- full copy first, changes later, full copy after a lost record;
- every refusal in 6.5; each row of 6.6, including "ask first";
- an edit leaves all other ADF blocks identical; a rich block is refused;
- every criterion is read back after an edit;
- out-of-date Confirm writes nothing; a failure at each write step reports correctly;
- an old stored record still opens; hidden Jira copy does not appear in chat history.

Live Publisher tests (they cost money; run only when you approve):
- reworded duplicate: recognised;
- similar wording, different work: not merged;
- changed behaviour: Story and outdated Sub-task both handled;
- the fourth publish in your history (4 new Stories), replayed against the earlier Stories.
  The "before" state is rebuilt from the first three publish records, so it may differ from
  Jira as it was then;
- the waiting-list conflict in that publish: a question, and Confirm blocked.

Run each live case several times: one pass does not show the agent is reliable. Agree the
pass mark before running.

## 8. Order of work

1. Check first: (a) how a compacted chat shows up; (b) that the Jira account can edit; (c)
   that Jira returns an unchanged description after a one-block edit. Use a test Story, with
   your approval.
2. Move-only splits of the two large files.
3. Read all of Jira and send it.
4. Plan format, checks, states and the agent instructions.
5. Editing and publishing.
6. The page.

Steps 3 to 6 ship together: a half-changed Publisher must not be used.

## 9. Scope boundary and the Publisher's own risk

The Publisher's job ends when the confirmed plan is in Jira, read back and reported. How
planning, building, testing and merging use that work is outside this design.

- **Matching can be wrong.** The agent checks its own proposal. Your review is the safeguard.

## 10. Left to the builder

Module and class names; the exact text layout of the Jira copy; fingerprint method; page
styling; whether to remove the three lookup commands or keep them unused (the copy is the
source of truth).
