# Graph Report - agent-brigade  (2026-11-30)

## Corpus Check
- 462 files · ~209,725 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 41 file(s) not represented in the graph (top: .css 32, (none) 5, .example 1)

## Summary
- 5277 nodes · 17089 edges · 275 communities (196 shown, 79 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 1077 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4b82bdbd`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AgentRequest
- profiles.py
- read_story
- PlanValidationError
- planned
- test_review_session.py
- StoryRun
- api/publisher.py
- test_mirror.py
- services/overview.py
- test_transcript.py
- TrackerError
- main.py
- orchestrator/orchestrator.js
- JiraClient
- reset.py
- facts.py
- pytest
- doc_task_run.py
- test_readiness.py
- test_planning_api.py
- services/publisher.py
- client.py
- test_cli.py
- Story
- task_run.py
- schedule.py
- api/planning.py
- test_publisher_api.py
- load_plan
- test_guard.py
- story
- checkpoint.py
- test_settings.py
- doc_kind.py
- create_app
- plan_story
- test_jira_sync.py
- Agent Brigade CLAUDE.md
- TeamRunner
- test_documenter_run.py
- test_interrupt.py
- FakeRunner
- answer
- attempt_rows.py
- test_tracker_items.py
- steps
- typing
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
- measure.py
- agent_stream.py
- review_loop.py
- test_check_testfiles.py
- markdown.js
- open
- .vsls.json
- Eight implementation phases
- Agent Brigade Favicon
- project_commands.py
- subprocess
- pathlib
- publisher/thread.js
- agent-brigade
- Item
- settled
- test_interrupted.py
- sources.py
- tester_run.py
- agent_reports.py
- git
- judge_run.py
- test_agent_prompts.py
- git.py
- planning/planning.js
- test_stream_events.py
- wanted
- project
- run_task
- decide.py
- test_context_evidence.py
- db/__init__.py
- builder_run.py
- test_run_control_api.py
- team_project
- Fields
- go
- runs.py
- agent_items
- test_chat.py
- orchestrator_items
- testfiles.py
- plan_order.py
- planner_session.py
- write_json_atomic
- launch.py
- .run
- test_task_limit.py
- story_plan.py
- FakeJira
- agent_definitions
- Tester Fixes Faulty Tests Implementation Plan
- story_loop.py
- uploads.py
- stages/__init__.py
- main
- check_run.py
- publisher/publisher.js
- db/models.py
- events.py
- orchestrator/orch-model.js
- ContinueService
- step_items.py
- Design: a systematic Planner with a Plan Reviewer
- builder_run.py
- orch-model.js
- claude_md_check.py
- context_evidence.py
- test_continue_all_restart.py
- builder_test_edits
- Design: the Planner reports what it read and reuses, and Brigade checks it (plan B)
- builder.md
- reviewer.md
- builder_setup.py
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
- planning_tree.py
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
- .__init__
- orch-cards.js
- orch-runs-table.js
- orch-views.js
- api/run_control.py
- planning/plan-view.js
- test_attempt_log.py
- test_stage_report_api.py
- json_lines
- feed/orch-diff.js
- test_heartbeat.py
- FakeClaude
- planning/story-card.js
- builder_prompt
- .run
- overview-model.js
- planning/check-panel.js
- planning/plan-side.js
- feed/orch-markdown.js
- components/plan-task.js
- Asked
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
- protected
- test_session_cost.py
- session_cost.py
- ChatError
- readiness.py
- test_packages.py
- docs_folder

## God Nodes (most connected - your core abstractions)
1. `get_session()` - 147 edges
2. `Settings` - 138 edges
3. `run_directory()` - 137 edges
4. `team_project()` - 114 edges
5. `TeamRunner` - 102 edges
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
- `1. Uncut input` --references--> `tracked_files()`  [INFERRED]
  docs/superpowers/specs/2026-11-26-planner-main-brain-design.md → pipeline/workspace/git.py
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

## Communities (275 total, 79 thin omitted)

### Community 0 - "AgentRequest"
Cohesion: 0.17
Nodes (26): agent_header(), claude_command(), ClaudeCliRunner, answer(), FakeRun, request(), test_a_limit_stop_without_a_known_limit_still_reports_the_reason(), test_a_read_only_agent_gets_its_tools_folders_and_deny_rules() (+18 more)

### Community 1 - "profiles.py"
Cohesion: 0.06
Nodes (44): _bad(), documentation_settings(), _number(), load_planner_limits(), load_reviewer_limits(), planner_limits(), PlannerLimits, _positive() (+36 more)

### Community 2 - "read_story"
Cohesion: 0.09
Nodes (30): acceptance_criteria(), _label(), _blocked_by(), check_story_key(), format_story(), _item(), _links(), read_story() (+22 more)

### Community 3 - "PlanValidationError"
Cohesion: 0.17
Nodes (17): Task 3: File checks (spec checks 2, 3, 4, 6, 8), _acceptance_criteria(), check_task(), _complexity(), _flag(), _paths(), PlanValidationError, relative_path() (+9 more)

### Community 4 - "planned"
Cohesion: 0.08
Nodes (44): _budget_lines(), _command_lines(), _footer(), format_plan(), _header(), _replan_lines(), _task_lines(), planned() (+36 more)

### Community 5 - "test_review_session.py"
Cohesion: 0.32
Nodes (10): read_project(), refused(), response(), said(), test_a_bad_review_is_named(), test_a_reviewers_evidence_must_have_been_read(), test_an_unknown_or_repeated_review_is_named(), test_every_objection_needs_a_response() (+2 more)

### Community 6 - "StoryRun"
Cohesion: 0.12
Nodes (5): PlanningJob, PlanningService, Executor, run_id_of(), RunView

### Community 7 - "api/publisher.py"
Cohesion: 0.13
Nodes (21): confirm(), download(), file_out(), list_chats(), open_chat(), _plan(), read_uploads(), run() (+13 more)

### Community 8 - "test_mirror.py"
Cohesion: 0.07
Nodes (52): A failing test, Existing test files, Feedback from an earlier attempt, Overview, What to do, What you must not do, Where you work, Your answer (+44 more)

### Community 9 - "services/overview.py"
Cohesion: 0.06
Nodes (36): attempt_events(), overview(), overview_runs(), overview_service(), progress(), run(), service(), stage_report() (+28 more)

### Community 10 - "test_transcript.py"
Cohesion: 0.06
Nodes (38): message_with_files(), split_files(), wrap(), _add(), fix_prompt(), main(), PublisherChat, find_plan_block() (+30 more)

### Community 11 - "TrackerError"
Cohesion: 0.12
Nodes (21): Plan, created_note(), main(), publish(), _with_epic(), work_types(), command(), created_requests() (+13 more)

### Community 12 - "main.py"
Cohesion: 0.18
Nodes (5): health(), db_session(), list_projects(), HealthOut, ProjectOut

### Community 13 - "orchestrator/orchestrator.js"
Cohesion: 0.15
Nodes (24): create(), draw(), rowFor(), row(), view(), init(), openRun(), paintRun() (+16 more)

### Community 14 - "JiraClient"
Cohesion: 0.05
Nodes (19): TrackerError, _error(), JiraClient, quote_jql(), _wait_seconds(), check(), _board_item(), Issue (+11 more)

### Community 15 - "reset.py"
Cohesion: 0.09
Nodes (22): _remove(), reset_run(), ResetResult, file_lock(), LockError, merge_lock(), run_lock(), delete_branches() (+14 more)

### Community 16 - "facts.py"
Cohesion: 0.08
Nodes (29): _attempt(), _check(), collect_facts(), commit_files(), FactsError, _attempt(), format_facts(), _money() (+21 more)

### Community 17 - "pytest"
Cohesion: 0.10
Nodes (32): main(), _candidate_documents(), load_plan(), parse_planner_answer(), plan_path(), PlanFileError, save_approval(), save_plan() (+24 more)

### Community 18 - "doc_task_run.py"
Cohesion: 0.10
Nodes (17): record_outcome(), rows_of_attempt(), set_stage(), decide_doc_task(), DocDecision, _lines(), limits(), _stage() (+9 more)

### Community 19 - "test_readiness.py"
Cohesion: 0.22
Nodes (19): Epic, item(), ready_project(), statuses(), story(), test_a_dirty_checkout_fails_the_run_of_checks(), test_a_ready_story(), test_all_done_fails() (+11 more)

### Community 20 - "test_planning_api.py"
Cohesion: 0.12
Nodes (18): Task 5: Put the report into planning, Inline, Later, make_world(), plan(), test_a_failed_readiness_check_fails_the_run_with_the_check_text(), test_a_refused_plan_fails_the_run_with_the_reason(), test_a_story_not_on_the_board_or_a_bad_key_is_refused() (+10 more)

### Community 21 - "services/publisher.py"
Cohesion: 0.09
Nodes (25): prepare_files(), save_files(), PublisherService, confirmed_keys(), confirmed_records(), created_from(), last_confirmed(), open_proposal() (+17 more)

### Community 22 - "client.py"
Cohesion: 0.12
Nodes (29): adf_to_text(), _inline(), text_to_adf(), JiraError, body(), issue_json(), make(), wrapped() (+21 more)

### Community 23 - "test_cli.py"
Cohesion: 0.23
Nodes (23): main(), run(), epic_reply(), reply(), issue(), ok(), runner(), factory() (+15 more)

### Community 24 - "Story"
Cohesion: 0.10
Nodes (21): Story, _clean(), _money(), _numbered(), plan_as_json(), planner_prompt(), _said(), story_block() (+13 more)

### Community 25 - "task_run.py"
Cohesion: 0.16
Nodes (9): format_judge(), JudgeResult, _reviewer_lines(), write_judge_report(), report_path(), removal_note(), TesterResult, _updated() (+1 more)

### Community 26 - "schedule.py"
Cohesion: 0.24
Nodes (10): attempt_branch(), attempt_worktree(), _key(), _number(), run_worktrees(), story_worktree(), test_a_bad_key_or_attempt_number_is_refused(), test_a_bad_run_id_never_becomes_a_name() (+2 more)

### Community 27 - "api/planning.py"
Cohesion: 0.18
Nodes (26): approve(), checks(), get_run(), plan(), replan(), run(), run_out(), service() (+18 more)

### Community 28 - "test_publisher_api.py"
Cohesion: 0.08
Nodes (29): check_upload(), _docx(), extract_text(), FileRejected, _pdf(), _plain(), docx_bytes(), proposal() (+21 more)

### Community 29 - "load_plan"
Cohesion: 0.16
Nodes (23): ApprovalError, approve_plan(), _check(), _comment(), JiraWriteError, mark_superseded(), _pair(), _waiting() (+15 more)

### Community 30 - "test_guard.py"
Cohesion: 0.11
Nodes (32): check_plan(), _documentation_rule(), is_documentation(), _norm(), parse_plan(), _Reader, _story(), _subtasks() (+24 more)

### Community 31 - "story"
Cohesion: 0.17
Nodes (19): work_item(), previous(), prompt(), replan_text(), test_a_budget_and_no_budget_are_both_stated(), test_a_first_plan_has_neither_section(), test_a_long_idea_and_a_long_previous_plan_are_kept_whole(), test_a_replan_holds_the_previous_plan_with_sub_task_keys_and_the_changes() (+11 more)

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
Cohesion: 0.14
Nodes (17): sync(), board_items(), sync_board(), SyncError, SyncResult, board(), engine(), project_id() (+9 more)

### Community 38 - "Agent Brigade CLAUDE.md"
Cohesion: 0.12
Nodes (18): Agent Brigade CLAUDE.md, Agent runner (claude_runner), Planner agent, Planner JSON plan answer, Re-plan flow, Publisher agent, pipeline.publisher.cli read-only tool, Choosing the Epic procedure (+10 more)

### Community 39 - "TeamRunner"
Cohesion: 0.13
Nodes (37): line(), answer_of_reviewer(), answer_of_tester(), declared(), TeamRunner, judge(), rewriting(), rows() (+29 more)

### Community 40 - "test_documenter_run.py"
Cohesion: 0.08
Nodes (24): _cut(), documenter_prompt(), _list(), doc_reviewer_request(), documenter_request(), DocResult, format_doc_result(), write_doc_result() (+16 more)

### Community 41 - "test_interrupt.py"
Cohesion: 0.29
Nodes (8): built_and_checked(), outcome(), test_a_task_with_a_checkpoint_resumes_from_the_first_stage_not_finished(), test_a_task_with_no_attempt_is_settled_to_resume_from_the_builder(), test_settling_an_open_attempt_marks_it_but_never_rewrites_a_decision_of_the_judge(), test_settling_names_only_the_attempt_it_was_asked_about(), test_the_guard_raises_with_the_state_and_where_the_task_resumes(), test_with_no_request_the_guard_lets_the_task_go_on()

### Community 42 - "FakeRunner"
Cohesion: 0.15
Nodes (26): reply(), review(), test_a_clean_document_with_all_claims_supported_passes(), test_a_reviewer_that_edits_a_file_is_an_error(), test_a_reviewer_that_fails_the_run_keeps_the_cost(), test_an_answer_that_cannot_be_used_twice_is_an_error_not_a_pass(), test_an_unsupported_claim_fails_and_its_line_is_named(), test_no_code_check_of_paths_or_amounts_overrules_the_reviewer() (+18 more)

### Community 43 - "answer"
Cohesion: 0.23
Nodes (14): answer(), entry(), merge(), test_a_good_answer_becomes_the_plan_and_records_only_new_jira_links(), test_a_jira_dependency_the_planner_left_out_is_put_back(), test_bad_dependencies_are_refused(), test_cycles_sizes_paths_and_empty_outcomes_are_refused(), test_doc_targets_must_be_in_the_docs_folder() (+6 more)

### Community 44 - "attempt_rows.py"
Cohesion: 0.15
Nodes (17): agent_runs_of(), attempt_of(), BuildRecordError, checks_of(), finish_agent_run(), finish_attempt(), record_checks(), reopen_attempt() (+9 more)

### Community 46 - "test_tracker_items.py"
Cohesion: 0.12
Nodes (31): get_session(), Project, TrackerItem, board(), BoardItem, _fields(), _key_order(), last_synced() (+23 more)

### Community 47 - "steps"
Cohesion: 0.11
Nodes (17): runs-on, steps, jobs, checks, name, on, pull_request, push (+9 more)

### Community 48 - "typing"
Cohesion: 0.11
Nodes (15): doc_review_prompt(), line_counts(), _numbered(), shown_lines(), read_documents(), ReviewDecision, StoryFacts, decide() (+7 more)

### Community 49 - "Orchestrator"
Cohesion: 0.12
Nodes (14): Agent Brigade Technical Document, Agent Brigade, Story budget and reservations, Builder agent, Worktree isolation per sub-task, Four locks, Merging into the story branch, Orchestrator (+6 more)

### Community 50 - "test_doc_task_run.py"
Cohesion: 0.13
Nodes (24): _newest(), review_only(), ReviewOnly, stuck(), test_a_false_sentence_is_reported_with_the_reason(), test_nothing_is_committed_and_the_recorded_outcome_is_not_changed(), test_the_command_prints_the_verdict_and_exits_by_it(), test_the_cost_of_the_review_is_recorded_as_an_agent_run() (+16 more)

### Community 51 - "_Loop"
Cohesion: 0.08
Nodes (5): TaskInterrupted, Hearing, _key(), _Loop, _newest()

### Community 52 - "Settings"
Cohesion: 0.06
Nodes (21): _finish(), JobContext, _plan(), _planning_total(), run_job(), get_settings(), Settings, main() (+13 more)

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
Cohesion: 0.18
Nodes (17): StoryRun, fail_unfinished(), get_run(), latest_runs(), _of_story(), run_by_id(), run_id_taken(), runs_of_story() (+9 more)

### Community 65 - "app.js"
Cohesion: 0.31
Nodes (5): getJson(), loadProjects(), recall(), start(), TABS

### Community 66 - "Planning Screen (plan view for story KAN-10)"
Cohesion: 0.32
Nodes (8): Approve Plan / Re-plan actions, JIRA Projects and Epics tree (KAN Ledger CLI, KAN-9 Reports), Plan for Story panel (epic, run ID, branch, model, summary), Planning Screen (plan view for story KAN-10), Sidebar navigation (Publisher, Planning, Orchestrator), Story list with Plan buttons (KAN-10, KAN-11, KAN-12) and subtasks, Sync from JIRA button, Task card T1 (needs, run as, files, accept, outcome, verify, read, notes)

### Community 67 - "merge_run.py"
Cohesion: 0.08
Nodes (30): run_flow(), check_lines(), failure_text(), run_checks(), format_merge(), MergeResult, write_merge_report(), _fail() (+22 more)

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
Cohesion: 0.09
Nodes (20): File Structure, Global Constraints, Planner Context Report Implementation Plan, Review Focus, Task 1: Uncut input, Task 2: The report's shape, Task 4: Database checks (spec checks 5, 7), Task 6: The text view and older plans (+12 more)

### Community 78 - "story-state.js"
Cohesion: 0.60
Nodes (3): describe(), newTally(), tally()

### Community 79 - "Agent Brigade logo"
Cohesion: 0.83
Nodes (4): Agent Brigade logo, Blue and orange ring connecting agents, Central orchestrator robot (large, glowing eyes, orange-rimmed visor), Four surrounding agent robots

### Community 80 - "render"
Cohesion: 0.83
Nodes (3): clear(), pick(), render()

### Community 81 - "measure.py"
Cohesion: 0.14
Nodes (13): Review Focus, Task 2: Measure test changes against the starting commit, Task 3: The check stage blocks Builder test edits, Task 5: The Tester stage, Task 6: Decision order and feedback, Task 8: Page, documents and the whole case, changes_lines(), changed_existing_tests() (+5 more)

### Community 82 - "agent_stream.py"
Cohesion: 0.11
Nodes (15): AgentStory, _dict(), _dump(), _list(), _money(), _edits_detail(), _file_title(), last_line() (+7 more)

### Community 83 - "review_loop.py"
Cohesion: 0.09
Nodes (12): Task 4: Wire the Planner, Conversation, PlanningError, ProjectChanged, Purse, usage(), fix_prompt(), _Loop (+4 more)

### Community 84 - "test_check_testfiles.py"
Cohesion: 0.15
Nodes (20): runs_tests(), problems(), test_a_build_or_lint_command_does_not_run_tests(), test_a_command_that_runs_tests_is_known(), test_a_declared_rewrite_and_a_declared_addition_pass(), test_a_file_that_declares_a_test_holds_one(), test_a_file_without_a_test_declaration_holds_none(), test_a_method_called_fit_and_an_old_skip_are_not_new_markers() (+12 more)

### Community 95 - "project_commands.py"
Cohesion: 0.11
Nodes (24): check_command_lists(), check_commands(), check_provenance(), _command(), describe(), empty_commands(), _linked_doc(), _normal() (+16 more)

### Community 98 - "subprocess"
Cohesion: 0.16
Nodes (7): wait_for(), Clock, test_a_process_that_ends_by_itself_is_done(), test_the_stop_file_appearing_ends_the_wait_as_stopped(), test_the_time_limit_still_applies_while_watching(), test_without_a_stop_file_it_is_just_a_wait(), Waiting

### Community 99 - "pathlib"
Cohesion: 0.05
Nodes (23): _by_psutil(), command_line(), _posix_command_line(), _windows_command_line(), kill_tree(), _rest(), run_command(), _since() (+15 more)

### Community 102 - "publisher/thread.js"
Cohesion: 0.29
Nodes (12): add(), clearThread(), createdLinks(), fileChip(), linkItem(), notice(), publisherBubble(), replay() (+4 more)

### Community 104 - "Item"
Cohesion: 0.09
Nodes (24): mask_secrets(), feed(), Item, _safe(), shorten(), stable_index(), _clean(), stage_report() (+16 more)

### Community 105 - "settled"
Cohesion: 0.14
Nodes (24): ask(), clear_request(), _path(), pending(), reason_of(), request_path(), settle(), settled() (+16 more)

### Community 106 - "test_interrupted.py"
Cohesion: 0.11
Nodes (23): clear_stale_lock(), _log(), notice(), reap_orphan(), unfinished_keys(), agent_record_path(), died_in_the_middle(), newest() (+15 more)

### Community 107 - "sources.py"
Cohesion: 0.13
Nodes (18): attempt_items(), available(), _checked(), FeedError, _path(), story_log_items(), test_a_build_attempt_has_no_documentation_tabs(), test_the_docs_report_has_what_was_written_and_what_was_refused() (+10 more)

### Community 108 - "tester_run.py"
Cohesion: 0.07
Nodes (18): AgentReply, _added(), ask_for_report(), Asked, _spent(), _sum(), usage_of(), agent_events_path() (+10 more)

### Community 109 - "agent_reports.py"
Cohesion: 0.07
Nodes (51): Task 4: Read the new report fields, BlockedTest, _declarations(), _entries(), extract_json(), _judgements(), _number(), parse_reviewer() (+43 more)

### Community 110 - "git"
Cohesion: 0.07
Nodes (37): measure_attempt(), verify_lines(), commit_message(), commit_staged(), stage_paths(), staged_diff(), current_branch(), task() (+29 more)

### Community 111 - "judge_run.py"
Cohesion: 0.08
Nodes (23): Task 7: The judge and the Reviewer, Baseline, read_baseline(), attempt_paths(), commit_attempt(), diff_for_review(), add_review(), build_findings() (+15 more)

### Community 112 - "test_agent_prompts.py"
Cohesion: 0.13
Nodes (18): changed_tests_text(), _how(), reviewer_prompt(), _tail(), _verify_lines(), _bullets(), check_lines(), tester_prompt() (+10 more)

### Community 113 - "git.py"
Cohesion: 0.11
Nodes (26): changed_files(), _foreign_branches(), _foreign_worktrees(), GitError, _is_ours(), repository_root(), run_git(), validate_base_ref() (+18 more)

### Community 114 - "planning/planning.js"
Cohesion: 0.38
Nodes (13): card(), check(), epicShown(), hit(), init(), load(), notice(), plan() (+5 more)

### Community 115 - "test_stream_events.py"
Cohesion: 0.21
Nodes (15): AgentStopped, test_a_stop_asked_before_the_start_means_the_agent_is_never_started(), test_a_stop_during_the_run_kills_the_agent_and_says_it_was_stopped(), test_a_stop_file_that_never_appears_changes_nothing(), events_path(), FakeProcess, lines(), run() (+7 more)

### Community 116 - "wanted"
Cohesion: 0.17
Nodes (20): go(), interrupted(), stopped(), test_a_cancelled_task_is_final(), test_a_continue_whose_worktree_is_gone_is_refused_and_keeps_the_stop(), test_a_merged_task_is_done(), test_a_run_whose_budget_is_used_up_is_refused(), test_a_task_of_a_running_loop_that_nobody_stopped_is_running() (+12 more)

### Community 117 - "project"
Cohesion: 0.09
Nodes (57): catch_up(), run_story(), test_a_story_loop_beats_for_as_long_as_it_runs(), test_a_board_that_missed_the_whole_run_is_caught_up_from_the_report(), test_a_run_without_a_report_is_refused(), test_the_command_exits_1_with_the_reason(), test_without_jira_set_up_it_says_so(), board() (+49 more)

### Community 118 - "run_task"
Cohesion: 0.13
Nodes (26): unsettle(), run_task(), look(), TaskResult, attempts(), _steps(), stop_at(), test_a_continue_that_is_stopped_again_resumes_from_the_same_place() (+18 more)

### Community 119 - "decide.py"
Cohesion: 0.11
Nodes (35): _build_problems(), _clip(), _criterion(), decide(), Decision, Findings, notes(), problems() (+27 more)

### Community 120 - "test_context_evidence.py"
Cohesion: 0.13
Nodes (42): action(), cited(), criterion(), entry(), report(), task(), problems(), test_a_complete_report_has_no_problem() (+34 more)

### Community 121 - "db/__init__.py"
Cohesion: 0.07
Nodes (21): get_engine(), make_engine(), session_factory(), init_db(), add_missing_columns(), UpgradeError, facts(), kind() (+13 more)

### Community 122 - "builder_run.py"
Cohesion: 0.09
Nodes (22): profile_for(), role_settings(), limits(), reviewer_request(), tester_request(), _ask_builder(), _feedback(), _limits() (+14 more)

### Community 123 - "test_run_control_api.py"
Cohesion: 0.15
Nodes (15): Launcher, Processes, start(), story_lines(), test_a_finished_run_is_not_started_again(), test_a_paused_run_is_continued_not_started(), test_a_run_that_is_not_in_the_project_is_not_found(), test_a_run_that_stopped_or_was_interrupted_is_continued_not_started() (+7 more)

### Community 124 - "team_project"
Cohesion: 0.16
Nodes (30): format_tester(), _names(), team_project(), agent_rows(), removing(), rewriting(), run(), run_none() (+22 more)

### Community 125 - "Fields"
Cohesion: 0.17
Nodes (10): Task 2: Report shape and coverage (checks 1-6), _action(), _criterion(), Fields, normal_path(), parse_report(), _task(), checked_responses() (+2 more)

### Community 126 - "go"
Cohesion: 0.12
Nodes (23): go(), interrupted(), Launcher, Processes, stopped(), test_a_cancelled_task_is_final(), test_a_continue_whose_worktree_is_gone_is_refused_and_keeps_the_stop(), test_a_merged_task_is_done() (+15 more)

### Community 127 - "runs.py"
Cohesion: 0.12
Nodes (13): new_run_id(), project_folder(), RunIdError, validate_run_id(), test_a_run_folder_is_inside_the_projects_brigade_folder(), test_a_run_id_is_the_story_key_the_date_and_4_hex_characters(), test_a_run_id_needs_a_real_story_key(), test_a_used_id_is_made_again() (+5 more)

### Community 128 - "agent_items"
Cohesion: 0.27
Nodes (17): agent_items(), test_a_call_without_a_result_yet_is_pending(), test_a_failed_result_is_an_error_and_a_refused_one_is_blocked(), test_a_failed_run_is_an_error(), test_a_missing_file_has_no_items(), test_a_rate_limit_warning_and_a_block_are_shown(), test_a_time_inside_the_event_wins_over_the_times_file(), test_a_tool_call_is_paired_with_its_result_and_shows_the_path_inside_the_worktree() (+9 more)

### Community 129 - "test_chat.py"
Cohesion: 0.26
Nodes (14): FakeRunner, jira(), make_chat(), plan_reply(), test_a_checked_plan_is_returned_without_its_block(), test_a_failed_run_is_raised(), test_a_fix_reply_without_a_plan_block_is_reported(), test_a_later_message_resumes_the_given_session() (+6 more)

### Community 130 - "orchestrator_items"
Cohesion: 0.25
Nodes (20): _make(), orchestrator_items(), story_items(), step(), test_a_builder_that_failed_shows_its_error(), test_a_finish_whose_start_is_missing_is_shown_with_its_outcome(), test_a_judge_that_did_not_finish_the_task_is_an_error(), test_a_line_that_is_not_a_step_is_skipped() (+12 more)

### Community 131 - "testfiles.py"
Cohesion: 0.11
Nodes (15): normalize(), under(), holds_a_test(), is_test_path(), listed_test_paths(), named_test_problems(), _names(), removal_problem() (+7 more)

### Community 132 - "plan_order.py"
Cohesion: 0.14
Nodes (20): _ancestors(), visit(), _check_dependencies(), check_order(), _enforce_parallel_safety(), _normalized_files(), overlapping_tasks(), _reject_cycles() (+12 more)

### Community 133 - "planner_session.py"
Cohesion: 0.13
Nodes (10): checked_answer(), planner_request(), read_only_rules(), _cut(), jira_tasks(), path_rule(), secret_rules(), test_jira_fields_are_copied_in_jira_order() (+2 more)

### Community 134 - "write_json_atomic"
Cohesion: 0.09
Nodes (25): remove_file(), _when_free(), write_json_atomic(), _path(), release(), spent(), wanted(), busy() (+17 more)

### Community 135 - "launch.py"
Cohesion: 0.07
Nodes (42): utc_now(), is_loop_process(), Launch, launch_loop(), _lock_pid(), loop_alive(), loop_command(), read_launch() (+34 more)

### Community 136 - ".run"
Cohesion: 0.19
Nodes (6): claude_settings(), parse_reply(), _reply(), stop_reason(), _table(), test_settings_allow_each_line_under_each_shell_and_deny_the_rest()

### Community 137 - "test_task_limit.py"
Cohesion: 0.17
Nodes (20): newest_attempt(), agent_rows(), LimitRunner, newest(), stop_at(), test_a_builder_that_runs_out_of_turns_stops_its_task_instead_of_failing_it(), test_a_cancel_asked_before_the_limit_is_not_turned_into_a_stop(), test_a_limit_hit_in_the_second_asking_of_an_agent_stops_it_too() (+12 more)

### Community 138 - "story_plan.py"
Cohesion: 0.22
Nodes (10): WorkItem, _answers(), _dependencies(), _doc_target(), _inside(), _jira_dependencies(), _jira_reason(), _merge_one() (+2 more)

### Community 139 - "FakeJira"
Cohesion: 0.10
Nodes (13): move_to(), NoPath, _to(), world(), board(), test_a_direct_transition_moves_the_issue(), test_labels_are_added_and_removed_in_one_call(), test_no_way_to_the_target_is_an_error_and_the_issue_is_put_back() (+5 more)

### Community 140 - "agent_definitions"
Cohesion: 0.17
Nodes (7): agent_definitions(), AgentFileError, split_agent_file(), test_a_bad_file_is_refused(), test_a_missing_file_is_refused(), test_header_and_body_are_split(), test_the_definition_is_what_claude_code_takes()

### Community 141 - "Tester Fixes Faulty Tests Implementation Plan"
Cohesion: 0.50
Nodes (3): After the plan (a person decides), Global Constraints, Tester Fixes Faulty Tests Implementation Plan

### Community 142 - "story_loop.py"
Cohesion: 0.10
Nodes (14): BackgroundSync, make_sync(), StorySync, StoryResult, TaskOutcome, write_story_report(), result(), SlowSync (+6 more)

### Community 143 - "uploads.py"
Cohesion: 0.21
Nodes (11): chat_folder(), find(), list_files(), safe_name(), save(), stored_names(), StoredFile, test_a_name_that_is_not_a_stored_name_is_not_saved() (+3 more)

### Community 144 - "stages/__init__.py"
Cohesion: 0.11
Nodes (18): make_client(), test_a_run_that_is_not_in_the_project_is_not_found(), test_a_source_key_or_number_that_cannot_exist_is_refused(), test_a_task_that_has_not_started_is_waiting_with_no_attempts(), test_an_agents_stream_is_shown_masked_and_cut_and_whole_only_when_asked(), test_progress_lists_every_task_with_its_attempts_agents_cost_and_merge(), world(), write_builder_stream() (+10 more)

### Community 145 - "main"
Cohesion: 0.27
Nodes (17): main(), parser(), test_a_builder_that_stops_with_an_error_exits_with_2(), test_a_failed_line_exits_with_2_and_says_which(), test_a_refusal_exits_with_1_and_the_reason(), test_build_prints_the_attempt_and_writes_its_report(), test_loop_runs_the_story_like_story_does(), test_loop_says_so_when_the_baseline_was_already_failing() (+9 more)

### Community 146 - "check_run.py"
Cohesion: 0.14
Nodes (18): CheckReport, check_rows(), format_checks(), _names(), write_check_report(), check_attempt(), _task(), build() (+10 more)

### Community 147 - "publisher/publisher.js"
Cohesion: 0.44
Nodes (12): autoGrow(), confirm(), init(), loadChats(), newChat(), openChat(), reportProblems(), send() (+4 more)

### Community 148 - "db/models.py"
Cohesion: 0.07
Nodes (39): AgentRun, Attempt, Base, BudgetReservation, ChatSession, Check, Merge, SubTask (+31 more)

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

### Community 154 - "builder_run.py"
Cohesion: 0.08
Nodes (20): open_attempt(), OpenAttempt, reopen_rows(), resume_note(), resume_ready(), build_attempt(), _row(), _start_rows() (+12 more)

### Community 155 - "orch-model.js"
Cohesion: 0.25
Nodes (6): cancelRule(), continueRule(), newest(), rules(), stopRule(), taskWord()

### Community 156 - "claude_md_check.py"
Cohesion: 0.36
Nodes (6): check_project(), _claude_md(), _docs(), Finding, section_headings(), _sections()

### Community 157 - "context_evidence.py"
Cohesion: 0.12
Nodes (18): _action_problems(), coverage_problems(), _criteria_problems(), planned_files(), _uncovered(), _all_cited(), _blocks(), check_context_report() (+10 more)

### Community 158 - "test_continue_all_restart.py"
Cohesion: 0.23
Nodes (9): post(), test_a_run_whose_loop_is_alive_is_not_restarted(), test_a_used_up_budget_refuses_the_restart(), test_with_a_retry_left_a_new_loop_is_started_to_retry_it(), test_with_no_retry_left_it_says_why_and_starts_nothing(), world(), Launcher, Processes (+1 more)

### Community 159 - "builder_test_edits"
Cohesion: 0.17
Nodes (8): Task 1: Pure rules for existing tests, builder_test_edits(), change_problems(), is_guarded_test(), test_documentation_in_a_test_folder_is_not_a_guarded_test(), test_only_an_allowed_removal_may_lose_tests_and_a_skip_never_passes(), check(), test_the_builder_may_not_change_a_test_or_create_one()

### Community 160 - "Design: the Planner reports what it read and reuses, and Brigade checks it (plan B)"
Cohesion: 0.15
Nodes (12): Anti-goals, Approaches, Constraints, Design: the Planner reports what it read and reuses, and Brigade checks it (plan B), Done when, Goals, Known limits, Left to the builder (+4 more)

### Community 161 - "builder.md"
Cohesion: 0.33
Nodes (5): Overview, What to do, What you must not do, Where you work, Your answer

### Community 162 - "reviewer.md"
Cohesion: 0.33
Nodes (5): Overview, What to do, What you must not do, Where you work, Your answer

### Community 163 - "builder_setup.py"
Cohesion: 0.20
Nodes (3): lifespan(), list_projects(), sync_env_project()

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
Nodes (15): taken(), run_directory(), look(), agent_file_of(), guard(), settle_task(), settle_waiting(), stop_file_of() (+7 more)

### Community 180 - "Tasks"
Cohesion: 0.13
Nodes (13): Global Constraints, Planner and Plan Reviewer Implementation Plan, Review Focus, Task 1: Uncut input, numbered criteria, Task 3: Evidence and reads (checks 7-9), Task 5: Plan Reviewer and loop, Task 6: Totals, Task 7: Text view (+5 more)

### Community 181 - "shared/plan-tree.js"
Cohesion: 0.42
Nodes (7): badge(), details(), el(), gist(), icon(), keyLabel(), render()

### Community 182 - "context_view.py"
Cohesion: 0.28
Nodes (10): _action_lines(), _coverage_lines(), header_lines(), _label(), _named(), open_count(), _review_lines(), _suggested() (+2 more)

### Community 183 - "planning_tree.py"
Cohesion: 0.36
Nodes (4): build_tree(), EpicNode, StoryNode, TreeView

### Community 184 - "test_tester_place.py"
Cohesion: 0.26
Nodes (8): Place, test_a_missing_or_unreadable_file_holds_no_test(), test_a_project_without_any_test_file_says_so(), test_a_script_in_a_test_folder_is_named_like_a_test_but_is_not_one(), test_a_test_the_task_lists_is_a_place_without_reading_anything(), test_one_real_test_among_empty_ones_is_a_place(), test_the_reason_names_only_the_first_files(), write()

### Community 185 - "orchestrator/orch-overview.js"
Cohesion: 0.47
Nodes (9): drawChart(), drawTable(), go(), init(), open(), paint(), read(), say() (+1 more)

### Community 186 - "test_changed_tests.py"
Cohesion: 0.24
Nodes (16): changed_paths(), _status_paths(), measured(), repo_with(), test_a_declaration_for_a_file_that_did_not_change_is_a_violation(), test_a_deleted_test_is_a_violation_even_when_declared(), test_a_file_someone_else_rewrote_is_not_the_testers_change(), test_a_path_with_brackets_and_spaces_is_read_literally() (+8 more)

### Community 187 - "stages/__main__.py"
Cohesion: 0.06
Nodes (46): BuildResult, format_build(), _money(), write_build_report(), is_prepared(), LoopRun, LoopStartError, start_loop() (+38 more)

### Community 188 - "orch-overview.js"
Cohesion: 0.47
Nodes (9): drawChart(), drawTable(), go(), init(), open(), paint(), read(), say() (+1 more)

### Community 189 - "test_agent_record.py"
Cohesion: 0.15
Nodes (12): AgentRecord, read_record(), recorded(), _request(), test_a_damaged_or_foreign_note_reads_as_none(), test_the_note_exists_only_while_the_block_runs(), test_the_note_goes_even_when_the_block_fails(), test_the_note_is_cleared_when_the_agent_is_killed_for_taking_too_long() (+4 more)

### Community 190 - "plan-report.js"
Cohesion: 0.47
Nodes (8): actions(), banner(), coverage(), details(), openCount(), overview(), reviewerRows(), task()

### Community 191 - "orch-chart.js"
Cohesion: 0.27
Nodes (13): ADR-0003, bars(), grid(), legend(), render(), svg(), tip(), bars() (+5 more)

### Community 192 - "AgentLimit"
Cohesion: 0.19
Nodes (11): AgentError, AgentLimit, asked(), hit(), test_a_limit_in_a_stream_keeps_what_it_spent(), test_a_limit_is_still_an_agent_error_for_every_caller_that_catches_one(), test_any_other_failure_is_not_a_limit(), test_running_out_of_time_in_a_stream_is_a_limit_too() (+3 more)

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

### Community 214 - "api/run_control.py"
Cohesion: 0.08
Nodes (26): cancel_task(), continue_run(), continue_task(), continuing(), service(), start(), stop_all(), stop_task() (+18 more)

### Community 215 - "planning/plan-view.js"
Cohesion: 0.46
Nodes (7): budgetLines(), commandRows(), header(), links(), metrics(), notes(), render()

### Community 216 - "test_attempt_log.py"
Cohesion: 0.48
Nodes (6): steps(), test_a_failed_attempt_says_why_in_its_log(), test_a_log_that_cannot_be_written_never_stops_the_task(), test_a_step_is_one_json_line_with_the_time_and_its_facts(), test_a_task_logs_each_stage_and_hands_each_agent_its_event_file(), test_the_steps_say_what_happened()

### Community 218 - "test_stage_report_api.py"
Cohesion: 0.23
Nodes (10): report(), test_a_damaged_report_counts_as_not_written(), test_a_run_that_does_not_exist_is_not_found(), test_a_secret_in_a_report_is_masked_before_it_leaves(), test_a_stage_key_or_number_that_cannot_exist_is_refused(), test_a_stage_that_has_not_written_yet_says_so_instead_of_failing(), test_nothing_the_page_does_not_need_is_sent(), test_the_builder_box_has_what_changed_what_it_said_and_what_it_cost() (+2 more)

### Community 219 - "json_lines"
Cohesion: 0.29
Nodes (5): json_lines(), read_lines(), test_a_missing_file_has_no_lines(), test_lines_keep_their_line_numbers_when_one_is_bad(), test_undecodable_bytes_do_not_stop_reading()

### Community 224 - "feed/orch-diff.js"
Cohesion: 0.52
Nodes (6): compare(), line(), mark(), pairs(), parse(), render()

### Community 225 - "test_heartbeat.py"
Cohesion: 0.24
Nodes (4): beating(), fresh(), test_a_beat_that_stopped_is_not_fresh(), test_a_loop_beats_while_it_runs_and_the_file_goes_when_it_ends()

### Community 226 - "FakeClaude"
Cohesion: 0.13
Nodes (6): AgentRequest, read_events(), _text(), FakeClaude, PlanningClaude, test_a_run_without_an_events_file_is_unchanged()

### Community 227 - "planning/story-card.js"
Cohesion: 0.52
Nodes (6): badge(), button(), panel(), render(), runLine(), viewButton()

### Community 228 - "builder_prompt"
Cohesion: 0.26
Nodes (8): builder_prompt(), _cut(), _list(), full_task(), test_feedback_comes_first_and_missing_parts_are_said_so(), test_long_text_is_cut(), test_the_builder_is_given_no_command_that_runs_tests(), test_the_prompt_holds_only_this_task_in_the_right_order()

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

### Community 255 - "protected"
Cohesion: 0.17
Nodes (9): extra_files(), is_secret_file(), protected(), test_a_file_is_under_a_listed_file_or_folder(), test_a_guide_the_task_lists_is_allowed_but_a_secret_never_is(), test_a_task_with_no_files_has_no_extra_files(), test_env_files_are_secret_but_their_templates_are_not(), test_extra_files_are_those_outside_the_task_files() (+1 more)

### Community 262 - "test_session_cost.py"
Cohesion: 0.27
Nodes (7): FakeProcess, result(), run(), test_a_resumed_run_cut_short_by_a_limit_reports_only_what_it_added(), test_a_total_that_covers_only_its_own_run_is_not_reduced(), test_another_session_in_the_same_file_is_not_subtracted(), test_each_resumed_run_costs_only_what_it_added_to_the_session()

### Community 263 - "session_cost.py"
Cohesion: 0.24
Nodes (4): earlier_result(), _own_output(), run_cost(), _session_output()

### Community 265 - "readiness.py"
Cohesion: 0.11
Nodes (13): Check, plural(), StoryCheck, check_checkout(), check_project_files(), format_checks(), main(), run_checks() (+5 more)

## Knowledge Gaps
- **49 isolated node(s):** `agent-brigade`, `Planner JSON plan answer`, `Re-plan flow`, `Publisher plan block`, `Agent Brigade .claude/CLAUDE.md (graphify trigger)` (+44 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1409 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **79 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Settings` connect `Settings` to `test_chat.py`, `StoryRun`, `test_mirror.py`, `services/overview.py`, `readiness.py`, `FakeJira`, `test_transcript.py`, `JiraClient`, `story_loop.py`, `reset.py`, `pytest`, `doc_task_run.py`, `check_run.py`, `db/models.py`, `services/publisher.py`, `client.py`, `ContinueService`, `test_cli.py`, `task_run.py`, `builder_run.py`, `test_readiness.py`, `test_publisher_api.py`, `test_settings.py`, `create_app`, `builder_setup.py`, `test_jira_sync.py`, `plan_story`, `test_doc_task_run.py`, `_Loop`, `stages/__main__.py`, `merge_run.py`, `api/run_control.py`, `.__init__`, `pathlib`, `tester_run.py`, `judge_run.py`, `project`, `run_task`, `builder_run.py`?**
  _High betweenness centrality (0.051) - this node is a cross-community bridge._
- **Are the 104 inferred relationships involving `get_session()` (e.g. with `lifespan()` and `.overview()`) actually correct?**
  _`get_session()` has 104 INFERRED edges - model-reasoned connections that need verification._
- **What connects `agent-brigade`, `Planner JSON plan answer`, `Re-plan flow` to the rest of the system?**
  _49 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `profiles.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0609009009009009 - nodes in this community are weakly interconnected._
- **Why does `get_session()` connect `test_tracker_items.py` to `StoryRun`, `services/overview.py`, `test_task_limit.py`, `main.py`, `story_loop.py`, `reset.py`, `facts.py`, `doc_task_run.py`, `check_run.py`, `db/models.py`, `services/publisher.py`, `test_planning_api.py`, `ContinueService`, `builder_run.py`, `test_continue_all_restart.py`, `builder_setup.py`, `test_jira_sync.py`, `TeamRunner`, `test_documenter_run.py`, `test_interrupt.py`, `FakeRunner`, `attempt_rows.py`, `test_doc_task_run.py`, `run_directory`, `Settings`, `_Loop`, `planning_tree.py`, `stages/__main__.py`, `StoryRun`, `merge_run.py`, `api/run_control.py`, `test_interrupted.py`, `tester_run.py`, `judge_run.py`, `wanted`, `project`, `run_task`, `db/__init__.py`, `test_run_control_api.py`, `team_project`, `go`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Are the 44 inferred relationships involving `Settings` (e.g. with `ProgressService` and `PublisherService`) actually correct?**
  _`Settings` has 44 INFERRED edges - model-reasoned connections that need verification._
- **Should `read_story` be split into smaller, more focused modules?**
  _Cohesion score 0.09065679925994449 - nodes in this community are weakly interconnected._