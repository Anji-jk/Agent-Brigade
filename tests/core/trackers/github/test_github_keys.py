"""GitHub item keys: the project's key code and the issue number."""

import pytest

from core.trackers.errors import TrackerError
from core.trackers.github.keys import make_key, number_of


def test_make_key_and_number_of_roundtrip():
    assert make_key("SMT", 12) == "SMT-12"
    assert number_of("SMT-12", "SMT") == 12
    assert number_of(make_key("AB2", 7), "AB2") == 7


def test_number_of_reads_a_lower_case_key():
    assert number_of(" smt-3 ", "SMT") == 3


def test_number_of_refuses_another_code():
    with pytest.raises(TrackerError, match="SMT"):
        number_of("ABC-12", "SMT")


@pytest.mark.parametrize("key", ["SMT", "SMT-", "SMT-0", "SMT-x", "", "SMT-1-2"])
def test_number_of_refuses_a_key_that_is_not_one(key):
    with pytest.raises(TrackerError):
        number_of(key, "SMT")
