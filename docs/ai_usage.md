# LLM-användning

Enligt instruktionen i uppgiften får LLM användas för mindre delar och som bollplank,
men inte för att lösa hela uppgifter. Här är en ärlig redovisning av hur jag har använt LLM (Claude).

## Där LLM har hjälpt till

| Del | Hur |
|---|---|
| Uppgift 0: setup | Hjälp med att hitta datafilen på myh.se, mappstruktur, `.gitignore`, virtuell miljö |
| Inläsning (`sql/01_data_ingestion.sql`) | Förslag på `read_xlsx()` med rätt `range`, `TRIM()` och `TRY_CAST` |
| Datakvalitet (`sql/02_data_quality.sql`) | Förslag på kontroller (unika id, tillåtna värden, relation T3–T4) |
| Python-hjälpkod (`src/database.py`, `run_sql.py`, `src/visualize.py`) | Kod för att köra SQL-filer, felhantering och diagram |
| Tester (`tests/`) | pytest-tester för inläsning och datakvalitet |
| Uppgift 1a | Ett genomgånget exempel på `GROUP BY` + `COUNT(*)` |
| Bollplank | Förklaringar av begrepp (window functions, set-operationer, regex, JOIN) |

## Där jag själv har gjort arbetet

- Uppgift 1b–1i: SQL-frågorna
- Uppgift 2: de tre egna frågorna, motiveringar och SQL
- Uppgift 3 (bonus): SQL-frågorna i `src/bonus_analysis.py`
- Tolkningar, slutsatser och rekommendationer till The Skool
- Presentation och video

Jag har gått igenom all kod och kan förklara vad den gör.
