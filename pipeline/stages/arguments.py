"""The commands and arguments of `python -m pipeline.stages`; __main__.py says what each does."""

import argparse


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(prog="python -m pipeline.stages")
    commands = top.add_subparsers(dest="command", required=True)
    commands.add_parser("prepare", help="branch, worktree, setup and baseline").add_argument(
        "run_id"
    )
    attempt = commands.add_parser("attempt", help="a fresh worktree for one sub-task attempt")
    attempt.add_argument("run_id")
    attempt.add_argument("key", help="the sub-task's Jira key, such as SMT-62")
    attempt.add_argument("--number", type=int, default=1, help="attempt number, from 1")
    build = commands.add_parser("build", help="one Builder run for one sub-task")
    build.add_argument("run_id")
    build.add_argument("key", help="the sub-task's Jira key, such as SMT-64")
    build.add_argument("--number", type=int, default=1, help="attempt number, from 1")
    check = commands.add_parser("check", help="measure a built attempt and run its Verify lines")
    check.add_argument("run_id")
    check.add_argument("key", help="the sub-task's Jira key, such as SMT-62")
    check.add_argument("--number", type=int, default=1, help="attempt number, from 1")
    for name, text in (
        ("test", "the Tester writes tests, then the Verify lines run again"),
        ("judge", "the Reviewer, the decision and the commit"),
        ("task", "build, check, test and judge one sub-task"),
    ):
        stage = commands.add_parser(name, help=text)
        stage.add_argument("run_id")
        stage.add_argument("key", help="the sub-task's Jira key, such as SMT-62")
        stage.add_argument("--number", type=int, default=1, help="attempt number, from 1")
    for name, text in (
        ("ready", "may this sub-task start now?"),
        ("retry", "the next attempt of a Failed sub-task, with the feedback"),
    ):
        stage = commands.add_parser(name, help=text)
        stage.add_argument("run_id")
        stage.add_argument("key", help="the sub-task's Jira key, such as SMT-62")
    merge = commands.add_parser("merge", help="merge a Done attempt into the story branch")
    merge.add_argument("run_id")
    merge.add_argument("key", help="the sub-task's Jira key, such as SMT-62")
    merge.add_argument("--number", type=int, default=None, help="attempt number (default newest)")
    commands.add_parser("jira-mirror", help="make Jira match a finished run").add_argument("run_id")
    commands.add_parser("story", help="build and merge every task of the story").add_argument(
        "run_id"
    )
    commands.add_parser("loop", help="prepare if needed, then the story loop").add_argument(
        "run_id"
    )
    commands.add_parser("reset", help="forget the builds of the run, keep its plan").add_argument(
        "run_id"
    )
    commands.add_parser("rows", help="the database rows the builds wrote").add_argument("run_id")
    clean = commands.add_parser("clean", help="remove the run's worktrees; branches stay")
    clean.add_argument("run_id")
    clean.add_argument("--discard", action="store_true", help="also drop uncommitted changes")
    return top
