"""Database helpers for The Skool project.

All paths are resolved relative to the repository root, so the code works
no matter which folder it is started from.
"""

from pathlib import Path

import duckdb

REPO_ROOT = Path(__file__).resolve().parent.parent
SQL_DIR = REPO_ROOT / "sql"
RAW_DATA_FILE = REPO_ROOT / "data" / "raw" / "resultat-ansokningsomgang-2025.xlsx"
DB_PATH = REPO_ROOT / "database" / "the_skool.duckdb"

INGESTION_SCRIPT = SQL_DIR / "01_data_ingestion.sql"
DATA_QUALITY_SCRIPT = SQL_DIR / "02_data_quality.sql"


def connect(db_path: Path | str = DB_PATH, read_only: bool = False) -> duckdb.DuckDBPyConnection:
    """Open a DuckDB connection where relative file paths in SQL point to the repo root.

    Pass db_path=":memory:" for a temporary in-memory database (used by the tests).
    """
    if db_path != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path), read_only=read_only)
    # Makes 'data/raw/...' in read_xlsx() resolve from the repo root, not from the current folder.
    con.execute("SET file_search_path = ?", [str(REPO_ROOT)])
    return con


def run_script(con: duckdb.DuckDBPyConnection, script: Path) -> list[tuple[str, duckdb.DuckDBPyRelation | None]]:
    """Run every statement in a SQL file.

    Returns (statement text, result) pairs; result is None for statements
    that do not return rows (CREATE, INSTALL, ...).
    DuckDB's own parser splits the file, so ';' inside strings or comments is safe.
    """
    script = Path(script)
    if not script.is_file():
        raise FileNotFoundError(f"SQL-filen finns inte: {script}")

    results = []
    for statement in duckdb.extract_statements(script.read_text(encoding="utf-8")):
        query = clean_statement(statement.query)
        if statement.type == duckdb.StatementType.SELECT:
            results.append((query, con.sql(query)))
        else:
            con.execute(query)
            results.append((query, None))
    return results


def clean_statement(query: str) -> str:
    """Remove the trailing ';' and any comment lines after it.

    The DuckDB parser attaches comments that follow the last statement to it
    (e.g. '-- TODO' lines). A relation wraps its query in a subquery when it is
    shown, and a ';' inside that subquery is a syntax error.
    """
    lines = query.strip().splitlines()
    while lines and (not lines[-1].strip() or lines[-1].strip().startswith("--")):
        lines.pop()
    return "\n".join(lines).rstrip().rstrip(";")


def build_database(con: duckdb.DuckDBPyConnection) -> None:
    """Load the raw Excel file into the tables 'ansokningar' and 'flera_kommuner'."""
    if not RAW_DATA_FILE.is_file():
        raise FileNotFoundError(
            f"Excelfilen saknas: {RAW_DATA_FILE}\n"
            "Ladda ned den från https://www.myh.se/yrkeshogskolan/resultat-ansokningsomgangar/resultat-for-program"
        )
    run_script(con, INGESTION_SCRIPT)
