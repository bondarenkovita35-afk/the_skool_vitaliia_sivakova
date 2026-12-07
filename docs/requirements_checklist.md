# Kravlista (requirements traceability)

Källa: uppgiftsbeskrivningen *The Skool* (sql_myh.pdf, 4 sidor).
Status: **KLAR** = gjord och verifierad · **PÅGÅR** = påbörjad · **ATT GÖRA** = inte påbörjad.

## Uppgift 0 – uppvärmning

| Krav | Var | Status |
|---|---|---|
| a) Repo `the_skool_förnamn_efternamn` | GitHub `the_skool_vitaliia_sivakova` | KLAR |
| b) `.gitignore` med `.env` och vim-filer | `.gitignore` | KLAR |
| c) Ladda ned resultat ansökningsomgång 2025 | `data/raw/resultat-ansokningsomgang-2025.xlsx` | KLAR |
| d) Tabell 3 läses med `read_xlsx()` | `sql/01_data_ingestion.sql` | KLAR |
| e) Ladda in datan i DuckDB | `python run_sql.py --build` | KLAR |
| f) Ett SQL-skript per uppgift, tydliga namn | `sql/01`–`06` | KLAR |
| Flera relevanta commits | `git log` | PÅGÅR (fortsätt committa per deluppgift) |

## Uppgift 1 – Grundläggande EDA (`sql/03_uppgift_1_eda.sql`)

| Krav | Status |
|---|---|
| a) Antal ansökningar per utbildningsområde, sorterat på flest | KLAR (exempel) |
| b) Antal BEVILJADE per utbildningsområde | ATT GÖRA |
| c) Antal AVSLAGNA per utbildningsområde | ATT GÖRA |
| d) Antal BEVILJADE per utbildningsnamn inom Data/IT | ATT GÖRA |
| e) Antal AVSLAGNA per utbildningsnamn inom Data/IT | ATT GÖRA |
| f) Antal BEVILJADE per utbildningsanordnare & utbildningsnamn inom Data/IT | ATT GÖRA |
| g) Topp 5 län efter antal beviljade | ATT GÖRA |
| h) Andel distans och andel bunden per utbildningsområde | ATT GÖRA |
| i) Antal utbildningar som innehåller ordet AI | ATT GÖRA |

## Uppgift 2 – Datadrivna beslut

| Krav | Fil | Status |
|---|---|---|
| Egen fråga 1 med window function + motivering | `sql/04_uppgift_2_window_functions.sql` | ATT GÖRA |
| Egen fråga 2 med set-operation + motivering | `sql/05_uppgift_2_set_operations.sql` | ATT GÖRA |
| Egen fråga 3 med regex + motivering | `sql/06_uppgift_2_regex.sql` | ATT GÖRA |

## Uppgift 3 – BONUS (krävs för VG) (`src/bonus_analysis.py`)

| Krav | Status |
|---|---|
| Python + SQL-frågor | PÅGÅR (Python-delen klar, SQL att göra) |
| Kombinera Tabell 3 och 4: Beslut, Län, Kommun för alla ansökningar | ATT GÖRA |
| Samma beslut i alla kommuner? | ATT GÖRA |
| Hur många ansökningar omfattar flera kommuner? | ATT GÖRA |
| Vilken utbildningsanordnare är verksam i flest kommuner? | ATT GÖRA |

## Uppgift 4 – README

| Krav | Status |
|---|---|
| Kort README så att man snabbt förstår arbetet | PÅGÅR (struktur, data, körning klart) |
| Relevanta screenshots med förklarande text | PÅGÅR (1 diagram, fler efter analysen) |

## Uppgift 5 – video och slides

| Krav | Status |
|---|---|
| Presentation (ppt/keynote eller liknande) | ATT GÖRA (disposition: `docs/presentation_outline.md`) |
| Presentation som PDF i repot | ATT GÖRA |
| Video 5–10 min, delad skärm | ATT GÖRA |
| Bonusen presenteras i videon | ATT GÖRA |

## Inlämning

| Krav | Status |
|---|---|
| Länk till GitHub-repo med presentationen som PDF | ATT GÖRA |
| Länk till video som alla med länken kan se | ATT GÖRA |

## LLM-användning

| Krav | Status |
|---|---|
| Notering där LLM har använts | KLAR (`docs/ai_usage.md`, uppdatera vid behov) |

## Betygskriterier

| Kriterium | Hur det uppfylls |
|---|---|
| G: alla uppgifter utom BONUS | Uppgift 0–2, 4, 5 |
| G: kan förklara i videon | Kommentarer i SQL-filerna + övning |
| VG: BONUS löst | Uppgift 3 |
| VG: högre nivå än G | Datakvalitetskontroller, tester, reproducerbar pipeline, diagram |
| VG: korrekt terminologi | Begreppen i `docs/` och i presentationen |
| VG: god kodkvalitet | Tydliga namn, en fil per uppgift, felhantering, pytest |
