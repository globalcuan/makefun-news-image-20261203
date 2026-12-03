"""Draw the front page of THE DAILY WORLD for Thursday, 3 December 2026.

A single 1024x1024 broadsheet page that sums up the day's world news:
Kim Jong Un's first state visit to China in 15 years as the lead, the
death of Warren Buffett as the second lead, and six shorter stories in
three columns below. Rendered with Pillow; writes entry.png beside
this file.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = '#f6f1e5'
INK = '#14181f'
RED = '#b3202c'
NAVY = '#1d3557'
TEAL = '#14666b'
SAND = '#ece4d3'
GREY = '#9a9487'
FAINT = '#aaa394'
STEEL = '#39424e'
STEEL_DARK = '#272e37'
GOLD = '#f7c948'

im = Image.new('RGB', (W, H), PAPER)
d = ImageDraw.Draw(im)

FONT_FILES = {
    ('serif', True): ('LiberationSerif-Bold.ttf', 'DejaVuSerif-Bold.ttf'),
    ('serif', False): ('LiberationSerif-Regular.ttf', 'DejaVuSerif.ttf'),
    ('sans', True): ('LiberationSans-Bold.ttf', 'DejaVuSans-Bold.ttf'),
    ('sans', False): ('LiberationSans-Regular.ttf', 'DejaVuSans.ttf'),
}
FONT_DIRS = ('/usr/share/fonts/truetype/liberation/',
             '/usr/share/fonts/truetype/dejavu/')


def font(size, face='sans', bold=False):
    for name in FONT_FILES[(face, bold)]:
        for folder in FONT_DIRS:
            try:
                return ImageFont.truetype(folder + name, size)
            except OSError:
                continue
    return ImageFont.load_default()


def text_w(text, f):
    box = d.textbbox((0, 0), text, font=f)
    return box[2] - box[0]


def wrap(text, f, width):
    """Greedy word wrap to a pixel width; honours explicit newlines."""
    lines = []
    for paragraph in text.split('\n'):
        words, line = paragraph.split(), ''
        for word in words:
            trial = word if not line else line + ' ' + word
            if text_w(trial, f) <= width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


def draw_wrapped(text, xy, f, fill, width, leading=3, max_lines=None):
    """Draw wrapped text; returns the y just below the last line."""
    x, y = xy
    lines = wrap(text, f, width)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and text_w(last + '…', f) > width:
            last = last[:-1]
        lines[-1] = last.rstrip() + '…'
    for line in lines:
        d.text((x, y), line, font=f, fill=fill)
        y += d.textbbox((0, 0), line, font=f)[3] + leading
    return y


def centered(text, y, f, fill, x0=0, x1=W):
    d.text((x0 + (x1 - x0 - text_w(text, f)) / 2, y), text, font=f, fill=fill)


def hrule(x0, y, x1, fill=INK, width=1):
    d.line((x0, y, x1, y), fill=fill, width=width)


def star(cx, cy, r, fill):
    """A small filled five-pointed star."""
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, fill=fill)


# ---------------------------------------------------------------- masthead
d.rectangle((30, 20, 994, 26), fill=RED)
centered('THE DAILY WORLD', 31, font(60, 'serif', True), INK)
hrule(30, 105, 994, fill=INK, width=2)
info_f = font(12, 'sans', True)
d.text((34, 113), 'VOL. XXII — NO. 337', font=info_f, fill=INK)
centered('THURSDAY, DECEMBER 3, 2026', 113, info_f, INK)
right_note = 'ONE IMAGE EDITION'
d.text((990 - text_w(right_note, info_f), 113), right_note, font=info_f, fill=INK)
hrule(30, 137, 994)

# ---------------------------------------------------------------- lead story
d.text((38, 149), 'BEIJING, CHINA — STATE VISIT', font=font(14, 'sans', True), fill=RED)
lead_head = font(37, 'serif', True)
y = draw_wrapped('KIM JONG UN IN BEIJING FOR FIRST STATE VISIT IN 15 YEARS',
                 (36, 172), lead_head, INK, 648, leading=0, max_lines=3)
lead_body = (
    "Kim Jong Un arrived in Beijing by armoured train at the invitation of "
    "President Xi Jinping — his first state visit to China in 15 years. He "
    "told Xi that strengthening bilateral relations is Pyongyang's primary "
    "strategic task, and the two leaders pledged closer political and "
    "economic ties between their countries."
)
draw_wrapped(lead_body, (38, y + 8), font(16), INK, 648, leading=3, max_lines=6)

# ------------------------------------------- illustration: the armoured train
# Exhaust puffs above the roof.
for cx, cy, r in ((742, 196, 10), (726, 182, 14), (704, 164, 18)):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill='#cfc8b8')
# Flag poles rising from the roof.
d.line((782, 262, 782, 200), fill=INK, width=2)
d.line((848, 262, 848, 200), fill=INK, width=2)
# Flag of China: red field, gold stars.
d.rectangle((782, 200, 820, 224), fill=RED)
star(792, 209, 5, GOLD)
for sx, sy in ((802, 204), (805, 210), (802, 216)):
    star(sx, sy, 2, GOLD)
# Flag of North Korea: blue edges, white field, red band, red star.
d.rectangle((848, 200, 886, 224), fill='#ffffff', outline=INK, width=1)
d.rectangle((848, 200, 886, 204), fill=NAVY)
d.rectangle((848, 220, 886, 224), fill=NAVY)
d.rectangle((848, 208, 886, 216), fill=RED)
d.ellipse((852, 206, 864, 218), fill='#ffffff')
star(858, 212, 4, RED)
# Roof and armoured body.
d.rectangle((720, 258, 974, 274), fill=STEEL_DARK)
d.rounded_rectangle((716, 272, 978, 352), radius=6, fill=STEEL, outline=INK, width=2)
d.rectangle((716, 292, 978, 298), fill=RED)
for px in range(752, 975, 37):  # armour panel seams
    d.line((px, 276, px, 348), fill=STEEL_DARK, width=1)
for wx in range(730, 950, 44):  # windows
    d.rectangle((wx, 306, wx + 24, 326), fill='#cfe3e2', outline=STEEL_DARK, width=1)
# Sloped nose at the front.
d.polygon([(978, 288), (992, 352), (978, 352)], fill=STEEL_DARK)
# Wheels and rail.
for cx in (752, 806, 888, 942):
    d.ellipse((cx - 14, 340, cx + 14, 368), fill=INK)
    d.ellipse((cx - 5, 349, cx + 5, 359), fill=PAPER)
hrule(712, 372, 986, fill=INK, width=2)
for tx in range(720, 984, 24):  # sleepers
    d.line((tx, 372, tx, 378), fill=INK, width=2)
centered('THE LEADER’S ARMOURED TRAIN', 388, font(12, 'sans', True), NAVY, 706, 990)
centered('ROLLS INTO BEIJING', 405, font(11, 'sans', True), RED, 706, 990)
hrule(30, 448, 994, fill=RED, width=2)

# ---------------------------------------------------------------- second lead
d.rectangle((30, 460, 994, 576), fill=NAVY)
d.text((46, 472), 'BUSINESS — AN ERA ENDS', font=font(11, 'sans', True), fill=SAND)
draw_wrapped('WARREN BUFFETT, ‘ORACLE OF OMAHA,’ DIES AT 96',
             (46, 492), font(26, 'serif', True), PAPER, 910, leading=0, max_lines=1)
draw_wrapped(
    "The Berkshire Hathaway chairman, whose folksy wisdom made him a Wall "
    "Street icon, was 96. Tributes were led by Barack Obama and Bill "
    "Clinton. Buffett still lived in the Omaha house he bought in 1958.",
    (46, 528), font(14), SAND, 910, leading=2, max_lines=2)
hrule(30, 588, 994)

# ---------------------------------------------------------------- three columns
COL_X = (38, 366, 694)
COL_W = 292
for vx in (350, 678):
    d.line((vx, 604, vx, 856), fill=GREY, width=1)

COLUMNS = [
    ('WAR & DIPLOMACY', [
        ('RUSSIAN STRIKES KILL 19 IN KYIV AND KHARKIV',
         "Russian drone and missile strikes on Kyiv and Kharkiv killed at "
         "least 19 people on Wednesday and damaged Germany's embassy in "
         "Kyiv. In Brussels, Secretary of State Marco Rubio warned NATO "
         "ministers that the war risks spreading."),
        ('EISENKOT CLOSES ON ISRAELI COALITION',
         "Opposition leader Gadi Eisenkot has coalition agreements with "
         "his main allies and now has until December 6 to secure a "
         "Knesset majority — a deal that would end Benjamin Netanyahu's "
         "premiership."),
    ]),
    ('WORLD', [
        ('224 MIGRANTS DIE AS BOAT SINKS OFF MAURITANIA',
         "At least 224 people drowned when a boat carrying hundreds of "
         "migrants from Senegal toward Spain capsized off the coast of "
         "Mauritania, one of the deadliest disasters on the Atlantic "
         "migrant route."),
        ('INDIA VOTES TO EXPAND PARLIAMENT',
         "The Lok Sabha passed the Delimitation and Women's Reservation "
         "Bills with 363 votes, lifting the number of MPs from 790 to "
         "850 and reserving one-third of all seats for women."),
    ]),
    ('CLIMATE & SPORT', [
        ('NOVEMBER FIRST MONTH ABOVE 2°C',
         "November averaged 2.05°C above pre-industrial levels — the "
         "first month ever above 2°C, beating December 2023's record "
         "anomaly by 0.27°C. A powerful El Niño spiked the heat, and "
         "November 28 peaked at 2.3°C. (Copernicus, preliminary.)"),
        ('SINDAROV LEADS TITLE MATCH 4–2',
         "Challenger Javokhir Sindarov beat champion D. Gukesh for the "
         "second straight game in Geneva — a 25-move win with black "
         "built on the rook sacrifice 13...Rxf3 — to lead the world "
         "title match 4–2. Game 7 was played on Wednesday."),
    ]),
]

head_f = font(17, 'sans', True)
body_f = font(13)
for ci, x in enumerate(COL_X):
    title, stories = COLUMNS[ci]
    d.text((x, 600), title, font=font(12, 'sans', True), fill=RED)
    yy = 621
    for si, (head, body) in enumerate(stories):
        yy = draw_wrapped(head, (x, yy), head_f, NAVY, COL_W, leading=0, max_lines=2)
        yy += 3
        yy = draw_wrapped(body, (x, yy), body_f, INK, COL_W, leading=2, max_lines=7)
        if si == 0:
            yy += 6
            hrule(x, yy, x + COL_W, fill=FAINT)
            yy += 9

# ---------------------------------------------------------------- day in numbers
d.rectangle((30, 884, 994, 968), fill=SAND, outline=INK, width=1)
d.text((40, 892), 'THE DAY IN NUMBERS', font=font(10, 'sans', True), fill=RED)
FIGURES = [
    ('15', 'YEARS SINCE KIM’S LAST CHINA STATE VISIT'),
    ('96', 'AGE OF WARREN BUFFETT, WHO DIED IN OMAHA'),
    ('19', 'KILLED IN STRIKES ON KYIV AND KHARKIV'),
    ('224', 'MIGRANTS DROWNED OFF MAURITANIA'),
    ('363', 'LOK SABHA VOTES TO EXPAND PARLIAMENT'),
    ('2.05°C', 'NOVEMBER HEAT ABOVE PRE-INDUSTRIAL LEVELS'),
]
cell_w = (994 - 30) / len(FIGURES)
for i, (num, label) in enumerate(FIGURES):
    cx0 = 30 + i * cell_w
    if i:
        d.line((cx0, 896, cx0, 960), fill=GREY, width=1)
    centered(num, 908, font(27, 'serif', True), NAVY, int(cx0) + 4, int(cx0 + cell_w) - 4)
    label_lines = wrap(label, font(8, 'sans', True), int(cell_w) - 16)[:2]
    ly = 944
    for line in label_lines:
        centered(line, ly, font(8, 'sans', True), INK, int(cx0) + 4, int(cx0 + cell_w) - 4)
        ly += 10

# ---------------------------------------------------------------- colophon
hrule(30, 978, 994, fill=INK, width=1)
centered('Compiled from wire reports around the world — Thursday 3 December 2026 · The day, in one image',
         986, font(9), INK)

im.save(Path(__file__).with_name('entry.png'), format='PNG', optimize=True)
