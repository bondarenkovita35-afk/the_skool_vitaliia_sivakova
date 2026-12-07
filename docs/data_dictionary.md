# Datakatalog (data dictionary)

Källa: Myndigheten för yrkeshögskolan (MYH), *Resultat ansökningsomgång 2025*
(`data/raw/resultat-ansokningsomgang-2025.xlsx`, hämtad 2026-12-01 från
[myh.se](https://www.myh.se/yrkeshogskolan/resultat-ansokningsomgangar/resultat-for-program)).

Viktigt: en **ansökan** här är en ansökan från en *utbildningsanordnare* om att få bedriva
ett YH-program, inte en ansökan från en student.

## Tabell `ansokningar` (från Tabell 3)

**Granularitet:** en rad per ansökan. **Nyckel:** `diarienummer` (unik, 1 184 rader).

| Kolumn | Typ | Original i Excel | Beskrivning |
|---|---|---|---|
| `utbildningsomrade` | VARCHAR | Utbildningsområde | 14 områden, t.ex. `Data/IT` |
| `sun5_inriktning` | VARCHAR | SUN5 inriktning | Kod för inriktning |
| `sun5_inriktning_namn` | VARCHAR | SUN5 inriktning namn | Namn på inriktning |
| `utbildningsnamn` | VARCHAR | Utbildningsnamn | Programmets namn |
| `beslut` | VARCHAR | Beslut | `Beviljad` (462), `Avslag` (721), `Återkallad` (1) |
| `diarienummer` | VARCHAR | Diarienummer | Unikt id, t.ex. `MYH 2025/3168` |
| `flera_kommuner` | VARCHAR | Flera kommuner | `Ja` / `Nej` |
| `antal_kommuner` | INTEGER | Antal kommuner | Antal studieorter |
| `lan` | VARCHAR | Län | `Flera kommuner` om programmet går i flera kommuner |
| `kommun` | VARCHAR | Kommun | `Flera kommuner` om programmet går i flera kommuner |
| `yh_poang` | INTEGER | YH-poäng | Programmets omfattning |
| `studieform` | VARCHAR | Studieform | `Bunden` (630) / `Distans` (554) |
| `studietakt_procent` | INTEGER | Studietakt % | t.ex. 100 = heltid |
| `examenstyp` | VARCHAR | Examenstyp | `Yrkeshögskoleexamen` (1 144), `KvalificeradYrkeshögskoleexamen` (23, skrivet ihop i källan), `Ingen` (17) |
| `seqf_niva` | INTEGER | SeQF nivå | NULL för 17 rader där examenstyp = `Ingen` |
| `smalt_yrkesomrade` | VARCHAR | Smalt yrkesområde | `Ja` / `Nej` |
| `utbildningsanordnare` | VARCHAR | Utbildningsanordnare administrativ enhet | Skolan som ansöker |
| `huvudmannatyp` | VARCHAR | Huvudmannatyp | `Privat` (984), `Kommun` (176), `Region` (24) |
| `sokta_omgangar` | INTEGER | Sökta utbildningsomgångar | |
| `beviljade_omgangar` | INTEGER | Beviljade utbildningsomgångar | 0 vid avslag |
| `sokta_platser_per_omgang` | INTEGER | Sökta platser per utbildningsomgång | |
| `sokta_platser_totalt` | INTEGER | Sökta platser totalt | |
| `beviljade_platser_totalt` | INTEGER | Beviljade platser totalt | 0 vid avslag |

## Tabell `flera_kommuner` (från Tabell 4)

**Granularitet:** en rad per (ansökan, kommun), endast för program i flera kommuner.
**Nyckel:** (`diarienummer`, `kommun`), 836 rader.

| Kolumn | Typ | Beskrivning |
|---|---|---|
| `utbildningsomrade` | VARCHAR | Som i Tabell 3 |
| `utbildningsnamn` | VARCHAR | Som i Tabell 3 |
| `beslut` | VARCHAR | Beslut |
| `diarienummer` | VARCHAR | Främmande nyckel till `ansokningar.diarienummer` |
| `lan` | VARCHAR | Riktigt län för kommunen |
| `kommun` | VARCHAR | Riktig kommun |
| `antal_kommuner` | INTEGER | Antal kommuner för ansökan |

## Relation mellan tabellerna

`ansokningar (1) —— (0..N) flera_kommuner` via `diarienummer`.

En JOIN mellan tabellerna ger **flera rader per ansökan**. Räkna därför ansökningar med
`COUNT(DISTINCT diarienummer)` efter en sådan JOIN, inte med `COUNT(*)`.

## Transformationer vid inläsning

Se `sql/01_data_ingestion.sql`. Själva Excelfilen ändras aldrig.

1. Kolumnnamn i snake_case utan mellanslag och å/ä/ö.
2. `TRIM()` på textkolumner: 130 celler i Tabell 3 hade mellanslag i början eller slutet.
3. Talkolumner konverteras till `INTEGER`.

## Datakvalitet

Se `sql/02_data_quality.sql`. Elva kontroller ger alla 0 fel: unika id, tillåtna värden,
mellanslag och att tabellerna hänger ihop åt båda hållen.
