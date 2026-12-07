-- Uppgift 1 - Grundläggande EDA
-- Run from the repo root:  python run_sql.py sql/uppgift_1.sql
-- Table "ansokningar" = Tabell 3 (one row per application), loaded by sql/00_load_data.sql

-- a) Antal ansökningar per utbildningsområde, sorterat på flest ansökningar
SELECT
    utbildningsomrade,
    COUNT(*) AS antal_ansokningar
FROM ansokningar
GROUP BY utbildningsomrade
ORDER BY antal_ansokningar DESC;


-- b) Antal BEVILJADE ansökningar per utbildningsområde
-- TODO


-- c) Antal AVSLAGNA ansökningar per utbildningsområde
-- TODO


-- d) Antal BEVILJADE ansökningar per utbildningsnamn inom Data/IT
-- TODO


-- e) Antal AVSLAGNA ansökningar per utbildningsnamn inom Data/IT
-- TODO


-- f) Antal BEVILJADE ansökningar per utbildningsanordnare administrativ enhet & utbildningsnamn, inom Data/IT
-- TODO


-- g) Topp 5 län efter antal beviljade ansökningar
-- TODO


-- h) Andel distans och andel bundna utbildningar inom respektive utbildningsområde
-- TODO


-- i) Antal utbildningar som innehåller ordet AI
-- TODO
