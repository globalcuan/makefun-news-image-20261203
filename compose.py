#!/usr/bin/env python3
"""Draw the 3 December 2026 edition of THE DAILY WORLD as a single image.

The page is data-driven: every story lives in the tables below and one
generic renderer walks them, so the layout logic never hard-codes a
headline.  Output is a 1024x1024 PNG written next to this file.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# --------------------------------------------------------------------------
# Page geometry (pixels, origin top-left)
# --------------------------------------------------------------------------
SQUARE = 1024
MARGIN = 40
RIGHT_EDGE = SQUARE - MARGIN
CONTENT_W = RIGHT_EDGE - MARGIN

TOP_RULE_Y = 22
NAMEPLATE_Y = 36
RULE_ONE_Y = 140
DATELINE_Y = 149
RULE_TWO_Y = 174

LEAD_KICKER_Y = 190
LEAD_HEAD_Y = 216
LEAD_BODY_Y = 318
LEAD_RULE_Y = 462

BAND_TOP = 474
BAND_BOTTOM = 588

COLS_RULE_Y = 596
COLS_TOP = 604
COLS_BOTTOM = 886

STRIP_TOP = 890
STRIP_BOTTOM = 976
FOOTER_Y = 986

# --------------------------------------------------------------------------
# Palette
# --------------------------------------------------------------------------
TONE = {
    "sheet": (246, 241, 229),
    "print": (20, 24, 31),
    "crimson": (179, 32, 44),
    "navy": (29, 53, 87),
    "lagoon": (20, 102, 107),
    "smoke": (186, 179, 165),
    "hull": (48, 60, 72),
    "hull_dark": (34, 43, 52),
    "gold": (248, 196, 32),
    "faded": (110, 106, 95),
    "mist": (169, 198, 225),
    "white": (255, 255, 255),
}

# --------------------------------------------------------------------------
# Typefaces: try the Liberation family first, fall back to DejaVu.
# --------------------------------------------------------------------------
_FACE_CANDIDATES = {
    ("serif", True): (
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ),
    ("serif", False): (
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    ),
    ("sans", True): (
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ),
    ("sans", False): (
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ),
}


def load_face(family, bold, size):
    """Load the first available font file for a family/weight at a size."""
    for candidate in _FACE_CANDIDATES[(family, bold)]:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    raise RuntimeError(f"no font available for {family} bold={bold}")


def wrap_paragraph(text, face, limit):
    """Greedy word wrap measured with the font's own advance widths."""
    lines = []
    pending = ""
    for word in text.split():
        trial = word if not pending else pending + " " + word
        if pending and face.getlength(trial) > limit:
            lines.append(pending)
            pending = word
        else:
            pending = trial
    if pending:
        lines.append(pending)
    return lines


def star_vertices(cx, cy, radius):
    """Ten points of a five-pointed star centred on (cx, cy)."""
    inner = radius * 0.42
    points = []
    for step in range(10):
        reach = radius if step % 2 == 0 else inner
        angle = math.radians(-90 + step * 36)
        points.append((cx + reach * math.cos(angle), cy + reach * math.sin(angle)))
    return points


# --------------------------------------------------------------------------
# The day's content — Thursday, 3 December 2026
# --------------------------------------------------------------------------
EDITION = {
    "nameplate": "THE DAILY WORLD",
    "volume_line": "VOL. XXII — NO. 337",
    "date_line": "THURSDAY, DECEMBER 3, 2026",
    "edition_line": "ONE IMAGE EDITION",
    "colophon": "Compiled from wire reports around the world · "
                "Thursday 3 December 2026 · The day, in one image",
}

FRONT_STORY = {
    "kicker": "BEIJING, CHINA — STATE VISIT",
    "headline": "KIM JONG UN IN BEIJING FOR FIRST STATE VISIT IN 15 YEARS",
    "body": (
        "Kim Jong Un arrived in Beijing by armoured train at the invitation "
        "of President Xi Jinping — his first state visit to China in 15 "
        "years. He told Xi that strengthening bilateral relations is "
        "Pyongyang's primary strategic task, and the two leaders pledged "
        "closer political and economic ties."
    ),
    "art_caption_top": "THE LEADER'S ARMOURED TRAIN",
    "art_caption_bottom": "ROLLS INTO BEIJING",
}

BAND_STORY = {
    "kicker": "BUSINESS — AN ERA ENDS",
    "headline": "WARREN BUFFETT, ‘ORACLE OF OMAHA,’ DIES AT 96",
    "body": (
        "The Berkshire Hathaway chairman, whose folksy wisdom made him a "
        "Wall Street icon, was 96. Tributes were led by Barack Obama and "
        "Bill Clinton. Buffett still lived in the Omaha house he bought "
        "in 1958."
    ),
}

SECTIONS = [
    {
        "section": "WAR & DIPLOMACY",
        "stories": [
            {
                "headline": "RUSSIAN STRIKES KILL 19 IN KYIV AND KHARKIV",
                "body": (
                    "Russian strikes killed at least 19 in Kyiv and Kharkiv "
                    "on Wednesday and damaged Germany's embassy in Kyiv. In "
                    "Brussels, Marco Rubio warned NATO ministers the war "
                    "risks spreading."
                ),
            },
            {
                "headline": "EISENKOT CLOSES ON ISRAELI COALITION",
                "body": (
                    "Opposition leader Gadi Eisenkot has agreements with "
                    "his main allies and until December 6 to secure a "
                    "Knesset majority that would end Benjamin Netanyahu's "
                    "premiership."
                ),
            },
        ],
    },
    {
        "section": "WORLD",
        "stories": [
            {
                "headline": "224 MIGRANTS DIE AS BOAT SINKS OFF MAURITANIA",
                "body": (
                    "At least 224 people drowned when a boat carrying "
                    "hundreds of migrants from Senegal toward Spain "
                    "capsized off the coast of Mauritania, one of the "
                    "deadliest disasters on the Atlantic migrant route."
                ),
            },
            {
                "headline": "INDIA VOTES TO EXPAND PARLIAMENT",
                "body": (
                    "The Lok Sabha passed the Delimitation and Women's "
                    "Reservation Bills with 363 votes, lifting the number "
                    "of MPs from 790 to 850 and reserving one-third of "
                    "all seats for women."
                ),
            },
        ],
    },
    {
        "section": "CLIMATE & SPORT",
        "stories": [
            {
                "headline": "NOVEMBER FIRST MONTH ABOVE 2°C",
                "body": (
                    "November averaged 2.05°C above pre-industrial levels "
                    "— the first month ever above 2°C, beating December "
                    "2023's record by 0.27°C amid a powerful El Niño. "
                    "November 28 peaked at 2.3°C."
                ),
            },
            {
                "headline": "SINDAROV LEADS TITLE MATCH 4–2",
                "body": (
                    "Javokhir Sindarov beat D. Gukesh for the second "
                    "straight game in Geneva — a 25-move win with black "
                    "built on the rook sacrifice 13...Rxf3 — to lead "
                    "the title match 4–2."
                ),
            },
        ],
    },
]

FIGURES = [
    ("15", "YEARS SINCE KIM'S LAST CHINA STATE VISIT"),
    ("96", "AGE OF WARREN BUFFETT, WHO DIED IN OMAHA"),
    ("19", "KILLED IN STRIKES ON KYIV AND KHARKIV"),
    ("224", "MIGRANTS DROWNED OFF MAURITANIA"),
    ("363", "LOK SABHA VOTES TO EXPAND PARLIAMENT"),
    ("2.05°C", "NOVEMBER HEAT ABOVE PRE-INDUSTRIAL LEVELS"),
]

# Flag specifications for the train artwork: (field painter key, label)
FLAG_SPECS = ("china", "north_korea")


class FrontPage:
    """Renders one broadsheet front page onto a fresh canvas."""

    def __init__(self):
        self.canvas = Image.new("RGB", (SQUARE, SQUARE), TONE["sheet"])
        self.pen = ImageDraw.Draw(self.canvas)
        self.faces = {
            "nameplate": load_face("serif", True, 90),
            "dateline": load_face("sans", True, 15),
            "kicker": load_face("sans", True, 17),
            "front_head": load_face("serif", True, 38),
            "front_body": load_face("sans", False, 17),
            "band_kicker": load_face("sans", True, 13),
            "band_head": load_face("serif", True, 31),
            "band_body": load_face("sans", False, 16),
            "section": load_face("sans", True, 15),
            "col_head": load_face("serif", True, 18),
            "col_body": load_face("sans", False, 14),
            "fig_label": load_face("sans", True, 12),
            "fig_value": load_face("serif", True, 30),
            "fig_note": load_face("sans", False, 10),
            "art_top": load_face("sans", True, 15),
            "art_bottom": load_face("sans", True, 13),
            "footer": load_face("sans", False, 11),
        }

    # -- drawing primitives ------------------------------------------------
    def rule(self, y, weight=2, tone="print", left=MARGIN, right=RIGHT_EDGE):
        self.pen.rectangle([left, y, right, y + weight - 1], fill=TONE[tone])

    def centered(self, text, face_key, y, tone="print",
                 left=MARGIN, right=RIGHT_EDGE):
        face = self.faces[face_key]
        x = left + (right - left - face.getlength(text)) / 2
        self.pen.text((x, y), text, font=face, fill=TONE[tone])
        return y

    def block(self, text, face_key, left, top, width, leading, tone="print"):
        """Draw a wrapped paragraph; return the y just below it."""
        face = self.faces[face_key]
        y = top
        for line in wrap_paragraph(text, face, width):
            self.pen.text((left, y), line, font=face, fill=TONE[tone])
            y += leading
        return y

    # -- regions ------------------------------------------------------------
    def masthead(self):
        self.rule(TOP_RULE_Y, weight=7, tone="crimson")
        self.centered(EDITION["nameplate"], "nameplate", NAMEPLATE_Y)
        self.rule(RULE_ONE_Y, weight=3)
        dateline = self.faces["dateline"]
        self.pen.text((MARGIN, DATELINE_Y), EDITION["volume_line"],
                      font=dateline, fill=TONE["print"])
        self.centered(EDITION["date_line"], "dateline", DATELINE_Y)
        tail = EDITION["edition_line"]
        tail_x = RIGHT_EDGE - dateline.getlength(tail)
        self.pen.text((tail_x, DATELINE_Y), tail,
                      font=dateline, fill=TONE["print"])
        self.rule(RULE_TWO_Y, weight=1)

    def front_feature(self):
        self.pen.text((MARGIN, LEAD_KICKER_Y), FRONT_STORY["kicker"],
                      font=self.faces["kicker"], fill=TONE["crimson"])
        self.block(FRONT_STORY["headline"], "front_head",
                   MARGIN, LEAD_HEAD_Y, 600, 44)
        self.block(FRONT_STORY["body"], "front_body",
                   MARGIN, LEAD_BODY_Y, 520, 23)
        self.armoured_train(left=636, top=196)
        self.rule(LEAD_RULE_Y, weight=3, tone="crimson")

    def armoured_train(self, left, top):
        pen = self.pen
        # Steam puffs drifting up from the locomotive.
        for dx, dy, r in ((30, 8, 13), (58, -2, 17), (92, -12, 22)):
            pen.ellipse([left + dx - r, top + dy - r,
                         left + dx + r, top + dy + r], fill=TONE["smoke"])
        # Flag poles and flags above the carriage.
        for index, spec in enumerate(FLAG_SPECS):
            pole_x = left + 118 + index * 128
            pen.line([pole_x, top + 30, pole_x, top + 92],
                     fill=TONE["print"], width=3)
            self._flag(spec, pole_x + 3, top + 30, 58, 34)
        # Carriage hull with a crimson waist stripe and lit windows.
        hull = [left + 12, top + 96, left + 336, top + 186]
        pen.rounded_rectangle(hull, radius=10, fill=TONE["hull"])
        pen.rectangle([left + 12, top + 120, left + 336, top + 131],
                      fill=TONE["crimson"])
        for i in range(5):
            wx = left + 34 + i * 52
            pen.rounded_rectangle([wx, top + 142, wx + 38, top + 172],
                                  radius=4, fill=TONE["mist"])
        pen.rectangle([left + 306, top + 108, left + 336, top + 186],
                      fill=TONE["hull_dark"])
        # Wheels on a rail with sleepers.
        for i in range(6):
            cx = left + 48 + i * 52
            pen.ellipse([cx - 12, top + 186, cx + 12, top + 210],
                        fill=TONE["print"])
            pen.ellipse([cx - 4, top + 194, cx + 4, top + 202],
                        fill=TONE["smoke"])
        pen.line([left + 4, top + 214, left + 344, top + 214],
                 fill=TONE["print"], width=3)
        for sx in range(left + 10, left + 344, 24):
            pen.line([sx, top + 214, sx, top + 224],
                     fill=TONE["print"], width=3)
        # Caption under the artwork.
        self.centered(FRONT_STORY["art_caption_top"], "art_top", top + 230,
                      tone="navy", left=left, right=left + 348)
        self.centered(FRONT_STORY["art_caption_bottom"], "art_bottom",
                      top + 248, tone="crimson", left=left, right=left + 348)

    def _flag(self, spec, x, y, w, h):
        pen = self.pen
        if spec == "china":
            pen.rectangle([x, y, x + w, y + h], fill=TONE["crimson"])
            pen.polygon(star_vertices(x + 13, y + 12, 8), fill=TONE["gold"])
            for dx, dy in ((24, 5), (27, 12), (27, 20), (24, 27)):
                pen.ellipse([x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2],
                            fill=TONE["gold"])
        else:
            stripe = h / 6
            bands = ["navy", "white", "crimson", "crimson", "white", "navy"]
            for i, tone in enumerate(bands):
                pen.rectangle([x, y + i * stripe, x + w, y + (i + 1) * stripe],
                              fill=TONE[tone])
            pen.ellipse([x + 8, y + h / 2 - 9, x + 26, y + h / 2 + 9],
                        fill=TONE["white"])
            pen.polygon(star_vertices(x + 17, y + h / 2, 6),
                        fill=TONE["crimson"])

    def band_story(self):
        pen = self.pen
        pen.rectangle([MARGIN, BAND_TOP, RIGHT_EDGE, BAND_BOTTOM],
                      fill=TONE["navy"])
        pen.text((MARGIN + 24, BAND_TOP + 12), BAND_STORY["kicker"],
                 font=self.faces["band_kicker"], fill=TONE["mist"])
        pen.text((MARGIN + 24, BAND_TOP + 34), BAND_STORY["headline"],
                 font=self.faces["band_head"], fill=TONE["white"])
        self.block(BAND_STORY["body"], "band_body",
                   MARGIN + 24, BAND_TOP + 78, CONTENT_W - 48, 18,
                   tone="white")

    def news_columns(self):
        self.rule(COLS_RULE_Y, weight=1)
        col_w = 300
        col_xs = [MARGIN, MARGIN + 322, MARGIN + 644]
        for sep_x in (MARGIN + 314, MARGIN + 636):
            self.pen.line([sep_x, COLS_TOP, sep_x, COLS_BOTTOM],
                          fill=TONE["print"], width=1)
        bottoms = []
        for x, section in zip(col_xs, SECTIONS):
            y = self._column(x, col_w, section)
            bottoms.append(y)
        print("column bottoms:", bottoms, "limit:", COLS_BOTTOM)

    def _column(self, x, width, section):
        y = COLS_TOP
        self.pen.text((x, y), section["section"],
                      font=self.faces["section"], fill=TONE["crimson"])
        y += 21
        for index, story in enumerate(section["stories"]):
            if index:
                self.rule(y, weight=1, left=x, right=x + width)
                y += 8
            y = self.block(story["headline"], "col_head", x, y, width, 21)
            y += 2
            y = self.block(story["body"], "col_body", x, y, width, 17)
            y += 5
        return y

    def figures_ribbon(self):
        pen = self.pen
        pen.rectangle([MARGIN, STRIP_TOP, RIGHT_EDGE, STRIP_BOTTOM],
                      outline=TONE["print"], width=2)
        pen.text((MARGIN + 12, STRIP_TOP + 8), "THE DAY IN NUMBERS",
                 font=self.faces["fig_label"], fill=TONE["crimson"])
        cell_w = CONTENT_W / len(FIGURES)
        for i, (value, note) in enumerate(FIGURES):
            cell_left = MARGIN + i * cell_w
            if i:
                pen.line([cell_left, STRIP_TOP + 30, cell_left,
                          STRIP_BOTTOM - 8], fill=TONE["faded"], width=1)
            self.centered(value, "fig_value", STRIP_TOP + 28,
                          left=int(cell_left), right=int(cell_left + cell_w))
            note_face = self.faces["fig_note"]
            ny = STRIP_TOP + 62
            for line in wrap_paragraph(note, note_face, cell_w - 18):
                self.centered(line, "fig_note", ny, tone="print",
                              left=int(cell_left), right=int(cell_left + cell_w))
                ny += 12

    def colophon(self):
        self.centered(EDITION["colophon"], "footer", FOOTER_Y, tone="faded")

    # -- assembly -------------------------------------------------------------
    def build(self, dest):
        # Regions are disjoint, so paint order is free; draw the lower
        # half of the page first and finish with the nameplate.
        self.figures_ribbon()
        self.news_columns()
        self.band_story()
        self.front_feature()
        self.masthead()
        self.colophon()
        self.canvas.save(dest)
        return dest


def main():
    target = Path(__file__).resolve().with_name("entry.png")
    FrontPage().build(target)
    print(f"drew {target} ({target.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
