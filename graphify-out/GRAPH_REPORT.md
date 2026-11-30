# Graph Report - agent-brigade  (2026-11-27)

## Corpus Check
- 421 files · ~191,804 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 16 file(s) not represented in the graph (top: .css 7, (none) 5, .example 1)

## Summary
- 4963 nodes · 16487 edges · 238 communities (186 shown, 52 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 1069 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8f79c270`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- ClaudeCliRunner
- planner_limits
- read_story
- PlanValidationError
- planned
- opened_files
- StoryRun
- api/publisher.py
- wanted_for
- story_plan.py
- test_transcript.py
- TrackerError
- api/planning.py
- run_command
- JiraClient
- test_jira_sync.py
- facts.py
- validate_run_id
- attempt_rows.py
- readiness.py
- test_planning_api.py
- services/publisher.py
- client.py
- test_cli.py
- test_planner_prompt.py
- stage_setup.py
- schedule.py
- test_readiness.py
- extract_text
- load_plan
- test_guard.py
- test_documenter_run.py
- test_task_stop.py
- test_settings.py
- sync_env_project
- create_app
- plan_story
- api/run_control.py
- Agent Brigade CLAUDE.md
- TeamRunner
- uploads.py
- load_plan
- cli.py
- answer
- db/models.py
- test_tracker_items.py
- steps
- Launch
- Orchestrator
- test_doc_task_run.py
- _Loop
- task_continue.py
- thread.js
- planning.js
- Design: the Tester fixes faulty tests, and every change is checked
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
- claude_runner.py
- FastAPI backend
- plan-view.js
- story-card.js
- team_setup.py
- check-panel.js
- plan-side.js
- Agent runner
- Plan (plan.json)
- epic-list.js
- Review Focus
- story-state.js
- Agent Brigade logo
- render
- test_check_run.py
- agent_stream.py
- main
- Settings
- markdown.js
- open
- .vsls.json
- Eight implementation phases
- Agent Brigade Favicon
- project_commands.py
- AgentError
- processes.py
- prepare_story
- agent-brigade
- Item
- settled
- test_interrupted.py
- sources.py
- tester_run.py
- agent_reports.py
- git
- typing
- test_merge_git.py
- GitError
- .run
- test_stream_events.py
- wanted
- project
- doc_task_run.py
- decide.py
- test_context_evidence.py
- db/__init__.py
- builder_session.py
- test_run_control_api.py
- team_project
- Fields
- go
- reset.py
- agent_items
- test_agent_prompts.py
- orchestrator_items
- measure.py
- plan_order.py
- role_settings
- release
- loop_alive
- run_lock
- test_task_limit.py
- attempt_log.py
- FakeJira
- agent_definitions
- Tester Fixes Faulty Tests Implementation Plan
- pathlib
- planner_prompt.py
- stages/__init__.py
- test_mirror.py
- stages/__main__.py
- planner_session.py
- services/overview.py
- events.py
- test_chat.py
- test_publisher_api.py
- step_items.py
- Design: a systematic Planner with a Plan Reviewer
- BuildError
- orch-model.js
- claude_md_check.py
- context_evidence.py
- main.py
- transcript.py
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
- beating
- Tasks
- completed
- context_view.py
- documentation_settings
- test_tester_place.py
- test_check_testfiles.py
- test_changed_tests.py
- FakeRunner
- orch-overview.js
- task
- plan-report.js
- orch-chart.js
- test_doc_decision.py
- plan-reviewer.md
- orch-diff.js
- doc-reviewer.md
- documenter.md
- orch-overview-model.js
- orch-markdown.js
- write_json_atomic
- story.py
- orch-cards.js
- orch-runs-table.js
- orch-views.js
- ContinueService
- reviewer_run.py
- review_session.py
- .__init__
- test_stage_report_api.py
- json_lines
- test_schedule.py
- validate_base_ref
- FakeClaude
- planner_limits.py
- context_checks.py
- prohibitions
- builder_report.py
- start_blockers
- agent_header

## God Nodes (most connected - your core abstractions)
1. `get_session()` - 147 edges
2. `Settings` - 138 edges
3. `run_directory()` - 137 edges
4. `team_project()` - 109 edges
5. `TeamRunner` - 97 edges
6. `JiraClient` - 90 edges
7. `run_task()` - 86 edges
8. `load_plan()` - 78 edges
9. `StoryRun` - 76 edges
10. `project()` - 75 edges

## Surprising Connections (you probably didn't know these)
- `4. The checks (new file `pipeline/planning/context_report.py`)` --references--> `PlanValidationError`  [INFERRED]
  docs/superpowers/specs/2026-11-26-planner-context-report-design.md → pipeline/planning/plan_fields.py
- `Global Constraints` --references--> `TeamRunner`  [INFERRED]
  docs/superpowers/plans/2026-11-27-tester-fixes-tests.md → tests/pipeline/stages/team_setup.py
- `Task 5: Plan Reviewer and loop` --references--> `reviewer_limits()`  [INFERRED]
  docs/superpowers/plans/2026-11-26-planner-main-brain.md → pipeline/planning/planner_limits.py
- `Task 2: Report shape and coverage (checks 1-6)` --references--> `normal_path()`  [INFERRED]
  docs/superpowers/plans/2026-11-26-planner-main-brain.md → pipeline/planning/context_report.py
- `Words used below` --references--> `is_test_path()`  [INFERRED]
  docs/superpowers/specs/2026-11-27-tester-fixes-tests-design.md → pipeline/checks/testfiles.py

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

## Communities (238 total, 52 thin omitted)

### Community 0 - "ClaudeCliRunner"
Cohesion: 0.20
Nodes (25): AgentRequest, claude_command(), ClaudeCliRunner, answer(), FakeRun, request(), test_a_limit_stop_without_a_known_limit_still_reports_the_reason(), test_a_read_only_agent_gets_its_tools_folders_and_deny_rules() (+17 more)

### Community 1 - "planner_limits"
Cohesion: 0.25
Nodes (10): load_planner_limits(), planner_limits(), PlannerLimits, table(), test_a_bad_value_names_the_key(), test_a_missing_or_broken_file_is_a_profile_error(), test_a_missing_table_says_what_to_add(), test_a_story_budget_can_only_lower_the_money_limit() (+2 more)

### Community 2 - "read_story"
Cohesion: 0.12
Nodes (25): acceptance_criteria(), _label(), check_story_key(), format_story(), read_story(), StoryError, board(), test_a_key_from_another_space_is_refused() (+17 more)

### Community 3 - "PlanValidationError"
Cohesion: 0.10
Nodes (27): Task 3: File checks (spec checks 2, 3, 4, 6, 8), Task 1: Uncut input, numbered criteria, _acceptance_criteria(), check_task(), _complexity(), _flag(), _paths(), PlanValidationError (+19 more)

### Community 4 - "planned"
Cohesion: 0.09
Nodes (37): format_plan(), docs_folder(), planned(), disputed_record(), objection(), test_a_missing_guide_is_said(), test_a_plan_saved_before_reviews_shows_as_it_did(), test_agreed_and_not_reviewed_plans_are_said() (+29 more)

### Community 5 - "opened_files"
Cohesion: 0.09
Nodes (12): Task 4: Wire the Planner, Conversation, PlanningError, ProjectChanged, Purse, usage(), check_budget(), Facts (+4 more)

### Community 6 - "StoryRun"
Cohesion: 0.09
Nodes (17): _finish(), JobContext, _plan(), _planning_total(), PlanningJob, run_job(), PlanningService, taken() (+9 more)

### Community 7 - "api/publisher.py"
Cohesion: 0.12
Nodes (22): confirm(), download(), file_out(), list_chats(), open_chat(), _plan(), read_uploads(), run() (+14 more)

### Community 8 - "wanted_for"
Cohesion: 0.22
Nodes (22): _story(), StoryFacts, _task(), TaskFacts, wanted_for(), facts(), ids(), task() (+14 more)

### Community 9 - "story_plan.py"
Cohesion: 0.23
Nodes (9): _answers(), _dependencies(), _doc_target(), _inside(), _jira_dependencies(), _jira_reason(), _merge_one(), merge_planner_output() (+1 more)

### Community 10 - "test_transcript.py"
Cohesion: 0.12
Nodes (27): message_with_files(), fix_prompt(), find_transcript(), main(), parse_transcript(), project_folder_name(), read_chat(), command() (+19 more)

### Community 11 - "TrackerError"
Cohesion: 0.15
Nodes (17): Plan, publish(), work_types(), created_requests(), jira(), plan(), test_a_failure_part_way_stops_and_says_what_exists(), test_a_space_without_sub_tasks_creates_nothing() (+9 more)

### Community 12 - "api/planning.py"
Cohesion: 0.18
Nodes (26): approve(), checks(), get_run(), plan(), replan(), run(), run_out(), service() (+18 more)

### Community 13 - "run_command"
Cohesion: 0.14
Nodes (12): check_lines(), run_checks(), CommandResult, _rest(), run_command(), _since(), test_a_line_is_run_by_the_shell_so_cd_and_chains_work(), test_a_missing_program_shows_the_shells_own_message() (+4 more)

### Community 14 - "JiraClient"
Cohesion: 0.07
Nodes (6): _inline(), text_to_adf(), _error(), JiraClient, _wait_seconds(), check()

### Community 15 - "test_jira_sync.py"
Cohesion: 0.15
Nodes (17): main(), story(), sync(), board_items(), sync_board(), SyncError, SyncResult, board() (+9 more)

### Community 16 - "facts.py"
Cohesion: 0.09
Nodes (28): _attempt(), _check(), collect_facts(), commit_files(), FactsError, _attempt(), format_facts(), _money() (+20 more)

### Community 17 - "validate_run_id"
Cohesion: 0.11
Nodes (12): new_run_id(), project_folder(), RunIdError, test_a_run_folder_is_inside_the_projects_brigade_folder(), test_a_run_id_is_the_story_key_the_date_and_4_hex_characters(), test_a_run_id_needs_a_real_story_key(), test_a_used_id_is_made_again(), test_anything_that_is_not_a_run_id_is_refused() (+4 more)

### Community 18 - "attempt_rows.py"
Cohesion: 0.11
Nodes (19): agent_runs_of(), attempt_of(), BuildRecordError, checks_of(), finish_agent_run(), finish_attempt(), record_checks(), reopen_attempt() (+11 more)

### Community 19 - "readiness.py"
Cohesion: 0.15
Nodes (10): Story, Check, plural(), StoryCheck, check_checkout(), check_project_files(), format_checks(), run_checks() (+2 more)

### Community 20 - "test_planning_api.py"
Cohesion: 0.13
Nodes (16): Inline, Later, make_world(), plan(), test_a_failed_readiness_check_fails_the_run_with_the_check_text(), test_a_refused_plan_fails_the_run_with_the_reason(), test_a_story_not_on_the_board_or_a_bad_key_is_refused(), test_approve_with_jira_down_keeps_the_plan_waiting() (+8 more)

### Community 21 - "services/publisher.py"
Cohesion: 0.10
Nodes (25): prepare_files(), save_files(), PublisherService, confirmed_keys(), confirmed_records(), created_from(), last_confirmed(), open_proposal() (+17 more)

### Community 22 - "client.py"
Cohesion: 0.16
Nodes (26): adf_to_text(), JiraError, body(), issue_json(), make(), wrapped(), test_a_blocks_link_puts_the_blocker_in_the_inward_issue(), test_a_comment_goes_to_its_own_issue_as_rich_text() (+18 more)

### Community 23 - "test_cli.py"
Cohesion: 0.24
Nodes (22): run(), epic_reply(), reply(), issue(), ok(), runner(), factory(), handler() (+14 more)

### Community 24 - "test_planner_prompt.py"
Cohesion: 0.19
Nodes (17): fix_prompt(), previous(), prompt(), replan_text(), test_a_budget_and_no_budget_are_both_stated(), test_a_first_plan_has_neither_section(), test_a_long_idea_and_a_long_previous_plan_are_kept_whole(), test_a_replan_holds_the_previous_plan_with_sub_task_keys_and_the_changes() (+9 more)

### Community 25 - "stage_setup.py"
Cohesion: 0.13
Nodes (18): LoopStartError, start_loop(), AttemptReady, format_attempt(), format_prepared(), Prepared, step_lines(), step_result() (+10 more)

### Community 26 - "schedule.py"
Cohesion: 0.20
Nodes (13): validate_run_id(), _leftovers(), attempt_branch(), attempt_worktree(), _key(), _number(), run_worktrees(), story_branch() (+5 more)

### Community 27 - "test_readiness.py"
Cohesion: 0.23
Nodes (18): item(), ready_project(), statuses(), story(), test_a_dirty_checkout_fails_the_run_of_checks(), test_a_ready_story(), test_all_done_fails(), test_clean_checkout_on_main() (+10 more)

### Community 28 - "extract_text"
Cohesion: 0.17
Nodes (13): check_upload(), _docx(), extract_text(), FileRejected, _pdf(), _plain(), blank_pdf(), test_docx_paragraphs_and_tables_are_read() (+5 more)

### Community 29 - "load_plan"
Cohesion: 0.10
Nodes (32): main(), ApprovalError, approve_plan(), _check(), _comment(), JiraWriteError, mark_superseded(), _pair() (+24 more)

### Community 30 - "test_guard.py"
Cohesion: 0.06
Nodes (46): documentation_keys(), is_documentation_task(), is_documentation_title(), kind(), _project_root(), _add(), check_plan(), _documentation_rule() (+38 more)

### Community 31 - "test_documenter_run.py"
Cohesion: 0.15
Nodes (15): _cut(), documenter_prompt(), _list(), outside_the_list(), documenter(), roles(), test_a_documenter_that_writes_a_listed_file_is_accepted(), test_a_file_outside_the_task_list_is_refused_and_named() (+7 more)

### Community 32 - "test_task_stop.py"
Cohesion: 0.12
Nodes (30): unsettle(), run_task(), TaskResult, steps(), test_a_failed_attempt_says_why_in_its_log(), test_a_log_that_cannot_be_written_never_stops_the_task(), test_a_step_is_one_json_line_with_the_time_and_its_facts(), test_a_task_logs_each_stage_and_hands_each_agent_its_event_file() (+22 more)

### Community 33 - "test_settings.py"
Cohesion: 0.15
Nodes (18): clean_env(), load(), test_a_path_with_a_hidden_escape_character_is_rejected(), test_defaults_when_nothing_is_set(), test_docs_dir(), test_docs_dir_must_be_inside_the_project(), test_empty_values_in_env_file_mean_not_set(), test_ensure_dirs_creates_folders() (+10 more)

### Community 34 - "sync_env_project"
Cohesion: 0.09
Nodes (19): lifespan(), AgentGroup, agents_grouped(), build_runs(), _mine(), planning_totals(), PlanningTotals, stories_approved() (+11 more)

### Community 35 - "create_app"
Cohesion: 0.09
Nodes (15): create_app(), client(), make_settings(), test_a_bad_setting_stops_startup_and_names_it(), test_local_only_project_is_named_after_its_folder(), test_no_project_in_env_means_an_empty_list(), test_starting_twice_does_not_duplicate_and_picks_up_changes(), test_a_run_whose_loop_is_alive_is_not_restarted() (+7 more)

### Community 36 - "plan_story"
Cohesion: 0.10
Nodes (46): Task 5: Put the report into planning, 5. Where the checks run, main(), plan_record(), plan_story(), replan_story(), jira_board(), planner() (+38 more)

### Community 37 - "api/run_control.py"
Cohesion: 0.16
Nodes (14): cancel_task(), continue_run(), continue_task(), continuing(), service(), start(), stop_all(), stop_task() (+6 more)

### Community 38 - "Agent Brigade CLAUDE.md"
Cohesion: 0.12
Nodes (18): Agent Brigade CLAUDE.md, Agent runner (claude_runner), Planner agent, Planner JSON plan answer, Re-plan flow, Publisher agent, pipeline.publisher.cli read-only tool, Choosing the Epic procedure (+10 more)

### Community 39 - "TeamRunner"
Cohesion: 0.13
Nodes (35): test_a_run_that_never_started_has_nothing_interrupted(), line(), answer_of_reviewer(), declared(), TeamRunner, judge(), rewriting(), rows() (+27 more)

### Community 40 - "uploads.py"
Cohesion: 0.21
Nodes (11): chat_folder(), find(), list_files(), safe_name(), save(), stored_names(), StoredFile, test_a_name_that_is_not_a_stored_name_is_not_saved() (+3 more)

### Community 41 - "load_plan"
Cohesion: 0.13
Nodes (23): _candidate_documents(), parse_planner_answer(), save_plan(), validate_tasks(), document(), task(), test_a_bad_run_id_never_becomes_a_path(), test_a_bad_stored_plan_is_refused() (+15 more)

### Community 42 - "cli.py"
Cohesion: 0.12
Nodes (13): quote_jql(), Issue, as_json(), cut(), epic(), epics(), main(), parse() (+5 more)

### Community 43 - "answer"
Cohesion: 0.23
Nodes (14): answer(), entry(), merge(), test_a_good_answer_becomes_the_plan_and_records_only_new_jira_links(), test_a_jira_dependency_the_planner_left_out_is_put_back(), test_bad_dependencies_are_refused(), test_cycles_sizes_paths_and_empty_outcomes_are_refused(), test_doc_targets_must_be_in_the_docs_folder() (+6 more)

### Community 44 - "db/models.py"
Cohesion: 0.08
Nodes (29): AgentRun, Attempt, Base, BudgetReservation, Check, Merge, Project, SubTask (+21 more)

### Community 46 - "test_tracker_items.py"
Cohesion: 0.14
Nodes (25): TrackerItem, board(), BoardItem, _fields(), _key_order(), last_synced(), replace_board(), _row_fields() (+17 more)

### Community 47 - "steps"
Cohesion: 0.11
Nodes (17): runs-on, steps, jobs, checks, name, on, pull_request, push (+9 more)

### Community 48 - "Launch"
Cohesion: 0.13
Nodes (22): Launch, read_launch(), write_launch(), build_state(), _ended(), _report(), test_a_launch_record_is_read_back(), test_the_record_file_is_plain_json_a_person_can_read() (+14 more)

### Community 49 - "Orchestrator"
Cohesion: 0.12
Nodes (14): Agent Brigade Technical Document, Agent Brigade, Story budget and reservations, Builder agent, Worktree isolation per sub-task, Four locks, Merging into the story branch, Orchestrator (+6 more)

### Community 50 - "test_doc_task_run.py"
Cohesion: 0.13
Nodes (23): review_only(), ReviewOnly, stuck(), test_a_false_sentence_is_reported_with_the_reason(), test_nothing_is_committed_and_the_recorded_outcome_is_not_changed(), test_the_command_prints_the_verdict_and_exits_by_it(), test_the_cost_of_the_review_is_recorded_as_an_agent_run(), test_the_reviewer_alone_judges_the_document_as_it_is() (+15 more)

### Community 51 - "_Loop"
Cohesion: 0.13
Nodes (4): Executor, _key(), _Loop, _newest()

### Community 52 - "task_continue.py"
Cohesion: 0.11
Nodes (12): RunLineOut, StartedOut, StoryLineOut, Conflict, NotFound, PlanningServiceError, RunControlService, find_run() (+4 more)

### Community 53 - "thread.js"
Cohesion: 0.29
Nodes (12): add(), clearThread(), createdLinks(), fileChip(), linkItem(), notice(), publisherBubble(), replay() (+4 more)

### Community 54 - "planning.js"
Cohesion: 0.38
Nodes (13): card(), check(), epicShown(), hit(), init(), load(), notice(), plan() (+5 more)

### Community 55 - "Design: the Tester fixes faulty tests, and every change is checked"
Cohesion: 0.07
Nodes (26): Anti-goals, Approaches, Blocked tests, Builder and its check, Cases, Constraints, Decision order, Design: the Tester fixes faulty tests, and every change is checked (+18 more)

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
Cohesion: 0.08
Nodes (25): db_session(), list_projects(), get_session(), fail_unfinished(), get_run(), latest_runs(), _of_story(), run_by_id() (+17 more)

### Community 65 - "app.js"
Cohesion: 0.31
Nodes (5): getJson(), loadProjects(), recall(), start(), TABS

### Community 66 - "Planning Screen (plan view for story KAN-10)"
Cohesion: 0.32
Nodes (8): Approve Plan / Re-plan actions, JIRA Projects and Epics tree (KAN Ledger CLI, KAN-9 Reports), Plan for Story panel (epic, run ID, branch, model, summary), Planning Screen (plan view for story KAN-10), Sidebar navigation (Publisher, Planning, Orchestrator), Story list with Plan buttons (KAN-10, KAN-11, KAN-12) and subtasks, Sync from JIRA button, Task card T1 (needs, run as, files, accept, outcome, verify, read, notes)

### Community 67 - "claude_runner.py"
Cohesion: 0.12
Nodes (11): AgentStopped, wait_for(), kill_tree(), test_models_can_be_imported_first(), Clock, test_a_process_that_ends_by_itself_is_done(), test_a_real_process_is_killed_within_a_second_of_the_stop_file_appearing(), test_the_stop_file_appearing_ends_the_wait_as_stopped() (+3 more)

### Community 68 - "FastAPI backend"
Cohesion: 0.29
Nodes (6): Backend JSON API, FastAPI backend, SQLite database (brigade.db), Live events (events.jsonl, SSE), Overview tab, Settings and environment variables

### Community 69 - "plan-view.js"
Cohesion: 0.46
Nodes (7): budgetLines(), commandRows(), header(), links(), metrics(), notes(), render()

### Community 70 - "story-card.js"
Cohesion: 0.52
Nodes (6): badge(), button(), panel(), render(), runLine(), viewButton()

### Community 71 - "team_setup.py"
Cohesion: 0.13
Nodes (14): look(), guard(), settle_task(), settle_waiting(), TaskInterrupted, look(), built_and_checked(), outcome() (+6 more)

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

### Community 81 - "test_check_run.py"
Cohesion: 0.27
Nodes (13): check_attempt(), _task(), build(), checks(), project(), test_a_failing_verify_line_is_recorded_for_the_reviewer_not_blocking(), test_a_good_attempt_passes_and_its_checks_are_recorded(), test_a_protected_change_fails_and_no_verify_line_runs() (+5 more)

### Community 82 - "agent_stream.py"
Cohesion: 0.11
Nodes (15): AgentStory, _dict(), _dump(), _list(), _money(), _edits_detail(), _file_title(), last_line() (+7 more)

### Community 83 - "main"
Cohesion: 0.31
Nodes (17): LoopRun, main(), test_a_builder_that_stops_with_an_error_exits_with_2(), test_a_failed_line_exits_with_2_and_says_which(), test_a_refusal_exits_with_1_and_the_reason(), test_build_prints_the_attempt_and_writes_its_report(), test_loop_runs_the_story_like_story_does(), test_loop_says_so_when_the_baseline_was_already_failing() (+9 more)

### Community 84 - "Settings"
Cohesion: 0.06
Nodes (18): load_settings(), get_settings(), Settings, TrackerError, approve(), fetch_story(), finish(), parser() (+10 more)

### Community 95 - "project_commands.py"
Cohesion: 0.12
Nodes (22): check_command_lists(), check_commands(), check_provenance(), _command(), empty_commands(), _linked_doc(), _normal(), _read_small() (+14 more)

### Community 98 - "AgentError"
Cohesion: 0.21
Nodes (14): AgentError, AgentLimit, test_a_failed_start_leaves_no_chat(), test_files_are_not_kept_when_the_agent_fails(), asked(), hit(), test_a_limit_in_a_stream_keeps_what_it_spent(), test_a_limit_is_still_an_agent_error_for_every_caller_that_catches_one() (+6 more)

### Community 99 - "processes.py"
Cohesion: 0.15
Nodes (10): _by_psutil(), command_line(), _posix_command_line(), _windows_command_line(), test_a_process_that_has_ended_has_no_command_line(), test_on_windows_powershell_is_the_fallback_when_psutil_cannot_say(), test_on_windows_the_quick_way_is_used_and_powershell_is_not_started(), test_psutil_reads_the_command_line_of_a_running_process_and_none_of_a_gone_one() (+2 more)

### Community 102 - "prepare_story"
Cohesion: 0.17
Nodes (16): is_prepared(), clean_run(), prepare_story(), approved_project(), test_a_run_is_prepared_only_after_its_story_worktree_exists(), test_a_base_commit_that_is_gone_is_refused(), test_a_failing_baseline_line_does_not_hide_the_others(), test_a_failing_setup_line_stops_before_the_baseline() (+8 more)

### Community 104 - "Item"
Cohesion: 0.09
Nodes (24): mask_secrets(), feed(), Item, _safe(), shorten(), stable_index(), _clean(), stage_report() (+16 more)

### Community 105 - "settled"
Cohesion: 0.10
Nodes (29): ask(), clear_request(), _path(), pending(), reason_of(), request_path(), settle(), settled() (+21 more)

### Community 106 - "test_interrupted.py"
Cohesion: 0.12
Nodes (22): clear_stale_lock(), _log(), notice(), reap_orphan(), unfinished_keys(), agent_record_path(), died_in_the_middle(), newest() (+14 more)

### Community 107 - "sources.py"
Cohesion: 0.13
Nodes (17): attempt_items(), available(), _checked(), FeedError, story_log_items(), test_a_build_attempt_has_no_documentation_tabs(), test_the_docs_report_has_what_was_written_and_what_was_refused(), test_the_documenter_and_its_reviewer_have_their_own_tabs() (+9 more)

### Community 108 - "tester_run.py"
Cohesion: 0.06
Nodes (26): doc_reviewer_request(), documenter_request(), limits(), doc_review_prompt(), line_counts(), _numbered(), shown_lines(), read_documents() (+18 more)

### Community 109 - "agent_reports.py"
Cohesion: 0.07
Nodes (48): Task 4: Read the new report fields, BlockedTest, _declarations(), _entries(), extract_json(), _judgements(), _number(), parse_reviewer() (+40 more)

### Community 110 - "git"
Cohesion: 0.10
Nodes (31): commit_message(), stage_paths(), staged_diff(), task(), test_a_builder_that_changed_a_test_fails_the_blocking_check(), test_a_task_that_changed_nothing_fails_even_when_its_lines_pass(), test_a_task_without_verify_lines_passes_with_nothing_measured(), test_files_outside_the_task_files_do_not_fail_it() (+23 more)

### Community 111 - "typing"
Cohesion: 0.08
Nodes (20): Task 7: The judge and the Reviewer, Baseline, read_baseline(), attempt_paths(), commit_attempt(), diff_for_review(), add_review(), build_findings() (+12 more)

### Community 112 - "test_merge_git.py"
Cohesion: 0.14
Nodes (22): failure_text(), _fail(), merge_feedback(), _merge_locked(), commit_staged(), head_commit(), abort_merge(), begin_merge() (+14 more)

### Community 113 - "GitError"
Cohesion: 0.09
Nodes (31): Task 1: Uncut input, 1. Uncut input, changed_files(), commit_of(), current_branch(), _foreign_branches(), _foreign_worktrees(), GitError (+23 more)

### Community 114 - ".run"
Cohesion: 0.12
Nodes (8): claude_settings(), read_events(), parse_reply(), _reply(), stop_reason(), _table(), _text(), test_settings_allow_each_line_under_each_shell_and_deny_the_rest()

### Community 115 - "test_stream_events.py"
Cohesion: 0.11
Nodes (26): AgentRecord, read_record(), recorded(), _request(), test_a_damaged_or_foreign_note_reads_as_none(), test_the_note_exists_only_while_the_block_runs(), test_the_note_goes_even_when_the_block_fails(), test_the_note_is_cleared_when_the_agent_is_killed_for_taking_too_long() (+18 more)

### Community 116 - "wanted"
Cohesion: 0.17
Nodes (20): go(), interrupted(), stopped(), test_a_cancelled_task_is_final(), test_a_continue_whose_worktree_is_gone_is_refused_and_keeps_the_stop(), test_a_merged_task_is_done(), test_a_run_whose_budget_is_used_up_is_refused(), test_a_task_of_a_running_loop_that_nobody_stopped_is_running() (+12 more)

### Community 117 - "project"
Cohesion: 0.08
Nodes (57): run_story(), world(), test_a_story_loop_beats_for_as_long_as_it_runs(), test_a_board_that_missed_the_whole_run_is_caught_up_from_the_report(), test_a_run_without_a_report_is_refused(), test_the_command_exits_1_with_the_reason(), test_without_jira_set_up_it_says_so(), board() (+49 more)

### Community 118 - "doc_task_run.py"
Cohesion: 0.06
Nodes (30): utc_now(), CheckReport, decide_doc_task(), DocDecision, _lines(), DocResult, format_doc_result(), write_doc_result() (+22 more)

### Community 119 - "decide.py"
Cohesion: 0.11
Nodes (35): _build_problems(), _clip(), _criterion(), decide(), Decision, Findings, notes(), problems() (+27 more)

### Community 120 - "test_context_evidence.py"
Cohesion: 0.13
Nodes (42): action(), cited(), criterion(), entry(), report(), task(), problems(), test_a_complete_report_has_no_problem() (+34 more)

### Community 121 - "db/__init__.py"
Cohesion: 0.07
Nodes (19): get_engine(), make_engine(), session_factory(), init_db(), add_missing_columns(), UpgradeError, facts(), review() (+11 more)

### Community 122 - "builder_session.py"
Cohesion: 0.20
Nodes (9): allowed_commands(), builder_commands(), builder_request(), test_on_windows_the_drive_becomes_a_folder_in_every_rule(), test_only_approved_lines_and_their_parts_may_run(), test_the_builder_may_run_no_line_that_runs_tests(), test_the_builder_runs_in_accept_edits_mode(), test_the_deny_rules_cover_env_files_and_brigade_state() (+1 more)

### Community 123 - "test_run_control_api.py"
Cohesion: 0.08
Nodes (22): run_directory(), retryable_keys(), Launcher, Processes, start(), story_lines(), test_a_finished_run_is_not_started_again(), test_a_paused_run_is_continued_not_started() (+14 more)

### Community 124 - "team_project"
Cohesion: 0.18
Nodes (28): format_tester(), _names(), answer_of_tester(), team_project(), agent_rows(), rewriting(), run(), run_none() (+20 more)

### Community 125 - "Fields"
Cohesion: 0.18
Nodes (8): _action(), _criterion(), Fields, normal_path(), parse_report(), _task(), checked_responses(), _objections()

### Community 126 - "go"
Cohesion: 0.12
Nodes (24): go(), interrupted(), Launcher, Processes, stopped(), test_a_cancelled_task_is_final(), test_a_continue_whose_worktree_is_gone_is_refused_and_keeps_the_stop(), test_a_merged_task_is_done() (+16 more)

### Community 127 - "reset.py"
Cohesion: 0.16
Nodes (13): _remove(), reset_run(), ResetResult, delete_branches(), finished(), locked(), test_a_folder_that_frees_itself_while_we_retry_is_removed(), test_a_folder_that_will_not_go_is_reported_not_a_crash_and_the_rest_is_removed() (+5 more)

### Community 128 - "agent_items"
Cohesion: 0.27
Nodes (17): agent_items(), test_a_call_without_a_result_yet_is_pending(), test_a_failed_result_is_an_error_and_a_refused_one_is_blocked(), test_a_failed_run_is_an_error(), test_a_missing_file_has_no_items(), test_a_rate_limit_warning_and_a_block_are_shown(), test_a_time_inside_the_event_wins_over_the_times_file(), test_a_tool_call_is_paired_with_its_result_and_shows_the_path_inside_the_worktree() (+9 more)

### Community 129 - "test_agent_prompts.py"
Cohesion: 0.13
Nodes (16): changed_tests_text(), _how(), reviewer_prompt(), _tail(), _verify_lines(), _bullets(), check_lines(), tester_prompt() (+8 more)

### Community 130 - "orchestrator_items"
Cohesion: 0.26
Nodes (19): orchestrator_items(), story_items(), step(), test_a_builder_that_failed_shows_its_error(), test_a_finish_whose_start_is_missing_is_shown_with_its_outcome(), test_a_judge_that_did_not_finish_the_task_is_an_error(), test_a_line_that_is_not_a_step_is_skipped(), test_a_merge_that_did_not_happen_is_an_error() (+11 more)

### Community 131 - "measure.py"
Cohesion: 0.07
Nodes (30): Review Focus, Task 1: Pure rules for existing tests, Task 2: Measure test changes against the starting commit, Task 3: The check stage blocks Builder test edits, Task 5: The Tester stage, Task 8: Page, documents and the whole case, measure_attempt(), verify_lines() (+22 more)

### Community 132 - "plan_order.py"
Cohesion: 0.14
Nodes (20): _ancestors(), visit(), _check_dependencies(), check_order(), _enforce_parallel_safety(), _normalized_files(), overlapping_tasks(), _reject_cycles() (+12 more)

### Community 133 - "role_settings"
Cohesion: 0.14
Nodes (23): _bad(), format_table(), load_profiles(), main(), _positive(), _profile(), profile_for(), Profiles (+15 more)

### Community 134 - "release"
Cohesion: 0.16
Nodes (9): _path(), release(), spent(), wanted(), test_a_damaged_note_names_no_attempt(), test_a_key_that_is_not_a_jira_key_is_refused(), test_a_task_stopped_before_it_had_an_attempt_leaves_no_note(), test_continue_takes_the_stop_back_and_names_the_attempt() (+1 more)

### Community 135 - "loop_alive"
Cohesion: 0.10
Nodes (19): is_loop_process(), launch_loop(), _lock_pid(), loop_alive(), loop_command(), spawn_detached(), lines(), test_a_damaged_record_reads_as_none() (+11 more)

### Community 136 - "run_lock"
Cohesion: 0.19
Nodes (9): file_lock(), LockError, merge_lock(), run_lock(), test_the_lock_allows_one_merge_at_a_time_and_is_always_released(), test_a_second_story_loop_on_the_same_run_is_refused(), test_the_lock_is_released_when_the_loop_ends_even_by_an_error(), test_the_refusal_names_the_file_to_delete_after_a_crash() (+1 more)

### Community 137 - "test_task_limit.py"
Cohesion: 0.15
Nodes (18): agent_rows(), LimitRunner, newest(), stop_at(), test_a_builder_that_runs_out_of_turns_stops_its_task_instead_of_failing_it(), test_a_cancel_asked_before_the_limit_is_not_turned_into_a_stop(), test_a_limit_hit_in_the_second_asking_of_an_agent_stops_it_too(), run() (+10 more)

### Community 138 - "attempt_log.py"
Cohesion: 0.15
Nodes (10): set_stage(), _path(), agent_events_path(), attempt_dir(), AttemptLog, tester_snapshot_path(), _run_checks(), run_tester() (+2 more)

### Community 139 - "FakeJira"
Cohesion: 0.11
Nodes (13): move_to(), NoPath, _to(), world(), board(), test_a_direct_transition_moves_the_issue(), test_labels_are_added_and_removed_in_one_call(), test_no_way_to_the_target_is_an_error_and_the_issue_is_put_back() (+5 more)

### Community 140 - "agent_definitions"
Cohesion: 0.15
Nodes (7): agent_definitions(), AgentFileError, split_agent_file(), test_a_bad_file_is_refused(), test_a_missing_file_is_refused(), test_header_and_body_are_split(), test_the_definition_is_what_claude_code_takes()

### Community 141 - "Tester Fixes Faulty Tests Implementation Plan"
Cohesion: 0.50
Nodes (3): After the plan (a person decides), Global Constraints, Tester Fixes Faulty Tests Implementation Plan

### Community 142 - "pathlib"
Cohesion: 0.08
Nodes (15): BackgroundSync, catch_up(), make_sync(), StorySync, StoryResult, TaskOutcome, write_story_report(), result() (+7 more)

### Community 143 - "planner_prompt.py"
Cohesion: 0.18
Nodes (10): WorkItem, _clean(), _money(), _numbered(), plan_as_json(), planner_prompt(), _said(), story_block() (+2 more)

### Community 144 - "stages/__init__.py"
Cohesion: 0.11
Nodes (18): make_client(), test_a_run_that_is_not_in_the_project_is_not_found(), test_a_source_key_or_number_that_cannot_exist_is_refused(), test_a_task_that_has_not_started_is_waiting_with_no_attempts(), test_an_agents_stream_is_shown_masked_and_cut_and_whole_only_when_asked(), test_progress_lists_every_task_with_its_attempts_agents_cost_and_merge(), world(), write_builder_stream() (+10 more)

### Community 145 - "test_mirror.py"
Cohesion: 0.12
Nodes (23): StatusNames, Journal, mirror(), _Mirror, Wanted, test_status_names_default_and_are_changed_in_settings(), board(), labels() (+15 more)

### Community 146 - "stages/__main__.py"
Cohesion: 0.13
Nodes (11): parser(), run_flow(), format_merge(), MergeResult, write_merge_report(), merge_attempt(), approved_plan(), prepare_attempt() (+3 more)

### Community 147 - "planner_session.py"
Cohesion: 0.13
Nodes (11): File Structure, Global Constraints, Planner Context Report Implementation Plan, checked_answer(), planner_request(), read_only_rules(), check(), path_rule() (+3 more)

### Community 148 - "services/overview.py"
Cohesion: 0.06
Nodes (36): attempt_events(), overview(), overview_runs(), overview_service(), progress(), run(), service(), stage_report() (+28 more)

### Community 149 - "events.py"
Cohesion: 0.29
Nodes (6): events_path(), read_events(), record(), test_a_run_without_events_reads_as_empty(), test_a_torn_last_line_from_a_crash_is_skipped(), test_events_are_read_back_in_the_order_they_were_recorded()

### Community 150 - "test_chat.py"
Cohesion: 0.24
Nodes (14): FakeRunner, jira(), make_chat(), plan_reply(), test_a_checked_plan_is_returned_without_its_block(), test_a_failed_run_is_raised(), test_a_fix_reply_without_a_plan_block_is_reported(), test_a_later_message_resumes_the_given_session() (+6 more)

### Community 151 - "test_publisher_api.py"
Cohesion: 0.17
Nodes (14): docx_bytes(), proposal(), start(), test_a_bad_file_is_refused_before_the_agent_runs(), test_a_chat_that_is_busy_refuses_a_second_message(), test_a_confirm_that_creates_nothing_withdraws_the_proposal(), test_a_new_chat_gets_an_id_and_a_checked_proposal(), test_a_new_message_resumes_the_chat_and_withdraws_the_proposal() (+6 more)

### Community 152 - "step_items.py"
Cohesion: 0.20
Nodes (15): _builder_outcome(), _checks_outcome(), _count(), _judge_outcome(), _lines(), _make(), _merge_outcome(), _single() (+7 more)

### Community 153 - "Design: a systematic Planner with a Plan Reviewer"
Cohesion: 0.10
Nodes (20): 2. The Planner's method (`planner.md`), 3. The context report, 4. Checks in code, 5. The Plan Reviewer, 6. The loop, 7. The Planning screen, 8. Documentation, Anti-goals (+12 more)

### Community 154 - "BuildError"
Cohesion: 0.13
Nodes (11): open_attempt(), OpenAttempt, reopen_rows(), resume_note(), resume_ready(), BuildError, test_a_missing_worktree_or_branch_is_said_plainly(), test_reopening_an_attempt_that_is_not_the_newest_is_refused() (+3 more)

### Community 155 - "orch-model.js"
Cohesion: 0.25
Nodes (6): cancelRule(), continueRule(), newest(), rules(), stopRule(), taskWord()

### Community 156 - "claude_md_check.py"
Cohesion: 0.36
Nodes (6): check_project(), _claude_md(), _docs(), Finding, section_headings(), _sections()

### Community 157 - "context_evidence.py"
Cohesion: 0.15
Nodes (15): planned_files(), _all_cited(), _blocks(), check_context_report(), cited_problems(), _events(), _is_secret(), opened_files() (+7 more)

### Community 158 - "main.py"
Cohesion: 0.18
Nodes (3): health(), HealthOut, ProjectOut

### Community 159 - "transcript.py"
Cohesion: 0.13
Nodes (7): split_files(), wrap(), Bubble, _Builder, _is_tool_result(), _records(), _texts()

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
Cohesion: 0.22
Nodes (8): A failing test, Existing test files, Feedback from an earlier attempt, Overview, What to do, What you must not do, Where you work, Your answer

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

### Community 169 - "orch-report.js"
Cohesion: 0.83
Nodes (3): itemText(), render(), value()

### Community 178 - "beating"
Cohesion: 0.29
Nodes (4): beating(), fresh(), test_a_beat_that_stopped_is_not_fresh(), test_a_loop_beats_while_it_runs_and_the_file_goes_when_it_ends()

### Community 180 - "Tasks"
Cohesion: 0.17
Nodes (11): Global Constraints, Planner and Plan Reviewer Implementation Plan, Review Focus, Task 2: Report shape and coverage (checks 1-6), Task 3: Evidence and reads (checks 7-9), Task 5: Plan Reviewer and loop, Task 6: Totals, Task 7: Text view (+3 more)

### Community 181 - "completed"
Cohesion: 0.28
Nodes (11): completed(), _path(), resume_stage(), save(), test_a_damaged_file_reads_as_nothing_finished(), test_a_new_attempt_has_finished_nothing_and_starts_with_the_builder(), test_an_unknown_stage_is_refused(), test_attempts_do_not_share_a_checkpoint() (+3 more)

### Community 182 - "context_view.py"
Cohesion: 0.13
Nodes (18): _action_lines(), _coverage_lines(), header_lines(), _label(), _named(), open_count(), _review_lines(), _suggested() (+10 more)

### Community 183 - "documentation_settings"
Cohesion: 0.22
Nodes (10): _bad(), documentation_settings(), _number(), ProfileError, table(), test_a_missing_file_or_section_is_named(), test_an_unknown_role_is_refused(), test_each_role_reads_its_own_limits() (+2 more)

### Community 184 - "test_tester_place.py"
Cohesion: 0.14
Nodes (14): is_test_path(), listed_test_paths(), writes_outside_tests(), find_place(), Place, _text(), test_what_the_tester_changed_outside_tests_is_listed(), test_a_missing_or_unreadable_file_holds_no_test() (+6 more)

### Community 185 - "test_check_testfiles.py"
Cohesion: 0.12
Nodes (20): holds_a_test(), named_test_problems(), runs_tests(), test_file_of(), problems(), test_a_build_or_lint_command_does_not_run_tests(), test_a_command_that_runs_tests_is_known(), test_a_declared_rewrite_and_a_declared_addition_pass() (+12 more)

### Community 186 - "test_changed_tests.py"
Cohesion: 0.44
Nodes (10): measured(), repo_with(), test_a_declaration_for_a_file_that_did_not_change_is_a_violation(), test_a_deleted_test_is_a_violation_even_when_declared(), test_a_file_someone_else_rewrote_is_not_the_testers_change(), test_a_path_with_brackets_and_spaces_is_read_literally(), test_an_undeclared_rewrite_is_a_violation_and_is_reviewed(), test_new_files_need_nothing_but_added_lines_need_a_declaration() (+2 more)

### Community 187 - "FakeRunner"
Cohesion: 0.09
Nodes (33): build_attempt(), _now(), _row(), _start_rows(), _sub_task_id(), _task(), _usage(), reply() (+25 more)

### Community 188 - "orch-overview.js"
Cohesion: 0.47
Nodes (9): drawChart(), drawTable(), go(), init(), open(), paint(), read(), say() (+1 more)

### Community 189 - "task"
Cohesion: 0.23
Nodes (9): Task 6: Decision order and feedback, builder_prompt(), _cut(), _list(), full_task(), test_feedback_comes_first_and_missing_parts_are_said_so(), test_long_text_is_cut(), test_the_builder_is_given_no_command_that_runs_tests() (+1 more)

### Community 190 - "plan-report.js"
Cohesion: 0.47
Nodes (8): actions(), banner(), coverage(), details(), openCount(), overview(), reviewerRows(), task()

### Community 191 - "orch-chart.js"
Cohesion: 0.50
Nodes (7): ADR-0003, bars(), grid(), legend(), render(), svg(), tip()

### Community 192 - "test_doc_decision.py"
Cohesion: 0.38
Nodes (9): ReviewDecision, decide(), review(), test_a_blocking_check_fails_the_attempt_with_feedback_for_the_next_one(), test_a_documenter_that_did_not_finish_goes_to_a_person_without_asking_the_reviewer(), test_a_reviewer_that_did_not_finish_needs_a_person_even_in_the_first_round(), test_nothing_wrong_is_done(), test_problems_after_the_second_try_need_a_person() (+1 more)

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

### Community 199 - "write_json_atomic"
Cohesion: 0.15
Nodes (7): write_json_atomic(), TesterResult, write_tester_result(), test_a_failed_replace_leaves_no_temporary(), test_a_failed_write_keeps_the_old_file_and_leaves_no_temporary(), test_replaces_an_existing_file(), test_writes_json_and_creates_the_folder()

### Community 200 - "story.py"
Cohesion: 0.15
Nodes (8): _blocked_by(), _item(), _links(), _refuse_non_story(), Epic, kind_of(), Link, _name()

### Community 215 - "reviewer_run.py"
Cohesion: 0.28
Nodes (5): limits(), reviewer_request(), tester_request(), deny_rules(), test_the_reviewer_can_only_read_and_the_tester_can_edit()

### Community 216 - "review_session.py"
Cohesion: 0.12
Nodes (20): request(), checked_review(), _coverage(), open_objections(), review_prompt(), reviewer_request(), revision_prompt(), read_project() (+12 more)

### Community 218 - "test_stage_report_api.py"
Cohesion: 0.29
Nodes (9): report(), test_a_damaged_report_counts_as_not_written(), test_a_run_that_does_not_exist_is_not_found(), test_a_secret_in_a_report_is_masked_before_it_leaves(), test_a_stage_key_or_number_that_cannot_exist_is_refused(), test_a_stage_that_has_not_written_yet_says_so_instead_of_failing(), test_nothing_the_page_does_not_need_is_sent(), test_the_builder_box_has_what_changed_what_it_said_and_what_it_cost() (+1 more)

### Community 219 - "json_lines"
Cohesion: 0.29
Nodes (5): json_lines(), read_lines(), test_a_missing_file_has_no_lines(), test_lines_keep_their_line_numbers_when_one_is_bad(), test_undecodable_bytes_do_not_stop_reading()

### Community 224 - "test_schedule.py"
Cohesion: 0.35
Nodes (10): plan_path(), blockers(), test_a_dependent_waits_until_its_dependency_is_merged_not_only_done(), test_a_failed_dependency_keeps_its_dependents_waiting(), test_a_stopped_task_still_holds_its_files_but_a_cancelled_one_lets_go(), test_a_task_that_depends_on_nothing_may_start(), test_files_of_unordered_tasks_that_do_not_overlap_never_wait(), test_the_waiting_ends_when_the_other_task_is_merged() (+2 more)

### Community 225 - "validate_base_ref"
Cohesion: 0.50
Nodes (3): validate_base_ref(), test_bad_base_branches_are_refused(), test_good_base_branches()

### Community 227 - "planner_limits.py"
Cohesion: 0.27
Nodes (4): load_reviewer_limits(), _positive(), reviewer_limits(), ReviewerLimits

### Community 228 - "context_checks.py"
Cohesion: 0.36
Nodes (4): _action_problems(), coverage_problems(), _criteria_problems(), _uncovered()

### Community 229 - "prohibitions"
Cohesion: 0.39
Nodes (3): prohibitions(), test_forbidding_text_is_found(), test_ordinary_text_passes()

### Community 230 - "builder_report.py"
Cohesion: 0.46
Nodes (4): BuildResult, format_build(), _money(), write_build_report()

### Community 232 - "start_blockers"
Cohesion: 0.36
Nodes (3): _name(), start_blockers(), task_states()

### Community 233 - "agent_header"
Cohesion: 0.40
Nodes (3): agent_header(), test_an_agents_header_is_read_from_its_file(), test_the_real_planner_header_is_read_only_opus()

## Knowledge Gaps
- **50 isolated node(s):** `agent-brigade`, `ADR-0003`, `Planner JSON plan answer`, `Re-plan flow`, `Publisher plan block` (+45 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1356 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **52 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Settings` connect `Settings` to `opened_files`, `StoryRun`, `wanted_for`, `attempt_log.py`, `FakeJira`, `JiraClient`, `test_jira_sync.py`, `pathlib`, `test_mirror.py`, `stages/__main__.py`, `readiness.py`, `services/overview.py`, `services/publisher.py`, `client.py`, `test_cli.py`, `test_publisher_api.py`, `stage_setup.py`, `BuildError`, `schedule.py`, `test_readiness.py`, `load_plan`, `main.py`, `test_chat.py`, `test_task_stop.py`, `test_settings.py`, `sync_env_project`, `create_app`, `plan_story`, `api/run_control.py`, `cli.py`, `db/models.py`, `test_doc_task_run.py`, `task_continue.py`, `FakeRunner`, `test_check_run.py`, `ContinueService`, `prepare_story`, `.__init__`, `.__init__`, `tester_run.py`, `typing`, `test_merge_git.py`, `project`, `doc_task_run.py`, `db/__init__.py`, `reset.py`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 104 inferred relationships involving `get_session()` (e.g. with `lifespan()` and `.overview()`) actually correct?**
  _`get_session()` has 104 INFERRED edges - model-reasoned connections that need verification._
- **What connects `agent-brigade`, `ADR-0003`, `Planner JSON plan answer` to the rest of the system?**
  _50 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `read_story` be split into smaller, more focused modules?**
  _Cohesion score 0.11596638655462185 - nodes in this community are weakly interconnected._
- **Why does `JiraClient` connect `JiraClient` to `read_story`, `StoryRun`, `FakeJira`, `TrackerError`, `pathlib`, `test_jira_sync.py`, `test_mirror.py`, `readiness.py`, `test_planning_api.py`, `services/publisher.py`, `client.py`, `test_cli.py`, `load_plan`, `test_guard.py`, `main.py`, `create_app`, `cli.py`, `story.py`, `Settings`, `.__init__`, `project`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Are the 44 inferred relationships involving `Settings` (e.g. with `ProgressService` and `PublisherService`) actually correct?**
  _`Settings` has 44 INFERRED edges - model-reasoned connections that need verification._
- **Should `PlanValidationError` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._