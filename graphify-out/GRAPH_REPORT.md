# Graph Report - agent-brigade  (2026-12-01)

## Corpus Check
- 464 files · ~211,609 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 41 file(s) not represented in the graph (top: .css 32, (none) 5, .example 1)

## Summary
- 5323 nodes · 17244 edges · 279 communities (198 shown, 81 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 1065 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a5097e0b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AgentRequest
- planner_limits.py
- read_story
- PlanValidationError
- planned
- test_review_session.py
- StoryRun
- api/publisher.py
- wanted_for
- services/overview.py
- test_transcript.py
- TrackerError
- settings.py
- orchestrator/orchestrator.js
- JiraClient
- reset.py
- git.py
- pytest
- get_session
- test_readiness.py
- test_planning_api.py
- services/publisher.py
- client.py
- test_cli.py
- test_planner_prompt.py
- cli.py
- extract_text
- api/planning.py
- test_publisher_api.py
- load_plan
- test_guard.py
- load_profiles
- checkpoint.py
- test_settings.py
- doc_kind.py
- create_app
- plan_story
- test_jira_sync.py
- Agent Brigade CLAUDE.md
- TeamRunner
- test_documenter_run.py
- hook.py
- build_attempt
- answer
- attempt_rows.py
- test_tracker_items.py
- steps
- profiles.py
- Orchestrator
- test_doc_task_run.py
- _Loop
- planning/__main__.py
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
- run_command
- app.js
- Planning Screen (plan view for story KAN-10)
- merge_run.py
- FastAPI backend
- plan-view.js
- story-card.js
- write_json_atomic
- check-panel.js
- plan-side.js
- Agent runner
- Plan (plan.json)
- epic-list.js
- normal_path
- story-state.js
- Agent Brigade logo
- render
- guard.py
- agent_stream.py
- typing
- test_mirror.py
- markdown.js
- open
- .vsls.json
- Eight implementation phases
- Agent Brigade Favicon
- project_commands.py
- test_stop_watch.py
- pathlib
- publisher/thread.js
- agent-brigade
- Item
- settled
- test_interrupted.py
- sources.py
- decide.py
- agent_reports.py
- git
- Settings
- test_agent_prompts.py
- git.py
- planning/planning.js
- StoryResult
- wanted
- project
- run_task
- decide.py
- test_context_evidence.py
- db/__init__.py
- builder_request
- test_run_control_api.py
- team_project
- Fields
- go
- runs.py
- agent_items
- AgentReply
- orchestrator_items
- testfiles.py
- plan_order.py
- deny_rules
- write_json_atomic
- launch.py
- claude_runner.py
- test_task_limit.py
- story_plan.py
- FakeJira
- agent_definitions
- Tester Fixes Faulty Tests Implementation Plan
- BackgroundSync
- uploads.py
- test_orchestrator_api.py
- main
- check_run.py
- publisher/publisher.js
- db/models.py
- events.py
- orchestrator/orch-model.js
- step_items.py
- Design: a systematic Planner with a Plan Reviewer
- team_setup.py
- orch-model.js
- Journal
- context_evidence.py
- test_continue_all_restart.py
- FakeRunner
- Design: the Planner reports what it read and reuses, and Brigade checks it (plan B)
- builder.md
- reviewer.md
- test_jira_moves.py
- orch-feed.js
- orch-run.js
- orch-stories.js
- test_review_loop.py
- orch-agent.js
- orch-report.js
- orch-strip.js
- orch-taskbar.js
- run_directory
- Tasks
- shared/plan-tree.js
- context_view.py
- split_test_changes
- test_tester_place.py
- orchestrator/orch-overview.js
- test_changed_tests.py
- stages/__main__.py
- orch-overview.js
- test_agent_record.py
- plan-report.js
- orch-chart.js
- AgentLimit
- plan-reviewer.md
- orch-diff.js
- doc-reviewer.md
- documenter.md
- orch-overview-model.js
- orch-markdown.js
- planning/plan-report.js
- documentation_settings
- orch-cards.js
- orch-runs-table.js
- orch-views.js
- api/run_control.py
- planning/plan-view.js
- test_attempt_log.py
- services/publisher.py
- json_lines
- feed/orch-diff.js
- test_overview_api.py
- FakeClaude
- planning/story-card.js
- builder_prompt
- context_checks.py
- overview-model.js
- planning/check-panel.js
- planning/plan-side.js
- feed/orch-markdown.js
- components/plan-task.js
- tester_prompt
- planning/epic-list.js
- planning/plan-task.js
- planning/story-state.js
- orchestrator/orch-agent.js
- orchestrator/orch-run.js
- orchestrator/orch-stories.js
- render
- orchestrator/orch-report.js
- orchestrator/orch-strip.js
- orchestrator/orch-taskbar.js
- orchestrator/orch-views.js
- overview-cards.js
- overview-runs-table.js
- shared/markdown.js
- open
- test_retryable.py
- test_session_cost.py
- Bubble
- tester.md
- world
- test_packages.py
- docs_folder

## God Nodes (most connected - your core abstractions)
1. `get_session()` - 147 edges
2. `Settings` - 138 edges
3. `run_directory()` - 137 edges
4. `team_project()` - 116 edges
5. `TeamRunner` - 102 edges
6. `JiraClient` - 90 edges
7. `run_task()` - 86 edges
8. `load_plan()` - 78 edges
9. `StoryRun` - 76 edges
10. `project()` - 75 edges

## Surprising Connections (you probably didn't know these)
- `Global Constraints` --references--> `TeamRunner`  [INFERRED]
  docs/superpowers/plans/2026-11-27-tester-fixes-tests.md → tests/pipeline/stages/team_setup.py
- `4. The checks (new file `pipeline/planning/context_report.py`)` --references--> `PlanValidationError`  [INFERRED]
  docs/superpowers/specs/2026-11-26-planner-context-report-design.md → pipeline/planning/plan_fields.py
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

## Communities (279 total, 81 thin omitted)

### Community 0 - "AgentRequest"
Cohesion: 0.16
Nodes (28): agent_header(), AgentRequest, claude_command(), ClaudeCliRunner, answer(), FakeRun, request(), test_a_limit_stop_without_a_known_limit_still_reports_the_reason() (+20 more)

### Community 1 - "planner_limits.py"
Cohesion: 0.14
Nodes (15): load_planner_limits(), load_reviewer_limits(), planner_limits(), PlannerLimits, _positive(), reviewer_limits(), ReviewerLimits, ProfileError (+7 more)

### Community 2 - "read_story"
Cohesion: 0.09
Nodes (30): acceptance_criteria(), _label(), _blocked_by(), check_story_key(), format_story(), _item(), _links(), read_story() (+22 more)

### Community 3 - "PlanValidationError"
Cohesion: 0.17
Nodes (17): Task 3: File checks (spec checks 2, 3, 4, 6, 8), _acceptance_criteria(), check_task(), _complexity(), _flag(), _paths(), PlanValidationError, relative_path() (+9 more)

### Community 4 - "planned"
Cohesion: 0.07
Nodes (45): _budget_lines(), _command_lines(), _footer(), format_plan(), _header(), _replan_lines(), _task_lines(), planned() (+37 more)

### Community 5 - "test_review_session.py"
Cohesion: 0.25
Nodes (12): read_project(), refused(), response(), said(), test_a_bad_review_is_named(), test_a_first_plan_needs_no_response(), test_a_reviewers_evidence_must_have_been_read(), test_an_unknown_or_repeated_review_is_named() (+4 more)

### Community 6 - "StoryRun"
Cohesion: 0.06
Nodes (33): _finish(), JobContext, _plan(), _planning_total(), PlanningJob, run_job(), PlanningService, build_tree() (+25 more)

### Community 7 - "api/publisher.py"
Cohesion: 0.13
Nodes (22): confirm(), download(), file_out(), list_chats(), open_chat(), _plan(), read_uploads(), run() (+14 more)

### Community 8 - "wanted_for"
Cohesion: 0.34
Nodes (18): wanted_for(), facts(), ids(), task(), test_a_blocked_task_stays_to_do_with_the_label_and_the_dependency(), test_a_continued_task_loses_the_stopped_label(), test_a_failed_task_and_finished_the_story_is_in_review_with_the_error_label(), test_a_merged_task_is_done_with_its_cost() (+10 more)

### Community 9 - "services/overview.py"
Cohesion: 0.06
Nodes (36): attempt_events(), overview(), overview_runs(), overview_service(), progress(), run(), service(), stage_report() (+28 more)

### Community 10 - "test_transcript.py"
Cohesion: 0.10
Nodes (30): message_with_files(), split_files(), wrap(), fix_prompt(), find_transcript(), main(), parse_transcript(), project_folder_name() (+22 more)

### Community 11 - "TrackerError"
Cohesion: 0.10
Nodes (25): TrackerError, Plan, _create(), Created, created_note(), main(), publish(), PublishResult (+17 more)

### Community 12 - "settings.py"
Cohesion: 0.09
Nodes (8): health(), db_session(), list_projects(), HealthOut, ProjectOut, get_engine(), get_settings(), review()

### Community 13 - "orchestrator/orchestrator.js"
Cohesion: 0.15
Nodes (24): create(), draw(), rowFor(), row(), view(), init(), openRun(), paintRun() (+16 more)

### Community 14 - "JiraClient"
Cohesion: 0.08
Nodes (6): _error(), JiraClient, JiraError, _wait_seconds(), check(), test_from_settings_names_what_is_missing()

### Community 15 - "reset.py"
Cohesion: 0.10
Nodes (22): clean_run(), reset_run(), ResetResult, file_lock(), LockError, merge_lock(), run_lock(), delete_branches() (+14 more)

### Community 16 - "git.py"
Cohesion: 0.04
Nodes (53): checks_of(), set_stage(), _cut(), documenter_prompt(), _list(), limits(), doc_review_prompt(), line_counts() (+45 more)

### Community 17 - "pytest"
Cohesion: 0.09
Nodes (33): project_folder(), _candidate_documents(), load_plan(), parse_planner_answer(), plan_path(), PlanFileError, save_approval(), save_plan() (+25 more)

### Community 18 - "get_session"
Cohesion: 0.10
Nodes (17): get_session(), session_factory(), AgentGroup, agents_grouped(), build_runs(), _mine(), planning_totals(), PlanningTotals (+9 more)

### Community 19 - "test_readiness.py"
Cohesion: 0.22
Nodes (19): Epic, item(), ready_project(), statuses(), story(), test_a_dirty_checkout_fails_the_run_of_checks(), test_a_ready_story(), test_all_done_fails() (+11 more)

### Community 20 - "test_planning_api.py"
Cohesion: 0.13
Nodes (16): Inline, Later, make_world(), plan(), test_a_failed_readiness_check_fails_the_run_with_the_check_text(), test_a_refused_plan_fails_the_run_with_the_reason(), test_a_story_not_on_the_board_or_a_bad_key_is_refused(), test_approve_with_jira_down_keeps_the_plan_waiting() (+8 more)

### Community 21 - "services/publisher.py"
Cohesion: 0.11
Nodes (12): prepare_files(), save_files(), PublisherService, ChatSummary, ChatView, ConfirmResult, Conflict, NotFound (+4 more)

### Community 22 - "client.py"
Cohesion: 0.22
Nodes (21): body(), issue_json(), make(), wrapped(), test_a_blocks_link_puts_the_blocker_in_the_inward_issue(), test_a_comment_goes_to_its_own_issue_as_rich_text(), test_check_lists_the_space_and_its_epics(), handler() (+13 more)

### Community 23 - "test_cli.py"
Cohesion: 0.21
Nodes (22): run(), epic_reply(), reply(), issue(), ok(), runner(), factory(), handler() (+14 more)

### Community 24 - "test_planner_prompt.py"
Cohesion: 0.10
Nodes (26): _clean(), fix_prompt(), _money(), _numbered(), plan_as_json(), planner_prompt(), _said(), story_block() (+18 more)

### Community 25 - "cli.py"
Cohesion: 0.12
Nodes (13): quote_jql(), Issue, as_json(), cut(), epic(), epics(), main(), parse() (+5 more)

### Community 26 - "extract_text"
Cohesion: 0.17
Nodes (13): check_upload(), _docx(), extract_text(), FileRejected, _pdf(), _plain(), blank_pdf(), test_docx_paragraphs_and_tables_are_read() (+5 more)

### Community 27 - "api/planning.py"
Cohesion: 0.06
Nodes (45): approve(), checks(), get_run(), plan(), replan(), run(), run_out(), service() (+37 more)

### Community 28 - "test_publisher_api.py"
Cohesion: 0.13
Nodes (18): AgentError, docx_bytes(), proposal(), start(), test_a_bad_file_is_refused_before_the_agent_runs(), test_a_chat_that_is_busy_refuses_a_second_message(), test_a_confirm_that_creates_nothing_withdraws_the_proposal(), test_a_failed_start_leaves_no_chat() (+10 more)

### Community 29 - "load_plan"
Cohesion: 0.17
Nodes (23): ApprovalError, approve_plan(), _check(), _comment(), JiraWriteError, mark_superseded(), _pair(), _waiting() (+15 more)

### Community 30 - "test_guard.py"
Cohesion: 0.16
Nodes (27): check_plan(), find_plan_block(), parse_plan(), without_plan_block(), PlanCheck, docs(), jira(), plan() (+19 more)

### Community 31 - "load_profiles"
Cohesion: 0.20
Nodes (9): load_profiles(), main(), table(), test_a_missing_file_is_named(), test_each_agent_gets_its_share_and_never_fewer_than_the_least_turns(), test_main_names_a_broken_table(), test_mistakes_in_the_table_are_named(), test_the_printed_table_shows_sizes_shares_and_agents() (+1 more)

### Community 32 - "checkpoint.py"
Cohesion: 0.26
Nodes (11): completed(), _path(), resume_stage(), save(), test_a_damaged_file_reads_as_nothing_finished(), test_a_new_attempt_has_finished_nothing_and_starts_with_the_builder(), test_an_unknown_stage_is_refused(), test_attempts_do_not_share_a_checkpoint() (+3 more)

### Community 33 - "test_settings.py"
Cohesion: 0.15
Nodes (18): clean_env(), load(), test_a_path_with_a_hidden_escape_character_is_rejected(), test_defaults_when_nothing_is_set(), test_docs_dir(), test_docs_dir_must_be_inside_the_project(), test_empty_values_in_env_file_mean_not_set(), test_ensure_dirs_creates_folders() (+10 more)

### Community 34 - "doc_kind.py"
Cohesion: 0.23
Nodes (8): documentation_keys(), is_documentation_task(), is_documentation_title(), test_a_documentation_title_is_recognised(), test_a_plan_without_a_documentation_task_gives_no_keys(), test_a_task_without_a_title_is_not_documentation(), test_anything_else_is_not(), test_the_keys_come_back_in_plan_order()

### Community 35 - "create_app"
Cohesion: 0.13
Nodes (8): create_app(), load_settings(), client(), make_settings(), test_a_bad_setting_stops_startup_and_names_it(), test_local_only_project_is_named_after_its_folder(), test_no_project_in_env_means_an_empty_list(), test_starting_twice_does_not_duplicate_and_picks_up_changes()

### Community 36 - "plan_story"
Cohesion: 0.13
Nodes (38): main(), plan_story(), replan_story(), jira_board(), planner(), project(), story(), test_a_budget_that_is_not_a_positive_amount_is_refused() (+30 more)

### Community 37 - "test_jira_sync.py"
Cohesion: 0.15
Nodes (18): main(), story(), sync(), _board_item(), board_items(), sync_board(), SyncError, SyncResult (+10 more)

### Community 38 - "Agent Brigade CLAUDE.md"
Cohesion: 0.12
Nodes (18): Agent Brigade CLAUDE.md, Agent runner (claude_runner), Planner agent, Planner JSON plan answer, Re-plan flow, Publisher agent, pipeline.publisher.cli read-only tool, Choosing the Epic procedure (+10 more)

### Community 39 - "TeamRunner"
Cohesion: 0.16
Nodes (34): answer_of_reviewer(), declared(), first_answer(), judge(), later_answer(), reviewing_two(), rewriting(), rows() (+26 more)

### Community 40 - "test_documenter_run.py"
Cohesion: 0.13
Nodes (16): doc_reviewer_request(), documenter_request(), DocResult, format_doc_result(), write_doc_result(), outside_the_list(), documenter(), roles() (+8 more)

### Community 41 - "hook.py"
Cohesion: 0.16
Nodes (6): StatusNames, mirror(), _story(), StoryFacts, _task(), TaskFacts

### Community 42 - "build_attempt"
Cohesion: 0.16
Nodes (20): BuildResult, format_build(), _money(), write_build_report(), build_attempt(), _feedback(), world(), build_project() (+12 more)

### Community 43 - "answer"
Cohesion: 0.23
Nodes (14): answer(), entry(), merge(), test_a_good_answer_becomes_the_plan_and_records_only_new_jira_links(), test_a_jira_dependency_the_planner_left_out_is_put_back(), test_bad_dependencies_are_refused(), test_cycles_sizes_paths_and_empty_outcomes_are_refused(), test_doc_targets_must_be_in_the_docs_folder() (+6 more)

### Community 44 - "attempt_rows.py"
Cohesion: 0.10
Nodes (19): agent_runs_of(), BuildRecordError, finish_agent_run(), finish_attempt(), start_agent_run(), start_attempt(), sub_task_row(), _row() (+11 more)

### Community 46 - "test_tracker_items.py"
Cohesion: 0.14
Nodes (25): TrackerItem, board(), BoardItem, _fields(), _key_order(), last_synced(), replace_board(), _row_fields() (+17 more)

### Community 47 - "steps"
Cohesion: 0.11
Nodes (17): runs-on, steps, jobs, checks, name, on, pull_request, push (+9 more)

### Community 48 - "profiles.py"
Cohesion: 0.20
Nodes (14): _bad(), format_table(), _positive(), _profile(), profile_for(), Profiles, profiles(), role_settings() (+6 more)

### Community 49 - "Orchestrator"
Cohesion: 0.12
Nodes (14): Agent Brigade Technical Document, Agent Brigade, Story budget and reservations, Builder agent, Worktree isolation per sub-task, Four locks, Merging into the story branch, Orchestrator (+6 more)

### Community 50 - "test_doc_task_run.py"
Cohesion: 0.14
Nodes (23): review_only(), ReviewOnly, stuck(), test_a_false_sentence_is_reported_with_the_reason(), test_nothing_is_committed_and_the_recorded_outcome_is_not_changed(), test_the_command_prints_the_verdict_and_exits_by_it(), test_the_cost_of_the_review_is_recorded_as_an_agent_run(), test_the_reviewer_alone_judges_the_document_as_it_is() (+15 more)

### Community 52 - "planning/__main__.py"
Cohesion: 0.23
Nodes (8): approve(), fetch_story(), finish(), parser(), plan(), project_root(), replan(), show()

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

### Community 64 - "run_command"
Cohesion: 0.15
Nodes (10): _remove(), _rest(), run_command(), _since(), test_a_line_is_run_by_the_shell_so_cd_and_chains_work(), test_a_missing_program_shows_the_shells_own_message(), test_a_timeout_stops_the_whole_tree_and_returns(), test_error_output_is_kept_with_the_normal_output() (+2 more)

### Community 65 - "app.js"
Cohesion: 0.31
Nodes (5): getJson(), loadProjects(), recall(), start(), TABS

### Community 66 - "Planning Screen (plan view for story KAN-10)"
Cohesion: 0.32
Nodes (8): Approve Plan / Re-plan actions, JIRA Projects and Epics tree (KAN Ledger CLI, KAN-9 Reports), Plan for Story panel (epic, run ID, branch, model, summary), Planning Screen (plan view for story KAN-10), Sidebar navigation (Publisher, Planning, Orchestrator), Story list with Plan buttons (KAN-10, KAN-11, KAN-12) and subtasks, Sync from JIRA button, Task card T1 (needs, run as, files, accept, outcome, verify, read, notes)

### Community 67 - "merge_run.py"
Cohesion: 0.05
Nodes (40): catch_up(), make_sync(), BuildError, Hearing, LoopStartError, run_flow(), check_lines(), failure_text() (+32 more)

### Community 68 - "FastAPI backend"
Cohesion: 0.29
Nodes (6): Backend JSON API, FastAPI backend, SQLite database (brigade.db), Live events (events.jsonl, SSE), Overview tab, Settings and environment variables

### Community 69 - "plan-view.js"
Cohesion: 0.46
Nodes (7): budgetLines(), commandRows(), header(), links(), metrics(), notes(), render()

### Community 70 - "story-card.js"
Cohesion: 0.52
Nodes (6): badge(), button(), panel(), render(), runLine(), viewButton()

### Community 71 - "write_json_atomic"
Cohesion: 0.36
Nodes (9): blockers(), test_a_dependent_waits_until_its_dependency_is_merged_not_only_done(), test_a_failed_dependency_keeps_its_dependents_waiting(), test_a_stopped_task_still_holds_its_files_but_a_cancelled_one_lets_go(), test_a_task_that_depends_on_nothing_may_start(), test_files_of_unordered_tasks_that_do_not_overlap_never_wait(), test_the_waiting_ends_when_the_other_task_is_merged(), test_two_tasks_that_share_a_file_do_not_run_together() (+1 more)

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

### Community 77 - "normal_path"
Cohesion: 0.08
Nodes (22): File Structure, Global Constraints, Planner Context Report Implementation Plan, Review Focus, Task 1: Uncut input, Task 2: The report's shape, Task 4: Database checks (spec checks 5, 7), Task 5: Put the report into planning (+14 more)

### Community 78 - "story-state.js"
Cohesion: 0.60
Nodes (3): describe(), newTally(), tally()

### Community 79 - "Agent Brigade logo"
Cohesion: 0.83
Nodes (4): Agent Brigade logo, Blue and orange ring connecting agents, Central orchestrator robot (large, glowing eyes, orange-rimmed visor), Four surrounding agent robots

### Community 80 - "render"
Cohesion: 0.83
Nodes (3): clear(), pick(), render()

### Community 81 - "guard.py"
Cohesion: 0.17
Nodes (8): _documentation_rule(), is_documentation(), _norm(), _Reader, _story(), _subtasks(), PlannedStory, PlannedSubtask

### Community 82 - "agent_stream.py"
Cohesion: 0.11
Nodes (15): AgentStory, _dict(), _dump(), _list(), _money(), _edits_detail(), _file_title(), last_line() (+7 more)

### Community 83 - "typing"
Cohesion: 0.07
Nodes (15): kind_of(), _name(), Story, Task 4: Wire the Planner, Conversation, PlanningError, ProjectChanged, Purse (+7 more)

### Community 84 - "test_mirror.py"
Cohesion: 0.38
Nodes (18): Wanted, board(), labels(), lines(), run(), status(), test_a_comment_that_failed_is_tried_again_next_time(), test_a_renamed_status_is_found_by_its_meaning() (+10 more)

### Community 95 - "project_commands.py"
Cohesion: 0.11
Nodes (24): check_command_lists(), check_commands(), check_provenance(), _command(), describe(), empty_commands(), _linked_doc(), _normal() (+16 more)

### Community 98 - "test_stop_watch.py"
Cohesion: 0.11
Nodes (13): _posix_command_line(), AgentStopped, wait_for(), kill_tree(), test_models_can_be_imported_first(), Clock, test_a_process_that_ends_by_itself_is_done(), test_a_real_process_is_killed_within_a_second_of_the_stop_file_appearing() (+5 more)

### Community 99 - "pathlib"
Cohesion: 0.07
Nodes (16): utc_now(), beating(), fresh(), _by_psutil(), command_line(), _windows_command_line(), read_events(), test_a_process_that_has_ended_has_no_command_line() (+8 more)

### Community 102 - "publisher/thread.js"
Cohesion: 0.29
Nodes (12): add(), clearThread(), createdLinks(), fileChip(), linkItem(), notice(), publisherBubble(), replay() (+4 more)

### Community 104 - "Item"
Cohesion: 0.11
Nodes (21): mask_secrets(), feed(), Item, _safe(), shorten(), stable_index(), test_a_bearer_token_keeps_the_word_bearer(), test_a_secret_assignment_keeps_its_name_and_hides_the_value() (+13 more)

### Community 105 - "settled"
Cohesion: 0.14
Nodes (24): ask(), clear_request(), _path(), pending(), reason_of(), request_path(), settle(), settled() (+16 more)

### Community 106 - "test_interrupted.py"
Cohesion: 0.12
Nodes (23): clear_stale_lock(), _log(), notice(), reap_orphan(), unfinished_keys(), agent_record_path(), died_in_the_middle(), newest() (+15 more)

### Community 107 - "sources.py"
Cohesion: 0.10
Nodes (21): _clean(), stage_report(), attempt_items(), available(), _checked(), FeedError, story_log_items(), report_path() (+13 more)

### Community 108 - "decide.py"
Cohesion: 0.18
Nodes (12): _build_problems(), _clip(), _criterion(), Decision, notes(), problems(), _reason_lines(), retry_feedback() (+4 more)

### Community 109 - "agent_reports.py"
Cohesion: 0.06
Nodes (61): Task 4: Read the new report fields, BlockedTest, _declarations(), _entries(), extract_json(), _judgements(), _number(), parse_reviewer() (+53 more)

### Community 110 - "git"
Cohesion: 0.08
Nodes (36): commit_message(), commit_staged(), stage_paths(), staged_diff(), current_branch(), written_between(), task(), test_a_builder_that_changed_a_test_fails_the_blocking_check() (+28 more)

### Community 111 - "Settings"
Cohesion: 0.03
Nodes (70): Settings, Task 7: The judge and the Reviewer, ReviewerReport, Findings, open_attempt(), OpenAttempt, DocDecision, DocTaskOutcome (+62 more)

### Community 112 - "test_agent_prompts.py"
Cohesion: 0.17
Nodes (16): changed_tests_text(), _criteria_lines(), _declared(), _file_lines(), _how(), only_tests_prompt(), _planned_lines(), reviewer_prompt() (+8 more)

### Community 113 - "git.py"
Cohesion: 0.12
Nodes (23): _leftovers(), changed_files(), GitError, run_git(), validate_base_ref(), add_attempt_worktree(), add_story_worktree(), branch_exists() (+15 more)

### Community 114 - "planning/planning.js"
Cohesion: 0.38
Nodes (13): card(), check(), epicShown(), hit(), init(), load(), notice(), plan() (+5 more)

### Community 115 - "StoryResult"
Cohesion: 0.16
Nodes (3): StorySync, StoryResult, write_story_report()

### Community 116 - "wanted"
Cohesion: 0.17
Nodes (20): go(), interrupted(), stopped(), test_a_cancelled_task_is_final(), test_a_continue_whose_worktree_is_gone_is_refused_and_keeps_the_stop(), test_a_merged_task_is_done(), test_a_run_whose_budget_is_used_up_is_refused(), test_a_task_of_a_running_loop_that_nobody_stopped_is_running() (+12 more)

### Community 117 - "project"
Cohesion: 0.08
Nodes (59): run_story(), world(), test_a_story_loop_beats_for_as_long_as_it_runs(), test_a_board_that_missed_the_whole_run_is_caught_up_from_the_report(), test_a_run_without_a_report_is_refused(), test_the_command_exits_1_with_the_reason(), test_without_jira_set_up_it_says_so(), board() (+51 more)

### Community 118 - "run_task"
Cohesion: 0.13
Nodes (26): unsettle(), run_task(), look(), TaskResult, attempts(), _steps(), stop_at(), test_a_continue_that_is_stopped_again_resumes_from_the_same_place() (+18 more)

### Community 119 - "decide.py"
Cohesion: 0.23
Nodes (22): decide(), VerifyResult, green(), test_a_blocked_test_needs_a_person_even_with_a_defect(), test_a_check_that_already_failed_at_baseline_is_left_to_the_reviewer(), test_a_check_that_did_not_exist_at_baseline_is_a_defect_too(), test_a_check_that_timed_out_is_a_defect_even_if_it_failed_at_baseline(), test_a_criterion_with_no_test_and_no_reason_names_the_criterion() (+14 more)

### Community 120 - "test_context_evidence.py"
Cohesion: 0.13
Nodes (42): action(), cited(), criterion(), entry(), report(), task(), problems(), test_a_complete_report_has_no_problem() (+34 more)

### Community 121 - "db/__init__.py"
Cohesion: 0.08
Nodes (20): make_engine(), init_db(), add_missing_columns(), UpgradeError, engine(), engine(), old_database(), test_a_column_that_may_not_be_empty_is_refused() (+12 more)

### Community 122 - "builder_request"
Cohesion: 0.21
Nodes (9): allowed_commands(), builder_commands(), builder_request(), test_on_windows_the_drive_becomes_a_folder_in_every_rule(), test_only_approved_lines_and_their_parts_may_run(), test_the_builder_may_run_no_line_that_runs_tests(), test_the_builder_runs_in_accept_edits_mode(), test_the_deny_rules_cover_env_files_and_brigade_state() (+1 more)

### Community 123 - "test_run_control_api.py"
Cohesion: 0.31
Nodes (11): start(), story_lines(), test_a_finished_run_is_not_started_again(), test_a_paused_run_is_continued_not_started(), test_a_run_that_is_not_in_the_project_is_not_found(), test_a_run_that_stopped_or_was_interrupted_is_continued_not_started(), test_a_second_start_while_it_runs_is_refused(), test_only_an_approved_plan_can_be_started() (+3 more)

### Community 124 - "team_project"
Cohesion: 0.12
Nodes (45): format_tester(), _names(), test_a_run_that_never_started_has_nothing_interrupted(), line(), answer_of_tester(), team_project(), TeamRunner, test_reopening_an_attempt_that_is_not_the_newest_is_refused() (+37 more)

### Community 125 - "Fields"
Cohesion: 0.19
Nodes (8): _action(), _criterion(), Fields, normal_path(), parse_report(), _task(), checked_responses(), _objections()

### Community 126 - "go"
Cohesion: 0.12
Nodes (24): go(), interrupted(), Launcher, Processes, stopped(), test_a_cancelled_task_is_final(), test_a_continue_whose_worktree_is_gone_is_refused_and_keeps_the_stop(), test_a_merged_task_is_done() (+16 more)

### Community 127 - "runs.py"
Cohesion: 0.09
Nodes (22): new_run_id(), RunIdError, validate_run_id(), attempt_branch(), attempt_worktree(), _key(), _number(), run_worktrees() (+14 more)

### Community 128 - "agent_items"
Cohesion: 0.27
Nodes (17): agent_items(), test_a_call_without_a_result_yet_is_pending(), test_a_failed_result_is_an_error_and_a_refused_one_is_blocked(), test_a_failed_run_is_an_error(), test_a_missing_file_has_no_items(), test_a_rate_limit_warning_and_a_block_are_shown(), test_a_time_inside_the_event_wins_over_the_times_file(), test_a_tool_call_is_paired_with_its_result_and_shows_the_path_inside_the_worktree() (+9 more)

### Community 129 - "AgentReply"
Cohesion: 0.09
Nodes (22): main(), _add(), ChatError, main(), PublisherChat, AgentReply, _ask_builder(), StopAware (+14 more)

### Community 130 - "orchestrator_items"
Cohesion: 0.25
Nodes (20): _make(), orchestrator_items(), story_items(), step(), test_a_builder_that_failed_shows_its_error(), test_a_finish_whose_start_is_missing_is_shown_with_its_outcome(), test_a_judge_that_did_not_finish_the_task_is_an_error(), test_a_line_that_is_not_a_step_is_skipped() (+12 more)

### Community 131 - "testfiles.py"
Cohesion: 0.04
Nodes (66): Review Focus, Task 1: Pure rules for existing tests, Task 2: Measure test changes against the starting commit, Task 3: The check stage blocks Builder test edits, Task 5: The Tester stage, Task 8: Page, documents and the whole case, CheckReport, measure_attempt() (+58 more)

### Community 132 - "plan_order.py"
Cohesion: 0.14
Nodes (20): _ancestors(), visit(), _check_dependencies(), check_order(), _enforce_parallel_safety(), _normalized_files(), overlapping_tasks(), _reject_cycles() (+12 more)

### Community 133 - "deny_rules"
Cohesion: 0.23
Nodes (6): read_only_rules(), path_rule(), secret_rules(), deny_rules(), test_path_rules_use_two_slashes_and_the_windows_drive_as_a_folder(), test_secret_rules_cover_every_env_file_in_every_folder()

### Community 134 - "write_json_atomic"
Cohesion: 0.07
Nodes (34): remove_file(), _when_free(), write_json_atomic(), _path(), release(), spent(), wanted(), report() (+26 more)

### Community 135 - "launch.py"
Cohesion: 0.07
Nodes (40): is_loop_process(), Launch, launch_loop(), _lock_pid(), loop_alive(), loop_command(), read_launch(), spawn_detached() (+32 more)

### Community 136 - "claude_runner.py"
Cohesion: 0.09
Nodes (11): claude_settings(), parse_reply(), _reply(), stop_reason(), _table(), _text(), earlier_result(), _own_output() (+3 more)

### Community 137 - "test_task_limit.py"
Cohesion: 0.20
Nodes (18): agent_rows(), LimitRunner, newest(), stop_at(), test_a_builder_that_runs_out_of_turns_stops_its_task_instead_of_failing_it(), test_a_cancel_asked_before_the_limit_is_not_turned_into_a_stop(), test_a_limit_hit_in_the_second_asking_of_an_agent_stops_it_too(), run() (+10 more)

### Community 138 - "story_plan.py"
Cohesion: 0.11
Nodes (20): WorkItem, Task 1: Uncut input, numbered criteria, _answers(), _dependencies(), _doc_target(), _inside(), _jira_dependencies(), _jira_reason() (+12 more)

### Community 139 - "FakeJira"
Cohesion: 0.11
Nodes (7): adf_to_text(), _inline(), text_to_adf(), test_labels_are_added_and_removed_in_one_call(), test_adf_lists_code_and_mentions(), test_adf_round_trip_keeps_paragraphs_and_lines(), FakeJira

### Community 140 - "agent_definitions"
Cohesion: 0.15
Nodes (7): agent_definitions(), AgentFileError, split_agent_file(), test_a_bad_file_is_refused(), test_a_missing_file_is_refused(), test_header_and_body_are_split(), test_the_definition_is_what_claude_code_takes()

### Community 141 - "Tester Fixes Faulty Tests Implementation Plan"
Cohesion: 0.50
Nodes (3): After the plan (a person decides), Global Constraints, Tester Fixes Faulty Tests Implementation Plan

### Community 142 - "BackgroundSync"
Cohesion: 0.26
Nodes (9): BackgroundSync, result(), SlowSync, test_a_long_backlog_drops_the_oldest_updates(), test_close_gives_up_after_its_time_and_the_run_ends_anyway(), test_close_waits_for_the_last_update(), test_every_update_is_sent_in_order(), test_the_state_is_copied_when_the_update_is_made() (+1 more)

### Community 143 - "uploads.py"
Cohesion: 0.21
Nodes (11): chat_folder(), find(), list_files(), safe_name(), save(), stored_names(), StoredFile, test_a_name_that_is_not_a_stored_name_is_not_saved() (+3 more)

### Community 144 - "test_orchestrator_api.py"
Cohesion: 0.15
Nodes (7): test_a_run_that_is_not_in_the_project_is_not_found(), test_a_source_key_or_number_that_cannot_exist_is_refused(), test_a_task_that_has_not_started_is_waiting_with_no_attempts(), test_an_agents_stream_is_shown_masked_and_cut_and_whole_only_when_asked(), test_progress_lists_every_task_with_its_attempts_agents_cost_and_merge(), world(), write_builder_stream()

### Community 145 - "main"
Cohesion: 0.26
Nodes (18): LoopRun, main(), parser(), test_a_builder_that_stops_with_an_error_exits_with_2(), test_a_failed_line_exits_with_2_and_says_which(), test_a_refusal_exits_with_1_and_the_reason(), test_build_prints_the_attempt_and_writes_its_report(), test_loop_runs_the_story_like_story_does() (+10 more)

### Community 146 - "check_run.py"
Cohesion: 0.27
Nodes (13): check_attempt(), _task(), build(), checks(), project(), test_a_failing_verify_line_is_recorded_for_the_reviewer_not_blocking(), test_a_good_attempt_passes_and_its_checks_are_recorded(), test_a_protected_change_fails_and_no_verify_line_runs() (+5 more)

### Community 147 - "publisher/publisher.js"
Cohesion: 0.44
Nodes (12): autoGrow(), confirm(), init(), loadChats(), newChat(), openChat(), reportProblems(), send() (+4 more)

### Community 148 - "db/models.py"
Cohesion: 0.06
Nodes (36): AgentRun, Attempt, Base, BudgetReservation, ChatSession, Check, Merge, Project (+28 more)

### Community 149 - "events.py"
Cohesion: 0.29
Nodes (6): events_path(), read_events(), record(), test_a_run_without_events_reads_as_empty(), test_a_torn_last_line_from_a_crash_is_skipped(), test_events_are_read_back_in_the_order_they_were_recorded()

### Community 150 - "orchestrator/orch-model.js"
Cohesion: 0.25
Nodes (6): cancelRule(), continueRule(), newest(), rules(), stopRule(), taskWord()

### Community 152 - "step_items.py"
Cohesion: 0.21
Nodes (14): _builder_outcome(), _checks_outcome(), _count(), _judge_outcome(), _lines(), _merge_outcome(), _single(), _skipped() (+6 more)

### Community 153 - "Design: a systematic Planner with a Plan Reviewer"
Cohesion: 0.09
Nodes (21): 1. Uncut input, 2. The Planner's method (`planner.md`), 3. The context report, 4. Checks in code, 5. The Plan Reviewer, 6. The loop, 7. The Planning screen, 8. Documentation (+13 more)

### Community 154 - "team_setup.py"
Cohesion: 0.12
Nodes (8): reopen_rows(), resume_note(), resume_ready(), _script(), test_a_missing_worktree_or_branch_is_said_plainly(), test_reopening_puts_the_attempt_and_its_task_back_to_running(), test_the_builders_note_comes_first_and_keeps_an_earlier_feedback(), test_the_ready_attempt_is_the_worktree_and_branch_it_already_has()

### Community 155 - "orch-model.js"
Cohesion: 0.25
Nodes (6): cancelRule(), continueRule(), newest(), rules(), stopRule(), taskWord()

### Community 157 - "context_evidence.py"
Cohesion: 0.09
Nodes (23): _all_cited(), _blocks(), check_context_report(), cited_problems(), _events(), _is_secret(), opened_files(), read_problems() (+15 more)

### Community 158 - "test_continue_all_restart.py"
Cohesion: 0.23
Nodes (9): post(), test_a_run_whose_loop_is_alive_is_not_restarted(), test_a_used_up_budget_refuses_the_restart(), test_with_a_retry_left_a_new_loop_is_started_to_retry_it(), test_with_no_retry_left_it_says_why_and_starts_nothing(), world(), Launcher, Processes (+1 more)

### Community 159 - "FakeRunner"
Cohesion: 0.29
Nodes (12): reply(), review(), test_a_clean_document_with_all_claims_supported_passes(), test_a_reviewer_that_edits_a_file_is_an_error(), test_a_reviewer_that_fails_the_run_keeps_the_cost(), test_an_answer_that_cannot_be_used_twice_is_an_error_not_a_pass(), test_an_unsupported_claim_fails_and_its_line_is_named(), test_no_code_check_of_paths_or_amounts_overrules_the_reviewer() (+4 more)

### Community 160 - "Design: the Planner reports what it read and reuses, and Brigade checks it (plan B)"
Cohesion: 0.15
Nodes (12): Anti-goals, Approaches, Constraints, Design: the Planner reports what it read and reuses, and Brigade checks it (plan B), Done when, Goals, Known limits, Left to the builder (+4 more)

### Community 161 - "builder.md"
Cohesion: 0.33
Nodes (5): Overview, What to do, What you must not do, Where you work, Your answer

### Community 162 - "reviewer.md"
Cohesion: 0.29
Nodes (6): A test-only review, Overview, What to do, What you must not do, Where you work, Your answer

### Community 163 - "test_jira_moves.py"
Cohesion: 0.27
Nodes (10): move_to(), NoPath, _to(), board(), test_a_direct_transition_moves_the_issue(), test_no_way_to_the_target_is_an_error_and_the_issue_is_put_back(), test_the_middle_status_is_not_tried_when_it_is_the_target(), test_the_status_names_of_a_space_are_read() (+2 more)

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

### Community 178 - "run_directory"
Cohesion: 0.12
Nodes (19): taken(), newest_attempt(), run_directory(), look(), agent_file_of(), guard(), settle_task(), settle_waiting() (+11 more)

### Community 180 - "Tasks"
Cohesion: 0.17
Nodes (11): Global Constraints, Planner and Plan Reviewer Implementation Plan, Review Focus, Task 2: Report shape and coverage (checks 1-6), Task 3: Evidence and reads (checks 7-9), Task 5: Plan Reviewer and loop, Task 6: Totals, Task 7: Text view (+3 more)

### Community 181 - "shared/plan-tree.js"
Cohesion: 0.42
Nodes (7): badge(), details(), el(), gist(), icon(), keyLabel(), render()

### Community 182 - "context_view.py"
Cohesion: 0.28
Nodes (10): _action_lines(), _coverage_lines(), header_lines(), _label(), _named(), open_count(), _review_lines(), _suggested() (+2 more)

### Community 183 - "split_test_changes"
Cohesion: 0.29
Nodes (12): split_test_changes(), declared(), diffs(), files_of(), test_a_batch_gets_its_own_explanations_in_full_and_one_line_for_the_others(), test_a_file_over_the_lone_file_limit_cannot_be_reviewed(), test_an_explanation_of_no_changed_file_is_given_to_the_first_review(), test_changes_that_fit_are_one_review_with_every_explanation_as_before() (+4 more)

### Community 184 - "test_tester_place.py"
Cohesion: 0.22
Nodes (10): find_place(), Place, _text(), test_a_missing_or_unreadable_file_holds_no_test(), test_a_project_without_any_test_file_says_so(), test_a_script_in_a_test_folder_is_named_like_a_test_but_is_not_one(), test_a_test_the_task_lists_is_a_place_without_reading_anything(), test_one_real_test_among_empty_ones_is_a_place() (+2 more)

### Community 185 - "orchestrator/orch-overview.js"
Cohesion: 0.47
Nodes (9): drawChart(), drawTable(), go(), init(), open(), paint(), read(), say() (+1 more)

### Community 186 - "test_changed_tests.py"
Cohesion: 0.24
Nodes (16): changed_paths(), _status_paths(), measured(), repo_with(), test_a_declaration_for_a_file_that_did_not_change_is_a_violation(), test_a_deleted_test_is_a_violation_even_when_declared(), test_a_file_someone_else_rewrote_is_not_the_testers_change(), test_a_path_with_brackets_and_spaces_is_read_literally() (+8 more)

### Community 187 - "stages/__main__.py"
Cohesion: 0.09
Nodes (35): is_prepared(), start_loop(), prepare_attempt(), prepare_story(), AttemptReady, format_attempt(), format_prepared(), Prepared (+27 more)

### Community 188 - "orch-overview.js"
Cohesion: 0.47
Nodes (9): drawChart(), drawTable(), go(), init(), open(), paint(), read(), say() (+1 more)

### Community 189 - "test_agent_record.py"
Cohesion: 0.11
Nodes (25): AgentRecord, read_record(), recorded(), _request(), test_a_damaged_or_foreign_note_reads_as_none(), test_the_note_exists_only_while_the_block_runs(), test_the_note_goes_even_when_the_block_fails(), test_the_note_is_cleared_when_the_agent_is_killed_for_taking_too_long() (+17 more)

### Community 190 - "plan-report.js"
Cohesion: 0.47
Nodes (8): actions(), banner(), coverage(), details(), openCount(), overview(), reviewerRows(), task()

### Community 191 - "orch-chart.js"
Cohesion: 0.27
Nodes (13): ADR-0003, bars(), grid(), legend(), render(), svg(), tip(), bars() (+5 more)

### Community 192 - "AgentLimit"
Cohesion: 0.22
Nodes (10): AgentLimit, asked(), hit(), test_a_limit_in_a_stream_keeps_what_it_spent(), test_a_limit_is_still_an_agent_error_for_every_caller_that_catches_one(), test_any_other_failure_is_not_a_limit(), test_running_out_of_time_in_a_stream_is_a_limit_too(), test_running_out_of_time_is_a_limit_with_nothing_to_record() (+2 more)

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

### Community 199 - "planning/plan-report.js"
Cohesion: 0.47
Nodes (8): actions(), banner(), coverage(), details(), openCount(), overview(), reviewerRows(), task()

### Community 200 - "documentation_settings"
Cohesion: 0.26
Nodes (9): _bad(), documentation_settings(), _number(), table(), test_a_missing_file_or_section_is_named(), test_an_unknown_role_is_refused(), test_each_role_reads_its_own_limits(), test_mistakes_in_the_table_are_named() (+1 more)

### Community 214 - "api/run_control.py"
Cohesion: 0.06
Nodes (32): cancel_task(), continue_run(), continue_task(), continuing(), service(), start(), stop_all(), stop_task() (+24 more)

### Community 215 - "planning/plan-view.js"
Cohesion: 0.46
Nodes (7): budgetLines(), commandRows(), header(), links(), metrics(), notes(), render()

### Community 216 - "test_attempt_log.py"
Cohesion: 0.25
Nodes (10): _path(), agent_events_path(), attempt_dir(), steps(), test_a_failed_attempt_says_why_in_its_log(), test_a_log_that_cannot_be_written_never_stops_the_task(), test_a_step_is_one_json_line_with_the_time_and_its_facts(), test_a_task_logs_each_stage_and_hands_each_agent_its_event_file() (+2 more)

### Community 218 - "services/publisher.py"
Cohesion: 0.33
Nodes (7): confirmed_keys(), confirmed_records(), created_from(), last_confirmed(), open_proposal(), withdraw_open_proposal(), PublishRecord

### Community 219 - "json_lines"
Cohesion: 0.23
Nodes (5): json_lines(), read_lines(), test_a_missing_file_has_no_lines(), test_lines_keep_their_line_numbers_when_one_is_bad(), test_undecodable_bytes_do_not_stop_reading()

### Community 224 - "feed/orch-diff.js"
Cohesion: 0.52
Nodes (6): compare(), line(), mark(), pairs(), parse(), render()

### Community 225 - "test_overview_api.py"
Cohesion: 0.25
Nodes (11): make_client(), overview(), run_page(), test_a_missing_plan_file_falls_back_to_the_database_count(), test_a_page_past_the_end_is_answered_with_the_last_page(), test_a_page_says_where_it_is_among_the_pages(), test_a_project_nobody_built_adds_up_to_zeros(), test_the_page_and_size_must_be_in_range() (+3 more)

### Community 226 - "FakeClaude"
Cohesion: 0.20
Nodes (3): world(), FakeClaude, PlanningClaude

### Community 227 - "planning/story-card.js"
Cohesion: 0.52
Nodes (6): badge(), button(), panel(), render(), runLine(), viewButton()

### Community 228 - "builder_prompt"
Cohesion: 0.23
Nodes (9): Task 6: Decision order and feedback, builder_prompt(), _cut(), _list(), full_task(), test_feedback_comes_first_and_missing_parts_are_said_so(), test_long_text_is_cut(), test_the_builder_is_given_no_command_that_runs_tests() (+1 more)

### Community 229 - "context_checks.py"
Cohesion: 0.29
Nodes (5): _action_problems(), coverage_problems(), _criteria_problems(), planned_files(), _uncovered()

### Community 232 - "planning/check-panel.js"
Cohesion: 0.53
Nodes (4): chips(), headline(), problem(), render()

### Community 233 - "planning/plan-side.js"
Cohesion: 0.60
Nodes (5): approvalBar(), notice(), notices(), render(), runStrip()

### Community 234 - "feed/orch-markdown.js"
Cohesion: 0.80
Nodes (4): inline(), list(), render(), table()

### Community 235 - "components/plan-task.js"
Cohesion: 0.70
Nodes (4): badges(), needs(), render(), row()

### Community 236 - "tester_prompt"
Cohesion: 0.23
Nodes (7): _bullets(), check_lines(), tester_prompt(), test_the_tester_message_carries_the_plan_notes_and_the_listed_files(), test_the_tester_message_numbers_the_criteria_and_lists_the_test_lines_once(), test_the_tester_message_shows_feedback_and_changed_tests_only_when_there_are_any(), test_the_tester_message_survives_missing_pieces()

### Community 238 - "planning/epic-list.js"
Cohesion: 0.60
Nodes (3): epicButton(), rail(), render()

### Community 239 - "planning/plan-task.js"
Cohesion: 0.70
Nodes (4): badges(), needs(), render(), row()

### Community 240 - "planning/story-state.js"
Cohesion: 0.60
Nodes (3): describe(), newTally(), tally()

### Community 242 - "orchestrator/orch-run.js"
Cohesion: 0.83
Nodes (3): button(), render(), summary()

### Community 243 - "orchestrator/orch-stories.js"
Cohesion: 0.83
Nodes (3): bar(), card(), render()

### Community 244 - "render"
Cohesion: 0.83
Nodes (3): clear(), pick(), render()

### Community 255 - "test_retryable.py"
Cohesion: 0.31
Nodes (6): retryable_keys(), failed_for_good(), test_a_cancelled_task_is_never_retryable(), test_a_task_that_never_started_is_not_retryable(), test_a_task_that_used_all_its_attempts_is_not_retryable(), test_raising_the_retries_makes_it_retryable_and_leaves_its_blocked_dependent_out()

### Community 262 - "test_session_cost.py"
Cohesion: 0.27
Nodes (7): FakeProcess, result(), run(), test_a_resumed_run_cut_short_by_a_limit_reports_only_what_it_added(), test_a_total_that_covers_only_its_own_run_is_not_reduced(), test_another_session_in_the_same_file_is_not_subtracted(), test_each_resumed_run_costs_only_what_it_added_to_the_session()

### Community 263 - "Bubble"
Cohesion: 0.27
Nodes (4): Bubble, _Builder, _is_tool_result(), _texts()

### Community 264 - "tester.md"
Cohesion: 0.22
Nodes (8): A failing test, Existing test files, Feedback from an earlier attempt, Overview, What to do, What you must not do, Where you work, Your answer

### Community 265 - "world"
Cohesion: 0.22
Nodes (3): Launcher, Processes, world()

## Knowledge Gaps
- **49 isolated node(s):** `agent-brigade`, `Planner JSON plan answer`, `Re-plan flow`, `Publisher plan block`, `Agent Brigade .claude/CLAUDE.md (graphify trigger)` (+44 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1421 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **81 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Settings` connect `Settings` to `AgentReply`, `StoryRun`, `services/overview.py`, `settings.py`, `JiraClient`, `reset.py`, `check_run.py`, `.__init__`, `db/models.py`, `services/publisher.py`, `client.py`, `.__init__`, `test_cli.py`, `cli.py`, `team_setup.py`, `api/planning.py`, `test_publisher_api.py`, `test_settings.py`, `create_app`, `plan_story`, `test_jira_sync.py`, `test_jira_moves.py`, `hook.py`, `build_attempt`, `attempt_rows.py`, `test_doc_task_run.py`, `planning/__main__.py`, `stages/__main__.py`, `merge_run.py`, `typing`, `api/run_control.py`, `.__init__`, `services/publisher.py`, `test_readiness.py`, `FakeClaude`, `git.py`, `project`, `run_task`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Are the 104 inferred relationships involving `get_session()` (e.g. with `lifespan()` and `.overview()`) actually correct?**
  _`get_session()` has 104 INFERRED edges - model-reasoned connections that need verification._
- **What connects `agent-brigade`, `Planner JSON plan answer`, `Re-plan flow` to the rest of the system?**
  _49 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `planner_limits.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1425287356321839 - nodes in this community are weakly interconnected._
- **Why does `run_directory()` connect `run_directory` to `test_retryable.py`, `StoryRun`, `services/overview.py`, `test_task_limit.py`, `reset.py`, `git.py`, `pytest`, `db/models.py`, `events.py`, `team_setup.py`, `test_continue_all_restart.py`, `plan_story`, `test_documenter_run.py`, `build_attempt`, `test_doc_task_run.py`, `stages/__main__.py`, `merge_run.py`, `typing`, `api/run_control.py`, `test_attempt_log.py`, `test_overview_api.py`, `pathlib`, `settled`, `test_interrupted.py`, `sources.py`, `Settings`, `StoryResult`, `wanted`, `project`, `run_task`, `test_run_control_api.py`, `go`, `runs.py`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Are the 44 inferred relationships involving `Settings` (e.g. with `ProgressService` and `PublisherService`) actually correct?**
  _`Settings` has 44 INFERRED edges - model-reasoned connections that need verification._
- **Should `read_story` be split into smaller, more focused modules?**
  _Cohesion score 0.08687943262411348 - nodes in this community are weakly interconnected._