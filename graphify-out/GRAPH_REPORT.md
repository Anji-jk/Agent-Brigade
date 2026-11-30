# Graph Report - agent-brigade  (2026-11-30)

## Corpus Check
- 460 files · ~206,224 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 41 file(s) not represented in the graph (top: .css 32, (none) 5, .example 1)

## Summary
- 5196 nodes · 16855 edges · 262 communities (192 shown, 70 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 1071 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `73d814eb`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AgentError
- planner_limits
- read_story
- PlanValidationError
- planned
- planner.py
- StoryRun
- api/publisher.py
- wanted_for
- progress.py
- test_transcript.py
- TrackerError
- api/planning.py
- orchestrator/orchestrator.js
- JiraClient
- test_context_checks.py
- test_facts.py
- validate_run_id
- guard.py
- test_readiness.py
- test_planning_api.py
- services/publisher.py
- client.py
- test_cli.py
- Story
- prepare.py
- schedule.py
- api/orchestrator.py
- extract_text
- load_plan
- test_guard.py
- decide.py
- test_task_stop.py
- test_settings.py
- doc_kind.py
- create_app
- plan_story
- test_continue_all_restart.py
- Agent Brigade CLAUDE.md
- TeamRunner
- facts.py
- git
- cli.py
- answer
- db/models.py
- test_tracker_items.py
- steps
- Launch
- Orchestrator
- test_doc_task_run.py
- _Loop
- Settings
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
- team_project
- check-panel.js
- plan-side.js
- Agent runner
- Plan (plan.json)
- epic-list.js
- normal_path
- story-state.js
- Agent Brigade logo
- render
- write_json_atomic
- agent_stream.py
- main
- planning/__main__.py
- markdown.js
- open
- .vsls.json
- Eight implementation phases
- Agent Brigade Favicon
- project_commands.py
- plan_view.py
- processes.py
- publisher/thread.js
- agent-brigade
- Item
- settled
- test_interrupted.py
- sources.py
- tester_run.py
- agent_reports.py
- make_repo
- typing
- test_merge_git.py
- GitError
- planning/planning.js
- test_stream_events.py
- wanted
- project
- run_task
- decide.py
- test_context_evidence.py
- db/__init__.py
- planner_session.py
- test_run_control_api.py
- team_project
- Fields
- go
- reset.py
- agent_items
- test_agent_prompts.py
- orchestrator_items
- pathlib
- plan_order.py
- role_settings
- release
- loop_alive
- run_lock
- test_task_limit.py
- merge_rows.py
- FakeJira
- agent_definitions
- Tester Fixes Faulty Tests Implementation Plan
- story_report.py
- documenting/__main__.py
- stages/__init__.py
- test_mirror.py
- stages/__main__.py
- publisher/publisher.js
- services/overview.py
- events.py
- orchestrator/orch-model.js
- test_publisher_api.py
- step_items.py
- Design: a systematic Planner with a Plan Reviewer
- builder_run.py
- orch-model.js
- claude_md_check.py
- context_evidence.py
- format_facts
- main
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
- control/__init__.py
- Tasks
- shared/plan-tree.js
- context_view.py
- documentation_settings
- test_tester_place.py
- orchestrator/orch-overview.js
- test_changed_tests.py
- FakeRunner
- orch-overview.js
- test_context_report.py
- plan-report.js
- orch-chart.js
- test_commit_snapshot.py
- plan-reviewer.md
- orch-diff.js
- doc-reviewer.md
- documenter.md
- orch-overview-model.js
- orch-markdown.js
- planning/plan-report.js
- planning_tree.py
- orch-cards.js
- orch-runs-table.js
- orch-views.js
- ContinueService
- planning/plan-view.js
- test_attempt_log.py
- .__init__
- test_stage_report_api.py
- json_lines
- feed/orch-diff.js
- git.py
- FakeClaude
- planning/story-card.js
- context_checks.py
- state.py
- overview-model.js
- planning/check-panel.js
- planning/plan-side.js
- feed/orch-markdown.js
- components/plan-task.js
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
- commit_message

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
- `File Structure` --references--> `check_context_report()`  [INFERRED]
  docs/superpowers/plans/2026-11-26-planner-context-report.md → pipeline/planning/context_evidence.py
- `Task 2: Report shape and coverage (checks 1-6)` --references--> `normal_path()`  [INFERRED]
  docs/superpowers/plans/2026-11-26-planner-main-brain.md → pipeline/planning/context_report.py
- `Task 5: Plan Reviewer and loop` --references--> `reviewer_limits()`  [INFERRED]
  docs/superpowers/plans/2026-11-26-planner-main-brain.md → pipeline/planning/planner_limits.py
- `Task 1: Uncut input` --references--> `tracked_files()`  [INFERRED]
  docs/superpowers/plans/2026-11-26-planner-context-report.md → pipeline/workspace/git.py
- `1. Uncut input` --references--> `tracked_files()`  [INFERRED]
  docs/superpowers/specs/2026-11-26-planner-context-report-design.md → pipeline/workspace/git.py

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

## Communities (262 total, 70 thin omitted)

### Community 0 - "AgentError"
Cohesion: 0.07
Nodes (48): agent_header(), AgentError, AgentLimit, AgentRequest, AgentStopped, claude_command(), claude_settings(), ClaudeCliRunner (+40 more)

### Community 1 - "planner_limits"
Cohesion: 0.15
Nodes (15): load_planner_limits(), load_reviewer_limits(), planner_limits(), PlannerLimits, _positive(), reviewer_limits(), ReviewerLimits, ProfileError (+7 more)

### Community 2 - "read_story"
Cohesion: 0.09
Nodes (30): acceptance_criteria(), _label(), _blocked_by(), check_story_key(), format_story(), _item(), _links(), read_story() (+22 more)

### Community 3 - "PlanValidationError"
Cohesion: 0.19
Nodes (16): _acceptance_criteria(), check_task(), _complexity(), _flag(), _paths(), PlanValidationError, relative_path(), _story_fields() (+8 more)

### Community 4 - "planned"
Cohesion: 0.09
Nodes (39): format_plan(), planned(), disputed_record(), objection(), test_a_missing_guide_is_said(), test_a_plan_saved_before_reviews_shows_as_it_did(), test_agreed_and_not_reviewed_plans_are_said(), test_each_task_shows_coverage_actions_and_the_review() (+31 more)

### Community 5 - "planner.py"
Cohesion: 0.05
Nodes (35): 5. Where the checks run, Conversation, PlanningError, ProjectChanged, Purse, usage(), check_budget(), docs_folder() (+27 more)

### Community 6 - "StoryRun"
Cohesion: 0.08
Nodes (16): _finish(), JobContext, _plan(), _planning_total(), PlanningJob, run_job(), PlanningService, taken() (+8 more)

### Community 7 - "api/publisher.py"
Cohesion: 0.08
Nodes (37): confirm(), download(), file_out(), list_chats(), open_chat(), _plan(), read_uploads(), run() (+29 more)

### Community 8 - "wanted_for"
Cohesion: 0.34
Nodes (18): wanted_for(), facts(), ids(), task(), test_a_blocked_task_stays_to_do_with_the_label_and_the_dependency(), test_a_continued_task_loses_the_stopped_label(), test_a_failed_task_and_finished_the_story_is_in_review_with_the_error_label(), test_a_merged_task_is_done_with_its_cost() (+10 more)

### Community 9 - "progress.py"
Cohesion: 0.12
Nodes (10): AgentOut, AttemptOut, MergeOut, ProgressOut, TaskOut, _agent(), ProgressService, AttemptRows (+2 more)

### Community 10 - "test_transcript.py"
Cohesion: 0.07
Nodes (36): split_files(), _add(), fix_prompt(), main(), PublisherChat, find_plan_block(), without_plan_block(), _Builder (+28 more)

### Community 11 - "TrackerError"
Cohesion: 0.10
Nodes (26): TrackerError, Plan, _create(), Created, created_note(), main(), publish(), PublishResult (+18 more)

### Community 12 - "api/planning.py"
Cohesion: 0.11
Nodes (31): health(), approve(), checks(), get_run(), plan(), replan(), run(), run_out() (+23 more)

### Community 13 - "orchestrator/orchestrator.js"
Cohesion: 0.15
Nodes (24): create(), draw(), rowFor(), row(), view(), init(), openRun(), paintRun() (+16 more)

### Community 14 - "JiraClient"
Cohesion: 0.07
Nodes (19): JiraClient, check(), main(), story(), sync(), _board_item(), board_items(), sync_board() (+11 more)

### Community 15 - "test_context_checks.py"
Cohesion: 0.30
Nodes (17): action(), cited(), criterion(), entry(), task(), problems(), test_a_complete_report_has_no_problem(), test_an_unknown_or_repeated_entry_is_named() (+9 more)

### Community 16 - "test_facts.py"
Cohesion: 0.20
Nodes (12): collect_facts(), FactsError, Reply, test_a_check_names_its_command_even_when_the_output_is_long(), test_a_commit_git_cannot_show_is_reported_not_guessed(), test_a_run_with_a_plan_but_no_database_row_is_refused(), test_a_run_without_a_plan_is_refused(), test_an_attempt_without_a_commit_has_no_files() (+4 more)

### Community 17 - "validate_run_id"
Cohesion: 0.14
Nodes (10): new_run_id(), project_folder(), test_a_run_folder_is_inside_the_projects_brigade_folder(), test_a_run_id_is_the_story_key_the_date_and_4_hex_characters(), test_a_run_id_needs_a_real_story_key(), test_a_used_id_is_made_again(), test_anything_that_is_not_a_run_id_is_refused(), test_old_run_ids_stay_valid() (+2 more)

### Community 18 - "guard.py"
Cohesion: 0.18
Nodes (8): _documentation_rule(), is_documentation(), _norm(), _Reader, _story(), _subtasks(), PlannedStory, PlannedSubtask

### Community 19 - "test_readiness.py"
Cohesion: 0.08
Nodes (32): Epic, kind_of(), _name(), Check, plural(), StoryCheck, check_checkout(), check_project_files() (+24 more)

### Community 20 - "test_planning_api.py"
Cohesion: 0.10
Nodes (18): Inline, Later, make_world(), plan(), test_a_failed_readiness_check_fails_the_run_with_the_check_text(), test_a_refused_plan_fails_the_run_with_the_reason(), test_a_story_not_on_the_board_or_a_bad_key_is_refused(), test_approve_with_jira_down_keeps_the_plan_waiting() (+10 more)

### Community 21 - "services/publisher.py"
Cohesion: 0.07
Nodes (33): prepare_files(), save_files(), PublisherService, confirmed_keys(), confirmed_records(), created_from(), last_confirmed(), open_proposal() (+25 more)

### Community 22 - "client.py"
Cohesion: 0.10
Nodes (30): adf_to_text(), _inline(), text_to_adf(), _error(), JiraError, _wait_seconds(), body(), issue_json() (+22 more)

### Community 23 - "test_cli.py"
Cohesion: 0.21
Nodes (22): run(), epic_reply(), reply(), issue(), ok(), runner(), factory(), handler() (+14 more)

### Community 24 - "Story"
Cohesion: 0.06
Nodes (47): Story, WorkItem, Task 1: Uncut input, numbered criteria, _clean(), fix_prompt(), _money(), _numbered(), plan_as_json() (+39 more)

### Community 25 - "prepare.py"
Cohesion: 0.07
Nodes (41): is_prepared(), LoopRun, LoopStartError, start_loop(), clean_run(), prepare_attempt(), prepare_story(), PrepareError (+33 more)

### Community 26 - "schedule.py"
Cohesion: 0.16
Nodes (14): RunIdError, validate_run_id(), _leftovers(), attempt_branch(), attempt_worktree(), _key(), _number(), run_worktrees() (+6 more)

### Community 27 - "api/orchestrator.py"
Cohesion: 0.28
Nodes (9): attempt_events(), overview(), overview_runs(), overview_service(), progress(), run(), service(), stage_report() (+1 more)

### Community 28 - "extract_text"
Cohesion: 0.17
Nodes (13): check_upload(), _docx(), extract_text(), FileRejected, _pdf(), _plain(), blank_pdf(), test_docx_paragraphs_and_tables_are_read() (+5 more)

### Community 29 - "load_plan"
Cohesion: 0.07
Nodes (52): ApprovalError, approve_plan(), _check(), _comment(), JiraWriteError, mark_superseded(), _pair(), _waiting() (+44 more)

### Community 30 - "test_guard.py"
Cohesion: 0.21
Nodes (24): check_plan(), parse_plan(), PlanCheck, docs(), jira(), plan(), story(), subtask() (+16 more)

### Community 31 - "decide.py"
Cohesion: 0.25
Nodes (11): _build_problems(), _clip(), _criterion(), Findings, notes(), problems(), _reason_lines(), _reviewer_problems() (+3 more)

### Community 32 - "test_task_stop.py"
Cohesion: 0.11
Nodes (26): attempt_dir(), tester_snapshot_path(), completed(), _path(), resume_stage(), save(), test_an_attempt_keeps_its_files_in_one_folder(), test_a_damaged_file_reads_as_nothing_finished() (+18 more)

### Community 33 - "test_settings.py"
Cohesion: 0.15
Nodes (18): clean_env(), load(), test_a_path_with_a_hidden_escape_character_is_rejected(), test_defaults_when_nothing_is_set(), test_docs_dir(), test_docs_dir_must_be_inside_the_project(), test_empty_values_in_env_file_mean_not_set(), test_ensure_dirs_creates_folders() (+10 more)

### Community 34 - "doc_kind.py"
Cohesion: 0.23
Nodes (8): documentation_keys(), is_documentation_task(), is_documentation_title(), test_a_documentation_title_is_recognised(), test_a_plan_without_a_documentation_task_gives_no_keys(), test_a_task_without_a_title_is_not_documentation(), test_anything_else_is_not(), test_the_keys_come_back_in_plan_order()

### Community 35 - "create_app"
Cohesion: 0.12
Nodes (9): create_app(), load_settings(), client(), make_settings(), test_a_bad_setting_stops_startup_and_names_it(), test_local_only_project_is_named_after_its_folder(), test_no_project_in_env_means_an_empty_list(), test_starting_twice_does_not_duplicate_and_picks_up_changes() (+1 more)

### Community 36 - "plan_story"
Cohesion: 0.12
Nodes (39): Task 5: Put the report into planning, main(), plan_record(), plan_story(), replan_story(), planner(), project(), story() (+31 more)

### Community 37 - "test_continue_all_restart.py"
Cohesion: 0.23
Nodes (9): post(), test_a_run_whose_loop_is_alive_is_not_restarted(), test_a_used_up_budget_refuses_the_restart(), test_with_a_retry_left_a_new_loop_is_started_to_retry_it(), test_with_no_retry_left_it_says_why_and_starts_nothing(), world(), Launcher, Processes (+1 more)

### Community 38 - "Agent Brigade CLAUDE.md"
Cohesion: 0.12
Nodes (18): Agent Brigade CLAUDE.md, Agent runner (claude_runner), Planner agent, Planner JSON plan answer, Re-plan flow, Publisher agent, pipeline.publisher.cli read-only tool, Choosing the Epic procedure (+10 more)

### Community 39 - "TeamRunner"
Cohesion: 0.17
Nodes (25): answer_of_reviewer(), declared(), judge(), rewriting(), rows(), said(), test_a_blocked_test_needs_a_person_without_paying_the_reviewer(), test_a_builder_test_edit_fails_without_a_tester_or_a_reviewer() (+17 more)

### Community 40 - "facts.py"
Cohesion: 0.20
Nodes (9): _attempt(), _check(), commit_files(), is_merged(), AgentRecord, CheckRecord, FileChange, TaskFact (+1 more)

### Community 41 - "git"
Cohesion: 0.14
Nodes (13): line(), test_a_builder_that_stops_ends_the_task_before_anything_else_is_paid(), test_an_outdated_test_is_updated_and_the_task_is_done_at_once(), test_judge_before_check_is_refused_with_the_command_to_run(), test_task_runs_every_stage_in_order_and_commits(), test_test_and_judge_can_be_run_one_after_the_other_from_the_command_line(), test_the_command_line_exit_codes_follow_the_decision(), use() (+5 more)

### Community 42 - "cli.py"
Cohesion: 0.12
Nodes (13): quote_jql(), Issue, as_json(), cut(), epic(), epics(), main(), parse() (+5 more)

### Community 43 - "answer"
Cohesion: 0.23
Nodes (14): answer(), entry(), merge(), test_a_good_answer_becomes_the_plan_and_records_only_new_jira_links(), test_a_jira_dependency_the_planner_left_out_is_put_back(), test_bad_dependencies_are_refused(), test_cycles_sizes_paths_and_empty_outcomes_are_refused(), test_doc_targets_must_be_in_the_docs_folder() (+6 more)

### Community 44 - "db/models.py"
Cohesion: 0.07
Nodes (44): AgentRun, Attempt, Base, BudgetReservation, ChatSession, Check, Merge, Project (+36 more)

### Community 46 - "test_tracker_items.py"
Cohesion: 0.12
Nodes (25): get_session(), board(), BoardItem, _fields(), _key_order(), last_synced(), replace_board(), _row_fields() (+17 more)

### Community 47 - "steps"
Cohesion: 0.11
Nodes (17): runs-on, steps, jobs, checks, name, on, pull_request, push (+9 more)

### Community 48 - "Launch"
Cohesion: 0.25
Nodes (17): Launch, write_launch(), build_state(), test_a_launch_record_is_read_back(), test_the_record_file_is_plain_json_a_person_can_read(), alive(), report(), test_a_cancelled_or_failed_task_alone_does_not_make_a_run_paused() (+9 more)

### Community 49 - "Orchestrator"
Cohesion: 0.12
Nodes (14): Agent Brigade Technical Document, Agent Brigade, Story budget and reservations, Builder agent, Worktree isolation per sub-task, Four locks, Merging into the story branch, Orchestrator (+6 more)

### Community 50 - "test_doc_task_run.py"
Cohesion: 0.17
Nodes (22): review_only(), ReviewOnly, stuck(), test_a_false_sentence_is_reported_with_the_reason(), test_nothing_is_committed_and_the_recorded_outcome_is_not_changed(), test_the_command_prints_the_verdict_and_exits_by_it(), test_the_cost_of_the_review_is_recorded_as_an_agent_run(), test_the_reviewer_alone_judges_the_document_as_it_is() (+14 more)

### Community 51 - "_Loop"
Cohesion: 0.11
Nodes (5): TaskInterrupted, _key(), _Loop, _newest(), test_a_stopped_task_nobody_continued_stays_stopped_in_a_live_loop()

### Community 52 - "Settings"
Cohesion: 0.05
Nodes (25): cancel_task(), continue_run(), continue_task(), continuing(), service(), start(), stop_all(), stop_task() (+17 more)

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
Cohesion: 0.16
Nodes (18): StoryRun, fail_unfinished(), get_run(), latest_runs(), _of_story(), run_by_id(), run_id_taken(), runs_of_story() (+10 more)

### Community 65 - "app.js"
Cohesion: 0.31
Nodes (5): getJson(), loadProjects(), recall(), start(), TABS

### Community 66 - "Planning Screen (plan view for story KAN-10)"
Cohesion: 0.32
Nodes (8): Approve Plan / Re-plan actions, JIRA Projects and Epics tree (KAN Ledger CLI, KAN-9 Reports), Plan for Story panel (epic, run ID, branch, model, summary), Planning Screen (plan view for story KAN-10), Sidebar navigation (Publisher, Planning, Orchestrator), Story list with Plan buttons (KAN-10, KAN-11, KAN-12) and subtasks, Sync from JIRA button, Task card T1 (needs, run as, files, accept, outcome, verify, read, notes)

### Community 67 - "claude_runner.py"
Cohesion: 0.05
Nodes (24): wait_for(), check_lines(), failure_text(), run_checks(), _remove(), CommandResult, kill_tree(), _rest() (+16 more)

### Community 68 - "FastAPI backend"
Cohesion: 0.29
Nodes (6): Backend JSON API, FastAPI backend, SQLite database (brigade.db), Live events (events.jsonl, SSE), Overview tab, Settings and environment variables

### Community 69 - "plan-view.js"
Cohesion: 0.46
Nodes (7): budgetLines(), commandRows(), header(), links(), metrics(), notes(), render()

### Community 70 - "story-card.js"
Cohesion: 0.52
Nodes (6): badge(), button(), panel(), render(), runLine(), viewButton()

### Community 71 - "team_project"
Cohesion: 0.17
Nodes (19): test_a_run_that_never_started_has_nothing_interrupted(), built_and_checked(), team_project(), outcome(), test_a_task_with_a_checkpoint_resumes_from_the_first_stage_not_finished(), test_a_task_with_no_attempt_is_settled_to_resume_from_the_builder(), test_settling_an_open_attempt_marks_it_but_never_rewrites_a_decision_of_the_judge(), test_settling_names_only_the_attempt_it_was_asked_about() (+11 more)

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
Cohesion: 0.15
Nodes (12): File Structure, Global Constraints, Planner Context Report Implementation Plan, Review Focus, Task 1: Uncut input, Task 2: The report's shape, Task 3: File checks (spec checks 2, 3, 4, 6, 8), Task 4: Database checks (spec checks 5, 7) (+4 more)

### Community 78 - "story-state.js"
Cohesion: 0.60
Nodes (3): describe(), newTally(), tally()

### Community 79 - "Agent Brigade logo"
Cohesion: 0.83
Nodes (4): Agent Brigade logo, Blue and orange ring connecting agents, Central orchestrator robot (large, glowing eyes, orange-rimmed visor), Four surrounding agent robots

### Community 80 - "render"
Cohesion: 0.83
Nodes (3): clear(), pick(), render()

### Community 81 - "write_json_atomic"
Cohesion: 0.10
Nodes (23): write_json_atomic(), CheckReport, check_rows(), format_checks(), _names(), write_check_report(), check_attempt(), _task() (+15 more)

### Community 82 - "agent_stream.py"
Cohesion: 0.11
Nodes (15): AgentStory, _dict(), _dump(), _list(), _money(), _edits_detail(), _file_title(), last_line() (+7 more)

### Community 83 - "main"
Cohesion: 0.27
Nodes (17): main(), parser(), test_a_builder_that_stops_with_an_error_exits_with_2(), test_a_failed_line_exits_with_2_and_says_which(), test_a_refusal_exits_with_1_and_the_reason(), test_build_prints_the_attempt_and_writes_its_report(), test_loop_runs_the_story_like_story_does(), test_loop_says_so_when_the_baseline_was_already_failing() (+9 more)

### Community 84 - "planning/__main__.py"
Cohesion: 0.17
Nodes (8): approve(), fetch_story(), finish(), parser(), plan(), project_root(), replan(), NotReady

### Community 95 - "project_commands.py"
Cohesion: 0.12
Nodes (22): check_command_lists(), check_commands(), check_provenance(), _command(), empty_commands(), _linked_doc(), _normal(), _read_small() (+14 more)

### Community 98 - "plan_view.py"
Cohesion: 0.22
Nodes (9): _budget_lines(), _command_lines(), _footer(), _header(), _replan_lines(), _task_lines(), profile_for(), describe() (+1 more)

### Community 99 - "processes.py"
Cohesion: 0.15
Nodes (10): _by_psutil(), command_line(), _posix_command_line(), _windows_command_line(), test_a_process_that_has_ended_has_no_command_line(), test_on_windows_powershell_is_the_fallback_when_psutil_cannot_say(), test_on_windows_the_quick_way_is_used_and_powershell_is_not_started(), test_psutil_reads_the_command_line_of_a_running_process_and_none_of_a_gone_one() (+2 more)

### Community 102 - "publisher/thread.js"
Cohesion: 0.29
Nodes (12): add(), clearThread(), createdLinks(), fileChip(), linkItem(), notice(), publisherBubble(), replay() (+4 more)

### Community 104 - "Item"
Cohesion: 0.09
Nodes (24): mask_secrets(), feed(), Item, _safe(), shorten(), stable_index(), _clean(), stage_report() (+16 more)

### Community 105 - "settled"
Cohesion: 0.06
Nodes (35): TaskControlService, ask(), clear_request(), _path(), pending(), reason_of(), request_path(), settle() (+27 more)

### Community 106 - "test_interrupted.py"
Cohesion: 0.12
Nodes (22): clear_stale_lock(), _log(), notice(), reap_orphan(), unfinished_keys(), agent_record_path(), died_in_the_middle(), newest() (+14 more)

### Community 107 - "sources.py"
Cohesion: 0.13
Nodes (18): attempt_items(), available(), _checked(), FeedError, _path(), story_log_items(), test_a_build_attempt_has_no_documentation_tabs(), test_the_docs_report_has_what_was_written_and_what_was_refused() (+10 more)

### Community 108 - "tester_run.py"
Cohesion: 0.05
Nodes (37): _cut(), documenter_prompt(), _list(), doc_reviewer_request(), documenter_request(), limits(), doc_review_prompt(), line_counts() (+29 more)

### Community 109 - "agent_reports.py"
Cohesion: 0.06
Nodes (60): Task 4: Read the new report fields, BlockedTest, _declarations(), _entries(), extract_json(), _judgements(), _number(), parse_reviewer() (+52 more)

### Community 110 - "make_repo"
Cohesion: 0.18
Nodes (13): measure_attempt(), verify_lines(), task(), test_a_builder_that_changed_a_test_fails_the_blocking_check(), test_a_task_that_changed_nothing_fails_even_when_its_lines_pass(), test_a_task_without_verify_lines_passes_with_nothing_measured(), test_files_outside_the_task_files_do_not_fail_it(), test_the_changed_extra_and_protected_files_are_measured() (+5 more)

### Community 111 - "typing"
Cohesion: 0.10
Nodes (20): Task 7: The judge and the Reviewer, Decision, Baseline, read_baseline(), attempt_paths(), commit_attempt(), diff_for_review(), add_review() (+12 more)

### Community 112 - "test_merge_git.py"
Cohesion: 0.15
Nodes (20): _merge_locked(), commit_staged(), head_commit(), run_git(), abort_merge(), begin_merge(), fast_forward(), finish_merge() (+12 more)

### Community 113 - "GitError"
Cohesion: 0.22
Nodes (14): GitError, add_attempt_worktree(), add_story_worktree(), branch_exists(), create_branch(), _free(), repo_with_two_commits(), test_a_branch_is_made_once() (+6 more)

### Community 114 - "planning/planning.js"
Cohesion: 0.38
Nodes (13): card(), check(), epicShown(), hit(), init(), load(), notice(), plan() (+5 more)

### Community 115 - "test_stream_events.py"
Cohesion: 0.11
Nodes (26): AgentRecord, read_record(), recorded(), _request(), test_a_damaged_or_foreign_note_reads_as_none(), test_the_note_exists_only_while_the_block_runs(), test_the_note_goes_even_when_the_block_fails(), test_the_note_is_cleared_when_the_agent_is_killed_for_taking_too_long() (+18 more)

### Community 116 - "wanted"
Cohesion: 0.17
Nodes (20): go(), interrupted(), stopped(), test_a_cancelled_task_is_final(), test_a_continue_whose_worktree_is_gone_is_refused_and_keeps_the_stop(), test_a_merged_task_is_done(), test_a_run_whose_budget_is_used_up_is_refused(), test_a_task_of_a_running_loop_that_nobody_stopped_is_running() (+12 more)

### Community 117 - "project"
Cohesion: 0.08
Nodes (55): catch_up(), run_story(), world(), test_a_story_loop_beats_for_as_long_as_it_runs(), test_a_board_that_missed_the_whole_run_is_caught_up_from_the_report(), test_a_run_without_a_report_is_refused(), test_the_command_exits_1_with_the_reason(), test_without_jira_set_up_it_says_so() (+47 more)

### Community 118 - "run_task"
Cohesion: 0.06
Nodes (40): utc_now(), unsettle(), OpenAttempt, DocDecision, DocTaskOutcome, _finish(), review_attempt(), run_doc_task() (+32 more)

### Community 119 - "decide.py"
Cohesion: 0.18
Nodes (23): decide(), retry_feedback(), VerifyResult, green(), test_a_blocked_test_needs_a_person_even_with_a_defect(), test_a_check_that_already_failed_at_baseline_is_left_to_the_reviewer(), test_a_check_that_did_not_exist_at_baseline_is_a_defect_too(), test_a_check_that_timed_out_is_a_defect_even_if_it_failed_at_baseline() (+15 more)

### Community 120 - "test_context_evidence.py"
Cohesion: 0.25
Nodes (19): report(), check(), events(), opened(), project(), refused(), test_a_file_listed_but_never_opened_is_refused(), test_a_path_must_be_a_readable_project_file() (+11 more)

### Community 121 - "db/__init__.py"
Cohesion: 0.07
Nodes (17): get_engine(), make_engine(), session_factory(), add_missing_columns(), UpgradeError, engine(), engine(), old_database() (+9 more)

### Community 122 - "planner_session.py"
Cohesion: 0.07
Nodes (31): Task 6: Decision order and feedback, planner_request(), read_only_rules(), role_settings(), path_rule(), secret_rules(), limits(), reviewer_request() (+23 more)

### Community 123 - "test_run_control_api.py"
Cohesion: 0.15
Nodes (15): Launcher, Processes, start(), story_lines(), test_a_finished_run_is_not_started_again(), test_a_paused_run_is_continued_not_started(), test_a_run_that_is_not_in_the_project_is_not_found(), test_a_run_that_stopped_or_was_interrupted_is_continued_not_started() (+7 more)

### Community 124 - "team_project"
Cohesion: 0.22
Nodes (25): answer_of_tester(), TeamRunner, agent_rows(), rewriting(), run(), run_none(), test_a_blocking_check_failure_skips_the_tester_and_a_missing_check_is_refused(), test_a_declaration_written_the_windows_way_matches() (+17 more)

### Community 125 - "Fields"
Cohesion: 0.22
Nodes (6): _action(), _criterion(), Fields, _task(), checked_responses(), _objections()

### Community 126 - "go"
Cohesion: 0.12
Nodes (24): go(), interrupted(), Launcher, Processes, stopped(), test_a_cancelled_task_is_final(), test_a_continue_whose_worktree_is_gone_is_refused_and_keeps_the_stop(), test_a_merged_task_is_done() (+16 more)

### Community 127 - "reset.py"
Cohesion: 0.16
Nodes (14): run_directory(), reset_run(), ResetResult, delete_branches(), finished(), locked(), test_a_folder_that_frees_itself_while_we_retry_is_removed(), test_a_folder_that_will_not_go_is_reported_not_a_crash_and_the_rest_is_removed() (+6 more)

### Community 128 - "agent_items"
Cohesion: 0.27
Nodes (17): agent_items(), test_a_call_without_a_result_yet_is_pending(), test_a_failed_result_is_an_error_and_a_refused_one_is_blocked(), test_a_failed_run_is_an_error(), test_a_missing_file_has_no_items(), test_a_rate_limit_warning_and_a_block_are_shown(), test_a_time_inside_the_event_wins_over_the_times_file(), test_a_tool_call_is_paired_with_its_result_and_shows_the_path_inside_the_worktree() (+9 more)

### Community 129 - "test_agent_prompts.py"
Cohesion: 0.13
Nodes (16): changed_tests_text(), _how(), reviewer_prompt(), _tail(), _verify_lines(), _bullets(), check_lines(), tester_prompt() (+8 more)

### Community 130 - "orchestrator_items"
Cohesion: 0.25
Nodes (20): _make(), orchestrator_items(), story_items(), step(), test_a_builder_that_failed_shows_its_error(), test_a_finish_whose_start_is_missing_is_shown_with_its_outcome(), test_a_judge_that_did_not_finish_the_task_is_an_error(), test_a_line_that_is_not_a_step_is_skipped() (+12 more)

### Community 131 - "pathlib"
Cohesion: 0.04
Nodes (51): Review Focus, Task 1: Pure rules for existing tests, Task 2: Measure test changes against the starting commit, Task 3: The check stage blocks Builder test edits, Task 5: The Tester stage, Task 8: Page, documents and the whole case, extra_files(), is_secret_file() (+43 more)

### Community 132 - "plan_order.py"
Cohesion: 0.14
Nodes (20): _ancestors(), visit(), _check_dependencies(), check_order(), _enforce_parallel_safety(), _normalized_files(), overlapping_tasks(), _reject_cycles() (+12 more)

### Community 133 - "role_settings"
Cohesion: 0.15
Nodes (19): _bad(), format_table(), load_profiles(), main(), _positive(), _profile(), Profiles, profiles() (+11 more)

### Community 134 - "release"
Cohesion: 0.19
Nodes (9): _path(), release(), spent(), wanted(), test_a_damaged_note_names_no_attempt(), test_a_key_that_is_not_a_jira_key_is_refused(), test_a_task_stopped_before_it_had_an_attempt_leaves_no_note(), test_continue_takes_the_stop_back_and_names_the_attempt() (+1 more)

### Community 135 - "loop_alive"
Cohesion: 0.09
Nodes (22): is_loop_process(), launch_loop(), _lock_pid(), loop_alive(), loop_command(), read_launch(), spawn_detached(), lines() (+14 more)

### Community 136 - "run_lock"
Cohesion: 0.20
Nodes (9): file_lock(), LockError, merge_lock(), run_lock(), test_the_lock_allows_one_merge_at_a_time_and_is_always_released(), test_a_second_story_loop_on_the_same_run_is_refused(), test_the_lock_is_released_when_the_loop_ends_even_by_an_error(), test_the_refusal_names_the_file_to_delete_after_a_crash() (+1 more)

### Community 137 - "test_task_limit.py"
Cohesion: 0.18
Nodes (19): newest_attempt(), agent_rows(), LimitRunner, newest(), stop_at(), test_a_builder_that_runs_out_of_turns_stops_its_task_instead_of_failing_it(), test_a_cancel_asked_before_the_limit_is_not_turned_into_a_stop(), test_a_limit_hit_in_the_second_asking_of_an_agent_stops_it_too() (+11 more)

### Community 138 - "merge_rows.py"
Cohesion: 0.23
Nodes (5): AttemptFact, attempts_of_run(), fail_merge(), merges_of(), record_merge()

### Community 139 - "FakeJira"
Cohesion: 0.12
Nodes (12): move_to(), NoPath, _to(), board(), test_a_direct_transition_moves_the_issue(), test_labels_are_added_and_removed_in_one_call(), test_no_way_to_the_target_is_an_error_and_the_issue_is_put_back(), test_the_middle_status_is_not_tried_when_it_is_the_target() (+4 more)

### Community 140 - "agent_definitions"
Cohesion: 0.15
Nodes (7): agent_definitions(), AgentFileError, split_agent_file(), test_a_bad_file_is_refused(), test_a_missing_file_is_refused(), test_header_and_body_are_split(), test_the_definition_is_what_claude_code_takes()

### Community 141 - "Tester Fixes Faulty Tests Implementation Plan"
Cohesion: 0.50
Nodes (3): After the plan (a person decides), Global Constraints, Tester Fixes Faulty Tests Implementation Plan

### Community 142 - "story_report.py"
Cohesion: 0.15
Nodes (11): BackgroundSync, StoryResult, write_story_report(), result(), SlowSync, test_a_long_backlog_drops_the_oldest_updates(), test_close_gives_up_after_its_time_and_the_run_ends_anyway(), test_close_waits_for_the_last_update() (+3 more)

### Community 143 - "documenting/__main__.py"
Cohesion: 0.24
Nodes (8): get_settings(), facts_path(), write_facts(), facts(), kind(), _project_root(), review(), test_the_facts_file_is_written_in_the_run_folder()

### Community 144 - "stages/__init__.py"
Cohesion: 0.11
Nodes (17): make_client(), test_a_run_that_is_not_in_the_project_is_not_found(), test_a_source_key_or_number_that_cannot_exist_is_refused(), test_a_task_that_has_not_started_is_waiting_with_no_attempts(), test_an_agents_stream_is_shown_masked_and_cut_and_whole_only_when_asked(), world(), write_builder_stream(), overview() (+9 more)

### Community 145 - "test_mirror.py"
Cohesion: 0.08
Nodes (29): StatusNames, make_sync(), StorySync, Journal, mirror(), _Mirror, _story(), StoryFacts (+21 more)

### Community 146 - "stages/__main__.py"
Cohesion: 0.12
Nodes (13): init_db(), run_flow(), format_merge(), MergeResult, write_merge_report(), _fail(), merge_attempt(), merge_feedback() (+5 more)

### Community 147 - "publisher/publisher.js"
Cohesion: 0.44
Nodes (12): autoGrow(), confirm(), init(), loadChats(), newChat(), openChat(), reportProblems(), send() (+4 more)

### Community 148 - "services/overview.py"
Cohesion: 0.08
Nodes (34): CostOut, GroupOut, OverviewOut, RunPageOut, RunRowOut, RunsOut, TasksOut, TimeOut (+26 more)

### Community 149 - "events.py"
Cohesion: 0.29
Nodes (6): events_path(), read_events(), record(), test_a_run_without_events_reads_as_empty(), test_a_torn_last_line_from_a_crash_is_skipped(), test_events_are_read_back_in_the_order_they_were_recorded()

### Community 150 - "orchestrator/orch-model.js"
Cohesion: 0.25
Nodes (6): cancelRule(), continueRule(), newest(), rules(), stopRule(), taskWord()

### Community 151 - "test_publisher_api.py"
Cohesion: 0.15
Nodes (16): docx_bytes(), proposal(), start(), test_a_bad_file_is_refused_before_the_agent_runs(), test_a_chat_that_is_busy_refuses_a_second_message(), test_a_confirm_that_creates_nothing_withdraws_the_proposal(), test_a_failed_start_leaves_no_chat(), test_a_new_chat_gets_an_id_and_a_checked_proposal() (+8 more)

### Community 152 - "step_items.py"
Cohesion: 0.21
Nodes (14): _builder_outcome(), _checks_outcome(), _count(), _judge_outcome(), _lines(), _merge_outcome(), _single(), _skipped() (+6 more)

### Community 153 - "Design: a systematic Planner with a Plan Reviewer"
Cohesion: 0.09
Nodes (21): 1. Uncut input, 2. The Planner's method (`planner.md`), 3. The context report, 4. Checks in code, 5. The Plan Reviewer, 6. The loop, 7. The Planning screen, 8. Documentation (+13 more)

### Community 154 - "builder_run.py"
Cohesion: 0.07
Nodes (25): open_attempt(), _newest(), reopen_rows(), resume_note(), resume_ready(), build_attempt(), _feedback(), _limits() (+17 more)

### Community 155 - "orch-model.js"
Cohesion: 0.25
Nodes (6): cancelRule(), continueRule(), newest(), rules(), stopRule(), taskWord()

### Community 156 - "claude_md_check.py"
Cohesion: 0.36
Nodes (6): check_project(), _claude_md(), _docs(), Finding, section_headings(), _sections()

### Community 157 - "context_evidence.py"
Cohesion: 0.17
Nodes (14): _all_cited(), _blocks(), check_context_report(), cited_problems(), _events(), _is_secret(), opened_files(), read_problems() (+6 more)

### Community 158 - "format_facts"
Cohesion: 0.25
Nodes (4): _attempt(), format_facts(), _money(), AttemptRecord

### Community 159 - "main"
Cohesion: 0.25
Nodes (6): main(), plan(), test_an_unreadable_plan_is_refused(), missing(), test_kind_exits_2_when_there_is_none(), test_kind_names_the_documentation_task()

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

### Community 178 - "control/__init__.py"
Cohesion: 0.13
Nodes (10): beating(), fresh(), retryable_keys(), test_a_beat_that_stopped_is_not_fresh(), test_a_loop_beats_while_it_runs_and_the_file_goes_when_it_ends(), failed_for_good(), test_a_cancelled_task_is_never_retryable(), test_a_task_that_never_started_is_not_retryable() (+2 more)

### Community 180 - "Tasks"
Cohesion: 0.14
Nodes (12): Global Constraints, Planner and Plan Reviewer Implementation Plan, Review Focus, Task 2: Report shape and coverage (checks 1-6), Task 3: Evidence and reads (checks 7-9), Task 4: Wire the Planner, Task 5: Plan Reviewer and loop, Task 6: Totals (+4 more)

### Community 181 - "shared/plan-tree.js"
Cohesion: 0.42
Nodes (7): badge(), details(), el(), gist(), icon(), keyLabel(), render()

### Community 182 - "context_view.py"
Cohesion: 0.28
Nodes (10): _action_lines(), _coverage_lines(), header_lines(), _label(), _named(), open_count(), _review_lines(), _suggested() (+2 more)

### Community 183 - "documentation_settings"
Cohesion: 0.23
Nodes (10): _bad(), documentation_settings(), _number(), RoleSettings, table(), test_a_missing_file_or_section_is_named(), test_an_unknown_role_is_refused(), test_each_role_reads_its_own_limits() (+2 more)

### Community 184 - "test_tester_place.py"
Cohesion: 0.23
Nodes (10): find_place(), Place, _text(), test_a_missing_or_unreadable_file_holds_no_test(), test_a_project_without_any_test_file_says_so(), test_a_script_in_a_test_folder_is_named_like_a_test_but_is_not_one(), test_a_test_the_task_lists_is_a_place_without_reading_anything(), test_one_real_test_among_empty_ones_is_a_place() (+2 more)

### Community 185 - "orchestrator/orch-overview.js"
Cohesion: 0.47
Nodes (9): drawChart(), drawTable(), go(), init(), open(), paint(), read(), say() (+1 more)

### Community 186 - "test_changed_tests.py"
Cohesion: 0.28
Nodes (12): changed_paths(), _status_paths(), measured(), repo_with(), test_a_declaration_for_a_file_that_did_not_change_is_a_violation(), test_a_deleted_test_is_a_violation_even_when_declared(), test_a_file_someone_else_rewrote_is_not_the_testers_change(), test_a_path_with_brackets_and_spaces_is_read_literally() (+4 more)

### Community 187 - "FakeRunner"
Cohesion: 0.08
Nodes (42): DocResult, format_doc_result(), write_doc_result(), BuildResult, format_build(), _money(), write_build_report(), reply() (+34 more)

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
Cohesion: 0.27
Nodes (13): ADR-0003, bars(), grid(), legend(), render(), svg(), tip(), bars() (+5 more)

### Community 192 - "test_commit_snapshot.py"
Cohesion: 0.36
Nodes (6): stage_paths(), staged_diff(), test_a_deletion_is_staged_and_odd_names_are_taken_literally(), test_an_earlier_staged_file_is_unstaged_when_the_index_is_set_again(), test_only_the_named_paths_are_staged_and_committed_as_brigade(), test_staging_nothing_is_fine_and_the_diff_context_is_adjustable()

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

### Community 200 - "planning_tree.py"
Cohesion: 0.39
Nodes (4): build_tree(), EpicNode, StoryNode, TreeView

### Community 215 - "planning/plan-view.js"
Cohesion: 0.46
Nodes (7): budgetLines(), commandRows(), header(), links(), metrics(), notes(), render()

### Community 216 - "test_attempt_log.py"
Cohesion: 0.43
Nodes (7): steps(), test_a_failed_attempt_says_why_in_its_log(), test_a_log_that_cannot_be_written_never_stops_the_task(), test_a_step_is_one_json_line_with_the_time_and_its_facts(), test_a_task_logs_each_stage_and_hands_each_agent_its_event_file(), test_the_steps_say_what_happened(), test_the_story_loop_logs_the_merge_and_each_retry_in_its_attempt_folder()

### Community 218 - "test_stage_report_api.py"
Cohesion: 0.29
Nodes (9): report(), test_a_damaged_report_counts_as_not_written(), test_a_run_that_does_not_exist_is_not_found(), test_a_secret_in_a_report_is_masked_before_it_leaves(), test_a_stage_key_or_number_that_cannot_exist_is_refused(), test_a_stage_that_has_not_written_yet_says_so_instead_of_failing(), test_nothing_the_page_does_not_need_is_sent(), test_the_builder_box_has_what_changed_what_it_said_and_what_it_cost() (+1 more)

### Community 219 - "json_lines"
Cohesion: 0.29
Nodes (5): json_lines(), read_lines(), test_a_missing_file_has_no_lines(), test_lines_keep_their_line_numbers_when_one_is_bad(), test_undecodable_bytes_do_not_stop_reading()

### Community 224 - "feed/orch-diff.js"
Cohesion: 0.52
Nodes (6): compare(), line(), mark(), pairs(), parse(), render()

### Community 225 - "git.py"
Cohesion: 0.11
Nodes (19): changed_files(), current_branch(), _foreign_branches(), _foreign_worktrees(), _is_ours(), repository_root(), tracked_files(), validate_base_ref() (+11 more)

### Community 227 - "planning/story-card.js"
Cohesion: 0.52
Nodes (6): badge(), button(), panel(), render(), runLine(), viewButton()

### Community 228 - "context_checks.py"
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

## Knowledge Gaps
- **49 isolated node(s):** `agent-brigade`, `Planner JSON plan answer`, `Re-plan flow`, `Publisher plan block`, `Agent Brigade .claude/CLAUDE.md (graphify trigger)` (+44 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1388 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **70 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Settings` connect `Settings` to `pathlib`, `planner.py`, `StoryRun`, `api/publisher.py`, `progress.py`, `test_transcript.py`, `FakeJira`, `JiraClient`, `documenting/__main__.py`, `test_mirror.py`, `stages/__main__.py`, `test_readiness.py`, `services/overview.py`, `services/publisher.py`, `client.py`, `test_cli.py`, `test_publisher_api.py`, `prepare.py`, `builder_run.py`, `schedule.py`, `load_plan`, `test_settings.py`, `create_app`, `plan_story`, `cli.py`, `test_doc_task_run.py`, `write_json_atomic`, `planning/__main__.py`, `ContinueService`, `settled`, `typing`, `test_merge_git.py`, `project`, `run_task`, `reset.py`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Are the 104 inferred relationships involving `get_session()` (e.g. with `lifespan()` and `.overview()`) actually correct?**
  _`get_session()` has 104 INFERRED edges - model-reasoned connections that need verification._
- **What connects `agent-brigade`, `Planner JSON plan answer`, `Re-plan flow` to the rest of the system?**
  _49 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `AgentError` be split into smaller, more focused modules?**
  _Cohesion score 0.0730282375851996 - nodes in this community are weakly interconnected._
- **Why does `run_directory()` connect `reset.py` to `pathlib`, `planner.py`, `StoryRun`, `progress.py`, `test_task_limit.py`, `story_report.py`, `documenting/__main__.py`, `stages/__init__.py`, `validate_run_id`, `stages/__main__.py`, `services/overview.py`, `events.py`, `prepare.py`, `schedule.py`, `builder_run.py`, `load_plan`, `test_task_stop.py`, `plan_story`, `test_continue_all_restart.py`, `control/__init__.py`, `test_doc_task_run.py`, `Settings`, `_Loop`, `FakeRunner`, `team_project`, `write_json_atomic`, `ContinueService`, `.__init__`, `settled`, `test_interrupted.py`, `tester_run.py`, `typing`, `wanted`, `project`, `run_task`, `test_run_control_api.py`, `go`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Are the 44 inferred relationships involving `Settings` (e.g. with `ProgressService` and `PublisherService`) actually correct?**
  _`Settings` has 44 INFERRED edges - model-reasoned connections that need verification._
- **Should `planner_limits` be split into smaller, more focused modules?**
  _Cohesion score 0.14532019704433496 - nodes in this community are weakly interconnected._