-- Uppgift 2.2 - Datadrivet beslut med SET-OPERATION (EXCEPT)
-- Run:  python run_sql.py sql/05_uppgift_2_set_operations.sql
--
-- Fråga:       I vilka län söktes Data/IT-program, men inte ett enda beviljades?
--
-- Motivering:  The Skool vill starta Data/IT-program. Län där anordnare har försökt men alla
--              fått avslag visar var det är svårt att få igenom en ansökan, t.ex. för att
--              MYH bedömer att behovet redan är täckt eller att ansökningarna var svaga.
--              Det är en signal att undersöka noga innan man söker där, eller att söka
--              med en tydligare förankring i arbetslivet.
--
-- Teknik:      EXCEPT tar alla län i första mängden (län med Data/IT-ansökningar) och tar
--              bort de län som finns i andra mängden (län med minst ett beviljat Data/IT-program).
--              Kvar blir län som bara har avslag. En set-operation jämför RADER (mängder);
--              en JOIN lägger ihop KOLUMNER från två tabeller.
--              'Flera kommuner' utesluts eftersom det inte är ett riktigt län.
--
-- Tolkning:    Nio län hade Data/IT-ansökningar utan något beviljat program, bland annat
--              Jönköping, Örebro och Västmanland. Den andra frågan visar hur många avslag
--              det handlar om per län.

-- Län med Data/IT-ansökningar men inga beviljade
SELECT lan
FROM ansokningar
WHERE utbildningsomrade = 'Data/IT'
  AND lan <> 'Flera kommuner'
EXCEPT
SELECT lan
FROM ansokningar
WHERE utbildningsomrade = 'Data/IT'
  AND beslut = 'Beviljad'
ORDER BY lan;

-- Samma län med antal avslagna Data/IT-ansökningar (EXCEPT i en CTE)
WITH lan_utan_beviljade AS (
    SELECT lan
    FROM ansokningar
    WHERE utbildningsomrade = 'Data/IT'
      AND lan <> 'Flera kommuner'
    EXCEPT
    SELECT lan
    FROM ansokningar
    WHERE utbildningsomrade = 'Data/IT'
      AND beslut = 'Beviljad'
)
SELECT
    a.lan,
    COUNT(*) AS antal_avslagna_data_it
FROM ansokningar AS a
JOIN lan_utan_beviljade USING (lan)
WHERE a.utbildningsomrade = 'Data/IT'
GROUP BY a.lan
ORDER BY antal_avslagna_data_it DESC, a.lan;
