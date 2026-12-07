"""Tests for ingestion, schema and data quality."""

import duckdb
import pytest

from src.database import DATA_QUALITY_SCRIPT, RAW_DATA_FILE, SQL_DIR, connect, run_script

EXPECTED_T3_COLUMNS = {
    "utbildningsomrade": "VARCHAR",
    "utbildningsnamn": "VARCHAR",
    "beslut": "VARCHAR",
    "diarienummer": "VARCHAR",
    "flera_kommuner": "VARCHAR",
    "antal_kommuner": "INTEGER",
    "lan": "VARCHAR",
    "kommun": "VARCHAR",
    "studieform": "VARCHAR",
    "utbildningsanordnare": "VARCHAR",
    "beviljade_platser_totalt": "INTEGER",
}


def test_raw_excel_file_exists():
    assert RAW_DATA_FILE.is_file()


def test_tables_are_created(con):
    tables = {row[0] for row in con.sql("SHOW TABLES").fetchall()}
    assert {"ansokningar", "flera_kommuner"} <= tables


def test_tabell_3_schema(con):
    actual = dict(con.sql("SELECT column_name, column_type FROM (DESCRIBE ansokningar)").fetchall())
    for column, column_type in EXPECTED_T3_COLUMNS.items():
        assert actual.get(column) == column_type, column


@pytest.mark.parametrize(
    ("table", "sheet", "last_column"),
    [("ansokningar", "Tabell 3", "AB"), ("flera_kommuner", "Tabell 4", "I")],
)
def test_no_rows_lost_by_the_excel_range(con, table, sheet, last_column):
    """Read the sheet with an open-ended range and compare row counts.

    Protects against a too short range like 'A7:AB1000' silently dropping rows.
    """
    raw_count = con.execute(
        f"""
        SELECT COUNT("Diarienummer")
        FROM read_xlsx('data/raw/resultat-ansokningsomgang-2025.xlsx',
                       sheet = ?, range = 'A7:{last_column}', header = true)
        """,
        [sheet],
    ).fetchall()[0][0]
    loaded_count = con.sql(f"SELECT COUNT(*) FROM {table}").fetchall()[0][0]
    assert loaded_count == raw_count > 0


def test_all_data_quality_checks_pass(con):
    run_script(con, DATA_QUALITY_SCRIPT)
    failed = con.sql("SELECT kontroll, antal_fel FROM data_quality_checks WHERE status <> 'OK'").fetchall()
    assert failed == []


def test_decision_counts_add_up(con):
    total = con.sql("SELECT COUNT(*) FROM ansokningar").fetchall()[0][0]
    by_decision = con.sql("SELECT SUM(n) FROM (SELECT COUNT(*) AS n FROM ansokningar GROUP BY beslut)").fetchall()[0][0]
    assert total == by_decision


def test_missing_sql_file_gives_clear_error(con):
    with pytest.raises(FileNotFoundError):
        run_script(con, SQL_DIR / "does_not_exist.sql")


def test_semicolon_inside_string_is_not_split(con, tmp_path):
    script = tmp_path / "semicolon.sql"
    script.write_text("SELECT 'a;b' AS text; -- comment; with semicolon\nSELECT 2 AS n;", encoding="utf-8")
    results = run_script(con, script)
    assert [r.fetchall()[0][0] for _, r in results] == ["a;b", 2]


def test_result_can_be_shown_when_comments_follow_last_statement(con, tmp_path, capsys):
    """Regression: '-- TODO' lines after the last ';' broke .show() (it wraps the query)."""
    script = tmp_path / "trailing.sql"
    script.write_text("-- a)\r\nSELECT 1 AS n\r\nORDER BY n DESC;\r\n\r\n-- b)\r\n-- TODO\r\n", encoding="utf-8")
    (_, result), = run_script(con, script)
    result.show()
    assert "n" in capsys.readouterr().out


@pytest.mark.parametrize("script", sorted(SQL_DIR.glob("0[3-9]_*.sql")), ids=lambda p: p.name)
def test_every_analysis_script_runs(script, capsys):
    """Smoke test: every analysis script must run and print without errors on a fresh database.

    Uses .show(), exactly like run_sql.py does.
    """
    from src.database import build_database

    connection = connect(":memory:")
    build_database(connection)
    try:
        for _, result in run_script(connection, script):
            if result is not None:
                result.show()
    except duckdb.Error as error:
        pytest.fail(f"{script.name}: {error}")
    finally:
        connection.close()
