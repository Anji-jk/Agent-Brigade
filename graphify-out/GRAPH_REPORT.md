# Graph Report - agent-brigade  (2026-12-03)

## Corpus Check
- 477 files · ~221,044 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 47 file(s) not represented in the graph (top: .css 38, (none) 5, .example 1)

## Summary
- 5538 nodes · 17987 edges · 292 communities (210 shown, 82 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 1052 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `78c169a8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AgentRequest
- planner_limits.py
- read_story
- PlanValidationError
- planned
- task_continue.py
- get_session
- api/publisher.py
- wanted_for
- services/overview.py
- test_transcript.py
- TrackerError
- main.py
- orchestrator/orchestrator.js
- JiraClient
- guidance.py
- git.py
- pytest
- get_session
- test_readiness.py
- test_planning_api.py
- services/publisher.py
- progress.py
- test_cli.py
- test_planner_prompt.py
- cli.py
- extract_text
- api/planning.py
- test_publisher_api.py
- test_retry_once_more_api.py
- test_guard.py
- Settings
- test_task_stop.py
- test_settings.py
- doc_kind.py
- create_app
- plan_story
- test_jira_sync.py
- Agent Brigade CLAUDE.md
- TeamRunner
- test_documenter_run.py
- attention.py
- build_attempt
- test_check_testfiles.py
- merge_run.py
- test_tracker_items.py
- steps
- profiles.py
- Orchestrator
- test_doc_task_run.py
- JiraClient
- test_task_resume_api.py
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
- test_merge_git.py
- FastAPI backend
- plan-view.js
- story-card.js
- write_json_atomic
- check-panel.js
- plan-side.js
- Agent runner
- Plan (plan.json)
- epic-list.js
- test_reset.py
- story-state.js
- Agent Brigade logo
- render
- plan_view.py
- agent_stream.py
- planner.py
- test_mirror.py
- markdown.js
- open
- .vsls.json
- Eight implementation phases
- Agent Brigade Favicon
- project_commands.py
- test_stream_events.py
- processes.py
- publisher/thread.js
- agent-brigade
- Item
- settled
- test_interrupted.py
- sources.py
- decide.py
- agent_reports.py
- git
- changed_tests.py
- test_agent_prompts.py
- git.py
- planning/planning.js
- StoryResult
- wanted
- project
- test_attempt_log.py
- decide.py
- test_context_evidence.py
- db/__init__.py
- orchestrator/orchestrator.js
- run_directory
- team_project
- measure_attempt
- go
- runs.py
- agent_items
- tester_run.py
- orchestrator_items
- testfiles.py
- plan_order.py
- hook.py
- test_readiness.py
- launch.py
- claude_runner.py
- test_task_limit.py
- story_plan.py
- answer
- agent_definitions
- Tester Fixes Faulty Tests Implementation Plan
- BackgroundSync
- uploads.py
- test_orchestrator_api.py
- threading
- check_run.py
- publisher/publisher.js
- db/models.py
- events.py
- orchestrator/orch-model.js
- ContinueService
- step_items.py
- Design: a systematic Planner with a Plan Reviewer
- run_directory
- orch-model.js
- Journal
- test_review_session.py
- test_chat.py
- session_cost.py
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
- PlanningService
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
- AgentError
- plan-reviewer.md
- orch-diff.js
- doc-reviewer.md
- documenter.md
- orch-overview-model.js
- orch-markdown.js
- plan-changes.js
- documentation_settings
- orch-cards.js
- orch-runs-table.js
- orch-views.js
- services/run_control.py
- planning/plan-view.js
- plan-coverage.js
- FakeJira
- planning_tree.py
- json_lines
- run_lock
- feed/orch-diff.js
- tracked_files
- FakeClaude
- planning/story-card.js
- task
- orch-attention.js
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
- chat.py
- tester.md
- spin.js
- test_packages.py
- services/task_control.py
- guard.py
- planning_jobs.py
- PublisherChat
- newest_attempt
- test_atomic.py
- changed_files
- .__init__
- Asked
- commit_message

## God Nodes (most connected - your core abstractions)
1. `run_directory()` - 154 edges
2. `get_session()` - 150 edges
3. `Settings` - 137 edges
4. `team_project()` - 120 edges
5. `TeamRunner` - 105 edges
6. `JiraClient` - 90 edges
7. `run_task()` - 86 edges
8. `project()` - 82 edges
9. `load_plan()` - 78 edges
10. `StoryRun` - 76 edges

## Surprising Connections (you probably didn't know these)
- `Words used below` --references--> `is_test_path()`  [INFERRED]
  docs/superpowers/specs/2026-11-27-tester-fixes-tests-design.md → pipeline/checks/testfiles.py
- `Global Constraints` --references--> `TeamRunner`  [INFERRED]
  docs/superpowers/plans/2026-11-27-tester-fixes-tests.md → tests/pipeline/stages/team_setup.py
- `Task 5: Plan Reviewer and loop` --references--> `reviewer_limits()`  [INFERRED]
  docs/superpowers/plans/2026-11-26-planner-main-brain.md → pipeline/planning/planner_limits.py
- `File Structure` --references--> `check_context_report()`  [INFERRED]
  docs/superpowers/plans/2026-11-26-planner-context-report.md → pipeline/planning/context_evidence.py
- `Task 2: Report shape and coverage (checks 1-6)` --references--> `normal_path()`  [INFERRED]
  docs/superpowers/plans/2026-11-26-planner-main-brain.md → pipeline/planning/context_report.py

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

## Communities (292 total, 82 thin omitted)

### Community 0 - "AgentRequest"
Cohesion: 0.16
Nodes (28): agent_header(), AgentRequest, claude_command(), ClaudeCliRunner, answer(), FakeRun, request(), test_a_limit_stop_without_a_known_limit_still_reports_the_reason() (+20 more)

### Community 1 - "planner_limits.py"
Cohesion: 0.16
Nodes (13): load_planner_limits(), load_reviewer_limits(), PlannerLimits, _positive(), reviewer_limits(), ReviewerLimits, ProfileError, table() (+5 more)

### Community 2 - "read_story"
Cohesion: 0.09
Nodes (30): acceptance_criteria(), _label(), _blocked_by(), check_story_key(), format_story(), _item(), _links(), read_story() (+22 more)

### Community 3 - "PlanValidationError"
Cohesion: 0.12
Nodes (24): Task 3: File checks (spec checks 2, 3, 4, 6, 8), 2. Reading order (`.claude/agents/planner.md`), 3. The context report, 4. The checks (new file `pipeline/planning/context_report.py`), 5. Where the checks run, 6. What a person sees, 7. Documentation, Design (+16 more)

### Community 4 - "planned"
Cohesion: 0.09
Nodes (38): format_plan(), docs_folder(), planned(), disputed_record(), objection(), test_a_missing_guide_is_said(), test_a_plan_saved_before_reviews_shows_as_it_did(), test_agreed_and_not_reviewed_plans_are_said() (+30 more)

### Community 5 - "task_continue.py"
Cohesion: 0.12
Nodes (23): cancel_task(), continue_run(), continue_task(), continuing(), resume_task(), resuming(), retry_task(), service() (+15 more)

### Community 6 - "get_session"
Cohesion: 0.18
Nodes (17): StoryRun, fail_unfinished(), get_run(), latest_runs(), _of_story(), run_by_id(), run_id_taken(), runs_of_story() (+9 more)

### Community 7 - "api/publisher.py"
Cohesion: 0.13
Nodes (21): confirm(), download(), file_out(), list_chats(), open_chat(), _plan(), read_uploads(), run() (+13 more)

### Community 8 - "wanted_for"
Cohesion: 0.34
Nodes (18): wanted_for(), facts(), ids(), task(), test_a_blocked_task_stays_to_do_with_the_label_and_the_dependency(), test_a_continued_task_loses_the_stopped_label(), test_a_failed_task_and_finished_the_story_is_in_review_with_the_error_label(), test_a_merged_task_is_done_with_its_cost() (+10 more)

### Community 9 - "services/overview.py"
Cohesion: 0.14
Nodes (19): CostOut, GroupOut, OverviewOut, RunPageOut, RunRowOut, RunsOut, TasksOut, TimeOut (+11 more)

### Community 10 - "test_transcript.py"
Cohesion: 0.13
Nodes (26): message_with_files(), fix_prompt(), find_transcript(), main(), parse_transcript(), project_folder_name(), read_chat(), answer() (+18 more)

### Community 11 - "TrackerError"
Cohesion: 0.10
Nodes (24): Plan, _create(), created_note(), main(), publish(), PublishResult, verify(), _with_epic() (+16 more)

### Community 12 - "main.py"
Cohesion: 0.13
Nodes (5): health(), db_session(), list_projects(), HealthOut, ProjectOut

### Community 13 - "orchestrator/orchestrator.js"
Cohesion: 0.24
Nodes (14): create(), draw(), rowFor(), row(), view(), approve(), finished(), learn() (+6 more)

### Community 14 - "JiraClient"
Cohesion: 0.12
Nodes (28): adf_to_text(), _inline(), text_to_adf(), JiraError, body(), issue_json(), make(), wrapped() (+20 more)

### Community 15 - "guidance.py"
Cohesion: 0.22
Nodes (11): clear(), _path(), read(), save(), test_a_damaged_note_reads_as_no_instruction(), test_a_key_that_is_not_a_jira_key_is_refused(), test_a_long_instruction_is_cut_to_the_limit(), test_a_new_instruction_replaces_the_old_one() (+3 more)

### Community 16 - "git.py"
Cohesion: 0.06
Nodes (39): get_engine(), get_settings(), doc_review_prompt(), line_counts(), _numbered(), shown_lines(), _attempt(), _check() (+31 more)

### Community 17 - "pytest"
Cohesion: 0.05
Nodes (64): main(), ApprovalError, approve_plan(), _check(), _comment(), JiraWriteError, mark_superseded(), _pair() (+56 more)

### Community 18 - "get_session"
Cohesion: 0.12
Nodes (18): Project, AgentGroup, agents_grouped(), build_runs(), _mine(), planning_totals(), PlanningTotals, stories_approved() (+10 more)

### Community 19 - "test_readiness.py"
Cohesion: 0.09
Nodes (21): Story, Check, plural(), StoryCheck, check_project(), _claude_md(), _docs(), Finding (+13 more)

### Community 20 - "test_planning_api.py"
Cohesion: 0.11
Nodes (18): Inline, Later, make_world(), plan(), test_a_failed_readiness_check_fails_the_run_with_the_check_text(), test_a_refused_plan_fails_the_run_with_the_reason(), test_a_story_not_on_the_board_or_a_bad_key_is_refused(), test_approve_with_jira_down_keeps_the_plan_waiting() (+10 more)

### Community 21 - "services/publisher.py"
Cohesion: 0.10
Nodes (22): prepare_files(), save_files(), PublisherService, confirmed_keys(), confirmed_records(), created_from(), last_confirmed(), open_proposal() (+14 more)

### Community 22 - "progress.py"
Cohesion: 0.08
Nodes (19): attempt_events(), overview(), overview_runs(), overview_service(), progress(), run(), service(), stage_report() (+11 more)

### Community 23 - "test_cli.py"
Cohesion: 0.24
Nodes (22): run(), epic_reply(), reply(), issue(), ok(), runner(), factory(), handler() (+14 more)

### Community 24 - "test_planner_prompt.py"
Cohesion: 0.10
Nodes (26): _clean(), fix_prompt(), _money(), _numbered(), plan_as_json(), planner_prompt(), _said(), story_block() (+18 more)

### Community 25 - "cli.py"
Cohesion: 0.14
Nodes (10): TrackerError, as_json(), cut(), epic(), epics(), main(), parse(), _Parser (+2 more)

### Community 26 - "extract_text"
Cohesion: 0.17
Nodes (13): check_upload(), _docx(), extract_text(), FileRejected, _pdf(), _plain(), blank_pdf(), test_docx_paragraphs_and_tables_are_read() (+5 more)

### Community 27 - "api/planning.py"
Cohesion: 0.18
Nodes (26): approve(), checks(), get_run(), plan(), replan(), run(), run_out(), service() (+18 more)

### Community 28 - "test_publisher_api.py"
Cohesion: 0.15
Nodes (16): docx_bytes(), proposal(), start(), test_a_bad_file_is_refused_before_the_agent_runs(), test_a_chat_that_is_busy_refuses_a_second_message(), test_a_confirm_that_creates_nothing_withdraws_the_proposal(), test_a_failed_start_leaves_no_chat(), test_a_new_chat_gets_an_id_and_a_checked_proposal() (+8 more)

### Community 29 - "test_retry_once_more_api.py"
Cohesion: 0.14
Nodes (22): grant(), _path(), read(), attention_of(), retry(), test_a_running_loop_is_not_asked_to_retry(), test_a_task_that_did_not_fail_is_refused(), test_a_task_that_is_not_in_the_plan_is_not_found() (+14 more)

### Community 30 - "test_guard.py"
Cohesion: 0.24
Nodes (23): check_plan(), parse_plan(), docs(), jira(), plan(), story(), subtask(), test_a_broken_plan_block_is_refused() (+15 more)

### Community 31 - "Settings"
Cohesion: 0.05
Nodes (35): Settings, open_attempt(), OpenAttempt, catch_up(), make_sync(), AgentReply, reopen_rows(), resume_note() (+27 more)

### Community 32 - "test_task_stop.py"
Cohesion: 0.11
Nodes (27): completed(), _path(), reset(), resume_stage(), save(), test_a_damaged_file_reads_as_nothing_finished(), test_a_new_attempt_has_finished_nothing_and_starts_with_the_builder(), test_a_reset_forgets_every_finished_stage_so_the_builder_runs_again() (+19 more)

### Community 33 - "test_settings.py"
Cohesion: 0.15
Nodes (18): clean_env(), load(), test_a_path_with_a_hidden_escape_character_is_rejected(), test_defaults_when_nothing_is_set(), test_docs_dir(), test_docs_dir_must_be_inside_the_project(), test_empty_values_in_env_file_mean_not_set(), test_ensure_dirs_creates_folders() (+10 more)

### Community 34 - "doc_kind.py"
Cohesion: 0.23
Nodes (8): documentation_keys(), is_documentation_task(), is_documentation_title(), test_a_documentation_title_is_recognised(), test_a_plan_without_a_documentation_task_gives_no_keys(), test_a_task_without_a_title_is_not_documentation(), test_anything_else_is_not(), test_the_keys_come_back_in_plan_order()

### Community 35 - "create_app"
Cohesion: 0.07
Nodes (26): create_app(), load_settings(), client(), make_settings(), test_a_bad_setting_stops_startup_and_names_it(), test_local_only_project_is_named_after_its_folder(), test_no_project_in_env_means_an_empty_list(), test_starting_twice_does_not_duplicate_and_picks_up_changes() (+18 more)

### Community 36 - "plan_story"
Cohesion: 0.11
Nodes (40): Task 5: Put the report into planning, main(), plan_record(), plan_story(), replan_story(), jira_board(), planner(), project() (+32 more)

### Community 37 - "test_jira_sync.py"
Cohesion: 0.15
Nodes (17): check(), main(), story(), sync(), sync_board(), SyncError, parser(), board() (+9 more)

### Community 38 - "Agent Brigade CLAUDE.md"
Cohesion: 0.12
Nodes (18): Agent Brigade CLAUDE.md, Agent runner (claude_runner), Planner agent, Planner JSON plan answer, Re-plan flow, Publisher agent, pipeline.publisher.cli read-only tool, Choosing the Epic procedure (+10 more)

### Community 39 - "TeamRunner"
Cohesion: 0.14
Nodes (37): answer_of_reviewer(), answer_of_tester(), declared(), first_answer(), judge(), later_answer(), reviewing_two(), rewriting() (+29 more)

### Community 40 - "test_documenter_run.py"
Cohesion: 0.08
Nodes (27): _cut(), documenter_prompt(), _list(), doc_reviewer_request(), documenter_request(), DocResult, format_doc_result(), write_doc_result() (+19 more)

### Community 41 - "attention.py"
Cohesion: 0.07
Nodes (26): Executor, Attention, _crash(), from_attempt(), from_dependency(), from_detail(), from_error(), from_exhausted() (+18 more)

### Community 42 - "build_attempt"
Cohesion: 0.08
Nodes (48): BuildResult, format_build(), _money(), write_build_report(), LoopRun, main(), parser(), format_attempt() (+40 more)

### Community 43 - "test_check_testfiles.py"
Cohesion: 0.10
Nodes (26): Task 1: Pure rules for existing tests, builder_test_edits(), change_problems(), holds_a_test(), runs_tests(), problems(), test_a_build_or_lint_command_does_not_run_tests(), test_a_command_that_runs_tests_is_known() (+18 more)

### Community 44 - "merge_run.py"
Cohesion: 0.10
Nodes (13): BuildRecordError, check_lines(), failure_text(), run_checks(), format_merge(), MergeResult, _fail(), merge_attempt() (+5 more)

### Community 46 - "test_tracker_items.py"
Cohesion: 0.17
Nodes (22): TrackerItem, board(), BoardItem, _fields(), _key_order(), last_synced(), replace_board(), _row_fields() (+14 more)

### Community 47 - "steps"
Cohesion: 0.11
Nodes (17): runs-on, steps, jobs, checks, name, on, pull_request, push (+9 more)

### Community 48 - "profiles.py"
Cohesion: 0.14
Nodes (22): _bad(), format_table(), load_profiles(), main(), _positive(), _profile(), Profiles, profiles() (+14 more)

### Community 49 - "Orchestrator"
Cohesion: 0.12
Nodes (14): Agent Brigade Technical Document, Agent Brigade, Story budget and reservations, Builder agent, Worktree isolation per sub-task, Four locks, Merging into the story branch, Orchestrator (+6 more)

### Community 50 - "test_doc_task_run.py"
Cohesion: 0.08
Nodes (32): _newest(), review_only(), ReviewOnly, StopAware, run_task(), look(), TaskResult, stuck() (+24 more)

### Community 51 - "JiraClient"
Cohesion: 0.05
Nodes (13): SyncCounts, _error(), JiraClient, quote_jql(), _wait_seconds(), _board_item(), board_items(), SyncResult (+5 more)

### Community 52 - "test_task_resume_api.py"
Cohesion: 0.23
Nodes (19): attention_of(), needing_a_person(), old_report(), resume(), test_a_resume_without_an_instruction_clears_an_older_one(), test_a_run_with_no_report_has_nothing_to_resume(), test_a_running_loop_is_not_asked_to_pick_the_task_up(), test_a_task_that_does_not_need_a_person_is_refused() (+11 more)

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
Cohesion: 0.23
Nodes (9): _rest(), run_command(), _since(), test_a_line_is_run_by_the_shell_so_cd_and_chains_work(), test_a_missing_program_shows_the_shells_own_message(), test_a_timeout_stops_the_whole_tree_and_returns(), test_error_output_is_kept_with_the_normal_output(), test_output_keeps_only_the_end() (+1 more)

### Community 65 - "app.js"
Cohesion: 0.31
Nodes (5): getJson(), loadProjects(), recall(), start(), TABS

### Community 66 - "Planning Screen (plan view for story KAN-10)"
Cohesion: 0.32
Nodes (8): Approve Plan / Re-plan actions, JIRA Projects and Epics tree (KAN Ledger CLI, KAN-9 Reports), Plan for Story panel (epic, run ID, branch, model, summary), Planning Screen (plan view for story KAN-10), Sidebar navigation (Publisher, Planning, Orchestrator), Story list with Plan buttons (KAN-10, KAN-11, KAN-12) and subtasks, Sync from JIRA button, Task card T1 (needs, run as, files, accept, outcome, verify, read, notes)

### Community 67 - "test_merge_git.py"
Cohesion: 0.14
Nodes (19): commit_staged(), head_commit(), run_git(), abort_merge(), begin_merge(), fast_forward(), finish_merge(), is_ancestor() (+11 more)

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

### Community 77 - "test_reset.py"
Cohesion: 0.17
Nodes (13): _remove(), reset_run(), ResetResult, delete_branches(), finished(), locked(), test_a_folder_that_frees_itself_while_we_retry_is_removed(), test_a_folder_that_will_not_go_is_reported_not_a_crash_and_the_rest_is_removed() (+5 more)

### Community 78 - "story-state.js"
Cohesion: 0.60
Nodes (3): describe(), newTally(), tally()

### Community 79 - "Agent Brigade logo"
Cohesion: 0.83
Nodes (4): Agent Brigade logo, Blue and orange ring connecting agents, Central orchestrator robot (large, glowing eyes, orange-rimmed visor), Four surrounding agent robots

### Community 80 - "render"
Cohesion: 0.83
Nodes (3): clear(), pick(), render()

### Community 81 - "plan_view.py"
Cohesion: 0.32
Nodes (7): _budget_lines(), _command_lines(), _footer(), _header(), _replan_lines(), _task_lines(), profile_for()

### Community 82 - "agent_stream.py"
Cohesion: 0.11
Nodes (15): AgentStory, _dict(), _dump(), _list(), _money(), _edits_detail(), _file_title(), last_line() (+7 more)

### Community 83 - "planner.py"
Cohesion: 0.07
Nodes (19): Task 4: Wire the Planner, Conversation, PlanningError, ProjectChanged, Purse, usage(), check_budget(), planner_limits() (+11 more)

### Community 84 - "test_mirror.py"
Cohesion: 0.38
Nodes (18): Wanted, board(), labels(), lines(), run(), status(), test_a_comment_that_failed_is_tried_again_next_time(), test_a_renamed_status_is_found_by_its_meaning() (+10 more)

### Community 95 - "project_commands.py"
Cohesion: 0.11
Nodes (24): check_command_lists(), check_commands(), check_provenance(), _command(), describe(), empty_commands(), _linked_doc(), _normal() (+16 more)

### Community 98 - "test_stream_events.py"
Cohesion: 0.09
Nodes (26): _posix_command_line(), wait_for(), kill_tree(), test_models_can_be_imported_first(), Clock, test_a_process_that_ends_by_itself_is_done(), test_a_real_process_is_killed_within_a_second_of_the_stop_file_appearing(), test_a_stop_asked_before_the_start_means_the_agent_is_never_started() (+18 more)

### Community 99 - "processes.py"
Cohesion: 0.15
Nodes (9): _by_psutil(), command_line(), _windows_command_line(), test_a_process_that_has_ended_has_no_command_line(), test_on_windows_powershell_is_the_fallback_when_psutil_cannot_say(), test_on_windows_the_quick_way_is_used_and_powershell_is_not_started(), test_psutil_reads_the_command_line_of_a_running_process_and_none_of_a_gone_one(), test_the_command_line_of_a_running_process_is_found() (+1 more)

### Community 102 - "publisher/thread.js"
Cohesion: 0.27
Nodes (13): add(), clearThread(), createdLinks(), fileChip(), linkItem(), notice(), outcome(), publisherBubble() (+5 more)

### Community 104 - "Item"
Cohesion: 0.09
Nodes (24): mask_secrets(), feed(), Item, _safe(), shorten(), stable_index(), _clean(), stage_report() (+16 more)

### Community 105 - "settled"
Cohesion: 0.06
Nodes (43): remove_file(), _path(), release(), spent(), wanted(), ask(), clear_request(), _path() (+35 more)

### Community 106 - "test_interrupted.py"
Cohesion: 0.11
Nodes (22): clear_stale_lock(), _log(), notice(), reap_orphan(), unfinished_keys(), agent_record_path(), died_in_the_middle(), newest() (+14 more)

### Community 107 - "sources.py"
Cohesion: 0.15
Nodes (16): attempt_items(), available(), _checked(), _path(), story_log_items(), test_a_build_attempt_has_no_documentation_tabs(), test_the_documenter_and_its_reviewer_have_their_own_tabs(), make_attempt() (+8 more)

### Community 108 - "decide.py"
Cohesion: 0.22
Nodes (13): _build_problems(), _clip(), _criterion(), Decision, Findings, notes(), problems(), _reason_lines() (+5 more)

### Community 109 - "agent_reports.py"
Cohesion: 0.06
Nodes (63): Task 4: Read the new report fields, BlockedTest, _declarations(), _entries(), extract_json(), _judgements(), _number(), parse_reviewer() (+55 more)

### Community 110 - "git"
Cohesion: 0.11
Nodes (27): stage_paths(), staged_diff(), current_branch(), git(), make_repo(), test_a_deletion_is_staged_and_odd_names_are_taken_literally(), test_an_earlier_staged_file_is_unstaged_when_the_index_is_set_again(), test_fingerprints_tell_what_was_written_between_two_moments() (+19 more)

### Community 111 - "changed_tests.py"
Cohesion: 0.13
Nodes (13): Task 2: Measure test changes against the starting commit, Task 3: The check stage blocks Builder test edits, changes_lines(), _names(), removal_problem(), test_file_of(), test_id(), changed_existing_tests() (+5 more)

### Community 112 - "test_agent_prompts.py"
Cohesion: 0.18
Nodes (11): _criteria_lines(), _declared(), _file_lines(), _how(), only_tests_prompt(), _planned_lines(), reviewer_prompt(), _tail() (+3 more)

### Community 113 - "git.py"
Cohesion: 0.15
Nodes (23): add_attempt_worktree(), add_story_worktree(), branch_exists(), create_branch(), delete_branch(), _free(), list_worktrees(), reclaimable_branch() (+15 more)

### Community 114 - "planning/planning.js"
Cohesion: 0.38
Nodes (13): card(), check(), epicShown(), hit(), init(), load(), notice(), plan() (+5 more)

### Community 115 - "StoryResult"
Cohesion: 0.14
Nodes (3): StorySync, StoryResult, write_story_report()

### Community 116 - "wanted"
Cohesion: 0.18
Nodes (19): go(), interrupted(), stopped(), test_a_cancelled_task_is_final(), test_a_continue_whose_worktree_is_gone_is_refused_and_keeps_the_stop(), test_a_merged_task_is_done(), test_a_run_whose_budget_is_used_up_is_refused(), test_a_task_still_being_stopped_must_be_waited_for() (+11 more)

### Community 117 - "project"
Cohesion: 0.08
Nodes (59): run_story(), world(), test_a_story_loop_beats_for_as_long_as_it_runs(), test_a_board_that_missed_the_whole_run_is_caught_up_from_the_report(), test_a_run_without_a_report_is_refused(), test_the_command_exits_1_with_the_reason(), test_without_jira_set_up_it_says_so(), board() (+51 more)

### Community 118 - "test_attempt_log.py"
Cohesion: 0.43
Nodes (7): steps(), test_a_failed_attempt_says_why_in_its_log(), test_a_log_that_cannot_be_written_never_stops_the_task(), test_a_step_is_one_json_line_with_the_time_and_its_facts(), test_a_task_logs_each_stage_and_hands_each_agent_its_event_file(), test_the_steps_say_what_happened(), test_the_story_loop_logs_the_merge_and_each_retry_in_its_attempt_folder()

### Community 119 - "decide.py"
Cohesion: 0.19
Nodes (22): decide(), VerifyResult, green(), test_a_blocked_test_needs_a_person_even_with_a_defect(), test_a_check_that_already_failed_at_baseline_is_left_to_the_reviewer(), test_a_check_that_did_not_exist_at_baseline_is_a_defect_too(), test_a_check_that_timed_out_is_a_defect_even_if_it_failed_at_baseline(), test_a_criterion_with_no_test_and_no_reason_names_the_criterion() (+14 more)

### Community 120 - "test_context_evidence.py"
Cohesion: 0.05
Nodes (68): _action_problems(), coverage_problems(), _criteria_problems(), planned_files(), _uncovered(), _all_cited(), _blocks(), check_context_report() (+60 more)

### Community 121 - "db/__init__.py"
Cohesion: 0.06
Nodes (22): make_engine(), add_missing_columns(), UpgradeError, _Reader, engine(), engine(), engine(), old_database() (+14 more)

### Community 122 - "orchestrator/orchestrator.js"
Cohesion: 0.34
Nodes (11): init(), loading(), openRun(), paintRun(), paintStories(), paintTask(), pickTask(), readAll() (+3 more)

### Community 123 - "run_directory"
Cohesion: 0.15
Nodes (15): Launcher, Processes, start(), story_lines(), test_a_finished_run_is_not_started_again(), test_a_paused_run_is_continued_not_started(), test_a_run_that_is_not_in_the_project_is_not_found(), test_a_run_that_stopped_or_was_interrupted_is_continued_not_started() (+7 more)

### Community 124 - "team_project"
Cohesion: 0.11
Nodes (48): test_a_run_that_never_started_has_nothing_interrupted(), line(), team_project(), TeamRunner, test_reopening_an_attempt_that_is_not_the_newest_is_refused(), test_judging_needs_a_built_and_checked_attempt(), test_retry_tells_the_builder_what_the_failed_attempt_got_wrong(), test_a_builder_that_stops_ends_the_task_before_anything_else_is_paid() (+40 more)

### Community 125 - "measure_attempt"
Cohesion: 0.24
Nodes (9): measure_attempt(), verify_lines(), task(), test_a_builder_that_changed_a_test_fails_the_blocking_check(), test_a_task_that_changed_nothing_fails_even_when_its_lines_pass(), test_a_task_without_verify_lines_passes_with_nothing_measured(), test_files_outside_the_task_files_do_not_fail_it(), test_the_changed_extra_and_protected_files_are_measured() (+1 more)

### Community 126 - "go"
Cohesion: 0.12
Nodes (23): go(), interrupted(), Launcher, Processes, stopped(), test_a_cancelled_task_is_final(), test_a_continue_whose_worktree_is_gone_is_refused_and_keeps_the_stop(), test_a_merged_task_is_done() (+15 more)

### Community 127 - "runs.py"
Cohesion: 0.11
Nodes (12): new_run_id(), project_folder(), RunIdError, test_a_run_folder_is_inside_the_projects_brigade_folder(), test_a_run_id_is_the_story_key_the_date_and_4_hex_characters(), test_a_run_id_needs_a_real_story_key(), test_a_used_id_is_made_again(), test_anything_that_is_not_a_run_id_is_refused() (+4 more)

### Community 128 - "agent_items"
Cohesion: 0.27
Nodes (17): agent_items(), test_a_call_without_a_result_yet_is_pending(), test_a_failed_result_is_an_error_and_a_refused_one_is_blocked(), test_a_failed_run_is_an_error(), test_a_missing_file_has_no_items(), test_a_rate_limit_warning_and_a_block_are_shown(), test_a_time_inside_the_event_wins_over_the_times_file(), test_a_tool_call_is_paired_with_its_result_and_shows_the_path_inside_the_worktree() (+9 more)

### Community 129 - "tester_run.py"
Cohesion: 0.04
Nodes (56): rows_of_attempt(), set_stage(), Task 7: The judge and the Reviewer, ReviewerReport, limits(), _stage(), read_documents(), run_doc_reviewer() (+48 more)

### Community 130 - "orchestrator_items"
Cohesion: 0.32
Nodes (18): orchestrator_items(), step(), test_a_builder_that_failed_shows_its_error(), test_a_finish_whose_start_is_missing_is_shown_with_its_outcome(), test_a_judge_that_did_not_finish_the_task_is_an_error(), test_a_line_that_is_not_a_step_is_skipped(), test_a_merge_that_did_not_happen_is_an_error(), test_a_started_step_waits_for_its_finish_and_then_holds_the_outcome() (+10 more)

### Community 131 - "testfiles.py"
Cohesion: 0.13
Nodes (13): extra_files(), is_secret_file(), normalize(), protected(), under(), is_guarded_test(), test_a_file_is_under_a_listed_file_or_folder(), test_a_guide_the_task_lists_is_allowed_but_a_secret_never_is() (+5 more)

### Community 132 - "plan_order.py"
Cohesion: 0.14
Nodes (20): _ancestors(), visit(), _check_dependencies(), check_order(), _enforce_parallel_safety(), _normalized_files(), overlapping_tasks(), _reject_cycles() (+12 more)

### Community 133 - "hook.py"
Cohesion: 0.16
Nodes (6): StatusNames, mirror(), _story(), StoryFacts, _task(), TaskFacts

### Community 134 - "test_readiness.py"
Cohesion: 0.22
Nodes (19): Epic, item(), ready_project(), statuses(), story(), test_a_dirty_checkout_fails_the_run_of_checks(), test_a_ready_story(), test_all_done_fails() (+11 more)

### Community 135 - "launch.py"
Cohesion: 0.07
Nodes (42): is_loop_process(), Launch, launch_loop(), _lock_pid(), loop_alive(), loop_command(), read_launch(), spawn_detached() (+34 more)

### Community 136 - "claude_runner.py"
Cohesion: 0.19
Nodes (6): claude_settings(), parse_reply(), _reply(), stop_reason(), _table(), test_settings_allow_each_line_under_each_shell_and_deny_the_rest()

### Community 137 - "test_task_limit.py"
Cohesion: 0.20
Nodes (18): agent_rows(), LimitRunner, newest(), stop_at(), test_a_builder_that_runs_out_of_turns_stops_its_task_instead_of_failing_it(), test_a_cancel_asked_before_the_limit_is_not_turned_into_a_stop(), test_a_limit_hit_in_the_second_asking_of_an_agent_stops_it_too(), run() (+10 more)

### Community 138 - "story_plan.py"
Cohesion: 0.10
Nodes (20): WorkItem, Task 1: Uncut input, numbered criteria, _answers(), _dependencies(), _doc_target(), _inside(), _jira_dependencies(), _jira_reason() (+12 more)

### Community 139 - "answer"
Cohesion: 0.23
Nodes (14): answer(), entry(), merge(), test_a_good_answer_becomes_the_plan_and_records_only_new_jira_links(), test_a_jira_dependency_the_planner_left_out_is_put_back(), test_bad_dependencies_are_refused(), test_cycles_sizes_paths_and_empty_outcomes_are_refused(), test_doc_targets_must_be_in_the_docs_folder() (+6 more)

### Community 140 - "agent_definitions"
Cohesion: 0.15
Nodes (7): agent_definitions(), AgentFileError, split_agent_file(), test_a_bad_file_is_refused(), test_a_missing_file_is_refused(), test_header_and_body_are_split(), test_the_definition_is_what_claude_code_takes()

### Community 141 - "Tester Fixes Faulty Tests Implementation Plan"
Cohesion: 0.29
Nodes (6): After the plan (a person decides), Global Constraints, Review Focus, Task 6: Decision order and feedback, Task 8: Page, documents and the whole case, Tester Fixes Faulty Tests Implementation Plan

### Community 142 - "BackgroundSync"
Cohesion: 0.31
Nodes (9): BackgroundSync, result(), SlowSync, test_a_long_backlog_drops_the_oldest_updates(), test_close_gives_up_after_its_time_and_the_run_ends_anyway(), test_close_waits_for_the_last_update(), test_every_update_is_sent_in_order(), test_the_state_is_copied_when_the_update_is_made() (+1 more)

### Community 143 - "uploads.py"
Cohesion: 0.21
Nodes (11): chat_folder(), find(), list_files(), safe_name(), save(), stored_names(), StoredFile, test_a_name_that_is_not_a_stored_name_is_not_saved() (+3 more)

### Community 144 - "test_orchestrator_api.py"
Cohesion: 0.11
Nodes (18): make_client(), test_a_run_that_is_not_in_the_project_is_not_found(), test_a_source_key_or_number_that_cannot_exist_is_refused(), test_a_task_that_has_not_started_is_waiting_with_no_attempts(), test_an_agents_stream_is_shown_masked_and_cut_and_whole_only_when_asked(), test_progress_lists_every_task_with_its_attempts_agents_cost_and_merge(), world(), write_builder_stream() (+10 more)

### Community 145 - "threading"
Cohesion: 0.21
Nodes (5): beating(), fresh(), test_a_beat_that_stopped_is_not_fresh(), test_a_loop_beats_while_it_runs_and_the_file_goes_when_it_ends(), test_an_action_still_looks_at_the_process_even_with_a_fresh_beat()

### Community 146 - "check_run.py"
Cohesion: 0.15
Nodes (17): CheckReport, check_rows(), format_checks(), _names(), check_attempt(), _task(), build(), checks() (+9 more)

### Community 147 - "publisher/publisher.js"
Cohesion: 0.44
Nodes (12): autoGrow(), confirm(), init(), loadChats(), newChat(), openChat(), reportProblems(), send() (+4 more)

### Community 148 - "db/models.py"
Cohesion: 0.06
Nodes (39): init_db(), AgentRun, Attempt, Base, BudgetReservation, Check, Merge, SubTask (+31 more)

### Community 149 - "events.py"
Cohesion: 0.29
Nodes (6): events_path(), read_events(), record(), test_a_run_without_events_reads_as_empty(), test_a_torn_last_line_from_a_crash_is_skipped(), test_events_are_read_back_in_the_order_they_were_recorded()

### Community 150 - "orchestrator/orch-model.js"
Cohesion: 0.25
Nodes (6): cancelRule(), continueRule(), newest(), rules(), stopRule(), taskWord()

### Community 152 - "step_items.py"
Cohesion: 0.17
Nodes (16): _builder_outcome(), _checks_outcome(), _count(), _judge_outcome(), _lines(), _make(), _merge_outcome(), _single() (+8 more)

### Community 153 - "Design: a systematic Planner with a Plan Reviewer"
Cohesion: 0.10
Nodes (20): 2. The Planner's method (`planner.md`), 3. The context report, 4. Checks in code, 5. The Plan Reviewer, 6. The loop, 7. The Planning screen, 8. Documentation, Anti-goals (+12 more)

### Community 154 - "run_directory"
Cohesion: 0.05
Nodes (34): _when_free(), write_json_atomic(), run_directory(), utc_now(), Task 5: The Tester stage, DocTaskOutcome, write_check_report(), agent_file_of() (+26 more)

### Community 155 - "orch-model.js"
Cohesion: 0.25
Nodes (6): cancelRule(), continueRule(), newest(), rules(), stopRule(), taskWord()

### Community 157 - "test_review_session.py"
Cohesion: 0.12
Nodes (21): check(), request(), checked_review(), _coverage(), open_objections(), review_prompt(), reviewer_request(), revision_prompt() (+13 more)

### Community 158 - "test_chat.py"
Cohesion: 0.24
Nodes (13): FakeRunner, make_chat(), plan_reply(), test_a_checked_plan_is_returned_without_its_block(), test_a_failed_run_is_raised(), test_a_fix_reply_without_a_plan_block_is_reported(), test_a_later_message_resumes_the_given_session(), test_a_new_chat_starts_a_claude_session() (+5 more)

### Community 159 - "session_cost.py"
Cohesion: 0.24
Nodes (4): earlier_result(), _own_output(), run_cost(), _session_output()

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

### Community 178 - "PlanningService"
Cohesion: 0.14
Nodes (6): PlanningService, taken(), run_id_of(), RunView, get_session(), session_factory()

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
Cohesion: 0.19
Nodes (15): split_test_changes(), text_of(), TooLarge, changed_tests_text(), declared(), diffs(), files_of(), test_a_batch_gets_its_own_explanations_in_full_and_one_line_for_the_others() (+7 more)

### Community 184 - "test_tester_place.py"
Cohesion: 0.11
Nodes (17): is_test_path(), listed_test_paths(), named_test_problems(), writes_outside_tests(), find_place(), Place, _text(), _measure() (+9 more)

### Community 185 - "orchestrator/orch-overview.js"
Cohesion: 0.42
Nodes (10): drawChart(), drawTable(), go(), init(), open(), paint(), read(), readOnce() (+2 more)

### Community 186 - "test_changed_tests.py"
Cohesion: 0.24
Nodes (16): changed_paths(), _status_paths(), measured(), repo_with(), test_a_declaration_for_a_file_that_did_not_change_is_a_violation(), test_a_deleted_test_is_a_violation_even_when_declared(), test_a_file_someone_else_rewrote_is_not_the_testers_change(), test_a_path_with_brackets_and_spaces_is_read_literally() (+8 more)

### Community 187 - "stages/__main__.py"
Cohesion: 0.06
Nodes (49): validate_run_id(), is_prepared(), LoopStartError, start_loop(), clean_run(), prepare_attempt(), prepare_story(), PrepareError (+41 more)

### Community 188 - "orch-overview.js"
Cohesion: 0.47
Nodes (9): drawChart(), drawTable(), go(), init(), open(), paint(), read(), say() (+1 more)

### Community 189 - "test_agent_record.py"
Cohesion: 0.20
Nodes (10): AgentRecord, read_record(), recorded(), _request(), test_a_damaged_or_foreign_note_reads_as_none(), test_the_note_exists_only_while_the_block_runs(), test_the_note_goes_even_when_the_block_fails(), test_the_runner_notes_its_agent_while_it_waits_and_clears_the_note() (+2 more)

### Community 190 - "plan-report.js"
Cohesion: 0.47
Nodes (8): actions(), banner(), coverage(), details(), openCount(), overview(), reviewerRows(), task()

### Community 191 - "orch-chart.js"
Cohesion: 0.26
Nodes (14): ADR-0003, bars(), grid(), legend(), render(), svg(), tip(), bars() (+6 more)

### Community 192 - "AgentError"
Cohesion: 0.12
Nodes (16): AgentError, AgentLimit, AgentStopped, read_events(), _text(), asked(), hit(), test_a_limit_in_a_stream_keeps_what_it_spent() (+8 more)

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

### Community 199 - "plan-changes.js"
Cohesion: 0.23
Nodes (19): actions(), banner(), coverage(), details(), openCount(), overview(), reviewerRows(), task() (+11 more)

### Community 200 - "documentation_settings"
Cohesion: 0.26
Nodes (9): _bad(), documentation_settings(), _number(), table(), test_a_missing_file_or_section_is_named(), test_an_unknown_role_is_refused(), test_each_role_reads_its_own_limits(), test_mistakes_in_the_table_are_named() (+1 more)

### Community 214 - "services/run_control.py"
Cohesion: 0.09
Nodes (10): lifespan(), RunLineOut, StoryLineOut, RunControlService, find_run(), project_root(), sync_env_project(), test_a_failure_is_not_kept_so_fixing_the_folder_and_retrying_works() (+2 more)

### Community 215 - "planning/plan-view.js"
Cohesion: 0.46
Nodes (7): budgetLines(), commandRows(), header(), links(), metrics(), notes(), render()

### Community 216 - "plan-coverage.js"
Cohesion: 0.45
Nodes (10): chip(), el(), group(), headline(), item(), pointLine(), related(), render() (+2 more)

### Community 217 - "FakeJira"
Cohesion: 0.18
Nodes (3): test_labels_are_added_and_removed_in_one_call(), FakeJira, jira()

### Community 218 - "planning_tree.py"
Cohesion: 0.39
Nodes (4): build_tree(), EpicNode, StoryNode, TreeView

### Community 219 - "json_lines"
Cohesion: 0.29
Nodes (5): json_lines(), read_lines(), test_a_missing_file_has_no_lines(), test_lines_keep_their_line_numbers_when_one_is_bad(), test_undecodable_bytes_do_not_stop_reading()

### Community 222 - "run_lock"
Cohesion: 0.21
Nodes (9): file_lock(), LockError, merge_lock(), run_lock(), test_the_lock_allows_one_merge_at_a_time_and_is_always_released(), test_a_second_story_loop_on_the_same_run_is_refused(), test_the_lock_is_released_when_the_loop_ends_even_by_an_error(), test_the_refusal_names_the_file_to_delete_after_a_crash() (+1 more)

### Community 224 - "feed/orch-diff.js"
Cohesion: 0.52
Nodes (6): compare(), line(), mark(), pairs(), parse(), render()

### Community 225 - "tracked_files"
Cohesion: 0.14
Nodes (13): File Structure, Global Constraints, Planner Context Report Implementation Plan, Review Focus, Task 1: Uncut input, Task 2: The report's shape, Task 4: Database checks (spec checks 5, 7), Task 6: The text view and older plans (+5 more)

### Community 226 - "FakeClaude"
Cohesion: 0.17
Nodes (3): world(), FakeClaude, PlanningClaude

### Community 227 - "planning/story-card.js"
Cohesion: 0.52
Nodes (6): badge(), button(), panel(), render(), runLine(), viewButton()

### Community 228 - "task"
Cohesion: 0.09
Nodes (27): path_rule(), secret_rules(), builder_prompt(), _cut(), _list(), allowed_commands(), builder_commands(), builder_request() (+19 more)

### Community 229 - "orch-attention.js"
Cohesion: 0.83
Nodes (3): body(), open(), section()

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
Cohesion: 0.19
Nodes (13): _bullets(), check_lines(), tester_prompt(), review(), test_a_long_diff_is_cut_with_a_note_and_empty_input_is_marked(), test_a_new_failure_is_marked_new_and_a_pass_is_just_listed(), test_the_reviewer_sees_the_baseline_output_of_a_check_that_failed_before(), test_the_reviewer_sees_the_plan_notes_and_each_replacement() (+5 more)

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

### Community 245 - "orchestrator/orch-report.js"
Cohesion: 0.83
Nodes (3): itemText(), render(), value()

### Community 247 - "orchestrator/orch-taskbar.js"
Cohesion: 0.83
Nodes (3): arrow(), button(), render()

### Community 249 - "overview-cards.js"
Cohesion: 0.83
Nodes (3): card(), meter(), render()

### Community 253 - "shared/markdown.js"
Cohesion: 0.44
Nodes (12): addItem(), block(), cells(), codeBlock(), inline(), isTable(), make(), quote() (+4 more)

### Community 255 - "test_retryable.py"
Cohesion: 0.27
Nodes (9): retryable_keys(), used_all_attempts(), failed_for_good(), test_a_cancelled_task_is_never_retryable(), test_a_task_that_never_started_is_not_retryable(), test_a_task_that_used_all_its_attempts_is_not_retryable(), test_an_attempt_a_person_added_makes_it_retryable_at_the_same_limit(), test_raising_the_retries_makes_it_retryable_and_leaves_its_blocked_dependent_out() (+1 more)

### Community 262 - "test_session_cost.py"
Cohesion: 0.27
Nodes (7): FakeProcess, result(), run(), test_a_resumed_run_cut_short_by_a_limit_reports_only_what_it_added(), test_a_total_that_covers_only_its_own_run_is_not_reduced(), test_another_session_in_the_same_file_is_not_subtracted(), test_each_resumed_run_costs_only_what_it_added_to_the_session()

### Community 263 - "chat.py"
Cohesion: 0.11
Nodes (10): split_files(), wrap(), find_plan_block(), without_plan_block(), Bubble, _Builder, _is_tool_result(), _records() (+2 more)

### Community 264 - "tester.md"
Cohesion: 0.20
Nodes (9): A failing test, Existing test files, Feedback from an earlier attempt, Overview, Running the check commands, What to do, What you must not do, Where you work (+1 more)

### Community 282 - "guard.py"
Cohesion: 0.24
Nodes (8): _documentation_rule(), is_documentation(), _norm(), _story(), _subtasks(), PlanCheck, PlannedStory, PlannedSubtask

### Community 283 - "planning_jobs.py"
Cohesion: 0.24
Nodes (6): _finish(), JobContext, _plan(), _planning_total(), PlanningJob, run_job()

### Community 284 - "PublisherChat"
Cohesion: 0.18
Nodes (4): _add(), ChatError, main(), PublisherChat

### Community 285 - "newest_attempt"
Cohesion: 0.26
Nodes (8): newest_attempt(), settle_task(), settle_waiting(), test_reopening_puts_the_attempt_and_its_task_back_to_running(), outcome(), test_a_task_with_a_checkpoint_resumes_from_the_first_stage_not_finished(), test_settling_an_open_attempt_marks_it_but_never_rewrites_a_decision_of_the_judge(), test_settling_names_only_the_attempt_it_was_asked_about()

### Community 286 - "test_atomic.py"
Cohesion: 0.21
Nodes (8): busy(), test_a_failed_replace_leaves_no_temporary(), test_a_failed_write_keeps_the_old_file_and_leaves_no_temporary(), test_a_write_waits_for_a_target_in_use(), test_remove_file_gives_up_when_the_file_stays_in_use(), test_remove_file_waits_for_a_file_in_use(), test_replaces_an_existing_file(), test_writes_json_and_creates_the_folder()

### Community 287 - "changed_files"
Cohesion: 0.33
Nodes (4): changed_files(), _foreign_branches(), _foreign_worktrees(), _is_ours()

## Knowledge Gaps
- **49 isolated node(s):** `agent-brigade`, `Planner JSON plan answer`, `Re-plan flow`, `Publisher plan block`, `Agent Brigade .claude/CLAUDE.md (graphify trigger)` (+44 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1461 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **82 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Settings` connect `Settings` to `tester_run.py`, `task_continue.py`, `hook.py`, `test_readiness.py`, `services/overview.py`, `main.py`, `JiraClient`, `git.py`, `pytest`, `check_run.py`, `services/task_control.py`, `db/models.py`, `services/publisher.py`, `progress.py`, `ContinueService`, `test_readiness.py`, `cli.py`, `run_directory`, `planning_jobs.py`, `PublisherChat`, `test_cli.py`, `test_publisher_api.py`, `test_chat.py`, `test_settings.py`, `create_app`, `plan_story`, `test_jira_sync.py`, `test_jira_moves.py`, `test_documenter_run.py`, `merge_run.py`, `test_doc_task_run.py`, `JiraClient`, `stages/__main__.py`, `test_reset.py`, `planner.py`, `services/run_control.py`, `FakeClaude`, `project`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Are the 107 inferred relationships involving `get_session()` (e.g. with `lifespan()` and `.overview()`) actually correct?**
  _`get_session()` has 107 INFERRED edges - model-reasoned connections that need verification._
- **What connects `agent-brigade`, `Planner JSON plan answer`, `Re-plan flow` to the rest of the system?**
  _49 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `read_story` be split into smaller, more focused modules?**
  _Cohesion score 0.08687943262411348 - nodes in this community are weakly interconnected._
- **Why does `run_directory()` connect `run_directory` to `tester_run.py`, `test_retryable.py`, `task_continue.py`, `launch.py`, `services/overview.py`, `test_task_limit.py`, `git.py`, `pytest`, `test_orchestrator_api.py`, `services/task_control.py`, `db/models.py`, `events.py`, `progress.py`, `ContinueService`, `newest_attempt`, `test_retry_once_more_api.py`, `Settings`, `test_task_stop.py`, `Asked`, `.__init__`, `create_app`, `plan_story`, `test_documenter_run.py`, `build_attempt`, `merge_run.py`, `PlanningService`, `test_doc_task_run.py`, `test_task_resume_api.py`, `stages/__main__.py`, `test_reset.py`, `planner.py`, `services/run_control.py`, `settled`, `test_interrupted.py`, `StoryResult`, `wanted`, `project`, `run_directory`, `go`, `runs.py`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Are the 37 inferred relationships involving `Settings` (e.g. with `PublisherService` and `RunControlService`) actually correct?**
  _`Settings` has 37 INFERRED edges - model-reasoned connections that need verification._
- **Should `PlanValidationError` be split into smaller, more focused modules?**
  _Cohesion score 0.11932773109243698 - nodes in this community are weakly interconnected._