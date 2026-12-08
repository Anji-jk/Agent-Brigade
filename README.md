# Agent Brigade

Multi-agent orchestration platform: Jira stories in, verified code out.

You describe what you want in chat. Brigade turns it into Jira stories, plans one story, and runs
builder, tester and reviewer agents (Claude Code) on your project. It checks their work itself,
merges what passes into one story branch and keeps Jira in step.

This repository holds only the platform. The projects it works on are separate Git repositories,
added on the **Projects** page. One Brigade works on several at once.

## How it works

| Step | What happens | Who decides |
| --- | --- | --- |
| 1. Publish | Chat a requirement or attach a document; the Publisher proposes Jira changes | You press **Confirm** |
| 2. Plan | The Planner plans a Story, the Plan Reviewer challenges it | You press **Approve** |
| 3. Build | For each sub-task: Builder, checks, Tester, checks, Reviewer, in its own Git worktree | Code gives the verdict |
| 4. Merge | Passing work is merged into the branch `agent/<run_id>` and checked again | Code |
| 5. Deliver | You review the story branch and merge it | You |

Brigade does not push, open pull requests or change your base branch.

The full step-by-step description, with every check, failure and recovery, is in
**[docs/workflow.md](docs/workflow.md)**.

## Screens

**Projects**: add a project (folder, base branch, Jira site and key, status names, limits). The page
opens on an empty form; pick a project in the list and press Update Project to change it. Browse
opens this computer's folder window for the Folder field. Every
other page has a project dropdown and shows one project at a time.

**Publisher**: chat a requirement and review the proposed Jira plan.

![Publisher](docs/screens/01-publisher.png)

**Planning**: Epics and Stories synced from Jira.

![Planning stories](docs/screens/02-planning-stories.png)

**Plan**: the plan of one Story, before approval.

![Story plan](docs/screens/03-planning-plan.png)

**Orchestrator**: a run, its tasks and the agents of each task.

![Orchestrator](docs/screens/04-orchestrator.png)

**Overview**: all runs at a glance.

![Orchestrator overview](docs/screens/05-orchestrator-overview.png)

## Requirements

- Python 3.12 or newer
- Git
- [Claude Code](https://code.claude.com/docs) installed and signed in (`claude` on the PATH).
  Agent runs spend your Claude usage.
- A Jira Cloud space and an API token
- A target project: a Git repository whose `CLAUDE.md` describes its structure, rules and the
  commands that set it up and check it. Brigade runs only commands written there (or in a
  Markdown file it names).

## Setup

Windows PowerShell:

```powershell
python -m venv .venv
```

```powershell
.venv\Scripts\Activate.ps1
```

```powershell
python -m pip install -e ".[dev]"
```

```powershell
Copy-Item .env.example .env
```

On macOS or Linux, activate with `source .venv/bin/activate` and copy with `cp`.

Then fill in `.env`. Never commit it.

### Upgrading an existing install

The first start of this version changes the ids in the database (`PRO-1`, `RUN-1` and so on). An
older version cannot read the database afterwards. Brigade keeps a copy first,
`brigade-before-ids.db`, in the data folder. Stop Brigade and any build before that first start. To
go back, stop Brigade and put the copy back as `brigade.db`.

## Settings

`.env` holds the sign-ins, the shared defaults and where things live. Everything about one project
is on the Projects page. The project values in `.env` (key, path, branch, name, repository) are
read once, to create the first project; after that, edit it on the page. The Jira site, status
names, limits and the docs folder in `.env` apply to every project that leaves them empty.

Projects may be on different Jira sites. There is one Jira email and token, so that account must be
able to open every site. A project's site is a Jira Cloud address (`https://name.atlassian.net`),
because the token is sent to it. Two projects cannot have the same Jira key, even on two sites.

| Setting | Meaning | Default |
| --- | --- | --- |
| `JIRA_SITE_URL` | `https://your-site.atlassian.net`, for projects that name no site | |
| `JIRA_EMAIL`, `JIRA_API_TOKEN` | Jira sign-in (secret) | |
| `JIRA_PROJECT_KEY` | Jira space key, for example `SM` | |
| `BRIGADE_PROJECT_PATH` | Full path of the target project | |
| `BRIGADE_BASE_BRANCH` | Branch that stories start from | `main` |
| `BRIGADE_DOCS_DIR` | The project's docs folder | `docs` |
| `BRIGADE_PROJECT_NAME` | Name shown on the page | repository or folder name |
| `BRIGADE_REPOSITORY` | GitHub `owner/name` | empty |
| `JIRA_STATUS_TODO`, `_IN_PROGRESS`, `_IN_REVIEW`, `_DONE`, `_ERROR` | Status names in your space | `To Do`, `In Progress`, `In Review`, `Done`, `Error` |
| `BRIGADE_JIRA_SYNC` | Let builds write statuses, labels and comments | `true` |
| `BRIGADE_DATA_DIR` | Database and uploads | `~/.agent-brigade` |
| `BRIGADE_WORKTREE_ROOT` | Git worktrees, one folder per project. Use a short path on Windows | `<data dir>/worktrees` |
| `BRIGADE_PROJECT_ID` | Command line only: the project `core.trackers.jira sync` works on | the only project |
| `BRIGADE_MAX_RETRIES` | Retries after a failed attempt (0 to 5) | `2` |
| `BRIGADE_MAX_PARALLEL` | Sub-tasks at once (1 to 8) | `3` |
| `BRIGADE_TEST_TIMEOUT` | Seconds one command may take | `1200` |
| `BRIGADE_PUBLISHER_JIRA_READ` | `auto` or `matched_epics` | `auto` |
| `BRIGADE_PUBLISHER_JIRA_MAX_CHARS` | Largest Jira copy sent to the Publisher | `400000` |

Agent models, turns, time and money limits are in
[pipeline/planning/profiles.toml](pipeline/planning/profiles.toml).

## Run

```powershell
python -m uvicorn backend.main:create_app --factory --port 8000
```

Open <http://localhost:8000>. Brigade has no sign-in of its own, so keep it on your machine.

## Using it

0. **Projects:** add each project once. Then choose it in the dropdown of the other pages.
1. **Publisher:** describe the requirement, read the proposal, press Confirm.
2. **Planning:** press Sync from Jira, pick a Story, plan it, read the plan, approve it. The
   target project must be clean and on its base branch.
3. **Orchestrator:** press Start. Watch the tasks; Stop, Continue or Resume when needed.
4. When every task is merged, review `agent/<run_id>` in your project and merge it yourself.
5. Remove the run's worktrees:

```powershell
python -m pipeline.stages clean <run_id>
```

Other commands (single stages, retry, reset, Jira catch-up) are listed in
[docs/workflow.md](docs/workflow.md#18-command-line-and-http-api). Problems that the page cannot
recover from yet are under [Known gaps](docs/workflow.md#17-known-gaps).

## Development

```powershell
python -m pytest -q
```

```powershell
python -m ruff check .
```

```powershell
python -m ruff format --check .
```

Tests replace Jira, GitHub and Claude Code with test doubles. CI is in
[.github/workflows/ci.yml](.github/workflows/ci.yml).

| Folder | Holds |
| --- | --- |
| `.claude/agents/` | The agent definitions: model, tools and prompt |
| `frontend/` | Plain HTML, CSS and JavaScript, no build step |
| `backend/` | FastAPI routes and use cases |
| `pipeline/` | The orchestrator: planning, stages, checks, control, Git |
| `core/` | Settings, database, Jira, locks |
| `tests/` | Tests, mirroring the source |
| `docs/` | Documents and screens |

Imports point down: `core`, then `pipeline`, then `backend`. No code file is longer than 250
lines. The rules for contributors are in [CLAUDE.md](CLAUDE.md).

## Documents

- [docs/workflow.md](docs/workflow.md): what happens at every step
- [docs/technical-document.md](docs/technical-document.md): the design and the reasons
- [docs/database.dbml](docs/database.dbml): the schema (paste into <https://dbdiagram.io/d>)
- [docs/adr/](docs/adr/): decisions and why they were made
