-- Uppgift 0: Load MYH "Resultat ansökningsomgång 2025" into DuckDB
-- Source: https://www.myh.se/yrkeshogskolan/resultat-ansokningsomgangar/resultat-for-program
-- Header row is row 7 in both sheets, data starts on row 8.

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
    'data/resultat-ansokningsomgang-2025.xlsx',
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
    'data/resultat-ansokningsomgang-2025.xlsx',
    sheet  = 'Tabell 4',
    range  = 'A7:I843',
    header = true
);

-- Sanity check
SELECT 'ansokningar' AS tabell, COUNT(*) AS antal_rader FROM ansokningar
UNION ALL
SELECT 'flera_kommuner', COUNT(*) FROM flera_kommuner;
