"""No test may reach the real data folder: opening its database can change it for good."""

from pathlib import Path

from core.db import get_engine
from core.settings import get_settings


def test_the_default_settings_and_database_are_throwaway(tmp_path_factory):
    inside = tmp_path_factory.getbasetemp().resolve()
    assert get_settings().data_dir.resolve().is_relative_to(inside)
    assert Path(get_engine().url.database).resolve().is_relative_to(inside)
