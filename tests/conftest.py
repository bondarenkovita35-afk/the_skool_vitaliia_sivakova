import sys
from pathlib import Path

import pytest

# Make "from src..." work when pytest is started from the repo root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.database import build_database, connect  # noqa: E402


@pytest.fixture(scope="session")
def con():
    """A fresh in-memory database built from the raw Excel file.

    The tests never depend on (or change) the local database/the_skool.duckdb.
    """
    connection = connect(":memory:")
    build_database(connection)
    yield connection
    connection.close()
