#!/usr/bin/env python3
"""Rebuild public/downloads/12-english-tenses-cheat-sheet.pdf.

The published cheat sheet is a ReportLab landscape A4 page (Helvetica family).
This script recreates that layout, colours and branding, with the corrected
tense list and notes.
"""
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

OUT = "public/downloads/12-english-tenses-cheat-sheet.pdf"

PAGE = landscape(A4)  # 841.8898 x 595.2756
LEFT = 39.68504
RIGHT = 802.2047
TABLE_W = 762.5197
# Wider example column so 11 pt italic examples stay inside the cell.
COL_X = (0.0, 162.0, 307.0, 557.0)
HEADER_H = 22.0
ROW_H = 23.0
TABLE_H = HEADER_H + 4 * ROW_H  # 114
TABLE_GAP = 8.0
NAME_SIZE = 11.0
BODY_SIZE = 11.0
HEADER_LABEL_SIZE = 10.5
SECTION_SIZE = 11.0
CELL_PAD_X = 6.0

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

NOTE_LINE_1 = [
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
NOTE_LINE_2 = [
    ("Helvetica", "Full lessons, quizzes and printable packs at hubesol.com/grammar/verb-tenses/"),
]
GOING_TO_NOTE = (
    "Also: be going to + base verb for plans and predictions from evidence (I'm going to work.)"
)


def baseline_in_row(row_bottom, row_height, font_size):
    return row_bottom + (row_height - font_size) / 2.0 + 1.0


def draw_header_footer(c):
    c.setFillColorRGB(*INDIGO)
    c.roundRect(LEFT, 547.0866, 22.67716, 22.67716, 6.236, fill=1, stroke=0)
    c.setFillColorRGB(*WHITE)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(47.05262, 555.5906, "H")
    c.setFillColorRGB(*INK)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(70.86614, 555.5906, "HubESOL")
    c.setFillColorRGB(*MUTED)
    c.setFont("Helvetica", 9)
    c.drawString(660.6617, 555.5906, "hubesol.com/grammar/verb-tenses/")
    c.setStrokeColorRGB(*LINE)
    c.setLineWidth(0.6)
    c.line(LEFT, 541.4173, RIGHT, 541.4173)
    c.line(LEFT, 34.01575, RIGHT, 34.01575)
    c.setFillColorRGB(*MUTED)
    c.setFont("Helvetica", 7.6)
    c.drawString(
        LEFT,
        24.09449,
        "© HubESOL — free to use and print with attribution. Get more free cheat sheets: hubesol.com",
    )
    c.drawString(709.2795, 24.09449, "One clear answer at a time.")


def draw_table(c, bottom, section):
    color = section["color"]
    top = bottom + TABLE_H

    y = top
    c.setFillColorRGB(*color)
    c.rect(LEFT, y - HEADER_H, TABLE_W, HEADER_H, fill=1, stroke=0)
    y -= HEADER_H
    for i in range(4):
        c.setFillColorRGB(*(WHITE if i % 2 == 0 else ZEBRA))
        c.rect(LEFT, y - ROW_H, TABLE_W, ROW_H, fill=1, stroke=0)
        y -= ROW_H

    c.setFillColorRGB(*WHITE)
    c.setFont("Helvetica-Bold", SECTION_SIZE)
    c.drawString(
        LEFT + CELL_PAD_X,
        baseline_in_row(top - HEADER_H, HEADER_H, SECTION_SIZE),
        section["title"],
    )
    c.setFont("Helvetica-Bold", HEADER_LABEL_SIZE)
    header_base = baseline_in_row(top - HEADER_H, HEADER_H, HEADER_LABEL_SIZE)
    for label, x in (("Form", COL_X[1]), ("Example", COL_X[2]), ("Use it for", COL_X[3])):
        c.drawString(LEFT + x + CELL_PAD_X, header_base, label)

    name_base_offset = baseline_in_row(0, ROW_H, NAME_SIZE)
    body_base_offset = baseline_in_row(0, ROW_H, BODY_SIZE)
    for i, (name, form, example, use) in enumerate(section["rows"]):
        row_bottom = top - HEADER_H - (i + 1) * ROW_H
        c.setFillColorRGB(*INK)
        c.setFont("Helvetica-Bold", NAME_SIZE)
        c.drawString(LEFT + CELL_PAD_X, row_bottom + name_base_offset, name)
        c.setFont("Helvetica", BODY_SIZE)
        c.drawString(LEFT + COL_X[1] + CELL_PAD_X, row_bottom + body_base_offset, form)
        c.setFillColorRGB(*EXAMPLE)
        c.setFont("Helvetica-Oblique", BODY_SIZE)
        c.drawString(LEFT + COL_X[2] + CELL_PAD_X, row_bottom + body_base_offset, example)
        c.setFillColorRGB(*INK)
        c.setFont("Helvetica", BODY_SIZE)
        c.drawString(LEFT + COL_X[3] + CELL_PAD_X, row_bottom + body_base_offset, use)

    c.setStrokeColorRGB(*LINE)
    c.setLineWidth(0.4)
    c.setLineJoin(1)
    c.setLineCap(1)
    c.rect(LEFT, bottom, TABLE_W, TABLE_H, fill=0, stroke=1)
    c.line(LEFT, top - HEADER_H, RIGHT, top - HEADER_H)
    for i in range(1, 4):
        yy = top - HEADER_H - i * ROW_H
        c.line(LEFT, yy, RIGHT, yy)
    for x in COL_X[1:]:
        c.line(LEFT + x, bottom, LEFT + x, top)
    c.setStrokeColorRGB(*color)
    c.line(LEFT, top, RIGHT, top)


def draw_note_box(c, bottom, height, lines, leading=10.0):
    c.setFillColorRGB(*NOTE_BG)
    c.rect(LEFT, bottom, TABLE_W, height, fill=1, stroke=0)
    c.setStrokeColorRGB(*INDIGO)
    c.setLineWidth(0.6)
    c.rect(LEFT, bottom, TABLE_W, height, fill=0, stroke=1)
    text_top = bottom + height - 8.3 - 4.0
    y = text_top
    for line in lines:
        x = LEFT + 8
        for font, text in line:
            c.setFillColorRGB(*INK)
            c.setFont(font, 8.3)
            c.drawString(x, y, text)
            x += stringWidth(text, font, 8.3)
        y -= leading


def assert_fits():
    col_rights = list(COL_X[1:]) + [TABLE_W]
    for section in SECTIONS:
        for name, form, example, use in section["rows"]:
            cells = (
                (name, "Helvetica-Bold", NAME_SIZE, 0, col_rights[0]),
                (form, "Helvetica", BODY_SIZE, COL_X[1], col_rights[1]),
                (example, "Helvetica-Oblique", BODY_SIZE, COL_X[2], col_rights[2]),
                (use, "Helvetica", BODY_SIZE, COL_X[3], col_rights[3]),
            )
            for text, font, size, x0, x1 in cells:
                width = stringWidth(text, font, size)
                if CELL_PAD_X + width > (x1 - x0) - 4:
                    raise SystemExit(f"overflow: {text!r} in column {x0}-{x1}")
    note_w = sum(stringWidth(text, font, 8.3) for font, text in NOTE_LINE_1)
    if note_w > TABLE_W - 16:
        raise SystemExit(f"remember note overflow: {note_w}")
    if stringWidth(GOING_TO_NOTE, "Helvetica", 8.3) > TABLE_W - 16:
        raise SystemExit("going-to note overflow")


def build():
    assert_fits()
    c = canvas.Canvas(OUT, pagesize=PAGE)
    c.setTitle("The 12 English Tenses — One-Page Cheat Sheet")
    c.setAuthor("HubESOL")
    draw_header_footer(c)

    c.setFillColorRGB(*INK)
    c.setFont("Helvetica-Bold", 17)
    c.drawString(45.68504, 507.0787, "The 12 English Tenses — One-Page Cheat Sheet")
    c.setFillColorRGB(*MUTED)
    c.setFont("Helvetica", 9.5)
    c.drawString(
        45.68504,
        495.5787,
        "Form, example and use for every tense. Present, past and future — at a glance.",
    )

    present_top = 485.0787
    present_bottom = present_top - TABLE_H
    past_bottom = present_bottom - TABLE_GAP - TABLE_H
    future_bottom = past_bottom - TABLE_GAP - TABLE_H
    draw_table(c, present_bottom, SECTIONS[0])
    draw_table(c, past_bottom, SECTIONS[1])
    draw_table(c, future_bottom, SECTIONS[2])

    going_y = future_bottom - 16.0
    c.setFillColorRGB(*INK)
    c.setFont("Helvetica", 8.3)
    c.drawString(LEFT + 8, going_y, GOING_TO_NOTE)

    note_lines = [NOTE_LINE_1, NOTE_LINE_2]
    leading = 10.0
    pad_top = 8.0
    pad_bot = 6.0
    height = pad_top + pad_bot + 8.3 + leading * (len(note_lines) - 1)
    note_top = going_y - 8.0
    note_bottom = note_top - height
    if note_bottom < 42:
        raise SystemExit(f"note box collides with footer: bottom={note_bottom}")
    draw_note_box(c, note_bottom, height, note_lines, leading=leading)

    c.save()
    print("wrote", OUT)
    print("tables", present_bottom, past_bottom, future_bottom, "note", note_bottom)


if __name__ == "__main__":
    build()
