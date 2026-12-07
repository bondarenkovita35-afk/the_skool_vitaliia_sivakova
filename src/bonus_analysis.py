"""Uppgift 3 (BONUS) - Python + DuckDB.

Tabell 3 shows län/kommun = "Flera kommuner" for applications run in several
kommuner. Tabell 4 lists those kommuner. This script combines the tables and
answers the three bonus questions with SQL.

Run from the repo root:
    python -m src.bonus_analysis
"""

import sys

import duckdb

from src.database import DB_PATH, connect

# ---------------------------------------------------------------------------
# Step 1: combined data - Beslut, Län and Kommun for ALL applications in Tabell 3.
# Applications in one kommun keep their own row; applications in several kommuner
# get one row per kommun from Tabell 4.
# ---------------------------------------------------------------------------
COMBINED_VIEW_SQL = """
-- TODO: CREATE OR REPLACE VIEW ansokningar_kommuner AS ...
"""

# ---------------------------------------------------------------------------
# Step 2: the three questions
# ---------------------------------------------------------------------------
QUESTIONS = {
    "Får ansökningar samma beslut i alla kommuner om de involverar flera kommuner?": """
        -- TODO
    """,
    "Hur många ansökningar omfattar flera kommuner?": """
        -- TODO
    """,
    "Vilken utbildningsanordnare är verksamma i flest kommuner?": """
        -- TODO
    """,
}


def is_todo(sql: str) -> bool:
    """True while a query only contains comments (not written yet)."""
    code = [line for line in sql.splitlines() if line.strip() and not line.strip().startswith("--")]
    return not code


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")

    if not DB_PATH.is_file():
        print("FEL: databasen finns inte. Kör först:  python run_sql.py --build", file=sys.stderr)
        return 1

    try:
        with connect() as con:
            if is_todo(COMBINED_VIEW_SQL):
                print("TODO: skriv COMBINED_VIEW_SQL först.")
                return 0
            con.execute(COMBINED_VIEW_SQL)

            for question, sql in QUESTIONS.items():
                print(f"\n{question}")
                if is_todo(sql):
                    print("  TODO: frågan är inte skriven ännu.")
                    continue
                con.sql(sql).show(max_rows=20, max_width=200)
    except duckdb.Error as error:
        print(f"FEL i SQL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
