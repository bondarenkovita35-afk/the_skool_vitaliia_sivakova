"""Uppgift 3 (BONUS) - Python + DuckDB.

Tabell 3 shows län/kommun = "Flera kommuner" for applications run in several
kommuner. Tabell 4 lists those kommuner. This script combines the tables so that
every application in Tabell 3 gets Beslut, Län and Kommun, and answers the three
bonus questions with SQL.

Run from the repo root (after `python run_sql.py --build`):
    python -m src.bonus_analysis
"""

import sys

import duckdb

from src.database import DB_PATH, connect

# ---------------------------------------------------------------------------
# Step 1: combined data - one row per (application, kommun) for ALL applications.
#   * Applications in one kommun (flera_kommuner = 'Nej') keep their row from Tabell 3.
#   * Applications in several kommuner get one row per kommun from Tabell 4.
# UNION ALL stacks the two parts; the columns must be in the same order in both.
# Grain of the view: (diarienummer, kommun). Count applications with COUNT(DISTINCT diarienummer).
# ---------------------------------------------------------------------------
COMBINED_VIEW_SQL = """
CREATE OR REPLACE VIEW ansokningar_kommuner AS
SELECT
    diarienummer,
    utbildningsomrade,
    utbildningsnamn,
    utbildningsanordnare,
    beslut,
    lan,
    kommun,
    FALSE AS flera_kommuner
FROM ansokningar
WHERE flera_kommuner = 'Nej'

UNION ALL

SELECT
    f.diarienummer,
    a.utbildningsomrade,
    a.utbildningsnamn,
    a.utbildningsanordnare,   -- the provider only exists in Tabell 3, so it is joined in
    f.beslut,
    f.lan,
    f.kommun,
    TRUE AS flera_kommuner
FROM flera_kommuner AS f
JOIN ansokningar AS a USING (diarienummer)
"""

# ---------------------------------------------------------------------------
# Step 2: the three questions
# ---------------------------------------------------------------------------
QUESTIONS = {
    # If an application had different decisions in different kommuner, it would have
    # more than one distinct beslut. We count how many applications that is true for.
    "Får ansökningar samma beslut i alla kommuner om de involverar flera kommuner?": """
        WITH beslut_per_ansokan AS (
            SELECT
                diarienummer,
                COUNT(DISTINCT beslut) AS antal_olika_beslut
            FROM ansokningar_kommuner
            WHERE flera_kommuner
            GROUP BY diarienummer
        )
        SELECT
            COUNT(*)                                       AS ansokningar_i_flera_kommuner,
            COUNT(*) FILTER (WHERE antal_olika_beslut = 1) AS samma_beslut_overallt,
            COUNT(*) FILTER (WHERE antal_olika_beslut > 1) AS olika_beslut
        FROM beslut_per_ansokan
    """,
    # The view has one row per kommun, so COUNT(*) would count kommuner, not applications.
    "Hur många ansökningar omfattar flera kommuner?": """
        SELECT
            COUNT(DISTINCT diarienummer)                                       AS antal_ansokningar,
            COUNT(DISTINCT diarienummer) FILTER (WHERE beslut = 'Beviljad')    AS varav_beviljade,
            COUNT(*)                                                           AS antal_rader_ansokan_kommun,
            ROUND(COUNT(*) / COUNT(DISTINCT diarienummer), 1)                  AS kommuner_per_ansokan_i_snitt
        FROM ansokningar_kommuner
        WHERE flera_kommuner
    """,
    # "Verksam" = has an approved program in the kommun. Applied kommuner are shown for comparison.
    "Vilken utbildningsanordnare är verksamma i flest kommuner?": """
        SELECT
            utbildningsanordnare,
            COUNT(DISTINCT kommun) FILTER (WHERE beslut = 'Beviljad') AS kommuner_med_beviljade_program,
            COUNT(DISTINCT kommun)                                    AS kommuner_i_ansokningar,
            COUNT(DISTINCT diarienummer) FILTER (WHERE beslut = 'Beviljad') AS beviljade_ansokningar
        FROM ansokningar_kommuner
        GROUP BY utbildningsanordnare
        ORDER BY kommuner_med_beviljade_program DESC, kommuner_i_ansokningar DESC
        LIMIT 10
    """,
    # Extra: Uppgift 1g had to leave out 'Flera kommuner'. With the combined data every
    # approved program is counted in each real län where it runs (once per län).
    "Extra: Topp 5 län efter beviljade ansökningar, med riktiga län i stället för 'Flera kommuner'": """
        SELECT
            lan,
            COUNT(DISTINCT diarienummer) AS antal_beviljade
        FROM ansokningar_kommuner
        WHERE beslut = 'Beviljad'
        GROUP BY lan
        ORDER BY antal_beviljade DESC
        LIMIT 5
    """,
}


def create_combined_view(con: duckdb.DuckDBPyConnection) -> None:
    con.execute(COMBINED_VIEW_SQL)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")

    if not DB_PATH.is_file():
        print("FEL: databasen finns inte. Kör först:  python run_sql.py --build", file=sys.stderr)
        return 1

    try:
        with connect() as con:
            create_combined_view(con)

            print("Kombinerad data (första raderna av vyn ansokningar_kommuner):")
            con.sql("SELECT * FROM ansokningar_kommuner WHERE flera_kommuner ORDER BY diarienummer").show(
                max_rows=8, max_width=200
            )

            for question, sql in QUESTIONS.items():
                print(f"\n{question}")
                con.sql(sql).show(max_rows=20, max_width=200)
    except duckdb.Error as error:
        print(f"FEL i SQL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
