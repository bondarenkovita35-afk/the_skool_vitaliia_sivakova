-- 01 Data ingestion (Uppgift 0 d-e)
-- Loads MYH "Resultat ansökningsomgång 2025" (Tabell 3 and Tabell 4) into DuckDB.
--
-- Source:   https://www.myh.se/yrkeshogskolan/resultat-ansokningsomgangar/resultat-for-program
-- File:     data/raw/resultat-ansokningsomgang-2025.xlsx (downloaded 2026-12-01, 278 125 bytes)
-- Layout:   rows 1-6 are titles/notes, row 7 is the header, data starts on row 8.
--
-- Transformations (the raw Excel file itself is never changed):
--   1. Columns renamed to snake_case without spaces/å/ä/ö, e.g. "Utbildningsområde" -> utbildningsomrade.
--   2. TRIM() on all text columns: 130 cells in Tabell 3 had leading/trailing spaces,
--      e.g. ' Integrerad Helikopterpilotutbildning'. Without TRIM, GROUP BY would treat
--      'X' and ' X' as two different values.
--   3. Number columns cast to INTEGER (Excel delivers them as DOUBLE).
--   4. Only the columns used in the analysis are kept from Tabell 3; the five
--      "Beviljade platser utbildningsomgång 1-5" columns are summarised by "Beviljade platser totalt".
--
-- Run:  python run_sql.py --build

INSTALL excel;
LOAD excel;

-- Tabell 3: one row per application (ansökan)
CREATE OR REPLACE TABLE ansokningar AS
SELECT
    TRIM("Utbildningsområde")                                  AS utbildningsomrade,
    TRIM("SUN5 inriktning")                                    AS sun5_inriktning,
    TRIM("SUN5 inriktning namn")                               AS sun5_inriktning_namn,
    TRIM("Utbildningsnamn")                                    AS utbildningsnamn,
    TRIM("Beslut")                                             AS beslut,
    TRIM("Diarienummer")                                       AS diarienummer,
    TRIM("Flera kommuner")                                     AS flera_kommuner,
    TRY_CAST("Antal kommuner" AS INTEGER)                      AS antal_kommuner,
    TRIM("Län")                                                AS lan,
    TRIM("Kommun")                                             AS kommun,
    TRY_CAST("YH-poäng" AS INTEGER)                            AS yh_poang,
    TRIM("Studieform")                                         AS studieform,
    TRY_CAST("Studietakt %" AS INTEGER)                        AS studietakt_procent,
    TRIM("Examenstyp")                                         AS examenstyp,
    TRY_CAST("SeQF nivå" AS INTEGER)                           AS seqf_niva,
    TRIM("Smalt yrkesområde")                                  AS smalt_yrkesomrade,
    TRIM("Utbildningsanordnare administrativ enhet")           AS utbildningsanordnare,
    TRIM("Huvudmannatyp")                                      AS huvudmannatyp,
    TRY_CAST("Sökta utbildningsomgångar" AS INTEGER)           AS sokta_omgangar,
    TRY_CAST("Beviljade utbildningsomgångar" AS INTEGER)       AS beviljade_omgangar,
    TRY_CAST("Sökta platser per utbildningsomgång" AS INTEGER) AS sokta_platser_per_omgang,
    TRY_CAST("Sökta platser totalt" AS INTEGER)                AS sokta_platser_totalt,
    TRY_CAST("Beviljade platser totalt" AS INTEGER)            AS beviljade_platser_totalt
FROM read_xlsx(
    'data/raw/resultat-ansokningsomgang-2025.xlsx',
    sheet  = 'Tabell 3',
    range  = 'A7:AB1191',
    header = true
);

-- Tabell 4: one row per (application, kommun) for applications in several kommuner
CREATE OR REPLACE TABLE flera_kommuner AS
SELECT
    TRIM("Utbildningsområde")             AS utbildningsomrade,
    TRIM("Utbildningsnamn")               AS utbildningsnamn,
    TRIM("Beslut")                        AS beslut,
    TRIM("Diarienummer")                  AS diarienummer,
    TRIM("Län")                           AS lan,
    TRIM("Kommun")                        AS kommun,
    TRY_CAST("Antal kommuner" AS INTEGER) AS antal_kommuner
FROM read_xlsx(
    'data/raw/resultat-ansokningsomgang-2025.xlsx',
    sheet  = 'Tabell 4',
    range  = 'A7:I843',
    header = true
);

-- Sanity check
SELECT 'ansokningar' AS tabell, COUNT(*) AS antal_rader FROM ansokningar
UNION ALL
SELECT 'flera_kommuner', COUNT(*) FROM flera_kommuner;
