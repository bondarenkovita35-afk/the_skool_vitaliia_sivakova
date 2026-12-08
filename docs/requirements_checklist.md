# Kravlista (requirements traceability)

Källa: uppgiftsbeskrivningen *The Skool* (sql_myh.pdf, 4 sidor).
Status: **KLAR** = gjord och verifierad · **ATT GÖRA** = återstår.

## Uppgift 0 – uppvärmning

| Krav | Var | Status |
|---|---|---|
| a) Repo `the_skool_förnamn_efternamn` | GitHub `the_skool_vitaliia_sivakova` | KLAR |
| b) `.gitignore` med `.env` och vim-filer | `.gitignore` | KLAR |
| c) Ladda ned resultat ansökningsomgång 2025 | `data/raw/resultat-ansokningsomgang-2025.xlsx` | KLAR |
| d) Tabell 3 läses med `read_xlsx()` | `sql/01_data_ingestion.sql` | KLAR |
| e) Ladda in datan i DuckDB | `python run_sql.py --build` | KLAR |
| f) Ett SQL-skript per uppgift, tydliga namn | `sql/01`–`06` | KLAR |
| Flera relevanta commits | `git log` | KLAR |

## Uppgift 1 – Grundläggande EDA (`sql/03_uppgift_1_eda.sql`)

| Krav | Status |
|---|---|
| a) Antal ansökningar per utbildningsområde, sorterat på flest | KLAR |
| b) Antal BEVILJADE per utbildningsområde | KLAR |
| c) Antal AVSLAGNA per utbildningsområde | KLAR |
| d) Antal BEVILJADE per utbildningsnamn inom Data/IT | KLAR |
| e) Antal AVSLAGNA per utbildningsnamn inom Data/IT | KLAR |
| f) Antal BEVILJADE per utbildningsanordnare & utbildningsnamn inom Data/IT | KLAR |
| g) Topp 5 län efter antal beviljade | KLAR |
| h) Andel distans och andel bunden per utbildningsområde | KLAR |
| i) Antal utbildningar som innehåller ordet AI | KLAR |

## Uppgift 2 – Datadrivna beslut

| Krav | Fil | Status |
|---|---|---|
| Egen fråga 1 med window function + motivering | `sql/04_uppgift_2_window_functions.sql` | KLAR |
| Egen fråga 2 med set-operation + motivering | `sql/05_uppgift_2_set_operations.sql` | KLAR |
| Egen fråga 3 med regex + motivering | `sql/06_uppgift_2_regex.sql` | KLAR |

## Uppgift 3 – BONUS (krävs för VG) (`src/bonus_analysis.py`)

| Krav | Status |
|---|---|
| Python + SQL-frågor | KLAR |
| Kombinera Tabell 3 och 4: Beslut, Län, Kommun för alla ansökningar | KLAR |
| Samma beslut i alla kommuner? | KLAR |
| Hur många ansökningar omfattar flera kommuner? | KLAR |
| Vilken utbildningsanordnare är verksam i flest kommuner? | KLAR |

## Uppgift 4 – README

| Krav | Status |
|---|---|
| Kort README så att man snabbt förstår arbetet | KLAR |
| Relevanta screenshots med förklarande text | KLAR (`screenshots/`, `visualizations/`) |

## Uppgift 5 – video och slides

| Krav | Status |
|---|---|
| Presentation (ppt/keynote eller liknande) | KLAR (`presentation/the_skool_presentation.pptx`) |
| Presentation som PDF i repot | KLAR (`presentation/the_skool_presentation.pdf`) |
| Video 5–10 min, delad skärm | ATT GÖRA (Vitaliia spelar in) |
| Bonusen presenteras i videon | ATT GÖRA (slide 11) |

## Inlämning

| Krav | Status |
|---|---|
| Länk till GitHub-repo med presentationen som PDF | ATT GÖRA (lämna in i studentportalen) |
| Länk till video som alla med länken kan se | ATT GÖRA |

## LLM-användning

| Krav | Status |
|---|---|
| Notering där LLM har använts | KLAR (`docs/ai_usage.md`) |

## Betygskriterier

| Kriterium | Hur det uppfylls |
|---|---|
| G: alla uppgifter utom BONUS | Uppgift 0–2, 4, 5 |
| G: kan förklara i videon | Kommentarer i SQL-filerna + övning |
| VG: BONUS löst | Uppgift 3 |
| VG: högre nivå än G | Datakvalitetskontroller, tester, reproducerbar pipeline, diagram |
| VG: korrekt terminologi | Begreppen i `docs/` och i presentationen |
| VG: god kodkvalitet | Tydliga namn, en fil per uppgift, felhantering, pytest |
