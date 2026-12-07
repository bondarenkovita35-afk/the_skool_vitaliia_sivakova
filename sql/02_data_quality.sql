-- 02 Data quality checks
-- Run after the ingestion:  python run_sql.py sql/02_data_quality.sql
--
-- Grain (what one row means):
--   ansokningar    (Tabell 3): one row per application  -> key: diarienummer
--   flera_kommuner (Tabell 4): one row per (application, kommun), only for
--                              applications run in several kommuner -> key: (diarienummer, kommun)
--
-- Because Tabell 4 has several rows per application, joining it to Tabell 3 multiplies rows.
-- Count applications with COUNT(DISTINCT diarienummer) after such a join, not COUNT(*).
--
-- Every check below returns the number of rows that BREAK the rule. Expected value: 0.

CREATE OR REPLACE VIEW data_quality_checks AS
WITH checks AS (
    SELECT 'T3: saknat diarienummer' AS kontroll,
           COUNT(*) AS antal_fel
    FROM ansokningar
    WHERE diarienummer IS NULL OR diarienummer = ''

    UNION ALL
    SELECT 'T3: dubbletter av diarienummer',
           COUNT(*) - COUNT(DISTINCT diarienummer)
    FROM ansokningar

    UNION ALL
    SELECT 'T3: okänt beslut (ej Beviljad/Avslag/Återkallad)',
           COUNT(*)
    FROM ansokningar
    WHERE beslut NOT IN ('Beviljad', 'Avslag', 'Återkallad')

    UNION ALL
    SELECT 'T3: okänd studieform (ej Bunden/Distans)',
           COUNT(*)
    FROM ansokningar
    WHERE studieform NOT IN ('Bunden', 'Distans')

    UNION ALL
    SELECT 'T3: flera_kommuner stämmer inte med län = ''Flera kommuner''',
           COUNT(*)
    FROM ansokningar
    WHERE (flera_kommuner = 'Ja') <> (lan = 'Flera kommuner')

    UNION ALL
    SELECT 'T3: avslag med beviljade platser > 0',
           COUNT(*)
    FROM ansokningar
    WHERE beslut <> 'Beviljad' AND beviljade_platser_totalt > 0

    UNION ALL
    SELECT 'T3: text med mellanslag i början/slutet',
           COUNT(*)
    FROM ansokningar
    WHERE utbildningsnamn <> TRIM(utbildningsnamn)
       OR utbildningsanordnare <> TRIM(utbildningsanordnare)

    UNION ALL
    SELECT 'T4: dubbletter av (diarienummer, kommun)',
           COUNT(*) - COUNT(DISTINCT (diarienummer, kommun))
    FROM flera_kommuner

    UNION ALL
    SELECT 'T4: diarienummer som saknas i T3',
           COUNT(DISTINCT f.diarienummer)
    FROM flera_kommuner AS f
    ANTI JOIN ansokningar AS a USING (diarienummer)

    UNION ALL
    SELECT 'T3: flera_kommuner = Ja men saknas i T4',
           COUNT(*)
    FROM ansokningar AS a
    ANTI JOIN flera_kommuner AS f USING (diarienummer)
    WHERE a.flera_kommuner = 'Ja'

    UNION ALL
    SELECT 'T4: antal_kommuner stämmer inte med antal rader',
           COUNT(*)
    FROM (
        SELECT diarienummer,
               COUNT(DISTINCT kommun) AS antal_rader,
               MAX(antal_kommuner)    AS antal_kommuner
        FROM flera_kommuner
        GROUP BY diarienummer
    )
    WHERE antal_rader <> antal_kommuner
)
SELECT kontroll,
       antal_fel,
       CASE WHEN antal_fel = 0 THEN 'OK' ELSE 'FEL' END AS status
FROM checks;

-- Result of all checks
SELECT * FROM data_quality_checks;

-- Known, accepted gaps (not errors): seqf_niva is NULL when examenstyp = 'Ingen'
SELECT examenstyp,
       COUNT(*) AS antal_utan_seqf
FROM ansokningar
WHERE seqf_niva IS NULL
GROUP BY examenstyp;

-- Overview of decisions (used as denominators later)
SELECT beslut,
       COUNT(*) AS antal_ansokningar
FROM ansokningar
GROUP BY beslut
ORDER BY antal_ansokningar DESC;
