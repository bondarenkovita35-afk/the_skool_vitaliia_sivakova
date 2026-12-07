# The Skool – analys av MYH:s ansökningsomgång 2025

SQL-analys med **DuckDB** av vilka YH-program som beviljades och avslogs i
Myndigheten för yrkeshögskolans (MYH) ansökningsomgång 2025. Syftet är att hjälpa
utbildningsanordnaren **The Skool** att fatta datadrivna beslut om vilka program
de ska söka.

> En *ansökan* i datan är en ansökan från en utbildningsanordnare om att få bedriva
> ett YH-program, inte en ansökan från en student.

## Innehåll

- [Datakälla](#datakälla)
- [Kom igång](#kom-igång)
- [Projektstruktur](#projektstruktur)
- [Datakvalitet](#datakvalitet)
- [Resultat](#resultat)
- [Tester](#tester)
- [Presentation och video](#presentation-och-video)
- [LLM-användning](#llm-användning)

## Datakälla

| | |
|---|---|
| Utgivare | Myndigheten för yrkeshögskolan (MYH) |
| Fil | *Resultat ansökningsomgång 2025* (`data/raw/resultat-ansokningsomgang-2025.xlsx`) |
| Länk | <https://www.myh.se/yrkeshogskolan/resultat-ansokningsomgangar/resultat-for-program> |
| Hämtad | 2026-12-01 |
| Tabeller | **Tabell 3**: alla 1 184 ansökningar. **Tabell 4**: kommuner för program i flera kommuner (836 rader) |

Kolumner och typer beskrivs i [docs/data_dictionary.md](docs/data_dictionary.md).

## Kom igång

Kräver Python 3.11+ och Git. Allt är gratis och körs lokalt.

```powershell
git clone https://github.com/bondarenkovita35-afk/the_skool_vitaliia_sivakova.git
cd the_skool_vitaliia_sivakova
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

Bygg databasen (läser Excelfilen med DuckDB:s `read_xlsx()`) och kör kontrollerna:

```powershell
python run_sql.py --build sql/02_data_quality.sql
```

Kör en analys:

```powershell
python run_sql.py sql/03_uppgift_1_eda.sql
python run_sql.py sql/04_uppgift_2_window_functions.sql
python -m src.bonus_analysis
```

Databasen sparas i `database/the_skool.duckdb`. Den finns inte i Git, eftersom den
alltid kan byggas om från Excelfilen med kommandot ovan.

## Projektstruktur

```text
the_skool_vitaliia_sivakova/
├── data/raw/                     # Original-Excelfilen från MYH (ändras aldrig)
├── database/                     # DuckDB-databasen (skapas lokalt, ignoreras av Git)
├── sql/
│   ├── 01_data_ingestion.sql     # Uppgift 0: read_xlsx() -> tabeller
│   ├── 02_data_quality.sql       # Datakvalitetskontroller
│   ├── 03_uppgift_1_eda.sql      # Uppgift 1 a–i
│   ├── 04_uppgift_2_window_functions.sql
│   ├── 05_uppgift_2_set_operations.sql
│   └── 06_uppgift_2_regex.sql
├── src/
│   ├── database.py               # Anslutning, sökvägar, körning av SQL-filer
│   ├── bonus_analysis.py         # Uppgift 3 (Python + DuckDB)
│   └── visualize.py              # Diagram till visualizations/
├── tests/                        # pytest
├── visualizations/               # Diagram (PNG)
├── screenshots/                  # Skärmdumpar till README
├── presentation/                 # Presentationen som PDF
├── docs/                         # Datakatalog, kravlista, LLM-användning
├── run_sql.py                    # Kör SQL-filer från terminalen
└── requirements.txt
```

## Datakvalitet

Innan analysen kontrolleras datan i `sql/02_data_quality.sql`:

- `diarienummer` är unikt i Tabell 3 (1 184 ansökningar, inga dubbletter).
- `beslut` har bara värdena `Beviljad` (462), `Avslag` (721) och `Återkallad` (1).
- 130 textceller hade mellanslag i början eller slutet. De tas bort med `TRIM()`.
- Varje ansökan i Tabell 4 finns i Tabell 3, och varje ansökan med `Flera kommuner = Ja`
  i Tabell 3 finns i Tabell 4.
- `seqf_niva` saknas för 17 program med examenstyp `Ingen`. Det är förväntat.

Tabell 4 har en rad per kommun, så en JOIN med Tabell 3 ger flera rader per ansökan.
Därför räknas ansökningar då med `COUNT(DISTINCT diarienummer)`.

## Resultat

### Uppgift 1 – Grundläggande EDA

**a) Antal ansökningar per utbildningsområde**

![Antal ansökningar per utbildningsområde](visualizations/1a_ansokningar_per_omrade.png)

Flest ansökningar finns inom Ekonomi, administration och försäljning (239), Teknik och
tillverkning (221) och Data/IT (220).

<!-- TODO (Vitaliia): resultat och kort tolkning för b–i, med skärmdumpar i screenshots/ -->

### Uppgift 2 – Datadrivna beslut

<!-- TODO (Vitaliia): de tre frågorna, motivering och resultat -->

### Uppgift 3 – Bonus: flera kommuner

<!-- TODO (Vitaliia): svar på de tre bonusfrågorna -->

### Slutsatser och rekommendationer till The Skool

<!-- TODO (Vitaliia): skilj på fakta från datan, tolkning och rekommendation.
Antal beviljade program visar MYH:s beslut, inte direkt studenternas efterfrågan. -->

## Tester

```powershell
python -m pytest
```

Testerna bygger en ny databas i minnet från Excelfilen och kontrollerar:

- att alla rader läses in och att schemat stämmer;
- att alla datakvalitetskontroller ger 0 fel;
- att varje analysfil i `sql/` kan köras utan SQL-fel.

## Presentation och video

- Presentation (PDF): `presentation/` <!-- TODO: lägg till PDF -->
- Video (5–10 min): <!-- TODO: länk som alla med länken kan se -->

## LLM-användning

Se [docs/ai_usage.md](docs/ai_usage.md).

## Författare

Vitaliia Sivakova, Nackademin
