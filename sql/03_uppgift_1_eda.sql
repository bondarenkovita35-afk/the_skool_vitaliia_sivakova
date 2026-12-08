-- Uppgift 1 - Grundläggande EDA
-- Run from the repo root:  python run_sql.py sql/03_uppgift_1_eda.sql
-- Table "ansokningar" = Tabell 3, one row per application (key: diarienummer).
-- Because every row is a unique application, COUNT(*) = number of applications.


-- a) Antal ansökningar per utbildningsområde, sorterat på flest ansökningar
SELECT
    utbildningsomrade,
    COUNT(*) AS antal_ansokningar
FROM ansokningar
GROUP BY utbildningsomrade
ORDER BY antal_ansokningar DESC;


-- b) Antal BEVILJADE ansökningar per utbildningsområde
SELECT
    utbildningsomrade,
    COUNT(*) AS antal_beviljade
FROM ansokningar
WHERE beslut = 'Beviljad'
GROUP BY utbildningsomrade
ORDER BY antal_beviljade DESC;


-- c) Antal AVSLAGNA ansökningar per utbildningsområde
SELECT
    utbildningsomrade,
    COUNT(*) AS antal_avslagna
FROM ansokningar
WHERE beslut = 'Avslag'
GROUP BY utbildningsomrade
ORDER BY antal_avslagna DESC;


-- b + c tillsammans) Beviljandegrad per område: one query with FILTER instead of two,
-- so the share of approved applications can be compared between areas.
SELECT
    utbildningsomrade,
    COUNT(*)                                     AS antal_ansokningar,
    COUNT(*) FILTER (WHERE beslut = 'Beviljad')  AS antal_beviljade,
    COUNT(*) FILTER (WHERE beslut = 'Avslag')    AS antal_avslagna,
    ROUND(100.0 * COUNT(*) FILTER (WHERE beslut = 'Beviljad') / COUNT(*), 1) AS beviljandegrad_procent
FROM ansokningar
GROUP BY utbildningsomrade
ORDER BY beviljandegrad_procent DESC;


-- d) Antal BEVILJADE ansökningar per utbildningsnamn inom Data/IT
SELECT
    utbildningsnamn,
    COUNT(*) AS antal_beviljade
FROM ansokningar
WHERE utbildningsomrade = 'Data/IT'
  AND beslut = 'Beviljad'
GROUP BY utbildningsnamn
ORDER BY antal_beviljade DESC, utbildningsnamn;


-- e) Antal AVSLAGNA ansökningar per utbildningsnamn inom Data/IT
SELECT
    utbildningsnamn,
    COUNT(*) AS antal_avslagna
FROM ansokningar
WHERE utbildningsomrade = 'Data/IT'
  AND beslut = 'Avslag'
GROUP BY utbildningsnamn
ORDER BY antal_avslagna DESC, utbildningsnamn;


-- f) Antal BEVILJADE ansökningar per utbildningsanordnare administrativ enhet & utbildningsnamn, inom Data/IT
SELECT
    utbildningsanordnare,
    utbildningsnamn,
    COUNT(*) AS antal_beviljade
FROM ansokningar
WHERE utbildningsomrade = 'Data/IT'
  AND beslut = 'Beviljad'
GROUP BY utbildningsanordnare, utbildningsnamn
ORDER BY antal_beviljade DESC, utbildningsanordnare, utbildningsnamn;


-- g) Topp 5 län efter antal beviljade ansökningar
-- Assumption: 'Flera kommuner' is not a real län (programs run in several kommuner, see Tabell 4).
-- It is excluded here; the bonus (src/bonus_analysis.py) places those programs in their real län.
SELECT
    lan,
    COUNT(*) AS antal_beviljade
FROM ansokningar
WHERE beslut = 'Beviljad'
  AND lan <> 'Flera kommuner'
GROUP BY lan
ORDER BY antal_beviljade DESC
LIMIT 5;

-- g, kontroll) How many approved applications were left out above
SELECT COUNT(*) AS beviljade_i_flera_kommuner
FROM ansokningar
WHERE beslut = 'Beviljad'
  AND lan = 'Flera kommuner';


-- h) Andel distans och andel bundna utbildningar inom respektive utbildningsområde
-- Denominator = all applications in the area, so the two shares add up to 100 %.
SELECT
    utbildningsomrade,
    COUNT(*) AS antal_ansokningar,
    ROUND(100.0 * COUNT(*) FILTER (WHERE studieform = 'Distans') / COUNT(*), 1) AS andel_distans_procent,
    ROUND(100.0 * COUNT(*) FILTER (WHERE studieform = 'Bunden')  / COUNT(*), 1) AS andel_bunden_procent
FROM ansokningar
GROUP BY utbildningsomrade
ORDER BY andel_distans_procent DESC;


-- i) Antal utbildningar som innehåller ordet AI
-- \b = word boundary, so 'AI' must be a whole word: matches "AI-utvecklare" and "Applied AI developer",
-- but not "Sustainability" or "Supply Chain" (ILIKE '%ai%' would give 56 hits instead of 48).
-- The match is case-sensitive on purpose: in the data the abbreviation is always written 'AI'.
SELECT
    COUNT(*)                                    AS antal_ansokningar,
    COUNT(DISTINCT utbildningsnamn)             AS antal_unika_utbildningsnamn,
    COUNT(*) FILTER (WHERE beslut = 'Beviljad') AS antal_beviljade
FROM ansokningar
WHERE regexp_matches(utbildningsnamn, '\bAI\b');

-- i, lista) Which AI programs, and what decision they got
SELECT
    utbildningsnamn,
    utbildningsanordnare,
    beslut
FROM ansokningar
WHERE regexp_matches(utbildningsnamn, '\bAI\b')
ORDER BY beslut DESC, utbildningsnamn;
