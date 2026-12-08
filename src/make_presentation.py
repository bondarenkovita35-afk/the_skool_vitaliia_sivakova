"""Build the presentation (presentation/the_skool_presentation.pptx) from the project's charts.

Every number on the slides comes from the SQL results described in README.md.
Speaker notes (manus) are added to each slide for the video.

Run from the repo root (after `python -m src.make_charts`):
    python -m src.make_presentation
The PDF is exported separately (PowerPoint: File > Export > PDF, or LibreOffice).
"""

import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

from src.database import REPO_ROOT

OUTPUT = REPO_ROOT / "presentation" / "the_skool_presentation.pptx"
CHARTS = REPO_ROOT / "visualizations"
SCREENSHOTS = REPO_ROOT / "screenshots"

NAVY = RGBColor(0x1B, 0x3A, 0x5C)
BLUE = RGBColor(0x2A, 0x6F, 0x97)
CORAL = RGBColor(0xE0, 0x7A, 0x5F)
GREY = RGBColor(0x55, 0x5F, 0x6B)
LIGHT = RGBColor(0xF2, 0xF5, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Calibri"

SLIDE_W, SLIDE_H = Inches(13.333), Inches(7.5)


def _text(slide, left, top, width, height, text, size=18, color=GREY, bold=False, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    for index, line in enumerate(text.split("\n")):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        run = paragraph.add_run()
        run.text = line
        run.font.size, run.font.bold, run.font.name = Pt(size), bold, FONT
        run.font.color.rgb = color
    return box


def _bullets(slide, left, top, width, height, items, size=18):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.space_after = Pt(10)
        bullet = paragraph.add_run()
        bullet.text = "•  "
        bullet.font.color.rgb, bullet.font.size, bullet.font.bold = CORAL, Pt(size), True
        run = paragraph.add_run()
        run.text = item
        run.font.size, run.font.name = Pt(size), FONT
        run.font.color.rgb = GREY
    return box


def _picture(slide, path: Path, left, top, max_width, max_height):
    """Add an image scaled to fit the box, keeping its aspect ratio, centred in the box."""
    with Image.open(path) as image:
        ratio = image.width / image.height
    width, height = max_width, int(max_width / ratio)
    if height > max_height:
        height, width = max_height, int(max_height * ratio)
    slide.shapes.add_picture(str(path), left + (max_width - width) // 2, top + (max_height - height) // 2,
                             Emu(width), Emu(height))


def _code(slide, left, top, width, height, code: str, size=13):
    """Dark box with monospaced code, like an editor window."""
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(0x1E, 0x1E, 0x1E)
    box.line.fill.background()
    code_box = _text(slide, left + Inches(0.15), top + Inches(0.15), width - Inches(0.2), height - Inches(0.2),
                     code, size=size, color=RGBColor(0xD4, 0xD4, 0xD4))
    for paragraph in code_box.text_frame.paragraphs:
        for run in paragraph.runs:
            run.font.name = "Consolas"


def _content_slide(prs, title, notes, number):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, Inches(1.1))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()
    _text(slide, Inches(0.6), Inches(0.22), Inches(11.5), Inches(0.8), title, size=30, color=WHITE, bold=True)
    _text(slide, Inches(12.2), Inches(7.0), Inches(0.9), Inches(0.4), str(number), size=12, align=PP_ALIGN.RIGHT)
    _text(slide, Inches(0.6), Inches(7.0), Inches(8), Inches(0.4),
          "The Skool · MYH ansökningsomgång 2025", size=12)
    slide.notes_slide.notes_text_frame.text = notes
    return slide


def _key_number(slide, left, top, value, label, color=BLUE):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, Inches(2.85), Inches(1.9))
    card.fill.solid()
    card.fill.fore_color.rgb = LIGHT
    card.line.fill.background()
    _text(slide, left, top + Inches(0.2), Inches(2.85), Inches(0.9), value, size=40, color=color, bold=True,
          align=PP_ALIGN.CENTER)
    _text(slide, left + Inches(0.15), top + Inches(1.1), Inches(2.55), Inches(0.8), label, size=14,
          align=PP_ALIGN.CENTER)


def build() -> Path:
    prs = Presentation()
    prs.slide_width, prs.slide_height = SLIDE_W, SLIDE_H

    # 1 Titel
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, SLIDE_H)
    background.fill.solid()
    background.fill.fore_color.rgb = NAVY
    background.line.fill.background()
    _text(slide, Inches(0.9), Inches(2.2), Inches(11.5), Inches(1.2), "Var ska The Skool söka YH-program?",
          size=44, color=WHITE, bold=True)
    _text(slide, Inches(0.9), Inches(3.4), Inches(11.5), Inches(0.8),
          "SQL-analys av MYH:s ansökningsomgång 2025 med DuckDB och Python", size=24, color=WHITE)
    _text(slide, Inches(0.9), Inches(5.6), Inches(11.5), Inches(0.6), "Vitaliia Sivakova · Nackademin",
          size=18, color=RGBColor(0xC9, 0xD6, 0xDF))
    slide.notes_slide.notes_text_frame.text = (
        "Hej! Jag heter Vitaliia Sivakova. I den här presentationen visar jag hur The Skool kan använda "
        "data från Myndigheten för yrkeshögskolan för att bestämma vilka YH-program de ska söka."
    )

    # 2 Syfte
    slide = _content_slide(prs, "Syfte och frågeställningar", (
        "Syftet är att ge The Skool ett datadrivet underlag. Jag besvarar grundfrågorna i uppgift 1, "
        "tre egna frågor i uppgift 2 och bonusfrågorna om program i flera kommuner."
    ), 2)
    _bullets(slide, Inches(0.8), Inches(1.6), Inches(11.5), Inches(5), [
        "Vilka utbildningsområden får flest ansökningar – och flest beviljade?",
        "Hur går det för Data/IT, och vilka inriktningar beviljas?",
        "Var finns konkurrenterna – vilka anordnare och vilka län?",
        "Hur fungerar program som drivs i flera kommuner? (bonus)",
        "Vad bör The Skool göra – och vad säger datan inte?",
    ], size=22)

    # 3 Datakälla
    slide = _content_slide(prs, "Datakälla", (
        "Datan kommer från MYH: Resultat ansökningsomgång 2025. Tabell 3 har en rad per ansökan, totalt 1 184. "
        "Tabell 4 visar vilka kommuner som ingår när ett program drivs i flera kommuner. "
        "Viktigt: en ansökan här är en skolas ansökan om att få driva ett program, inte en students ansökan."
    ), 3)
    _key_number(slide, Inches(0.8), Inches(1.7), "1 184", "ansökningar\n(Tabell 3)")
    _key_number(slide, Inches(3.9), Inches(1.7), "836", "rader ansökan + kommun\n(Tabell 4)")
    _key_number(slide, Inches(7.0), Inches(1.7), "462", "beviljade (39 %)")
    _key_number(slide, Inches(10.1), Inches(1.7), "14", "utbildningsområden")
    _bullets(slide, Inches(0.8), Inches(4.1), Inches(11.8), Inches(2.8), [
        "Källa: myh.se – Resultat ansökningsomgång 2025 (Excel), hämtad 2026-12-01",
        "En ansökan = en utbildningsanordnares ansökan om att få driva ett YH-program",
        "Originalfilen sparas oförändrad i data/raw – allt kan byggas om från den",
    ])

    # 4 DuckDB och SQL
    slide = _content_slide(prs, "DuckDB och SQL", (
        "Jag använder DuckDB, en analytisk databas som körs lokalt och kan läsa Excel direkt med read_xlsx. "
        "Rubrikraden ligger på rad 7, därför anger jag range. Vid inläsningen byter jag kolumnnamn, tar bort "
        "mellanslag med TRIM och gör om talen till heltal. Varje uppgift har en egen SQL-fil."
    ), 4)
    _text(slide, Inches(0.8), Inches(1.5), Inches(6.2), Inches(0.5), "Pipeline", size=20, color=NAVY, bold=True)
    _bullets(slide, Inches(0.8), Inches(2.1), Inches(6.2), Inches(4.5), [
        "Excel (MYH)  →  read_xlsx()  →  DuckDB",
        "01 inläsning · 02 datakvalitet · 03–06 analys",
        "Python: kör SQL-filer, bonus, diagram",
        "pytest: 23 automatiska tester",
    ])
    code = (
        "CREATE OR REPLACE TABLE ansokningar AS\n"
        "SELECT TRIM(\"Utbildningsområde\") AS utbildningsomrade,\n"
        "       TRIM(\"Beslut\")            AS beslut,\n"
        "       ...\n"
        "FROM read_xlsx(\n"
        "    'data/raw/resultat-ansokningsomgang-2025.xlsx',\n"
        "    sheet = 'Tabell 3',\n"
        "    range = 'A7:AB1191', header = true);"
    )
    _code(slide, Inches(6.6), Inches(1.6), Inches(6.2), Inches(2.9), code)

    # 5 Datakvalitet
    slide = _content_slide(prs, "Datakvalitet – 11 kontroller, 0 fel", (
        "Innan analysen kontrollerar jag datan. Diarienummer är unikt, besluten har bara tre värden, och "
        "tabellerna hänger ihop åt båda hållen. Viktigast: Tabell 4 har flera rader per ansökan. "
        "Efter en JOIN måste jag därför räkna COUNT DISTINCT diarienummer, annars räknas ansökningar flera gånger."
    ), 5)
    _bullets(slide, Inches(0.6), Inches(1.5), Inches(5.6), Inches(5.3), [
        "Diarienummer unikt – 1 184 ansökningar",
        "Beslut: Beviljad 462 · Avslag 721 · Återkallad 1",
        "130 celler med mellanslag → TRIM()",
        "Tabell 3 ↔ Tabell 4 hänger ihop åt båda hållen",
        "1:N-relation → COUNT(DISTINCT diarienummer) efter JOIN",
    ], size=17)
    _picture(slide, SCREENSHOTS / "02_data_quality.png", Inches(6.4), Inches(1.4), Inches(6.5), Inches(5.4))

    # 6 EDA beviljade/avslagna
    slide = _content_slide(prs, "Uppgift 1: Ansökningar och beslut per område", (
        "Ekonomi, Teknik och Data/IT har flest ansökningar. Teknik och tillverkning får flest beviljade, 117. "
        "Data/IT får flest avslag, 189. Jag använder WHERE för att filtrera på beslut och GROUP BY per område."
    ), 6)
    _picture(slide, CHARTS / "1bc_beviljade_avslagna_per_omrade.png", Inches(0.5), Inches(1.3), Inches(8.3),
             Inches(5.6))
    _bullets(slide, Inches(9.0), Inches(1.8), Inches(3.9), Inches(5), [
        "Flest ansökningar: Ekonomi 239, Teknik 221, Data/IT 220",
        "Flest beviljade: Teknik 117",
        "Flest avslag: Data/IT 189",
    ], size=17)

    # 7 Beviljandegrad
    slide = _content_slide(prs, "Data/IT har lägst beviljandegrad: 14 %", (
        "Här räknar jag andelen beviljade per område med COUNT FILTER delat med COUNT. Data/IT har lägst "
        "beviljandegrad av alla områden, 31 av 220, alltså 14 procent jämfört med 39 procent totalt. "
        "Det betyder hård konkurrens om besluten inom IT."
    ), 7)
    _picture(slide, CHARTS / "1bc_beviljandegrad_per_omrade.png", Inches(0.5), Inches(1.3), Inches(8.3),
             Inches(5.6))
    _key_number(slide, Inches(9.4), Inches(1.8), "31 / 220", "Data/IT beviljade", color=CORAL)
    _key_number(slide, Inches(9.4), Inches(4.1), "39 %", "beviljandegrad totalt")

    # 8 Län, distans, AI
    slide = _content_slide(prs, "Uppgift 1: Län, distans och AI", (
        "Topp fem län: Stockholm och Västra Götaland leder. Program i flera kommuner står som Flera kommuner i "
        "Tabell 3; med Tabell 4 räknas de i sina riktiga län. Distans är ovanligt inom Data/IT, 24,5 procent. "
        "48 ansökningar innehåller ordet AI, men bara 2 beviljades. Jag använder regex med ordgräns så att "
        "ord som Sustainability inte räknas."
    ), 8)
    _picture(slide, CHARTS / "1g_topp5_lan.png", Inches(0.5), Inches(1.3), Inches(6.6), Inches(2.9))
    _code(slide, Inches(0.6), Inches(4.4), Inches(6.4), Inches(2.3), (
        "-- 1i) Utbildningar med ordet AI\n"
        "SELECT COUNT(*) AS antal_ansokningar,\n"
        "       COUNT(*) FILTER (WHERE beslut = 'Beviljad')\n"
        "                AS antal_beviljade\n"
        "FROM ansokningar\n"
        "WHERE regexp_matches(utbildningsnamn, '\\bAI\\b');\n"
        "-- Resultat: 48 ansökningar, 2 beviljade"
    ))
    _bullets(slide, Inches(7.4), Inches(1.6), Inches(5.5), Inches(5.2), [
        "Topp 5 län: Stockholm 135, Västra Götaland 122, Skåne 77, Jönköping 34, Västerbotten 29",
        "Distans: 47 % totalt – men bara 24,5 % inom Data/IT",
        "AI: 48 ansökningar, endast 2 beviljade",
        r"Regex \bAI\b undviker falska träffar (ILIKE '%ai%' ger 56)",
    ], size=17)

    # 9 Window function
    slide = _content_slide(prs, "Uppgift 2.1: Konkurrenter per område (window function)", (
        "Min första egna fråga: vilka anordnare har flest beviljade platser i varje område, och hur stor andel? "
        "RANK OVER PARTITION BY rankar inom varje område, och SUM OVER ger områdets totala platser på samma rad. "
        "Data/IT är koncentrerat: Nackademin har 22 procent av platserna."
    ), 9)
    _picture(slide, CHARTS / "2_1_data_it_platser_per_anordnare.png", Inches(0.5), Inches(1.3), Inches(7.6),
             Inches(5.6))
    _bullets(slide, Inches(8.4), Inches(1.6), Inches(4.5), Inches(5.2), [
        "RANK() OVER (PARTITION BY område ORDER BY platser DESC)",
        "SUM(platser) OVER (PARTITION BY område) → andel",
        "Data/IT: Nackademin 525 platser = 22 %",
        "Ekonomi och Teknik: ingen över 9 % → mer öppen marknad",
    ], size=16)

    # 10 Set + regex
    slide = _content_slide(prs, "Uppgift 2.2–2.3: EXCEPT och regex", (
        "Fråga två: i vilka län söktes Data/IT men inget beviljades? EXCEPT tar bort län med beviljade program. "
        "Nio län blev kvar. Fråga tre: vilka inriktningar inom Data/IT beviljas? Med regexp_matches delar jag in "
        "namnen. Moln och cybersäkerhet beviljas oftast, AI och allmän utveckling sällan."
    ), 10)
    _text(slide, Inches(0.6), Inches(1.4), Inches(5), Inches(0.5), "2.2 EXCEPT – Data/IT utan beviljade",
          size=18, color=NAVY, bold=True)
    _bullets(slide, Inches(0.6), Inches(2.0), Inches(5), Inches(4.8), [
        "9 län: Blekinge, Dalarna, Gävleborg, Jönköping, Norrbotten, Värmland, Västerbotten, Västmanland, Örebro",
        "Flest avslag: Örebro (5)",
        "Set-operation jämför rader – JOIN lägger ihop kolumner",
    ], size=16)
    _text(slide, Inches(6.0), Inches(1.4), Inches(6.8), Inches(0.5), "2.3 Regex – beviljandegrad per inriktning",
          size=18, color=NAVY, bold=True)
    _picture(slide, CHARTS / "2_3_beviljandegrad_inriktning.png", Inches(6.0), Inches(2.0), Inches(7.0),
             Inches(4.6))

    # 11 Bonus
    slide = _content_slide(prs, "Bonus: Program i flera kommuner (Python + DuckDB)", (
        "I bonusen kombinerar jag Tabell 3 och 4 med UNION ALL i Python, så att varje ansökan får riktigt "
        "beslut, län och kommun. 295 ansökningar gäller flera kommuner, och alla får samma beslut i alla "
        "kommuner. YH Akademin är verksam i flest kommuner, 20 stycken."
    ), 11)
    _key_number(slide, Inches(0.6), Inches(1.6), "295", "ansökningar i flera kommuner")
    _key_number(slide, Inches(0.6), Inches(3.7), "0", "med olika beslut i olika kommuner", color=CORAL)
    _bullets(slide, Inches(3.7), Inches(1.6), Inches(3.9), Inches(5.2), [
        "Samma beslut i alla kommuner: Ja",
        "103 av 295 beviljade, i snitt 2,8 kommuner",
        "Flest kommuner: YH Akademin AB (20)",
        "Tabell 3 + 4 kombineras med UNION ALL",
    ], size=16)
    _picture(slide, CHARTS / "3_anordnare_flest_kommuner.png", Inches(7.6), Inches(1.4), Inches(5.4),
             Inches(5.4))

    # 12 Resultat
    slide = _content_slide(prs, "Resultat i korthet", (
        "Sammanfattning: Data/IT är populärt men svårt att få beviljat. Inom Data/IT går moln och säkerhet "
        "bättre än AI och allmän utveckling. Marknaden domineras av en stor aktör."
    ), 12)
    _key_number(slide, Inches(0.8), Inches(1.8), "14 %", "beviljandegrad Data/IT", color=CORAL)
    _key_number(slide, Inches(3.9), Inches(1.8), "33 %", "beviljandegrad moln")
    _key_number(slide, Inches(7.0), Inches(1.8), "2 / 48", "beviljade AI-program", color=CORAL)
    _key_number(slide, Inches(10.1), Inches(1.8), "22 %", "av Data/IT-platserna hos en anordnare")
    _bullets(slide, Inches(0.8), Inches(4.3), Inches(11.8), Inches(2.5), [
        "Data/IT: många ansökningar, få beviljade",
        "Moln och cybersäkerhet beviljas oftare än AI och bred utveckling",
        "Program i flera kommuner bedöms som en helhet – samma beslut överallt",
    ])

    # 13 Rekommendationer
    slide = _content_slide(prs, "Rekommendationer till The Skool", (
        "Mina rekommendationer: Prioritera moln, infrastruktur och cybersäkerhet om ni söker inom Data/IT. "
        "Var försiktiga med breda utvecklarprogram och AI. Förankra ansökan väl i arbetslivet, särskilt i län "
        "där inget Data/IT-program beviljades. Att driva programmet i flera kommuner kan vara ett sätt att växa."
    ), 13)
    _bullets(slide, Inches(0.8), Inches(1.6), Inches(11.8), Inches(5.2), [
        "Prioritera moln/infrastruktur och cybersäkerhet inom Data/IT",
        "Undvik breda utvecklar- och AI-program utan tydlig nisch – låg beviljandegrad 2025",
        "Stark arbetslivsförankring där inget Data/IT-program beviljades (t.ex. Örebro, Västmanland)",
        "Överväg program i flera kommuner – samma beslut gäller alla orter",
        "Följ upp med fler års data innan stora investeringar",
    ], size=20)

    # 14 Slutsats
    slide = _content_slide(prs, "Slutsats och begränsningar", (
        "Till sist begränsningarna: datan visar MYH:s beslut, inte hur många studenter som söker. "
        "Det är bara ett år, och samma utbildning kan stavas olika. Allt är reproducerbart: databasen byggs om "
        "från Excelfilen och 23 tester kontrollerar resultaten. Tack för att ni lyssnade!"
    ), 14)
    _text(slide, Inches(0.8), Inches(1.5), Inches(5.6), Inches(0.5), "Begränsningar", size=20, color=NAVY,
          bold=True)
    _bullets(slide, Inches(0.8), Inches(2.1), Inches(5.6), Inches(4.7), [
        "Ansökan = skolans ansökan, inte studenters efterfrågan",
        "Bara ett år (2025) – inga trender över tid",
        "Namn stavas olika (Data Engineer / Data engineer)",
        "Regex-indelningen är en förenkling",
    ], size=17)
    _text(slide, Inches(6.9), Inches(1.5), Inches(5.8), Inches(0.5), "Kvalitet i arbetet", size=20, color=NAVY,
          bold=True)
    _bullets(slide, Inches(6.9), Inches(2.1), Inches(5.8), Inches(4.7), [
        "Reproducerbart: python run_sql.py --build",
        "11 datakvalitetskontroller, 23 pytest-tester",
        "En SQL-fil per uppgift, versionshanterat i Git",
        "github.com/bondarenkovita35-afk/the_skool_vitaliia_sivakova",
    ], size=17)

    OUTPUT.parent.mkdir(exist_ok=True)
    prs.save(OUTPUT)
    return OUTPUT


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    missing = [p for p in [*CHARTS.glob("*.png")] if not p.is_file()]
    if not any(CHARTS.glob("*.png")) or missing:
        print("FEL: diagrammen saknas. Kör först:  python -m src.make_charts", file=sys.stderr)
        return 1
    print(f"Sparad: {build().relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
