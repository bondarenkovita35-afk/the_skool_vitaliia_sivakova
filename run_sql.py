"""Run SQL scripts against the project's DuckDB database and print every result.

Usage (from the repo root):
    python run_sql.py --build                      # (re)create the database from the Excel file
    python run_sql.py sql/02_data_quality.sql      # run one script
    python run_sql.py sql/03_uppgift_1_eda.sql
"""

import argparse
import sys

import duckdb

from src.database import build_database, connect, run_script

# Windows terminals default to cp1252, which cannot print the table borders or å/ä/ö.
sys.stdout.reconfigure(encoding="utf-8")


def first_comment_or_line(statement: str) -> str:
    """A short label for a statement: its first line (usually the '-- a) ...' comment)."""
    return statement.splitlines()[0][:120]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scripts", nargs="*", help="SQL files to run, in order")
    parser.add_argument("--build", action="store_true", help="load the Excel data into DuckDB first")
    args = parser.parse_args()

    if not args.build and not args.scripts:
        parser.print_help()
        return 1

    try:
        with connect() as con:
            if args.build:
                build_database(con)
                print("Databasen är byggd: tabellerna 'ansokningar' och 'flera_kommuner'.\n")
            for script in args.scripts:
                print(f"=== {script} ===\n")
                for statement, result in run_script(con, script):
                    if result is not None:
                        print(first_comment_or_line(statement))
                        result.show(max_rows=60, max_width=200)
                        print()
    except (FileNotFoundError, duckdb.Error) as error:
        print(f"FEL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
