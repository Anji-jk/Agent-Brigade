"""The command line of the build stages: which commands there are and what they take."""

import pytest

from pipeline.stages.arguments import parser


def test_a_task_command_takes_the_run_the_key_and_a_number_that_defaults_to_one():
    args = parser().parse_args(["task", "run-1", "SMT-62"])
    assert (args.command, args.run_id, args.key, args.number) == ("task", "run-1", "SMT-62", 1)


def test_retry_takes_no_number_and_merge_defaults_to_the_newest():
    assert not hasattr(parser().parse_args(["retry", "run-1", "SMT-62"]), "number")
    assert parser().parse_args(["merge", "run-1", "SMT-62"]).number is None


def test_no_command_is_refused():
    with pytest.raises(SystemExit):
        parser().parse_args([])
