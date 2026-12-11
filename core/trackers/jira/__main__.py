"""Jira from the command line:

python -m core.trackers.jira              check the connection and list the epics (read-only)
python -m core.trackers.jira story KEY    read one story with its sub-tasks (read-only)
python -m core.trackers.jira sync         copy a project's board into tracker_items

A story is read with the space of its project. With several projects, check and sync need
BRIGADE_PROJECT_ID (the number of the project).
"""

import argparse
import sys

from core.db import get_session, init_db, make_engine
from core.project_settings import (
    NO_PROJECT,
    ProjectError,
    command_settings,
    find_project,
    seed_env_project,
    settings_for,
)
from core.settings import Settings, get_settings
from core.trackers.errors import TrackerError
from core.trackers.jira.client import JiraClient
from core.trackers.jira.story import read_story
from core.trackers.jira.sync import board_items
from core.trackers.keys import format_story
from core.trackers.sync import SyncError, sync_board


def check(client: JiraClient, settings: Settings) -> list[str]:
    me = client.myself()
    lines = [f"Connected to {client.site_url} as {me.get('displayName', '?')}"]
    key = settings.jira_project_key
    if not key:
        return [*lines, "This project has no Jira key: no space to read."]
    project = client.project(key)
    lines.append(f"Space {project.get('key')}: {project.get('name')}")
    epics = client.epics(key)
    lines.append(f"Epics ({len(epics)}):")
    lines += [f"  {e.key}  {e.summary}  [{e.status or '-'}]" for e in epics]
    return lines


def story(client: JiraClient, settings: Settings, key: str) -> list[str]:
    own = command_settings(settings, issue_key=key)
    return [
        format_story(read_story(client, key, own.jira_project_key or None, own.jira_status_done))
    ]


def synced_project(settings: Settings) -> Settings:
    """The settings of the project check and sync read: BRIGADE_PROJECT_ID's, or the only one's."""
    engine = init_db(make_engine(settings.db_path))
    try:
        with get_session(engine) as session:
            seed_env_project(session, settings)
            try:
                project = find_project(session, settings, settings.project_id)
            except ProjectError as exc:
                hint = "" if str(exc) == NO_PROJECT else " Set BRIGADE_PROJECT_ID."
                raise SyncError(f"{exc}{hint}") from None
            return settings_for(settings, project)
    finally:
        engine.dispose()


def sync(client: JiraClient, settings: Settings) -> list[str]:
    own = synced_project(settings)
    engine = init_db(make_engine(settings.db_path))
    try:
        with get_session(engine) as session:
            items = board_items(client, own.jira_project_key)
            result = sync_board(session, own.project_id, items, own.jira_project_key)
    finally:
        engine.dispose()
    return [result.describe(), f"Last synced: {result.synced_at:%Y-%m-%d %H:%M} UTC"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m core.trackers.jira")
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("check", help="check the connection and list the epics")
    read = commands.add_parser("story", help="read one story with its sub-tasks")
    read.add_argument("key")
    commands.add_parser("sync", help="copy the space's board into tracker_items")
    args = parser.parse_args(argv)

    settings = get_settings()
    try:
        # each project may be on its own Jira site, so connect with the project's settings
        if args.command == "story":
            own = command_settings(settings, issue_key=args.key)
        else:
            own = synced_project(settings)
        client = JiraClient.from_settings(own)
        try:
            if args.command == "story":
                lines = story(client, settings, args.key)
            elif args.command == "sync":
                lines = sync(client, settings)
            else:
                lines = check(client, own)
        finally:
            client.close()
    except (TrackerError, ProjectError) as exc:
        print(f"Jira {args.command or 'check'} failed: {exc}", file=sys.stderr)
        return 1
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
