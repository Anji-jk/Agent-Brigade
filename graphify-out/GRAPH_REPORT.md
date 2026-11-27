# Graph Report - agent-brigade  (2026-11-26)

## Corpus Check
- 415 files · ~180,091 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 16 file(s) not represented in the graph (top: .css 7, (none) 5, .example 1)

## Summary
- 4793 nodes · 16006 edges · 214 communities (169 shown, 45 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 1080 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b79d1ccc`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- ClaudeCliRunner
- planner_limits.py
- read_story
- PlanValidationError
- init_db
- review_loop.py
- PlanningService
- api/publisher.py
- hook.py
- planner.py
- chat.py
- TrackerError
- api/planning.py
- tester_run.py
- JiraClient
- test_jira_sync.py
- facts.py
- validate_run_id
- format_plan
- readiness.py
- test_planning_api.py
- services/publisher.py
- client.py
- test_cli.py
- test_planner_prompt.py
- stage_setup.py
- BuildError
- test_readiness.py
- test_publisher_api.py
- load_plan
- test_guard.py
- get_session
- run_directory
- test_settings.py
- FastAPI
- Settings
- json
- validate_base_ref
- Agent Brigade CLAUDE.md
- team_project
- uploads.py
- pytest
- db/__init__.py
- answer
- SubTask
- story_loop.py
- steps
- Launch
- Orchestrator
- test_doc_task_run.py
- _Loop
- pathlib
- thread.js
- planning.js
- story
- test_layers.py
- publisher.js
- Publisher screen (chat UI)
- Web page (five tabs)
- EPIC-101: CSV Summariser
- Publisher panel section
- plan-tree.js
- orchestrator.js
- StoryRun
- app.js
- Planning Screen (plan view for story KAN-10)
- prohibitions
- FastAPI backend
- plan-view.js
- story-card.js
- project
- check-panel.js
- plan-side.js
- Agent runner
- Plan (plan.json)
- epic-list.js
- Review Focus
- story-state.js
- Agent Brigade logo
- render
- test_packages.py
- agent_stream.py
- main
- agent_conversation.py
- markdown.js
- open
- .vsls.json
- Eight implementation phases
- Agent Brigade Favicon
- project_commands.py
- testfiles.py
- progress.py
- test_continue_all_restart.py
- agent-brigade
- Item
- settled
- test_interrupted.py
- sources.py
- AgentError
- agent_reports.py
- _ask
- doc_task_run.py
- test_merge_git.py
- GitError
- .run
- test_stream_events.py
- wanted
- project
- run_doc_task
- decide.py
- test_context_evidence.py
- test_agent_record.py
- builder_session.py
- test_run_control_api.py
- AgentLimit
- Fields
- go
- test_reset.py
- agent_items
- step_items.py
- orchestrator_items
- services/planning.py
- plan_order.py
- role_settings
- run_lock
- ContinueService
- test_task_limit.py
- measure_attempt
- command_line
- agent_definitions
- run_git
- TaskControlService
- review_session.py
- stages/__init__.py
- api/run_control.py
- merge_attempt
- test_stage_report_api.py
- services/overview.py
- events.py
- test_chat.py
- json_lines
- plan_view.py
- Design: a systematic Planner with a Plan Reviewer
- builder_run.py
- orch-model.js
- claude_md_check.py
- context_evidence.py
- loop_alive
- test_context_checks.py
- Design: the Planner reports what it read and reuses, and Brigade checks it (plan B)
- builder.md
- reviewer.md
- tester.md
- orch-feed.js
- orch-run.js
- orch-stories.js
- test_review_loop.py
- orch-agent.js
- orch-report.js
- orch-strip.js
- orch-taskbar.js
- path_rule
- Tasks
- doc_kind.py
- context_view.py
- documentation_settings
- launch_loop
- test_control_launch.py
- context_checks.py
- test_review_session.py
- orch-overview.js
- test_context_report.py
- plan-report.js
- orch-chart.js
- test_project_root.py
- plan-reviewer.md
- orch-diff.js
- doc-reviewer.md
- documenter.md
- orch-overview-model.js
- orch-markdown.js
- stage_report
- Planner Context Report Implementation Plan
- orch-cards.js
- orch-runs-table.js
- orch-views.js

## God Nodes (most connected - your core abstractions)
1. `get_session()` - 144 edges
2. `Settings` - 137 edges
3. `run_directory()` - 137 edges
4. `team_project()` - 97 edges
5. `JiraClient` - 90 edges
6. `TeamRunner` - 88 edges
7. `run_task()` - 85 edges
8. `load_plan()` - 78 edges
9. `StoryRun` - 77 edges
10. `project()` - 75 edges

## Surprising Connections (you probably didn't know these)
- `File Structure` --references--> `check_context_report()`  [INFERRED]
  docs/superpowers/plans/2026-11-26-planner-context-report.md → pipeline/planning/context_evidence.py
- `Task 2: Report shape and coverage (checks 1-6)` --references--> `normal_path()`  [INFERRED]
  docs/superpowers/plans/2026-11-26-planner-main-brain.md → pipeline/planning/context_report.py
- `Task 5: Plan Reviewer and loop` --references--> `reviewer_limits()`  [INFERRED]
  docs/superpowers/plans/2026-11-26-planner-main-brain.md → pipeline/planning/planner_limits.py
- `1. Uncut input` --references--> `tracked_files()`  [INFERRED]
  docs/superpowers/specs/2026-11-26-planner-context-report-design.md → pipeline/workspace/git.py
- `4. The checks (new file `pipeline/planning/context_report.py`)` --references--> `PlanValidationError`  [INFERRED]
  docs/superpowers/specs/2026-11-26-planner-context-report-design.md → pipeline/planning/plan_fields.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Architecture decision records 0001-0004** — docs_adr_0001_one_central_database, docs_adr_0002_core_pipeline_backend_layers, docs_adr_0003_plain_html_frontend, docs_adr_0004_agents_in_claude_agents [EXTRACTED 1.00]
- **Builder, tester and reviewer sub-task loop** — docs_technical_document_builder_agent, docs_technical_document_tester_agent, docs_technical_document_reviewer_agent, docs_technical_document_orchestrator [EXTRACTED 1.00]
- **Five-tab web page** — docs_technical_document_publisher_tab, docs_technical_document_planning_tab, docs_technical_document_orchestrator_tab, docs_technical_document_overview_tab, docs_technical_document_delivery_tab [EXTRACTED 1.00]
- **index.html tab panels** — frontend_index_publisher_section, frontend_index_planning_section, frontend_index_orchestrator_section, frontend_index_sidebar_nav [EXTRACTED 1.00]
- **Epic to Story to Sub-task hierarchy** — docs_screens_02_planning_stories_epic_101, docs_screens_02_planning_stories_story_101, docs_screens_02_planning_stories_story_102, docs_screens_02_planning_stories_story_103, docs_screens_02_planning_stories_subtasks [EXTRACTED 1.00]
- **Epic to Stories hierarchy in Jira plan** — docs_screens_01_publisher_epic_101, docs_screens_01_publisher_story_101, docs_screens_01_publisher_story_102, docs_screens_01_publisher_story_103 [EXTRACTED 1.00]
- **Planning flow: browse JIRA tree, pick story, review and approve plan** — docs_screens_03_planning_plan_jira_projects_tree, docs_screens_03_planning_plan_story_list, docs_screens_03_planning_plan_plan_panel, docs_screens_03_planning_plan_approve_replan [INFERRED 0.85]

## Communities (214 total, 45 thin omitted)

### Community 0 - "ClaudeCliRunner"
Cohesion: 0.17
Nodes (26): agent_header(), claude_command(), ClaudeCliRunner, answer(), FakeRun, request(), test_a_limit_stop_without_a_known_limit_still_reports_the_reason(), test_a_read_only_agent_gets_its_tools_folders_and_deny_rules() (+18 more)

### Community 1 - "planner_limits.py"
Cohesion: 0.15
Nodes (14): load_planner_limits(), load_reviewer_limits(), planner_limits(), PlannerLimits, _positive(), ReviewerLimits, ProfileError, table() (+6 more)

### Community 2 - "read_story"
Cohesion: 0.07
Nodes (31): acceptance_criteria(), _label(), _blocked_by(), check_story_key(), format_story(), _item(), _links(), read_story() (+23 more)

### Community 3 - "PlanValidationError"
Cohesion: 0.18
Nodes (17): Task 3: File checks (spec checks 2, 3, 4, 6, 8), _acceptance_criteria(), check_task(), _complexity(), _flag(), _paths(), PlanValidationError, relative_path() (+9 more)

### Community 4 - "init_db"
Cohesion: 0.08
Nodes (24): make_engine(), init_db(), Base, TrackerItem, add_missing_columns(), UpgradeError, test_the_list_has_only_stories_with_an_approved_plan_and_their_runs(), engine() (+16 more)

### Community 5 - "review_loop.py"
Cohesion: 0.08
Nodes (19): 5. Where the checks run, reviewer_limits(), plan_record(), checked_answer(), Facts, _Loop, check(), check() (+11 more)

### Community 6 - "PlanningService"
Cohesion: 0.15
Nodes (6): PlanningService, taken(), NotFound, PlanningServiceError, run_id_of(), RunView

### Community 7 - "api/publisher.py"
Cohesion: 0.12
Nodes (22): confirm(), download(), file_out(), list_chats(), open_chat(), _plan(), read_uploads(), run() (+14 more)

### Community 8 - "hook.py"
Cohesion: 0.06
Nodes (56): move_to(), NoPath, _to(), StatusNames, Journal, mirror(), _Mirror, _story() (+48 more)

### Community 9 - "planner.py"
Cohesion: 0.10
Nodes (15): kind_of(), _name(), Story, check_budget(), _answers(), _dependencies(), _doc_target(), _inside() (+7 more)

### Community 10 - "chat.py"
Cohesion: 0.06
Nodes (39): message_with_files(), split_files(), wrap(), _add(), fix_prompt(), main(), PublisherChat, find_plan_block() (+31 more)

### Community 11 - "TrackerError"
Cohesion: 0.11
Nodes (22): TrackerError, Plan, _create(), created_note(), main(), publish(), _with_epic(), work_types() (+14 more)

### Community 12 - "api/planning.py"
Cohesion: 0.18
Nodes (26): approve(), checks(), get_run(), plan(), replan(), run(), run_out(), service() (+18 more)

### Community 13 - "tester_run.py"
Cohesion: 0.10
Nodes (16): _posix_command_line(), check_lines(), run_checks(), CommandResult, kill_tree(), _rest(), run_command(), _since() (+8 more)

### Community 14 - "JiraClient"
Cohesion: 0.06
Nodes (14): JiraClient, quote_jql(), Issue, as_json(), cut(), epic(), epics(), main() (+6 more)

### Community 15 - "test_jira_sync.py"
Cohesion: 0.08
Nodes (41): Project, board(), BoardItem, _fields(), _key_order(), last_synced(), replace_board(), _row_fields() (+33 more)

### Community 16 - "facts.py"
Cohesion: 0.06
Nodes (39): AttemptRows, rows_of_run(), _cut(), documenter_prompt(), _list(), doc_review_prompt(), line_counts(), _numbered() (+31 more)

### Community 17 - "validate_run_id"
Cohesion: 0.11
Nodes (13): new_run_id(), project_folder(), RunIdError, validate_run_id(), test_a_run_folder_is_inside_the_projects_brigade_folder(), test_a_run_id_is_the_story_key_the_date_and_4_hex_characters(), test_a_run_id_needs_a_real_story_key(), test_a_used_id_is_made_again() (+5 more)

### Community 18 - "format_plan"
Cohesion: 0.20
Nodes (16): format_plan(), disputed_record(), objection(), test_a_missing_guide_is_said(), test_a_plan_saved_before_reviews_shows_as_it_did(), test_agreed_and_not_reviewed_plans_are_said(), test_each_task_shows_coverage_actions_and_the_review(), test_the_budget_counts_both_agents() (+8 more)

### Community 19 - "readiness.py"
Cohesion: 0.15
Nodes (9): Check, plural(), StoryCheck, check_checkout(), check_project_files(), format_checks(), run_checks(), check_story() (+1 more)

### Community 20 - "test_planning_api.py"
Cohesion: 0.11
Nodes (19): Task 5: Put the report into planning, Inline, Later, make_world(), plan(), test_a_failed_readiness_check_fails_the_run_with_the_check_text(), test_a_refused_plan_fails_the_run_with_the_reason(), test_a_story_not_on_the_board_or_a_bad_key_is_refused() (+11 more)

### Community 21 - "services/publisher.py"
Cohesion: 0.09
Nodes (24): prepare_files(), save_files(), PublisherService, confirmed_keys(), confirmed_records(), created_from(), last_confirmed(), open_proposal() (+16 more)

### Community 22 - "client.py"
Cohesion: 0.10
Nodes (30): adf_to_text(), _inline(), text_to_adf(), _error(), JiraError, _wait_seconds(), body(), issue_json() (+22 more)

### Community 23 - "test_cli.py"
Cohesion: 0.24
Nodes (22): run(), epic_reply(), reply(), issue(), ok(), runner(), factory(), handler() (+14 more)

### Community 24 - "test_planner_prompt.py"
Cohesion: 0.19
Nodes (17): fix_prompt(), previous(), prompt(), replan_text(), test_a_budget_and_no_budget_are_both_stated(), test_a_first_plan_has_neither_section(), test_a_long_idea_and_a_long_previous_plan_are_kept_whole(), test_a_replan_holds_the_previous_plan_with_sub_task_keys_and_the_changes() (+9 more)

### Community 25 - "stage_setup.py"
Cohesion: 0.11
Nodes (28): is_prepared(), start_loop(), clean_run(), prepare_story(), format_prepared(), Prepared, write_report(), commit_of() (+20 more)

### Community 26 - "BuildError"
Cohesion: 0.08
Nodes (23): open_attempt(), OpenAttempt, reopen_rows(), resume_note(), resume_ready(), BuildError, _leftovers(), attempt_branch() (+15 more)

### Community 27 - "test_readiness.py"
Cohesion: 0.22
Nodes (19): Epic, item(), ready_project(), statuses(), story(), test_a_dirty_checkout_fails_the_run_of_checks(), test_a_ready_story(), test_all_done_fails() (+11 more)

### Community 28 - "test_publisher_api.py"
Cohesion: 0.08
Nodes (29): check_upload(), _docx(), extract_text(), FileRejected, _pdf(), _plain(), docx_bytes(), proposal() (+21 more)

### Community 29 - "load_plan"
Cohesion: 0.12
Nodes (28): ApprovalError, approve_plan(), _check(), _comment(), JiraWriteError, mark_superseded(), _pair(), _waiting() (+20 more)

### Community 30 - "test_guard.py"
Cohesion: 0.10
Nodes (33): check_against_jira(), check_plan(), _documentation_rule(), is_documentation(), _norm(), parse_plan(), _Reader, _story() (+25 more)

### Community 31 - "get_session"
Cohesion: 0.06
Nodes (25): db_session(), list_projects(), lifespan(), find_run(), project_root(), get_engine(), get_session(), session_factory() (+17 more)

### Community 32 - "run_directory"
Cohesion: 0.07
Nodes (43): run_directory(), unsettle(), attempt_dir(), AttemptLog, agent_file_of(), guard(), settle_task(), settle_waiting() (+35 more)

### Community 33 - "test_settings.py"
Cohesion: 0.15
Nodes (18): clean_env(), load(), test_a_path_with_a_hidden_escape_character_is_rejected(), test_defaults_when_nothing_is_set(), test_docs_dir(), test_docs_dir_must_be_inside_the_project(), test_empty_values_in_env_file_mean_not_set(), test_ensure_dirs_creates_folders() (+10 more)

### Community 34 - "FastAPI"
Cohesion: 0.31
Nodes (3): health(), HealthOut, ProjectOut

### Community 35 - "Settings"
Cohesion: 0.04
Nodes (31): create_app(), load_settings(), get_settings(), Settings, check(), main(), story(), kind() (+23 more)

### Community 36 - "json"
Cohesion: 0.09
Nodes (48): main(), docs_folder(), plan_story(), jira_board(), planned(), planner(), project(), commands_project() (+40 more)

### Community 37 - "validate_base_ref"
Cohesion: 0.50
Nodes (3): validate_base_ref(), test_bad_base_branches_are_refused(), test_good_base_branches()

### Community 38 - "Agent Brigade CLAUDE.md"
Cohesion: 0.12
Nodes (18): Agent Brigade CLAUDE.md, Agent runner (claude_runner), Planner agent, Planner JSON plan answer, Re-plan flow, Publisher agent, pipeline.publisher.cli read-only tool, Choosing the Epic procedure (+10 more)

### Community 39 - "team_project"
Cohesion: 0.10
Nodes (52): write_check_report(), line(), answer_of_reviewer(), answer_of_tester(), built_and_checked(), team_project(), TeamRunner, steps() (+44 more)

### Community 40 - "uploads.py"
Cohesion: 0.21
Nodes (11): chat_folder(), find(), list_files(), safe_name(), save(), stored_names(), StoredFile, test_a_name_that_is_not_a_stored_name_is_not_saved() (+3 more)

### Community 41 - "pytest"
Cohesion: 0.11
Nodes (29): parse_planner_answer(), save_plan(), validate_tasks(), builder_prompt(), _cut(), _list(), test_a_key_that_is_not_a_jira_key_is_refused(), document() (+21 more)

### Community 42 - "db/__init__.py"
Cohesion: 0.06
Nodes (28): AgentRun, doc_reviewer_request(), documenter_request(), limits(), DocResult, format_doc_result(), write_doc_result(), outside_the_list() (+20 more)

### Community 43 - "answer"
Cohesion: 0.23
Nodes (14): answer(), entry(), merge(), test_a_good_answer_becomes_the_plan_and_records_only_new_jira_links(), test_a_jira_dependency_the_planner_left_out_is_put_back(), test_bad_dependencies_are_refused(), test_cycles_sizes_paths_and_empty_outcomes_are_refused(), test_doc_targets_must_be_in_the_docs_folder() (+6 more)

### Community 44 - "SubTask"
Cohesion: 0.07
Nodes (38): Attempt, BudgetReservation, Check, Merge, SubTask, agent_runs_of(), attempt_of(), BuildRecordError (+30 more)

### Community 46 - "story_loop.py"
Cohesion: 0.10
Nodes (14): BackgroundSync, make_sync(), StorySync, StoryResult, TaskOutcome, write_story_report(), result(), SlowSync (+6 more)

### Community 47 - "steps"
Cohesion: 0.11
Nodes (17): runs-on, steps, jobs, checks, name, on, pull_request, push (+9 more)

### Community 48 - "Launch"
Cohesion: 0.18
Nodes (19): Launch, write_launch(), build_state(), _ended(), _report(), test_a_launch_record_is_read_back(), test_the_record_file_is_plain_json_a_person_can_read(), alive() (+11 more)

### Community 49 - "Orchestrator"
Cohesion: 0.12
Nodes (14): Agent Brigade Technical Document, Agent Brigade, Story budget and reservations, Builder agent, Worktree isolation per sub-task, Four locks, Merging into the story branch, Orchestrator (+6 more)

### Community 50 - "test_doc_task_run.py"
Cohesion: 0.17
Nodes (21): stuck(), test_a_false_sentence_is_reported_with_the_reason(), test_nothing_is_committed_and_the_recorded_outcome_is_not_changed(), test_the_command_prints_the_verdict_and_exits_by_it(), test_the_cost_of_the_review_is_recorded_as_an_agent_run(), test_the_reviewer_alone_judges_the_document_as_it_is(), test_the_stage_word_of_the_task_is_put_back(), attempt() (+13 more)

### Community 51 - "_Loop"
Cohesion: 0.08
Nodes (4): TaskInterrupted, Hearing, _key(), _Loop

### Community 52 - "pathlib"
Cohesion: 0.04
Nodes (30): write_json_atomic(), utc_now(), BuildResult, format_build(), _money(), write_build_report(), LoopStartError, run_flow() (+22 more)

### Community 53 - "thread.js"
Cohesion: 0.29
Nodes (12): add(), clearThread(), createdLinks(), fileChip(), linkItem(), notice(), publisherBubble(), replay() (+4 more)

### Community 54 - "planning.js"
Cohesion: 0.38
Nodes (13): card(), check(), epicShown(), hit(), init(), load(), notice(), plan() (+5 more)

### Community 55 - "story"
Cohesion: 0.21
Nodes (19): replan_story(), story(), work_item(), Client, jira(), first_plan(), test_a_plan_of_another_story_or_a_missing_run_is_named(), test_a_refused_replan_leaves_the_old_plan_waiting() (+11 more)

### Community 56 - "test_layers.py"
Cohesion: 0.27
Nodes (8): layer_of(), module_name(), runtime_imports(), visit(), source_files(), test_no_module_imports_a_layer_above_it(), test_the_check_sees_runtime_imports_and_skips_type_checking_ones(), violations()

### Community 57 - "publisher.js"
Cohesion: 0.44
Nodes (12): autoGrow(), confirm(), init(), loadChats(), newChat(), openChat(), reportProblems(), send() (+4 more)

### Community 58 - "Publisher screen (chat UI)"
Cohesion: 0.20
Nodes (12): Chat ID badge (PUB-001234), Jira items creation notice, EPIC-101: CSV Summariser, JIRA Plan card (Epic, Stories, Sub-tasks tree), Message composer (attach, send), Previous Chats collapsible panel, Publisher screen (chat UI), Sidebar navigation (Publisher, Planning, Orchestrator) (+4 more)

### Community 59 - "Web page (five tabs)"
Cohesion: 0.22
Nodes (11): Delivery tab, Documenter agent, Orchestrator tab, Planning tab, Web page (five tabs), frontend/index.html page shell, SVG icon sprite, Orchestrator panel placeholder (+3 more)

### Community 60 - "EPIC-101: CSV Summariser"
Cohesion: 0.22
Nodes (10): EPIC-101: CSV Summariser, JIRA Projects and Epics panel, Plan button (per story), Planning screen (Agent Brigade UI), Sidebar navigation (Publisher, Planning, Orchestrator), STORY-101: CSV Upload & Validation, STORY-102: Data Analysis & Summary Generation, STORY-103: Visualizations & Output (+2 more)

### Community 61 - "Publisher panel section"
Cohesion: 0.20
Nodes (10): GitHub optional tracker, Jira Cloud tracker, Jira status, label and comment flow, Publish guard, Jira Publisher agent, Publisher tab, Tracker adapters (Jira, GitHub), Previous chats drawer (+2 more)

### Community 62 - "plan-tree.js"
Cohesion: 0.42
Nodes (7): badge(), details(), el(), gist(), icon(), keyLabel(), render()

### Community 63 - "orchestrator.js"
Cohesion: 0.18
Nodes (21): foldLeft(), init(), openRun(), paintRun(), paintStories(), paintTask(), pickTask(), readAll() (+13 more)

### Community 64 - "StoryRun"
Cohesion: 0.12
Nodes (21): build_tree(), EpicNode, StoryNode, StoryRun, fail_unfinished(), get_run(), latest_runs(), _of_story() (+13 more)

### Community 65 - "app.js"
Cohesion: 0.31
Nodes (5): getJson(), loadProjects(), recall(), start(), TABS

### Community 66 - "Planning Screen (plan view for story KAN-10)"
Cohesion: 0.32
Nodes (8): Approve Plan / Re-plan actions, JIRA Projects and Epics tree (KAN Ledger CLI, KAN-9 Reports), Plan for Story panel (epic, run ID, branch, model, summary), Planning Screen (plan view for story KAN-10), Sidebar navigation (Publisher, Planning, Orchestrator), Story list with Plan buttons (KAN-10, KAN-11, KAN-12) and subtasks, Sync from JIRA button, Task card T1 (needs, run as, files, accept, outcome, verify, read, notes)

### Community 67 - "prohibitions"
Cohesion: 0.39
Nodes (3): prohibitions(), test_forbidding_text_is_found(), test_ordinary_text_passes()

### Community 68 - "FastAPI backend"
Cohesion: 0.29
Nodes (6): Backend JSON API, FastAPI backend, SQLite database (brigade.db), Live events (events.jsonl, SSE), Overview tab, Settings and environment variables

### Community 69 - "plan-view.js"
Cohesion: 0.46
Nodes (7): budgetLines(), commandRows(), header(), links(), metrics(), notes(), render()

### Community 70 - "story-card.js"
Cohesion: 0.52
Nodes (6): badge(), button(), panel(), render(), runLine(), viewButton()

### Community 71 - "project"
Cohesion: 0.10
Nodes (21): release(), beating(), attempts(), StopOnceHolding, test_a_continued_task_waits_for_its_turn_like_any_other(), test_a_loop_that_is_running_puts_a_continued_task_back_to_work(), test_a_new_loop_continues_a_stopped_task_in_the_same_attempt(), test_a_new_loop_deletes_the_report_of_the_old_one_before_it_starts() (+13 more)

### Community 72 - "check-panel.js"
Cohesion: 0.53
Nodes (4): chips(), headline(), problem(), render()

### Community 73 - "plan-side.js"
Cohesion: 0.60
Nodes (5): approvalBar(), notice(), notices(), render(), runStrip()

### Community 74 - "Agent runner"
Cohesion: 0.40
Nodes (5): Agent runner, Claude Code CLI runtime, Environment allowlist for agents, No sandbox limitation, Threats and controls

### Community 75 - "Plan (plan.json)"
Cohesion: 0.40
Nodes (5): Approve and re-plan, Plan (plan.json), Planner agent, Readiness checks, Target project and CLAUDE.md

### Community 76 - "epic-list.js"
Cohesion: 0.60
Nodes (3): epicButton(), rail(), render()

### Community 77 - "Review Focus"
Cohesion: 0.24
Nodes (10): Review Focus, Task 2: The report's shape, Task 4: Database checks (spec checks 5, 7), Task 6: The text view and older plans, Task 7: The Planning screen, Task 8: Documentation and full verification, badges(), needs() (+2 more)

### Community 78 - "story-state.js"
Cohesion: 0.60
Nodes (3): describe(), newTally(), tally()

### Community 79 - "Agent Brigade logo"
Cohesion: 0.83
Nodes (4): Agent Brigade logo, Blue and orange ring connecting agents, Central orchestrator robot (large, glowing eyes, orange-rimmed visor), Four surrounding agent robots

### Community 80 - "render"
Cohesion: 0.83
Nodes (3): clear(), pick(), render()

### Community 82 - "agent_stream.py"
Cohesion: 0.11
Nodes (15): AgentStory, _dict(), _dump(), _list(), _money(), _edits_detail(), _file_title(), last_line() (+7 more)

### Community 83 - "main"
Cohesion: 0.16
Nodes (22): LoopRun, main(), parser(), format_tester(), _names(), TesterResult, write_tester_result(), test_a_builder_that_stops_with_an_error_exits_with_2() (+14 more)

### Community 84 - "agent_conversation.py"
Cohesion: 0.10
Nodes (6): Task 4: Wire the Planner, Conversation, PlanningError, ProjectChanged, Purse, usage()

### Community 95 - "project_commands.py"
Cohesion: 0.11
Nodes (23): _candidate_documents(), check_command_lists(), check_commands(), check_provenance(), _command(), empty_commands(), _linked_doc(), _normal() (+15 more)

### Community 98 - "testfiles.py"
Cohesion: 0.06
Nodes (38): extra_files(), is_secret_file(), normalize(), protected(), under(), files_that_lost_tests(), holds_a_test(), is_test_path() (+30 more)

### Community 99 - "progress.py"
Cohesion: 0.14
Nodes (8): AgentOut, AttemptOut, MergeOut, ProgressOut, TaskOut, _agent(), ProgressService, TaskRows

### Community 102 - "test_continue_all_restart.py"
Cohesion: 0.21
Nodes (8): test_a_run_whose_loop_is_alive_is_not_restarted(), test_a_used_up_budget_refuses_the_restart(), test_with_a_retry_left_a_new_loop_is_started_to_retry_it(), test_with_no_retry_left_it_says_why_and_starts_nothing(), world(), Launcher, Processes, world()

### Community 104 - "Item"
Cohesion: 0.11
Nodes (21): mask_secrets(), feed(), Item, _safe(), shorten(), stable_index(), test_a_bearer_token_keeps_the_word_bearer(), test_a_secret_assignment_keeps_its_name_and_hides_the_value() (+13 more)

### Community 105 - "settled"
Cohesion: 0.14
Nodes (28): ask(), clear_request(), _path(), pending(), reason_of(), request_path(), settle(), settled() (+20 more)

### Community 106 - "test_interrupted.py"
Cohesion: 0.11
Nodes (24): clear_stale_lock(), _log(), notice(), reap_orphan(), unfinished_keys(), agent_record_path(), died_in_the_middle(), newest() (+16 more)

### Community 107 - "sources.py"
Cohesion: 0.13
Nodes (17): attempt_items(), available(), _checked(), FeedError, _path(), story_log_items(), test_a_build_attempt_has_no_documentation_tabs(), test_the_documenter_and_its_reviewer_have_their_own_tabs() (+9 more)

### Community 108 - "AgentError"
Cohesion: 0.09
Nodes (13): AgentError, AgentReply, AgentRequest, _added(), ask_for_report(), Asked, _spent(), _sum() (+5 more)

### Community 109 - "agent_reports.py"
Cohesion: 0.09
Nodes (35): _entries(), extract_json(), _number(), parse_reviewer(), parse_tester(), ReportError, ReviewerReport, TesterReport (+27 more)

### Community 110 - "_ask"
Cohesion: 0.15
Nodes (13): attempt_paths(), commit_attempt(), diff_for_review(), commit_message(), commit_staged(), stage_paths(), staged_diff(), test_a_deletion_is_staged_and_odd_names_are_taken_literally() (+5 more)

### Community 111 - "doc_task_run.py"
Cohesion: 0.06
Nodes (39): record_outcome(), rows_of_attempt(), set_stage(), decide_doc_task(), DocDecision, _lines(), _newest(), review_only() (+31 more)

### Community 112 - "test_merge_git.py"
Cohesion: 0.15
Nodes (22): failure_text(), MergeResult, _fail(), merge_feedback(), _merge_locked(), head_commit(), abort_merge(), begin_merge() (+14 more)

### Community 113 - "GitError"
Cohesion: 0.11
Nodes (27): GitError, add_attempt_worktree(), add_story_worktree(), branch_exists(), create_branch(), _free(), list_worktrees(), WorktreeInfo (+19 more)

### Community 114 - ".run"
Cohesion: 0.13
Nodes (8): claude_settings(), read_events(), parse_reply(), _reply(), stop_reason(), _table(), _text(), test_settings_allow_each_line_under_each_shell_and_deny_the_rest()

### Community 115 - "test_stream_events.py"
Cohesion: 0.12
Nodes (22): AgentStopped, wait_for(), Clock, test_a_process_that_ends_by_itself_is_done(), test_a_stop_asked_before_the_start_means_the_agent_is_never_started(), test_a_stop_during_the_run_kills_the_agent_and_says_it_was_stopped(), test_a_stop_file_that_never_appears_changes_nothing(), test_the_stop_file_appearing_ends_the_wait_as_stopped() (+14 more)

### Community 116 - "wanted"
Cohesion: 0.11
Nodes (26): _path(), spent(), wanted(), remove_worktree(), go(), interrupted(), stopped(), test_a_cancelled_task_is_final() (+18 more)

### Community 117 - "project"
Cohesion: 0.11
Nodes (39): catch_up(), run_story(), world(), test_a_story_loop_beats_for_as_long_as_it_runs(), test_a_board_that_missed_the_whole_run_is_caught_up_from_the_report(), test_a_run_without_a_report_is_refused(), test_the_command_exits_1_with_the_reason(), test_without_jira_set_up_it_says_so() (+31 more)

### Community 118 - "run_doc_task"
Cohesion: 0.15
Nodes (18): DocTaskOutcome, run_doc_task(), look(), completed(), _path(), resume_stage(), save(), format_judge() (+10 more)

### Community 119 - "decide.py"
Cohesion: 0.07
Nodes (42): _build_problems(), _clip(), _criterion(), decide(), Decision, Findings, notes(), problems() (+34 more)

### Community 120 - "test_context_evidence.py"
Cohesion: 0.22
Nodes (21): opened_files(), report(), check(), events(), opened(), project(), refused(), test_a_file_listed_but_never_opened_is_refused() (+13 more)

### Community 121 - "test_agent_record.py"
Cohesion: 0.15
Nodes (12): AgentRecord, read_record(), recorded(), _request(), test_a_damaged_or_foreign_note_reads_as_none(), test_the_note_exists_only_while_the_block_runs(), test_the_note_goes_even_when_the_block_fails(), test_the_note_is_cleared_when_the_agent_is_killed_for_taking_too_long() (+4 more)

### Community 122 - "builder_session.py"
Cohesion: 0.14
Nodes (12): limits(), reviewer_request(), tester_request(), allowed_commands(), builder_request(), deny_rules(), test_the_reviewer_can_only_read_and_the_tester_can_edit(), test_on_windows_the_drive_becomes_a_folder_in_every_rule() (+4 more)

### Community 123 - "test_run_control_api.py"
Cohesion: 0.15
Nodes (14): Launcher, Processes, start(), story_lines(), test_a_finished_run_is_not_started_again(), test_a_paused_run_is_continued_not_started(), test_a_run_that_is_not_in_the_project_is_not_found(), test_a_run_that_stopped_or_was_interrupted_is_continued_not_started() (+6 more)

### Community 124 - "AgentLimit"
Cohesion: 0.23
Nodes (12): AgentLimit, asked(), hit(), test_a_limit_in_a_stream_keeps_what_it_spent(), test_a_limit_is_still_an_agent_error_for_every_caller_that_catches_one(), test_any_other_failure_is_not_a_limit(), test_running_out_of_time_in_a_stream_is_a_limit_too(), test_running_out_of_time_is_a_limit_with_nothing_to_record() (+4 more)

### Community 125 - "Fields"
Cohesion: 0.20
Nodes (7): _action(), _criterion(), Fields, normal_path(), _task(), checked_responses(), _objections()

### Community 126 - "go"
Cohesion: 0.12
Nodes (24): go(), interrupted(), Launcher, Processes, stopped(), test_a_cancelled_task_is_final(), test_a_continue_whose_worktree_is_gone_is_refused_and_keeps_the_stop(), test_a_merged_task_is_done() (+16 more)

### Community 127 - "test_reset.py"
Cohesion: 0.17
Nodes (13): _remove(), reset_run(), ResetResult, delete_branches(), finished(), locked(), test_a_folder_that_frees_itself_while_we_retry_is_removed(), test_a_folder_that_will_not_go_is_reported_not_a_crash_and_the_rest_is_removed() (+5 more)

### Community 128 - "agent_items"
Cohesion: 0.27
Nodes (17): agent_items(), test_a_call_without_a_result_yet_is_pending(), test_a_failed_result_is_an_error_and_a_refused_one_is_blocked(), test_a_failed_run_is_an_error(), test_a_missing_file_has_no_items(), test_a_rate_limit_warning_and_a_block_are_shown(), test_a_time_inside_the_event_wins_over_the_times_file(), test_a_tool_call_is_paired_with_its_result_and_shows_the_path_inside_the_worktree() (+9 more)

### Community 129 - "step_items.py"
Cohesion: 0.19
Nodes (13): _builder_outcome(), _count(), _judge_outcome(), _lines(), _make(), _merge_outcome(), _single(), _skipped() (+5 more)

### Community 130 - "orchestrator_items"
Cohesion: 0.33
Nodes (17): orchestrator_items(), step(), test_a_builder_that_failed_shows_its_error(), test_a_finish_whose_start_is_missing_is_shown_with_its_outcome(), test_a_judge_that_did_not_finish_the_task_is_an_error(), test_a_line_that_is_not_a_step_is_skipped(), test_a_merge_that_did_not_happen_is_an_error(), test_a_started_step_waits_for_its_finish_and_then_holds_the_outcome() (+9 more)

### Community 131 - "services/planning.py"
Cohesion: 0.14
Nodes (10): _finish(), JobContext, _plan(), _planning_total(), PlanningJob, run_job(), TreeView, Executor (+2 more)

### Community 132 - "plan_order.py"
Cohesion: 0.14
Nodes (20): _ancestors(), visit(), _check_dependencies(), check_order(), _enforce_parallel_safety(), _normalized_files(), overlapping_tasks(), _reject_cycles() (+12 more)

### Community 133 - "role_settings"
Cohesion: 0.14
Nodes (21): _bad(), format_table(), load_profiles(), main(), _positive(), _profile(), Profiles, profiles() (+13 more)

### Community 134 - "run_lock"
Cohesion: 0.19
Nodes (9): file_lock(), LockError, merge_lock(), run_lock(), test_the_lock_allows_one_merge_at_a_time_and_is_always_released(), test_a_second_story_loop_on_the_same_run_is_refused(), test_the_lock_is_released_when_the_loop_ends_even_by_an_error(), test_the_refusal_names_the_file_to_delete_after_a_crash() (+1 more)

### Community 137 - "test_task_limit.py"
Cohesion: 0.17
Nodes (17): _script(), agent_rows(), LimitRunner, newest(), stop_at(), test_a_builder_that_runs_out_of_turns_stops_its_task_instead_of_failing_it(), test_a_cancel_asked_before_the_limit_is_not_turned_into_a_stop(), test_a_limit_with_no_usage_to_record_still_stops_the_task() (+9 more)

### Community 138 - "measure_attempt"
Cohesion: 0.14
Nodes (12): CheckReport, measure_attempt(), verify_lines(), check_rows(), format_checks(), _names(), task(), test_a_task_that_changed_nothing_fails_even_when_its_lines_pass() (+4 more)

### Community 139 - "command_line"
Cohesion: 0.15
Nodes (9): _by_psutil(), command_line(), _windows_command_line(), test_a_process_that_has_ended_has_no_command_line(), test_on_windows_powershell_is_the_fallback_when_psutil_cannot_say(), test_on_windows_the_quick_way_is_used_and_powershell_is_not_started(), test_psutil_reads_the_command_line_of_a_running_process_and_none_of_a_gone_one(), test_the_command_line_of_a_running_process_is_found() (+1 more)

### Community 140 - "agent_definitions"
Cohesion: 0.15
Nodes (7): agent_definitions(), AgentFileError, split_agent_file(), test_a_bad_file_is_refused(), test_a_missing_file_is_refused(), test_header_and_body_are_split(), test_the_definition_is_what_claude_code_takes()

### Community 141 - "run_git"
Cohesion: 0.14
Nodes (14): Task 1: Uncut input, 1. Uncut input, changed_files(), changed_paths(), current_branch(), _foreign_branches(), _foreign_worktrees(), _is_ours() (+6 more)

### Community 142 - "TaskControlService"
Cohesion: 0.16
Nodes (8): RunLineOut, StartedOut, StopAllOut, StoryLineOut, TaskControlOut, Conflict, RunControlService, TaskControlService

### Community 143 - "review_session.py"
Cohesion: 0.17
Nodes (11): WorkItem, _clean(), _money(), _numbered(), plan_as_json(), planner_prompt(), _said(), story_block() (+3 more)

### Community 144 - "stages/__init__.py"
Cohesion: 0.08
Nodes (24): retryable_keys(), make_client(), test_a_run_that_is_not_in_the_project_is_not_found(), test_a_source_key_or_number_that_cannot_exist_is_refused(), test_a_task_that_has_not_started_is_waiting_with_no_attempts(), test_an_agents_stream_is_shown_masked_and_cut_and_whole_only_when_asked(), test_progress_lists_every_task_with_its_attempts_agents_cost_and_merge(), world() (+16 more)

### Community 145 - "api/run_control.py"
Cohesion: 0.33
Nodes (11): cancel_task(), continue_run(), continue_task(), continuing(), service(), start(), stop_all(), stop_task() (+3 more)

### Community 146 - "merge_attempt"
Cohesion: 0.16
Nodes (14): plan_path(), merge_attempt(), _name(), start_blockers(), task_states(), blockers(), test_a_dependent_waits_until_its_dependency_is_merged_not_only_done(), test_a_failed_dependency_keeps_its_dependents_waiting() (+6 more)

### Community 147 - "test_stage_report_api.py"
Cohesion: 0.29
Nodes (9): report(), test_a_damaged_report_counts_as_not_written(), test_a_run_that_does_not_exist_is_not_found(), test_a_secret_in_a_report_is_masked_before_it_leaves(), test_a_stage_key_or_number_that_cannot_exist_is_refused(), test_a_stage_that_has_not_written_yet_says_so_instead_of_failing(), test_nothing_the_page_does_not_need_is_sent(), test_the_builder_box_has_what_changed_what_it_said_and_what_it_cost() (+1 more)

### Community 148 - "services/overview.py"
Cohesion: 0.10
Nodes (29): attempt_events(), overview(), overview_runs(), overview_service(), progress(), run(), service(), stage_report() (+21 more)

### Community 149 - "events.py"
Cohesion: 0.29
Nodes (6): events_path(), read_events(), record(), test_a_run_without_events_reads_as_empty(), test_a_torn_last_line_from_a_crash_is_skipped(), test_events_are_read_back_in_the_order_they_were_recorded()

### Community 150 - "test_chat.py"
Cohesion: 0.20
Nodes (14): FakeRunner, jira(), make_chat(), plan_reply(), test_a_checked_plan_is_returned_without_its_block(), test_a_failed_run_is_raised(), test_a_fix_reply_without_a_plan_block_is_reported(), test_a_later_message_resumes_the_given_session() (+6 more)

### Community 151 - "json_lines"
Cohesion: 0.29
Nodes (5): json_lines(), read_lines(), test_a_missing_file_has_no_lines(), test_lines_keep_their_line_numbers_when_one_is_bad(), test_undecodable_bytes_do_not_stop_reading()

### Community 152 - "plan_view.py"
Cohesion: 0.22
Nodes (9): _budget_lines(), _command_lines(), _footer(), _header(), _replan_lines(), _task_lines(), profile_for(), describe() (+1 more)

### Community 153 - "Design: a systematic Planner with a Plan Reviewer"
Cohesion: 0.10
Nodes (20): 2. The Planner's method (`planner.md`), 3. The context report, 4. Checks in code, 5. The Plan Reviewer, 6. The loop, 7. The Planning screen, 8. Documentation, Anti-goals (+12 more)

### Community 154 - "builder_run.py"
Cohesion: 0.08
Nodes (44): format_rows(), build_attempt(), _feedback(), _limits(), _now(), _row(), _start_rows(), _sub_task_id() (+36 more)

### Community 155 - "orch-model.js"
Cohesion: 0.25
Nodes (6): cancelRule(), continueRule(), newest(), rules(), stopRule(), taskWord()

### Community 156 - "claude_md_check.py"
Cohesion: 0.36
Nodes (6): check_project(), _claude_md(), _docs(), Finding, section_headings(), _sections()

### Community 157 - "context_evidence.py"
Cohesion: 0.20
Nodes (11): _all_cited(), _blocks(), check_context_report(), cited_problems(), _events(), _is_secret(), read_problems(), _readable_text() (+3 more)

### Community 158 - "loop_alive"
Cohesion: 0.18
Nodes (8): fresh(), _lock_pid(), loop_alive(), test_a_beat_that_stopped_is_not_fresh(), test_a_loop_beats_while_it_runs_and_the_file_goes_when_it_ends(), test_an_action_still_looks_at_the_process_even_with_a_fresh_beat(), test_the_page_trusts_a_fresh_beat_and_never_looks_at_the_process(), test_without_a_beat_the_process_is_looked_at_as_before()

### Community 159 - "test_context_checks.py"
Cohesion: 0.30
Nodes (17): action(), cited(), criterion(), entry(), task(), problems(), test_a_complete_report_has_no_problem(), test_an_unknown_or_repeated_entry_is_named() (+9 more)

### Community 160 - "Design: the Planner reports what it read and reuses, and Brigade checks it (plan B)"
Cohesion: 0.10
Nodes (19): 1. Uncut input, 2. Reading order (`.claude/agents/planner.md`), 3. The context report, 4. The checks (new file `pipeline/planning/context_report.py`), 6. What a person sees, 7. Documentation, Anti-goals, Approaches (+11 more)

### Community 161 - "builder.md"
Cohesion: 0.33
Nodes (5): Overview, What to do, What you must not do, Where you work, Your answer

### Community 162 - "reviewer.md"
Cohesion: 0.33
Nodes (5): Overview, What to do, What you must not do, Where you work, Your answer

### Community 163 - "tester.md"
Cohesion: 0.33
Nodes (5): Overview, What to do, What you must not do, Where you work, Your answer

### Community 164 - "orch-feed.js"
Cohesion: 0.53
Nodes (5): create(), draw(), rowFor(), row(), view()

### Community 165 - "orch-run.js"
Cohesion: 0.83
Nodes (3): button(), render(), summary()

### Community 166 - "orch-stories.js"
Cohesion: 0.83
Nodes (3): bar(), card(), render()

### Community 167 - "test_review_loop.py"
Cohesion: 0.25
Nodes (17): review(), revised(), run(), test_a_changed_project_saves_nothing_even_when_a_plan_exists(), writes(), test_a_failed_reviewer_saves_the_plan_as_not_reviewed(), test_a_failed_revision_keeps_the_last_valid_plan_and_its_objection(), test_a_failed_second_review_keeps_the_revised_plan_and_the_earlier_objection() (+9 more)

### Community 178 - "path_rule"
Cohesion: 0.24
Nodes (6): planner_request(), read_only_rules(), path_rule(), secret_rules(), test_path_rules_use_two_slashes_and_the_windows_drive_as_a_folder(), test_secret_rules_cover_every_env_file_in_every_folder()

### Community 180 - "Tasks"
Cohesion: 0.12
Nodes (14): Global Constraints, Planner and Plan Reviewer Implementation Plan, Review Focus, Task 1: Uncut input, numbered criteria, Task 2: Report shape and coverage (checks 1-6), Task 3: Evidence and reads (checks 7-9), Task 5: Plan Reviewer and loop, Task 6: Totals (+6 more)

### Community 181 - "doc_kind.py"
Cohesion: 0.23
Nodes (8): documentation_keys(), is_documentation_task(), is_documentation_title(), test_a_documentation_title_is_recognised(), test_a_plan_without_a_documentation_task_gives_no_keys(), test_a_task_without_a_title_is_not_documentation(), test_anything_else_is_not(), test_the_keys_come_back_in_plan_order()

### Community 182 - "context_view.py"
Cohesion: 0.28
Nodes (10): _action_lines(), _coverage_lines(), header_lines(), _label(), _named(), open_count(), _review_lines(), _suggested() (+2 more)

### Community 183 - "documentation_settings"
Cohesion: 0.26
Nodes (9): _bad(), documentation_settings(), _number(), table(), test_a_missing_file_or_section_is_named(), test_an_unknown_role_is_refused(), test_each_role_reads_its_own_limits(), test_mistakes_in_the_table_are_named() (+1 more)

### Community 184 - "launch_loop"
Cohesion: 0.18
Nodes (8): launch_loop(), loop_command(), read_launch(), spawn_detached(), test_a_detached_process_outlives_its_caller_and_can_be_found(), test_a_run_never_launched_has_no_record(), test_launching_records_the_process_and_runs_it_from_the_repository_folder(), test_the_loop_command_names_the_run_and_the_module()

### Community 185 - "test_control_launch.py"
Cohesion: 0.24
Nodes (9): is_loop_process(), lines(), test_a_damaged_record_reads_as_none(), test_a_loop_started_by_hand_is_found_by_its_lock_file(), test_a_process_with_the_loops_command_line_is_ours(), test_a_reused_process_id_does_not_count_as_the_loop(), test_any_other_command_line_is_not_ours(), test_nothing_recorded_and_no_lock_means_not_alive() (+1 more)

### Community 186 - "context_checks.py"
Cohesion: 0.29
Nodes (5): _action_problems(), coverage_problems(), _criteria_problems(), planned_files(), _uncovered()

### Community 187 - "test_review_session.py"
Cohesion: 0.30
Nodes (10): read_project(), refused(), response(), said(), test_a_bad_review_is_named(), test_a_first_plan_needs_no_response(), test_a_reviewers_evidence_must_have_been_read(), test_an_unknown_or_repeated_review_is_named() (+2 more)

### Community 188 - "orch-overview.js"
Cohesion: 0.47
Nodes (9): drawChart(), drawTable(), go(), init(), open(), paint(), read(), say() (+1 more)

### Community 189 - "test_context_report.py"
Cohesion: 0.33
Nodes (7): parse_report(), refused(), test_a_badly_formed_report_names_the_field(), test_a_good_report_is_returned_as_given(), test_a_missing_report_is_said(), test_every_problem_is_named_at_once(), test_paths_are_written_one_way()

### Community 190 - "plan-report.js"
Cohesion: 0.47
Nodes (8): actions(), banner(), coverage(), details(), openCount(), overview(), reviewerRows(), task()

### Community 191 - "orch-chart.js"
Cohesion: 0.50
Nodes (7): ADR-0003, bars(), grid(), legend(), render(), svg(), tip()

### Community 192 - "test_project_root.py"
Cohesion: 0.33
Nodes (3): test_a_failure_is_not_kept_so_fixing_the_folder_and_retrying_works(), test_a_found_repository_is_not_asked_of_git_again(), git()

### Community 193 - "plan-reviewer.md"
Cohesion: 0.29
Nodes (6): Answer, Method, Overview, Untrusted input, What to object to, Where the project is

### Community 194 - "orch-diff.js"
Cohesion: 0.52
Nodes (6): compare(), line(), mark(), pairs(), parse(), render()

### Community 195 - "doc-reviewer.md"
Cohesion: 0.33
Nodes (5): Overview, What to do, What you must not do, Where you work, Your answer

### Community 196 - "documenter.md"
Cohesion: 0.33
Nodes (5): Overview, What to do, What you must not do, Where you work, Your answer

### Community 198 - "orch-markdown.js"
Cohesion: 0.80
Nodes (4): inline(), list(), render(), table()

### Community 200 - "Planner Context Report Implementation Plan"
Cohesion: 0.50
Nodes (3): File Structure, Global Constraints, Planner Context Report Implementation Plan

## Knowledge Gaps
- **50 isolated node(s):** `ADR-0003`, `agent-brigade`, `Planner JSON plan answer`, `Re-plan flow`, `Publisher plan block` (+45 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1295 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **45 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Settings` connect `Settings` to `services/planning.py`, `.__init__`, `ContinueService`, `hook.py`, `planner.py`, `chat.py`, `TaskControlService`, `JiraClient`, `test_jira_sync.py`, `merge_attempt`, `readiness.py`, `services/overview.py`, `services/publisher.py`, `client.py`, `test_cli.py`, `test_chat.py`, `stage_setup.py`, `BuildError`, `builder_run.py`, `test_publisher_api.py`, `test_readiness.py`, `get_session`, `run_directory`, `test_settings.py`, `json`, `db/__init__.py`, `SubTask`, `story_loop.py`, `_Loop`, `pathlib`, `story`, `test_project_root.py`, `progress.py`, `doc_task_run.py`, `test_merge_git.py`, `project`, `run_doc_task`, `test_reset.py`?**
  _High betweenness centrality (0.051) - this node is a cross-community bridge._
- **Are the 101 inferred relationships involving `get_session()` (e.g. with `lifespan()` and `.overview()`) actually correct?**
  _`get_session()` has 101 INFERRED edges - model-reasoned connections that need verification._
- **What connects `ADR-0003`, `agent-brigade`, `Planner JSON plan answer` to the rest of the system?**
  _50 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `read_story` be split into smaller, more focused modules?**
  _Cohesion score 0.06554019457245264 - nodes in this community are weakly interconnected._
- **Why does `get_session()` connect `get_session` to `services/planning.py`, `init_db`, `PlanningService`, `ContinueService`, `test_task_limit.py`, `TaskControlService`, `test_jira_sync.py`, `facts.py`, `stages/__init__.py`, `merge_attempt`, `test_planning_api.py`, `services/publisher.py`, `builder_run.py`, `BuildError`, `run_directory`, `Settings`, `team_project`, `db/__init__.py`, `SubTask`, `story_loop.py`, `test_doc_task_run.py`, `pathlib`, `StoryRun`, `project`, `progress.py`, `test_continue_all_restart.py`, `test_interrupted.py`, `doc_task_run.py`, `wanted`, `test_run_control_api.py`, `go`, `test_reset.py`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Are the 45 inferred relationships involving `Settings` (e.g. with `ProgressService` and `PublisherService`) actually correct?**
  _`Settings` has 45 INFERRED edges - model-reasoned connections that need verification._
- **Should `init_db` be split into smaller, more focused modules?**
  _Cohesion score 0.07955596669750231 - nodes in this community are weakly interconnected._