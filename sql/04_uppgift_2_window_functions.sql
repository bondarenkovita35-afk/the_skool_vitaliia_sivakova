-- Uppgift 2.1 - Datadrivet beslut med WINDOW FUNCTION
-- Run:  python run_sql.py sql/04_uppgift_2_window_functions.sql
--
-- Fråga:       Vilka tre utbildningsanordnare har flest beviljade platser inom varje
--              utbildningsområde, och hur stor andel av områdets beviljade platser har de?
--
-- Motivering:  Innan The Skool söker ett program inom ett område behöver de veta vilka
--              konkurrenterna är och hur koncentrerad marknaden är. Om en anordnare har en
--              stor andel av platserna är det en etablerad konkurrent; om andelarna är små
--              och utspridda är området mer öppet för nya aktörer.
--
-- Teknik:      RANK() OVER (PARTITION BY utbildningsomrade ORDER BY platser DESC) rankar
--              anordnarna INOM varje område, och SUM(platser) OVER (PARTITION BY utbildningsomrade)
--              ger områdets totala platser på varje rad, så andelen kan räknas utan en extra JOIN.
--              En vanlig GROUP BY kan inte göra detta, eftersom den slår ihop raderna.
--              QUALIFY filtrerar på resultatet av en window function (som WHERE, fast efteråt).
--              RANK ger samma plats vid lika antal, därför kan ett område ha fler än tre rader.
--
-- Tolkning:    Data/IT är det mest koncentrerade stora området: Nackademin har 525 av
--              områdets beviljade platser (22,2 %), mer än dubbelt så många som tvåan.
--              I Ekonomi och Teknik har de största anordnarna under 9 %, dvs. en mer
--              utspridd marknad.

WITH platser_per_anordnare AS (
    SELECT
        utbildningsomrade,
        utbildningsanordnare,
        SUM(beviljade_platser_totalt) AS beviljade_platser
    FROM ansokningar
    WHERE beslut = 'Beviljad'
    GROUP BY utbildningsomrade, utbildningsanordnare
)
SELECT
    utbildningsomrade,
    utbildningsanordnare,
    beviljade_platser,
    RANK() OVER (PARTITION BY utbildningsomrade ORDER BY beviljade_platser DESC) AS rang,
    ROUND(
        100.0 * beviljade_platser / SUM(beviljade_platser) OVER (PARTITION BY utbildningsomrade),
        1
    ) AS andel_av_omradets_platser_procent
FROM platser_per_anordnare
QUALIFY rang <= 3
ORDER BY utbildningsomrade, rang, utbildningsanordnare;
