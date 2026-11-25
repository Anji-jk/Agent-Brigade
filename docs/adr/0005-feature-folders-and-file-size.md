# 0005 Feature folders and a 250-line file limit

Status: accepted, 25 Nov 2026.

## Decision
Code is grouped into folders by what it does, and no code file is longer than 250 lines.
This covers Python, JavaScript and CSS, tests included. `tests/test_file_size.py` fails any
file over the limit.

## Why
- `pipeline/stages` held 42 flat files, `frontend/js/components` 32, `pipeline/planning` 23.
  Nobody could see which files belong together.
- Nine files were over 250 lines (`claude_runner.py` was 382, `app.css` 914) and mixed several jobs.

## Consequences
- A folder holds about a dozen files at most. A new feature gets its own folder, with matching
  folders in `tests/` (tests mirror the source).
- `-m` entry points stay where they were (`pipeline/stages/__main__.py`,
  `pipeline/planning/__main__.py`, `pipeline/documenting/__main__.py`, `pipeline/publisher/cli.py`,
  `backend/main.py`), so commands and agent files keep working.
- A sub-folder is never named like a module it holds or replaces (`planning/plan/`, not
  `planning/planning/`), so `from pipeline.planning.plan import ...` is never ambiguous.
- No re-export files were left behind: imports name the module that holds the code.
- The frontend has no module system, so `index.html` still loads every script in order;
  moving a script means editing its path there.
