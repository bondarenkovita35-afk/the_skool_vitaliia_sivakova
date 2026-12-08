"""Tests for the combined Tabell 3 + Tabell 4 view used in the bonus task."""

import pytest

from src.bonus_analysis import QUESTIONS, create_combined_view


@pytest.fixture(scope="module")
def combined(con):
    create_combined_view(con)
    return con


def scalar(con, sql):
    return con.sql(sql).fetchall()[0][0]


def test_every_application_is_in_the_combined_view(combined):
    ids_t3 = scalar(combined, "SELECT COUNT(*) FROM ansokningar")
    ids_view = scalar(combined, "SELECT COUNT(DISTINCT diarienummer) FROM ansokningar_kommuner")
    assert ids_view == ids_t3


def test_row_count_is_single_kommun_rows_plus_tabell_4(combined):
    single = scalar(combined, "SELECT COUNT(*) FROM ansokningar WHERE flera_kommuner = 'Nej'")
    tabell_4 = scalar(combined, "SELECT COUNT(*) FROM flera_kommuner")
    view = scalar(combined, "SELECT COUNT(*) FROM ansokningar_kommuner")
    assert view == single + tabell_4


def test_no_placeholder_lan_left(combined):
    assert scalar(combined, "SELECT COUNT(*) FROM ansokningar_kommuner WHERE lan = 'Flera kommuner'") == 0


def test_multi_kommun_applications_have_at_least_two_kommuner(combined):
    too_few = scalar(
        combined,
        """
        SELECT COUNT(*) FROM (
            SELECT diarienummer FROM ansokningar_kommuner
            WHERE flera_kommuner
            GROUP BY diarienummer
            HAVING COUNT(DISTINCT kommun) < 2
        )
        """,
    )
    assert too_few == 0


def test_python_answer_matches_tabell_3(combined):
    """The bonus count (from the view) must agree with the flag in Tabell 3."""
    question = "Hur många ansökningar omfattar flera kommuner?"
    from_view = combined.sql(QUESTIONS[question]).fetchall()[0][0]
    from_t3 = scalar(combined, "SELECT COUNT(*) FROM ansokningar WHERE flera_kommuner = 'Ja'")
    assert from_view == from_t3


@pytest.mark.parametrize("question", list(QUESTIONS))
def test_every_bonus_question_runs(combined, question):
    assert combined.sql(QUESTIONS[question]).fetchall()
