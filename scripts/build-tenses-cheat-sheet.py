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
COL_X = (0.0, 152.5039, 350.7591, 564.2646)
HEADER_H = 19.0
ROW_H = 17.5
TABLE_H = HEADER_H + 4 * ROW_H  # 89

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
        " For questions and negatives, use the auxiliary (do/does/did in simple tenses): ",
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
GOING_TO_NOTE = "Also: be going to for plans"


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
    # row backgrounds, top to bottom
    y = bottom + TABLE_H
    c.setFillColorRGB(*color)
    c.rect(LEFT, y - HEADER_H, TABLE_W, HEADER_H, fill=1, stroke=0)
    y -= HEADER_H
    for i in range(4):
        c.setFillColorRGB(*(WHITE if i % 2 == 0 else ZEBRA))
        c.rect(LEFT, y - ROW_H, TABLE_W, ROW_H, fill=1, stroke=0)
        y -= ROW_H

    # header labels
    c.setFillColorRGB(*WHITE)
    c.setFont("Helvetica-Bold", 10.5)
    c.drawString(LEFT + 5, bottom + 73.5 + 1.5, section["title"])
    c.setFont("Helvetica-Bold", 8.6)
    for label, x in (("Form", COL_X[1]), ("Example", COL_X[2]), ("Use it for", COL_X[3])):
        c.drawString(LEFT + x + 5, bottom + 74.5 + 1.4, label)

    # body rows
    row_name_y = [56.0, 38.5, 21.0, 3.5]
    row_cell_y = [56.25, 38.75, 21.25, 3.75]
    for i, (name, form, example, use) in enumerate(section["rows"]):
        c.setFillColorRGB(*INK)
        c.setFont("Helvetica-Bold", 8.8)
        c.drawString(LEFT + 5, bottom + row_name_y[i] + 1.7, name)
        c.setFont("Helvetica", 8.3)
        c.drawString(LEFT + COL_X[1] + 5, bottom + row_cell_y[i] + 1.7, form)
        c.setFillColorRGB(*EXAMPLE)
        c.setFont("Helvetica-Oblique", 8.3)
        c.drawString(LEFT + COL_X[2] + 5, bottom + row_cell_y[i] + 1.7, example)
        c.setFillColorRGB(*INK)
        c.setFont("Helvetica", 8.3)
        c.drawString(LEFT + COL_X[3] + 5, bottom + row_cell_y[i] + 1.7, use)

    # grid
    c.setStrokeColorRGB(*LINE)
    c.setLineWidth(0.4)
    c.setLineJoin(1)
    c.setLineCap(1)
    top = bottom + TABLE_H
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


def build():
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

    # Same table positions as the original one-page sheet.
    draw_table(c, 396.0787, SECTIONS[0])
    draw_table(c, 302.0787, SECTIONS[1])
    draw_table(c, 208.0787, SECTIONS[2])

    c.setFillColorRGB(*INK)
    c.setFont("Helvetica", 8.3)
    c.drawString(LEFT + 8, 192.5, GOING_TO_NOTE)

    note_lines = [NOTE_LINE_1, NOTE_LINE_2]
    leading = 10.0
    pad_top = 8.0
    pad_bot = 6.0
    height = pad_top + pad_bot + 8.3 + leading * (len(note_lines) - 1)
    note_top = 186.0
    note_bottom = note_top - height
    draw_note_box(c, note_bottom, height, note_lines, leading=leading)

    c.save()
    print("wrote", OUT)


if __name__ == "__main__":
    build()
