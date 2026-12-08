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
python -m src.make_charts         # alla diagram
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
│   ├── visualize.py              # Diagramfunktioner
│   ├── make_charts.py            # Skapar alla diagram i visualizations/
│   ├── make_screenshots.py       # Sparar riktig terminalutdata som bilder i screenshots/
│   └── make_presentation.py      # Skapar presentationen (pptx + pdf)
├── tests/                        # pytest (23 tester)
├── visualizations/               # Diagram (PNG)
├── screenshots/                  # Skärmdumpar av terminalutdata
├── presentation/                 # Presentationen (pptx + PDF)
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

![Datakvalitetskontroller i terminalen](screenshots/02_data_quality.png)

## Resultat

### Uppgift 1 – Grundläggande EDA

**a) Antal ansökningar per utbildningsområde**

![Antal ansökningar per utbildningsområde](visualizations/1a_ansokningar_per_omrade.png)

Flest ansökningar finns inom Ekonomi, administration och försäljning (239), Teknik och
tillverkning (221) och Data/IT (220).

**b–c) Beviljade och avslagna per utbildningsområde**

![Beviljade och avslagna per område](visualizations/1bc_beviljade_avslagna_per_omrade.png)

Av 1 184 ansökningar beviljades 462 (39 %). Teknik och tillverkning fick flest beviljade (117).
Data/IT fick flest avslag (189).

![Beviljandegrad per område](visualizations/1bc_beviljandegrad_per_omrade.png)

Data/IT har lägst beviljandegrad av alla områden: **14,1 %** (31 av 220), jämfört med
39 % totalt.

**d–f) Data/IT.** De 31 beviljade Data/IT-ansökningarna är utspridda på 30 olika
utbildningsnamn, främst inom IT-säkerhet, moln/infrastruktur, test och spelutveckling.
Flest avslag fick Fullstack Developer (6), Pythonutvecklare inriktning AI (5) och
Webbutvecklare inom .NET (5). Nackademin har flest beviljade Data/IT-ansökningar (7).

**g) Topp 5 län efter beviljade ansökningar**

![Topp 5 län](visualizations/1g_topp5_lan.png)

I Tabell 3 står 103 beviljade program som län = *Flera kommuner*. Därför finns två versioner:

| Version | Topp 5 |
|---|---|
| Endast Tabell 3, utan *Flera kommuner* (`sql/03`) | Västra Götaland 89, Stockholm 89, Skåne 45, Jönköping 19, Östergötland 18 |
| Med riktiga län från Tabell 4 (bonus, diagrammet) | Stockholm 135, Västra Götaland 122, Skåne 77, Jönköping 34, Västerbotten 29 |

**h) Andel distans och bunden per område**

![Andel distans](visualizations/1h_andel_distans.png)

Totalt är 47 % av ansökningarna distansutbildningar. Inom Data/IT är bara 24,5 % distans.
Andelen är högst inom Hälso- och sjukvård (72 %).

**i) Utbildningar med ordet AI.** 48 ansökningar (37 olika namn) innehåller ordet *AI*,
men bara **2** beviljades. Matchningen görs med regex och ordgräns (`\bAI\b`). En enkel
`ILIKE '%ai%'` hade gett 56 träffar, bland annat felaktiga som *Sustainability* och *Supply Chain*.

![Uppgift 1i i terminalen](screenshots/03_uppgift_1_i_ai.png)

### Uppgift 2 – Datadrivna beslut

| # | Fråga | Teknik | Fil |
|---|---|---|---|
| 2.1 | Vilka tre anordnare har flest beviljade platser per område, och hur stor andel? | `RANK()`, `SUM() OVER (PARTITION BY)`, `QUALIFY` | `sql/04_…` |
| 2.2 | I vilka län söktes Data/IT men inget beviljades? | `EXCEPT` | `sql/05_…` |
| 2.3 | Vilken Data/IT-inriktning har högst beviljandegrad? | `regexp_matches` | `sql/06_…` |

**2.1** ![Data/IT-platser per anordnare](visualizations/2_1_data_it_platser_per_anordnare.png)

Data/IT är ett koncentrerat område. Nackademin har 525 beviljade platser (22 %),
mer än dubbelt så många som tvåan. I Ekonomi och Teknik har ingen anordnare över 9 %.

**2.2** Nio län hade Data/IT-ansökningar men inga beviljade: Blekinge, Dalarna, Gävleborg,
Jönköping, Norrbotten, Värmland, Västerbotten, Västmanland och Örebro (flest avslag: Örebro, 5).

![EXCEPT i terminalen](screenshots/05_set_operation_except.png)

**2.3** ![Beviljandegrad per inriktning](visualizations/2_3_beviljandegrad_inriktning.png)

Moln (33 %) och cybersäkerhet (25 %) beviljas oftare än allmän utveckling (9 %) och AI (3 %).

### Uppgift 3 – Bonus: flera kommuner (Python + DuckDB)

`src/bonus_analysis.py` skapar vyn `ansokningar_kommuner`. Program i en kommun hämtas från
Tabell 3, och program i flera kommuner får en rad per kommun från Tabell 4 (`UNION ALL`).
Därmed har varje ansökan riktiga värden för Beslut, Län och Kommun.

| Fråga | Svar |
|---|---|
| Samma beslut i alla kommuner? | **Ja.** Alla 295 ansökningar har exakt ett beslut i alla sina kommuner. |
| Hur många ansökningar omfattar flera kommuner? | **295** (103 beviljade), i snitt 2,8 kommuner per ansökan. |
| Vilken anordnare är verksam i flest kommuner? | **YH Akademin AB**: beviljade program i 20 kommuner (sökte i 38). |

![Bonusanalysen i terminalen](screenshots/bonus_analysis.png)

![Anordnare i flest kommuner](visualizations/3_anordnare_flest_kommuner.png)

### Slutsatser och rekommendationer till The Skool

**Fakta från datan**

- Data/IT har många ansökningar (220) men lägst beviljandegrad (14 %).
- Inom Data/IT beviljas moln och cybersäkerhet oftare. AI och allmän utveckling beviljas sällan.
- Data/IT-marknaden domineras av en anordnare (Nackademin, 22 % av platserna).
- Distans är ovanligt inom Data/IT (24,5 %) jämfört med totalt (47 %).

**Tolkning och rekommendationer**

1. Om The Skool söker inom Data/IT bör de prioritera **moln/infrastruktur och cybersäkerhet**
   framför breda utvecklarprogram och AI, där konkurrensen om besluten är hård.
2. Konkurrensen om platserna är hårdast i Stockholm och Västra Götaland. Ansökningar i län
   utan beviljade Data/IT-program (t.ex. Örebro) kräver extra stark förankring i arbetslivet.
3. Program i flera kommuner får samma beslut överallt. Det är alltså ansökans kvalitet
   som bedöms, inte varje ort. Att söka i flera kommuner är en möjlig väg att växa geografiskt.

**Begränsningar**

- En *ansökan* är en anordnares ansökan till MYH, inte studenters. Antal beviljade program
  visar MYH:s bedömning av arbetsmarknadens behov, inte hur många studenter som söker.
- Bara ett år (2025) analyseras, så trender över tid kan inte bedömas.
- Samma utbildning kan stavas olika (t.ex. *Data Engineer* och *Data engineer*). Namnen
  har inte normaliserats, eftersom det skulle ändra källdatans betydelse.
- Regex-indelningen i inriktningar är en förenkling: 54 Data/IT-program matchar ingen inriktning.

## Tester

```powershell
python -m pytest
```

Testerna (23 st) bygger en ny databas i minnet från Excelfilen och kontrollerar:

- att alla rader läses in och att schemat stämmer;
- att alla datakvalitetskontroller ger 0 fel;
- att varje analysfil i `sql/` kan köras utan SQL-fel;
- att den kombinerade vyn i bonusen behåller alla 1 184 ansökningar och att Python-svaret
  stämmer med Tabell 3.

Alla diagram skapas om med `python -m src.make_charts`.

## Presentation och video

- Presentation (PDF): [presentation/the_skool_presentation.pdf](presentation/the_skool_presentation.pdf) (talarmanus finns i anteckningarna i pptx-filen)
- Video (5–10 min): <!-- TODO: länk som alla med länken kan se -->

## LLM-användning

Se [docs/ai_usage.md](docs/ai_usage.md).

## Författare

Vitaliia Sivakova, Nackademin
