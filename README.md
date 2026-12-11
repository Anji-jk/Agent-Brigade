# Agent Brigade

Multi-agent orchestration platform: tracker stories in, verified code out.

You describe what you want in chat. Brigade turns it into stories in your tracker (Jira or GitHub),
plans one story, and runs builder, tester and reviewer agents (Claude Code) on your project. It
checks their work itself, merges what passes into one story branch and keeps the tracker in step.

This repository holds only the platform. The projects it works on are separate Git repositories,
added on the **Projects** page. One Brigade works on several at once.

## How it works

| Step | What happens | Who decides |
| --- | --- | --- |
| 1. Publish | Chat a requirement or attach a document; the Publisher proposes changes to the tracker | You press **Confirm** |
| 2. Plan | The Planner plans a Story, the Plan Reviewer challenges it | You press **Approve** |
| 3. Build | For each sub-task: Builder, checks, Tester, checks, Reviewer, in its own Git worktree | Code gives the verdict |
| 4. Merge | Passing work is merged into the branch `agent/<run_id>` and checked again | Code |
| 5. Deliver | You review the story branch and merge it | You |

Brigade does not push, open pull requests or change your base branch.

The full step-by-step description, with every check, failure and recovery, is in
**[docs/workflow.md](docs/workflow.md)**.

## Screens

**Projects**: add a project (folder, base branch, tracker, key code, status names, limits; for
Jira also the site, for GitHub the repository and Project number). The page
opens on an empty form; pick a project in the list and press Update Project to change it. Browse
opens this computer's folder window for the Folder field. Every
other page has a project dropdown and shows one project at a time.

**Publisher**: chat a requirement and review the proposed plan.

![Publisher](docs/screens/01-publisher.png)

**Planning**: Epics and Stories synced from the tracker.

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
- A tracker for each project: a Jira Cloud space with an API token, or a GitHub repository with
  issue types and a Project board (see [Choosing a tracker](#choosing-a-tracker))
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

`.env` holds only what is the same for every project. Everything about one project (folder, base
branch, docs folder, tracker and its key code, status names, Jira site or GitHub repository and
Project number, retries, tasks at once, command timeout) is on the Projects page.

Projects may be on different Jira sites. There is one Jira email and token, so that account must be
able to open every site. A project's site is a Jira Cloud address (`https://name.atlassian.net`),
because the token is sent to it. Two projects cannot have the same key code, even on two
trackers.

| Setting | Meaning | Default |
| --- | --- | --- |
| `JIRA_EMAIL`, `JIRA_API_TOKEN` | Jira sign-in (secret) | |
| `BRIGADE_GITHUB_TOKEN` | GitHub issue token (secret): fine-grained, limited to the repository, Issues read and write | empty |
| `BRIGADE_GITHUB_PROJECT_TOKEN` | GitHub Project token (secret): a classic token with only the `project` scope. Empty: the issue token is tried | empty |
| `BRIGADE_DATA_DIR` | Database and uploads | `~/.agent-brigade` |
| `BRIGADE_WORKTREE_ROOT` | Git worktrees, one folder per project. Use a short path on Windows | `<data dir>/worktrees` |
| `BRIGADE_PUBLISHER_JIRA_READ` | `auto` or `matched_epics` | `auto` |
| `BRIGADE_PUBLISHER_JIRA_MAX_CHARS` | Largest tracker copy sent to the Publisher | `400000` |

An older `.env` may still hold project values. They keep working: `JIRA_SITE_URL`, the status
names (`JIRA_STATUS_*`), `BRIGADE_JIRA_SYNC`, `BRIGADE_DOCS_DIR`, `BRIGADE_MAX_RETRIES`,
`BRIGADE_MAX_PARALLEL` and `BRIGADE_TEST_TIMEOUT` apply to every project that leaves that field
empty, and `BRIGADE_PROJECT_PATH`, with `JIRA_PROJECT_KEY`, `BRIGADE_BASE_BRANCH` and
`BRIGADE_PROJECT_NAME`, creates the first project when the database has none.

On the command line, `BRIGADE_PROJECT_ID` (the project's number) says which project
`core.trackers.jira check` and `sync` work on when there are several.

Agent models, turns, time and money limits are in
[pipeline/planning/profiles.toml](pipeline/planning/profiles.toml).

## Run

```powershell
python -m uvicorn backend.main:create_app --factory --port 8000
```

Open <http://localhost:8000>. Brigade has no sign-in of its own, so keep it on your machine.

## Choosing a tracker

Each project chooses its tracker on the Projects page: **Jira** or **GitHub**. Publisher, Planning
and the Orchestrator work the same on either. Items keep keys such as `SMT-12`: the project's key
code and the item's number. The key code is one short code per project (for example `SMT`); two
projects cannot share one. After saving a project, press **Check setup**: it only reads, and lists
what is fine and what you must still create, with a link to each place. Brigade never creates
issue types or board columns for you.

**Jira:** the site address, the space key (the key code) and the sign-in in `.env`
(`JIRA_EMAIL`, `JIRA_API_TOKEN`). The five status names default to To Do, In Progress, In Review,
Done and Error and can be changed per project.

**GitHub:** a repository `OWNER/REPO` in a personal account, and these set up once:

1. **Issue types.** Create the types Epic, Story and Sub-task (Bug is optional) at
   <https://github.com/settings/issue-types> (Settings, Planning, Issue types; an account starts
   with only Task, Bug and Feature). Epics hold stories as sub-issues, stories hold
   sub-tasks. An issue with no such type is skipped in lists and refused when asked for by key.
2. **A Project board** (`https://github.com/users/<owner>/projects/<number>`) with a
   single-select field named **Status** that has five options: To Do, In Progress, In Review,
   Done and Error. The board's Project number goes on the Projects page.
3. **Two tokens in `.env`.** `BRIGADE_GITHUB_TOKEN` is a fine-grained token limited to the
   repository, with Issues read and write. `BRIGADE_GITHUB_PROJECT_TOKEN` is a classic token with
   the `project` and `read:user` scopes: `project` because a fine-grained token cannot write to a
   personal account's Project, `read:user` to list the account's issue types. When the second is
   empty, the first is tried.
4. **The Projects page:** choose GitHub, give the repository, the key code and the Project number.

Limits of the GitHub tracker: a story or epic holds at most 100 sub-issues (more is refused, not
cut); without `read:user` the issue types are guessed from the newest 100 issues; the whole board is read on each sync; an issue made before a crash is
found again only among the newest 100 open issues; organisation repositories, Enterprise and
Projects owned by someone else are not supported. Details are in section 12.2 of the
[technical document](docs/technical-document.md).

## Using it

0. **Projects:** add each project once. Then choose it in the dropdown of the other pages.
1. **Publisher:** describe the requirement, read the proposal, press Confirm.
2. **Planning:** press Sync from tracker, pick a Story, plan it, read the plan, approve it. The
   target project must be clean and on its base branch.
3. **Orchestrator:** press Start. Watch the tasks; Stop, Continue or Resume when needed.
4. When every task is merged, review `agent/<run_id>` in your project and merge it yourself.
5. Remove the run's worktrees:

```powershell
python -m pipeline.stages clean <run_id>
```

Other commands (single stages, retry, reset, tracker catch-up) are listed in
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
| `core/` | Settings, database, the Jira and GitHub trackers, locks |
| `tests/` | Tests, mirroring the source |
| `docs/` | Documents and screens |

Imports point down: `core`, then `pipeline`, then `backend`. No code file is longer than 250
lines. The rules for contributors are in [CLAUDE.md](CLAUDE.md).

## Documents

- [docs/workflow.md](docs/workflow.md): what happens at every step
- [docs/technical-document.md](docs/technical-document.md): the design and the reasons
- [docs/database.dbml](docs/database.dbml): the schema (paste into <https://dbdiagram.io/d>)
- [docs/adr/](docs/adr/): decisions and why they were made
