"""Create every chart used in the README and the presentation.

Run from the repo root (after `python run_sql.py --build`):
    python -m src.make_charts
"""

import sys

import duckdb

from src.bonus_analysis import create_combined_view
from src.database import DB_PATH, connect
from src.visualize import bar_chart, stacked_bar


def make_all(con: duckdb.DuckDBPyConnection) -> list:
    create_combined_view(con)
    paths = [
        bar_chart(
            con=con,
            sql="""SELECT utbildningsomrade, COUNT(*) FROM ansokningar
                   GROUP BY utbildningsomrade ORDER BY COUNT(*) DESC""",
            title="Antal ansökningar per utbildningsområde (1a)",
            filename="1a_ansokningar_per_omrade.png",
            highlight="Data/IT",
        ),
        stacked_bar(
            con=con,
            sql="""SELECT utbildningsomrade,
                          COUNT(*) FILTER (WHERE beslut = 'Beviljad') AS "Beviljade",
                          COUNT(*) FILTER (WHERE beslut <> 'Beviljad') AS "Avslag/återkallade"
                   FROM ansokningar GROUP BY utbildningsomrade ORDER BY COUNT(*) DESC""",
            title="Beviljade och avslagna ansökningar per område (1b–c)",
            filename="1bc_beviljade_avslagna_per_omrade.png",
        ),
        bar_chart(
            con=con,
            sql="""SELECT utbildningsomrade,
                          ROUND(100.0 * COUNT(*) FILTER (WHERE beslut = 'Beviljad') / COUNT(*), 1)
                   FROM ansokningar GROUP BY utbildningsomrade ORDER BY 2 DESC""",
            title="Beviljandegrad per utbildningsområde (%)",
            filename="1bc_beviljandegrad_per_omrade.png",
            xlabel="Andel beviljade ansökningar (%)",
            highlight="Data/IT",
            value_suffix=" %",
        ),
        bar_chart(
            con=con,
            sql="""SELECT lan, COUNT(DISTINCT diarienummer) FROM ansokningar_kommuner
                   WHERE beslut = 'Beviljad' GROUP BY lan ORDER BY 2 DESC LIMIT 5""",
            title="Topp 5 län efter beviljade ansökningar (1g, riktiga län)",
            filename="1g_topp5_lan.png",
        ),
        bar_chart(
            con=con,
            sql="""SELECT utbildningsomrade,
                          ROUND(100.0 * COUNT(*) FILTER (WHERE studieform = 'Distans') / COUNT(*), 1)
                   FROM ansokningar GROUP BY utbildningsomrade ORDER BY 2 DESC""",
            title="Andel distansutbildningar per område (1h)",
            filename="1h_andel_distans.png",
            xlabel="Andel distans (%)",
            highlight="Data/IT",
            value_suffix=" %",
        ),
        bar_chart(
            con=con,
            sql="""SELECT utbildningsanordnare, SUM(beviljade_platser_totalt) FROM ansokningar
                   WHERE utbildningsomrade = 'Data/IT' AND beslut = 'Beviljad'
                   GROUP BY utbildningsanordnare ORDER BY 2 DESC LIMIT 8""",
            title="Flest beviljade platser inom Data/IT (2.1)",
            filename="2_1_data_it_platser_per_anordnare.png",
            xlabel="Beviljade platser",
        ),
        bar_chart(
            con=con,
            sql=r"""WITH inriktningar (inriktning, monster) AS (VALUES
                        ('AI / maskininlärning', '(?i)\bAI\b|maskininlärning|machine learning'),
                        ('Cybersäkerhet', '(?i)säkerhet|security|cyber'),
                        ('Moln / cloud', '(?i)\bmoln|\bcloud'),
                        ('Data / analys', '(?i)\bdata\b|analy|\bBI\b'),
                        ('Utveckling / programmering', '(?i)utvecklare|developer|programm'))
                    SELECT i.inriktning,
                           ROUND(100.0 * COUNT(*) FILTER (WHERE a.beslut = 'Beviljad') / COUNT(*), 1)
                    FROM ansokningar a JOIN inriktningar i ON regexp_matches(a.utbildningsnamn, i.monster)
                    WHERE a.utbildningsomrade = 'Data/IT' GROUP BY i.inriktning ORDER BY 2 DESC""",
            title="Beviljandegrad per inriktning inom Data/IT (2.3)",
            filename="2_3_beviljandegrad_inriktning.png",
            xlabel="Andel beviljade (%)",
            value_suffix=" %",
        ),
        bar_chart(
            con=con,
            sql="""SELECT utbildningsanordnare,
                          COUNT(DISTINCT kommun) FILTER (WHERE beslut = 'Beviljad')
                   FROM ansokningar_kommuner GROUP BY utbildningsanordnare
                   ORDER BY 2 DESC, utbildningsanordnare LIMIT 8""",
            title="Anordnare verksamma i flest kommuner (bonus)",
            filename="3_anordnare_flest_kommuner.png",
            xlabel="Kommuner med beviljade program",
        ),
    ]
    return paths


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if not DB_PATH.is_file():
        print("FEL: databasen finns inte. Kör först:  python run_sql.py --build", file=sys.stderr)
        return 1
    with connect() as con:
        for path in make_all(con):
            print(f"Sparad: {path.relative_to(path.parent.parent)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
