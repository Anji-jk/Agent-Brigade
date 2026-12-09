"""The checks before a story is planned: is the story ready, and is the project?

Ported from Agent Lab (execution/story_check.py). Each check says ok, FAIL, a warning or
skipped, with what to fix. A failure stops planning, since the plan and the money spent on it
would be wasted; a warning only reports something that helps when filled in.

Story     it has sub-tasks and some are open; each open one has acceptance criteria; its text
          does not forbid the work; the tracker's blocked-by links between the sub-tasks do not loop
Checkout  the base branch exists; the checkout has no uncommitted changes and is on that
          branch, so the plan matches what the build starts from
Project   CLAUDE.md has its structure, commands and rules; the docs folder exists (warnings)
Tracker   the tracker's setup check (core.trackers.contract.SetupReport) when one is given: each
          missing thing fails with its fix, each thing that cannot be told warns
The project's own test, lint and build commands are not run here: they come from its CLAUDE.md
with the plan, and the build runs them once on the untouched story branch before any agent starts.

Nothing here writes anything or starts an agent. It only reads the tracker and Git.

python -m pipeline.planning.ready.readiness SMT-12
"""

import argparse
import sys

from core.project_settings import ProjectError, command_settings
from core.settings import Settings, get_settings
from core.trackers.contract import SetupReport
from core.trackers.errors import TrackerError
from core.trackers.factory import tracker_for
from core.trackers.models import Story
from pipeline.planning.ready.check_model import (
    FAILED,
    GROUPS,
    LABELS,
    OK,
    SKIPPED,
    WARNING,
    Check,
    StoryCheck,
    plural,
)
from pipeline.planning.ready.folder_checks import check_checkout, check_project_files
from pipeline.planning.ready.story_checks import check_story

# The checks live in check_model, story_checks and folder_checks; they are named here too,
# because this is the module the rest of the code (and python -m) uses.
__all__ = [
    "FAILED",
    "OK",
    "SKIPPED",
    "WARNING",
    "Check",
    "StoryCheck",
    "check_checkout",
    "check_project_files",
    "check_story",
    "check_tracker",
    "format_checks",
    "main",
    "run_checks",
]


def check_tracker(setup: SetupReport) -> list[Check]:
    """The setup report's missing things (FAIL) and unknowns (warnings); one ok line if none."""
    found = [
        Check(
            "Tracker",
            FAILED if check.ok is False else WARNING,
            check.what,
            " ".join(part for part in (check.fix, check.url) if part),
        )
        for check in setup.checks
        if check.ok is not True
    ]
    return found or [Check("Tracker", OK, f"The {setup.tracker} tracker is set up")]


def run_checks(story: Story, settings: Settings, setup: SetupReport | None = None) -> StoryCheck:
    """All the checks, in order; the tracker's only when its `setup` report is given."""
    checks = check_story(story)
    folder = settings.project_path
    if folder is None:
        checks.append(
            Check(
                "Checkout",
                FAILED,
                "A project folder is set",
                "Set the folder on the Projects page.",
            )
        )
    else:
        checks += check_checkout(folder, settings.base_branch)
        checks += check_project_files(folder, settings.docs_dir)
    if setup is not None:
        checks += check_tracker(setup)
    return StoryCheck(story.story.key, tuple(checks))


def format_checks(result: StoryCheck) -> str:
    lines = [f"Checks before planning {result.story_key}"]
    for group in GROUPS:
        mine = [check for check in result.checks if check.group == group]
        if not mine:
            continue
        lines.append(f"\n{group}")
        for check in mine:
            inline = check.detail and check.status == OK
            lines.append(
                f"  {LABELS[check.status]:<4} {check.what}"
                + (f"  ({check.detail})" if inline else "")
            )
            if check.detail and not inline:
                lines.append(f"       {check.detail}")
    lines.append("")
    failed, warnings = len(result.failed), len(result.warnings)
    lines.append(
        f"{plural(failed, 'check')} failed; nothing was planned. "
        "Fix the lines marked FAIL and check again."
        if failed
        else "Ready to plan."
    )
    if warnings:
        lines.append(
            f"{plural(warnings, 'warning')} (--): they stop nothing; "
            "filling them in helps the agents."
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m pipeline.planning.ready.readiness")
    parser.add_argument("story", help="the story's key, such as SMT-12")
    args = parser.parse_args(argv)
    try:
        settings = command_settings(get_settings(), issue_key=args.story)
        tracker = tracker_for(settings)
        try:
            story = tracker.read_story(args.story)
            setup = tracker.check_setup()
        finally:
            tracker.close()
    except (TrackerError, ProjectError) as exc:
        print(f"Could not read {args.story}: {exc}", file=sys.stderr)
        return 1
    result = run_checks(story, settings, setup)
    print(format_checks(result))
    return 0 if result.ready else 2


if __name__ == "__main__":
    raise SystemExit(main())
