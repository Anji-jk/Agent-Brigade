"""Every test gets a throwaway data folder, so none can open or change the real database.

Some commands and functions open the default database when given none, whatever settings the
test built. The variable is also inherited by any process a test starts.
"""

import pytest

from core.db import get_engine
from core.settings import get_settings


@pytest.fixture(autouse=True)
def throwaway_data_folder(tmp_path_factory, monkeypatch):
    monkeypatch.setenv("BRIGADE_DATA_DIR", str(tmp_path_factory.mktemp("data")))
    get_settings.cache_clear()
    get_engine.cache_clear()
    yield
    get_settings.cache_clear()
    get_engine.cache_clear()
