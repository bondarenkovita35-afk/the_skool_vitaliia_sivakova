# Disposition: presentation och video (5–10 min)

Målgrupp: ledningen på The Skool. Skärmdelning: slides + VS Code/terminal.
Ungefärlig tid per del står inom parentes.

| # | Slide | Innehåll | Visa |
|---|---|---|---|
| 1 | **Introduktion** (0:30) | Vem du är, vad The Skool behöver veta | Titelslide |
| 2 | **Syfte och frågeställningar** (0:30) | Vilka program har chans att beviljas? Var finns konkurrensen? | Punktlista |
| 3 | **Datakälla** (0:30) | MYH, ansökningsomgång 2025, Tabell 3 och 4, 1 184 ansökningar | Skärmdump av myh.se/Excel |
| 4 | **DuckDB och SQL** (0:45) | Varför DuckDB (analytisk databas, läser Excel direkt), `read_xlsx()` | `sql/01_data_ingestion.sql` |
| 5 | **Datakvalitet** (0:45) | 11 kontroller, 0 fel; TRIM av 130 celler; granularitet | Resultat av `02_data_quality.sql` |
| 6–7 | **EDA, Uppgift 1** (2:00) | De viktigaste resultaten a–i, särskilt Data/IT | Diagram + en SQL-fråga live |
| 8 | **Avancerade SQL-funktioner, Uppgift 2** (1:30) | Dina 3 frågor: window function, set-operation, regex | SQL + resultat |
| 9 | **Python och DuckDB, bonus** (1:00) | Kombination av Tabell 3 + 4, svaren på 3 frågor | `src/bonus_analysis.py` |
| 10 | **Resultat** (0:30) | 3–4 viktigaste siffrorna | Sammanfattning |
| 11 | **Rekommendationer till The Skool** (0:45) | Vad ska de söka/undvika, och varför | Punktlista |
| 12 | **Slutsats** (0:15) | Begränsningar i datan + nästa steg | |

## Tips

- Skilj på **fakta** ("Data/IT hade 220 ansökningar"), **tolkning** och **rekommendation**.
- Antal beviljade program visar MYH:s beslut, inte direkt hur många studenter som söker.
- Visa minst en fråga live i terminalen: `python run_sql.py sql/03_uppgift_1_eda.sql`.
- Exportera slides till PDF och lägg den i `presentation/`.
- Gratis verktyg: Google Slides, Canva Free eller LibreOffice Impress för slides;
  OBS Studio eller Teams/Zoom-inspelning för video; YouTube (olistad) eller Google Drive
  ("Alla med länken kan visa") för delning.
