#!/usr/bin/env python3
"""Rebuild public/downloads/12-english-tenses-cheat-sheet.pdf.

Two-page landscape A4 cheat sheet. All text is at least 12 pt, with leading
of 1.5 × font size. Page 1 is Present + Past; page 2 is Future + notes.
"""
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

OUT = "public/downloads/12-english-tenses-cheat-sheet.pdf"
TITLE = "The 12 English Tenses — Cheat Sheet"
SUBTITLE = "Form, example and use for every tense. Present, past and future — at a glance."

PAGE = landscape(A4)  # 841.8898 x 595.2756
PAGE_W, PAGE_H = PAGE
LEFT = 39.68504
RIGHT = 802.2047
TABLE_W = 762.5197
COL_X = (0.0, 172.0, 322.0, 552.0)
COL_W = (172.0, 150.0, 230.0, 210.5197)
HEADER_H = 32.0
ROW_MIN_H = 34.0
ROW_PAD_Y = 8.0
TABLE_GAP = 18.0
FONT = 12.0
LEADING = FONT * 1.5  # 18
TITLE_SIZE = 17.0
TITLE_LEADING = TITLE_SIZE * 1.5  # 25.5
CELL_PAD_X = 6.0
NOTE_PAD_X = 10.0

INK = (0.070588, 0.078431, 0.101961)
MUTED = (0.419608, 0.447059, 0.501961)
LINE = (0.898039, 0.905882, 0.921569)
INDIGO = (0.309804, 0.27451, 0.898039)
TEAL = (0.058824, 0.462745, 0.431373)
AMBER = (0.705882, 0.32549, 0.035294)
EXAMPLE = (0.215686, 0.188235, 0.690196)
ZEBRA = (0.964706, 0.964706, 0.988235)
NOTE_BG = (0.92549, 0.921569, 0.992157)
WHITE = (1, 1, 1)

SECTIONS = [
    {
        "title": "Present tenses",
        "color": INDIGO,
        "rows": [
            ("Present Simple", "base / verb + -s", "She works in Girona.", "Habits, facts, timetables"),
            ("Present Continuous", "am/is/are + -ing", "I'm working right now.", "Now; temporary; changing"),
            ("Present Perfect", "have/has + past participle", "I've visited Rome.", "Past with a link to now; experience"),
            ("Present Perfect Continuous", "have/has been + -ing", "I've been working all day.", "Duration up to now"),
        ],
    },
    {
        "title": "Past tenses",
        "color": TEAL,
        "rows": [
            ("Past Simple", "verb + -ed / 2nd form", "I worked yesterday.", "Finished past actions"),
            ("Past Continuous", "was/were + -ing", "I was working at 8 p.m.", "In progress in the past"),
            ("Past Perfect", "had + past participle", "I had finished before she arrived.", "An earlier past before another past"),
            ("Past Perfect Continuous", "had been + -ing", "I had been working for hours.", "Duration before a past point"),
        ],
    },
    {
        "title": "Future tenses",
        "color": AMBER,
        "rows": [
            ("Future Simple (will)", "will + base verb", "I'll work tomorrow.", "Decisions now; predictions; promises"),
            ("Future Continuous", "will be + -ing", "I'll be working at noon.", "In progress at a future time"),
            ("Future Perfect", "will have + past participle", "I'll have finished by 5.", "Done before a future point"),
            (
                "Future Perfect Continuous",
                "will have been + -ing",
                "By June, I'll have been working here for a year.",
                "Duration up to a future point",
            ),
        ],
    },
]

NOTE_RUNS = [
    ("Helvetica-Bold", "Remember:"),
    (
        "Helvetica",
        " for questions and negatives, use the auxiliary (do/does/did in the present simple and past simple): ",
    ),
    ("Helvetica-Bold", "Do"),
    ("Helvetica", " you work? / I "),
    ("Helvetica-Bold", "don't"),
    ("Helvetica", " work; "),
    ("Helvetica-Bold", "Have"),
    ("Helvetica", " you finished? / I "),
    ("Helvetica-Bold", "haven't"),
    ("Helvetica", " finished."),
]
NOTE_LESSONS = "Full lessons, quizzes and printable packs at hubesol.com/grammar/verb-tenses/"
GOING_TO_NOTE = (
    "Also: be going to + base verb for plans and predictions from evidence (I'm going to work.)"
)
FOOTER_LEFT = "© HubESOL — free to use and print with attribution. Get more free cheat sheets: hubesol.com"
FOOTER_RIGHT = "One clear answer at a time."
HEADER_URL = "hubesol.com/grammar/verb-tenses/"


def wrap_text(text, font, font_size, max_width):
    if stringWidth(text, font, font_size) <= max_width:
        return [text]
    words = text.split(" ")
    lines, current = [], ""
    for word in words:
        trial = word if not current else current + " " + word
        if stringWidth(trial, font, font_size) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines or [text]


def wrap_runs(runs, font_size, max_width):
    """Wrap mixed-font runs onto lines, breaking on spaces."""
    lines = [[]]
    line_w = 0.0

    def new_line():
        nonlocal line_w
        if lines[-1]:
            lines.append([])
        line_w = 0.0

    for font, text in runs:
        remaining = text
        while remaining:
            if remaining[0] == " " and not lines[-1]:
                remaining = remaining[1:]
                continue
            width = stringWidth(remaining, font, font_size)
            if line_w + width <= max_width:
                lines[-1].append((font, remaining))
                line_w += width
                break
            # Fit as many characters as possible, then back up to a space.
            lo, hi, fit = 1, len(remaining), 0
            while lo <= hi:
                mid = (lo + hi) // 2
                if line_w + stringWidth(remaining[:mid], font, font_size) <= max_width:
                    fit = mid
                    lo = mid + 1
                else:
                    hi = mid - 1
            if fit == 0:
                if lines[-1]:
                    new_line()
                    continue
                fit = 1
            chunk = remaining[:fit]
            space = chunk.rfind(" ")
            if space > 0:
                chunk = chunk[: space + 1]
            lines[-1].append((font, chunk))
            remaining = remaining[len(chunk) :]
            new_line()
    return [ln for ln in lines if ln]


def draw_header_footer(c):
    logo = 24.0
    logo_bottom = PAGE_H - 16.0 - logo
    c.setFillColorRGB(*INDIGO)
    c.roundRect(LEFT, logo_bottom, logo, logo, 6.0, fill=1, stroke=0)
    c.setFillColorRGB(*WHITE)
    c.setFont("Helvetica-Bold", FONT)
    c.drawString(LEFT + 7.4, logo_bottom + 6.2, "H")
    c.setFillColorRGB(*INK)
    c.setFont("Helvetica-Bold", FONT)
    c.drawString(LEFT + logo + 8.0, logo_bottom + 6.2, "HubESOL")
    c.setFillColorRGB(*MUTED)
    c.setFont("Helvetica", FONT)
    url_w = stringWidth(HEADER_URL, "Helvetica", FONT)
    c.drawString(RIGHT - url_w, logo_bottom + 6.2, HEADER_URL)

    header_line_y = logo_bottom - 10.0
    c.setStrokeColorRGB(*LINE)
    c.setLineWidth(0.6)
    c.line(LEFT, header_line_y, RIGHT, header_line_y)

    footer_line_y = 40.0
    c.line(LEFT, footer_line_y, RIGHT, footer_line_y)
    c.setFillColorRGB(*MUTED)
    c.setFont("Helvetica", FONT)
    c.drawString(LEFT, 18.0, FOOTER_LEFT)
    right_w = stringWidth(FOOTER_RIGHT, "Helvetica", FONT)
    c.drawString(RIGHT - right_w, 18.0, FOOTER_RIGHT)
    return header_line_y


def cell_lines(row):
    name, form, example, use = row
    usable = [w - 2 * CELL_PAD_X for w in COL_W]
    return [
        wrap_text(name, "Helvetica-Bold", FONT, usable[0]),
        wrap_text(form, "Helvetica", FONT, usable[1]),
        wrap_text(example, "Helvetica-Oblique", FONT, usable[2]),
        wrap_text(use, "Helvetica", FONT, usable[3]),
    ]


def row_height(row):
    n = max(len(lines) for lines in cell_lines(row))
    return max(ROW_MIN_H, ROW_PAD_Y * 2 + FONT + LEADING * (n - 1))


def table_height(section):
    return HEADER_H + sum(row_height(row) for row in section["rows"])


def draw_wrapped_cell(c, text_lines, font, size, color, x, row_top, row_h):
    c.setFillColorRGB(*color)
    c.setFont(font, size)
    block_h = FONT + LEADING * (len(text_lines) - 1)
    first_base = row_top - (row_h - block_h) / 2.0 - FONT + 1.0
    for i, line in enumerate(text_lines):
        c.drawString(x, first_base - i * LEADING, line)


def draw_table(c, top, section):
    color = section["color"]
    heights = [row_height(row) for row in section["rows"]]
    table_h = HEADER_H + sum(heights)
    bottom = top - table_h

    y = top
    c.setFillColorRGB(*color)
    c.rect(LEFT, y - HEADER_H, TABLE_W, HEADER_H, fill=1, stroke=0)
    y -= HEADER_H
    for i, h in enumerate(heights):
        c.setFillColorRGB(*(WHITE if i % 2 == 0 else ZEBRA))
        c.rect(LEFT, y - h, TABLE_W, h, fill=1, stroke=0)
        y -= h

    header_base = (top - HEADER_H) + (HEADER_H - FONT) / 2.0 + 1.0
    c.setFillColorRGB(*WHITE)
    c.setFont("Helvetica-Bold", FONT)
    c.drawString(LEFT + CELL_PAD_X, header_base, section["title"])
    for label, x in (("Form", COL_X[1]), ("Example", COL_X[2]), ("Use it for", COL_X[3])):
        c.drawString(LEFT + x + CELL_PAD_X, header_base, label)

    row_top = top - HEADER_H
    fonts = (
        ("Helvetica-Bold", INK),
        ("Helvetica", INK),
        ("Helvetica-Oblique", EXAMPLE),
        ("Helvetica", INK),
    )
    for i, row in enumerate(section["rows"]):
        h = heights[i]
        lines = cell_lines(row)
        for col, (font, ink) in enumerate(fonts):
            draw_wrapped_cell(
                c,
                lines[col],
                font,
                FONT,
                ink,
                LEFT + COL_X[col] + CELL_PAD_X,
                row_top,
                h,
            )
        row_top -= h

    c.setStrokeColorRGB(*LINE)
    c.setLineWidth(0.4)
    c.setLineJoin(1)
    c.setLineCap(1)
    c.rect(LEFT, bottom, TABLE_W, table_h, fill=0, stroke=1)
    c.line(LEFT, top - HEADER_H, RIGHT, top - HEADER_H)
    yy = top - HEADER_H
    for h in heights[:-1]:
        yy -= h
        c.line(LEFT, yy, RIGHT, yy)
    for x in COL_X[1:]:
        c.line(LEFT + x, bottom, LEFT + x, top)
    c.setStrokeColorRGB(*color)
    c.line(LEFT, top, RIGHT, top)
    return bottom


def draw_note_box(c, top, lines):
    pad_top = 10.0
    pad_bot = 10.0
    height = pad_top + pad_bot + FONT + LEADING * (len(lines) - 1)
    bottom = top - height
    c.setFillColorRGB(*NOTE_BG)
    c.rect(LEFT, bottom, TABLE_W, height, fill=1, stroke=0)
    c.setStrokeColorRGB(*INDIGO)
    c.setLineWidth(0.6)
    c.rect(LEFT, bottom, TABLE_W, height, fill=0, stroke=1)
    y = top - pad_top - FONT
    for line in lines:
        x = LEFT + NOTE_PAD_X
        for font, text in line:
            c.setFillColorRGB(*INK)
            c.setFont(font, FONT)
            c.drawString(x, y, text)
            x += stringWidth(text, font, FONT)
        y -= LEADING
    return bottom


def assert_fits(note_lines):
    usable = [w - 2 * CELL_PAD_X for w in COL_W]
    fonts = ("Helvetica-Bold", "Helvetica", "Helvetica-Oblique", "Helvetica")
    for section in SECTIONS:
        for row in section["rows"]:
            for text, font, width in zip(row, fonts, usable):
                for line in wrap_text(text, font, FONT, width):
                    if stringWidth(line, font, FONT) > width + 0.2:
                        raise SystemExit(f"overflow: {line!r}")
    for line in note_lines:
        width = sum(stringWidth(text, font, FONT) for font, text in line)
        if width > TABLE_W - 2 * NOTE_PAD_X:
            raise SystemExit(f"note overflow: {width}")
    if stringWidth(GOING_TO_NOTE, "Helvetica", FONT) > TABLE_W - 16:
        raise SystemExit("going-to note overflow")
    if stringWidth(FOOTER_LEFT, "Helvetica", FONT) + stringWidth(FOOTER_RIGHT, "Helvetica", FONT) > TABLE_W - 12:
        raise SystemExit("footer overflow")
    if stringWidth(TITLE, "Helvetica-Bold", TITLE_SIZE) > TABLE_W:
        raise SystemExit("title overflow")
    if stringWidth(SUBTITLE, "Helvetica", FONT) > TABLE_W:
        raise SystemExit("subtitle overflow")


def start_page(c):
    header_line_y = draw_header_footer(c)
    return header_line_y


def build():
    note_lines = wrap_runs(NOTE_RUNS, FONT, TABLE_W - 2 * NOTE_PAD_X)
    note_lines.append([("Helvetica", NOTE_LESSONS)])
    assert_fits(note_lines)

    c = canvas.Canvas(OUT, pagesize=PAGE)
    c.setTitle(TITLE)
    c.setAuthor("HubESOL")

    # Page 1: title, Present, Past
    header_line_y = start_page(c)
    title_base = header_line_y - 16.0 - TITLE_SIZE
    c.setFillColorRGB(*INK)
    c.setFont("Helvetica-Bold", TITLE_SIZE)
    c.drawString(LEFT + 6.0, title_base, TITLE)
    subtitle_base = title_base - TITLE_LEADING
    c.setFillColorRGB(*MUTED)
    c.setFont("Helvetica", FONT)
    c.drawString(LEFT + 6.0, subtitle_base, SUBTITLE)

    present_top = subtitle_base - 22.0
    present_bottom = draw_table(c, present_top, SECTIONS[0])
    past_top = present_bottom - TABLE_GAP
    past_bottom = draw_table(c, past_top, SECTIONS[1])
    if past_bottom < 52:
        raise SystemExit(f"page 1 overflow: past_bottom={past_bottom}")
    c.showPage()

    # Page 2: Future + notes
    header_line_y = start_page(c)
    future_top = header_line_y - 22.0
    future_bottom = draw_table(c, future_top, SECTIONS[2])

    going_base = future_bottom - 16.0 - FONT
    c.setFillColorRGB(*INK)
    c.setFont("Helvetica", FONT)
    c.drawString(LEFT + 8.0, going_base, GOING_TO_NOTE)

    note_top = going_base - 16.0
    note_bottom = draw_note_box(c, note_top, note_lines)
    if note_bottom < 52:
        raise SystemExit(f"page 2 overflow: note_bottom={note_bottom}")

    c.save()
    print("wrote", OUT)
    print("page1 past_bottom", past_bottom, "page2 note_bottom", note_bottom)
    print("note lines", len(note_lines))


if __name__ == "__main__":
    build()
