"""Run a SQL script against the project's DuckDB database and print every result.

Usage (from the repo root):
    python run_sql.py sql/00_load_data.sql
    python run_sql.py sql/uppgift_1.sql
"""

import sys
from pathlib import Path

import duckdb

DB_PATH = Path("data/the_skool.duckdb")


def split_statements(sql_text: str) -> list[str]:
    """Split a script on ';' and drop empty / comment-only statements."""
    statements = []
    for chunk in sql_text.split(";"):
        code_lines = [l for l in chunk.splitlines() if l.strip() and not l.strip().startswith("--")]
        if code_lines:
            statements.append(chunk.strip())
    return statements


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)

    script = Path(sys.argv[1])
    with duckdb.connect(str(DB_PATH)) as con:
        for statement in split_statements(script.read_text(encoding="utf-8")):
            result = con.sql(statement)
            if result is not None:  # SELECT-statements return a relation
                print(statement.splitlines()[0][:100])
                result.show(max_rows=60, max_width=200)
                print()


if __name__ == "__main__":
    main()
