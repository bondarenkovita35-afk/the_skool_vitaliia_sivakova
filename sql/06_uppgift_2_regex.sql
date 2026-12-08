-- Uppgift 2.3 - Datadrivet beslut med REGEX-funktion
-- Run:  python run_sql.py sql/06_uppgift_2_regex.sql
--
-- Fråga:       Vilka teknikinriktningar inom Data/IT (AI, cybersäkerhet, moln, data/analys,
--              utveckling) har högst beviljandegrad?
--
-- Motivering:  Det räcker inte att ett ämne är populärt; The Skool vill söka program som har
--              god chans att beviljas. Genom att dela in programnamnen i inriktningar kan vi
--              se var konkurrensen är hård (många ansökningar, få beviljade) och var
--              chansen är större.
--
-- Teknik:      regexp_matches(utbildningsnamn, mönster) testar namnet mot ett reguljärt uttryck.
--              Mönstren ligger i en CTE (VALUES), så det är lätt att lägga till nya inriktningar.
--              (?i) = skiftlägesokänslig matchning, | = eller, \b = ordgräns, så 'AI' inte
--              matchar inuti andra ord (t.ex. "Sustainability"). Ett program kan matcha flera
--              inriktningar, t.ex. "Cloud and IT security"; då räknas det i båda.
--
-- Tolkning:    Moln (33 %) och cybersäkerhet (25 %) har betydligt högre beviljandegrad än
--              AI (3 %) och allmän utveckling (9 %). AI är populärt att söka men nästan alla
--              ansökningar fick avslag 2025.

WITH inriktningar (inriktning, monster) AS (
    VALUES
        ('AI / maskininlärning',       '(?i)\bAI\b|maskininlärning|machine learning'),
        ('Cybersäkerhet',              '(?i)säkerhet|security|cyber'),
        ('Moln / cloud',               '(?i)\bmoln|\bcloud'),
        ('Data / analys',              '(?i)\bdata\b|analy|\bBI\b'),
        ('Utveckling / programmering', '(?i)utvecklare|developer|programm')
)
SELECT
    i.inriktning,
    COUNT(*)                                    AS antal_ansokningar,
    COUNT(*) FILTER (WHERE a.beslut = 'Beviljad') AS antal_beviljade,
    ROUND(100.0 * COUNT(*) FILTER (WHERE a.beslut = 'Beviljad') / COUNT(*), 1) AS beviljandegrad_procent
FROM ansokningar AS a
JOIN inriktningar AS i
    ON regexp_matches(a.utbildningsnamn, i.monster)
WHERE a.utbildningsomrade = 'Data/IT'
GROUP BY i.inriktning
ORDER BY beviljandegrad_procent DESC;

-- Kontroll: Data/IT-program som inte matchar någon inriktning (för att se vad mönstren missar)
SELECT
    COUNT(*) AS antal_utan_inriktning
FROM ansokningar AS a
WHERE a.utbildningsomrade = 'Data/IT'
  AND NOT regexp_matches(
        a.utbildningsnamn,
        '(?i)\bAI\b|maskininlärning|machine learning|säkerhet|security|cyber|\bmoln|\bcloud|\bdata\b|analy|\bBI\b|utvecklare|developer|programm'
      );
