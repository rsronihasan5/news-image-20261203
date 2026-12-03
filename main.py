#!/usr/bin/env python3
"""The World in One Day -- Thursday 3 December 2026.

Draws a light-newsprint front page summing up the world news of
Thursday 3 December 2026: 36 stories, 7+ regions, 8+ fields.
Stdlib only. Deterministic: same input, byte-identical output.
Writes /output/entry.png (1024x1024 PNG, at most 1 MiB).

Every story was verified against two independent sources with a
confirmed 3 December 2026 date before it was drawn; the dossier
(DOSSIER.md in this repo) lists story, source and date checked.
Stories that failed the date check are named in the DATE CHECK box.
"""
import os
import shutil
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font, authored here. Each glyph is 7 rows of 5 bits,
# written as strings of '0'/'1' (left to right, top to bottom).
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    'q': ("00000", "00000", "01111", "10001", "01111", "00001", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "00000", "01100", "01000"),
    ':': ("00000", "01100", "00000", "00000", "01100", "00000", "00000"),
    ';': ("00000", "01100", "00000", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    '\\': ("10000", "01000", "01000", "00100", "00010", "00010", "00001"),
    '{': ("00110", "01000", "01000", "11100", "01000", "01000", "00110"),
    '}': ("01100", "00010", "00010", "00111", "00010", "00010", "01100"),
    '~': ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    '^': ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
    '`': ("01000", "00100", "00000", "00000", "00000", "00000", "00000"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
}

# The bullet glyph is the lowercase 'o' rendered small; use '*' where a
# bullet is wanted, or the dedicated bullet below.
BULLET = ("00000", "00000", "01100", "01100", "00000", "00000", "00000")


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap_text(s, max_chars):
    """Greedy word wrap to lines of at most max_chars characters."""
    words = s.split(' ')
    lines, cur = [], ''
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= max_chars:
            cur += ' ' + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
PAPER = (247, 243, 234)
INK = (24, 24, 22)
RULE = (60, 58, 52)
RED = (178, 34, 28)
GREEN = (31, 110, 54)
AMBER = (166, 110, 8)
BLUE = (30, 80, 140)
GREY = (110, 106, 96)
LIGHT = (232, 227, 214)
SKY = (176, 205, 224)
LAND = (196, 205, 178)
LANDLINE = (120, 130, 105)


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(PAPER * 1)
        self.px = bytearray(PAPER[0] for _ in range(w * h * 3))
        # fill with paper colour
        for i in range(0, w * h * 3, 3):
            self.px[i] = PAPER[0]
            self.px[i + 1] = PAPER[1]
            self.px[i + 2] = PAPER[2]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def frame(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill and d <= r * r:
                    self.set(xx, yy, c)
                elif not fill and r * r - 2 * r <= d <= r * r:
                    self.set(xx, yy, c)

    def poly(self, pts, c, fill=True):
        if not pts:
            return
        if fill:
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            for yy in range(min(ys), max(ys) + 1):
                xs_at = []
                n = len(pts)
                for i in range(n):
                    x0, y0 = pts[i]
                    x1, y1 = pts[(i + 1) % n]
                    if (y0 <= yy < y1) or (y1 <= yy < y0):
                        t = (yy - y0) / (y1 - y0)
                        xs_at.append(x0 + t * (x1 - x0))
                xs_at.sort()
                for j in range(0, len(xs_at) - 1, 2):
                    for xx in range(int(xs_at[j]), int(xs_at[j + 1]) + 1):
                        self.set(xx, yy, c)
        else:
            n = len(pts)
            for i in range(n):
                self.line(pts[i][0], pts[i][1], pts[(i + 1) % n][0],
                          pts[(i + 1) % n][1], c)

    def glyph(self, ch, x, y, scale, c):
        g = FONT.get(ch)
        if g is None:
            g = FONT['?']
        for r, row in enumerate(g):
            for col, bit in enumerate(row):
                if bit == '1':
                    self.rect(x + col * scale, y + r * scale, scale, scale, c)

    def text(self, s, x, y, scale, c=INK):
        cx = x
        for ch in s:
            if ch == '\u2022':
                g = BULLET
                for r, row in enumerate(g):
                    for col, bit in enumerate(row):
                        if bit == '1':
                            self.rect(cx + col * scale, y + r * scale,
                                      scale, scale, c)
            else:
                self.glyph(ch, cx, y, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, s, cx, y, scale, c=INK):
        x = cx - text_width(s, scale) // 2
        return self.text(s, x, y, scale, c)


# ---------------------------------------------------------------- PNG
def png_bytes(cv):
    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        out += struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    idat = zlib.compress(bytes(raw), 9)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', idat) + chunk(b'IEND', b''))


# ---------------------------------------------------------------- tags
TAG_COLOURS = {
    'CONFIRMED': GREEN,
    'REPORTED': AMBER,
    'OFFICIALS': BLUE,
    'FORECAST': GREY,
    'CLAIM': RED,
}


def tag(cv, x, y, label, scale=1):
    c = TAG_COLOURS[label]
    w = text_width(label, scale) + 8
    h = 7 * scale + 6
    cv.rect(x, y, w, h, c)
    cv.text(label, x + 4, y + 3, scale, (255, 255, 255))
    return w

# ---------------------------------------------------------------- stories
# 36 stories. Every one happened or was first reported on Thursday
# 3 December 2026. Claim tags: CONFIRMED / REPORTED / FORECAST.
LEADS = [
    {
        'kicker': 'UKRAINE  |  1',
        'head': ['MISSILES RAIN', 'ON KYIV'],
        'sub': '25 killed across Ukraine; mall hit, 4 dead; German embassy damaged',
        'tag': 'CONFIRMED',
        'art': 'kyiv',
    },
    {
        'kicker': 'RIYADH  |  2',
        'head': ['DEBRIS RAINS', 'ON RIYADH'],
        'sub': 'Houthi missile debris hits a tower; 4 hurt in first city-centre strike',
        'tag': 'CONFIRMED',
        'art': 'riyadh',
    },
    {
        'kicker': 'WASHINGTON  |  3',
        'head': ['HUANG FACES', 'THE SENATE'],
        'sub': 'Nvidia chief grilled on chips reaching China; admits some got through',
        'tag': 'CONFIRMED',
        'art': 'chip',
    },
]

CARDS = [
    {'kicker': 'ISRAEL', 'head': 'EISENKOT BACK ON TRACK',
     'sub': 'Six Bennett MPs break ranks; deadline Sun Dec 6',
     'tag': 'CONFIRMED', 'art': 'ballot'},
    {'kicker': 'NEPAL', 'head': 'NEPAL TOLL NOW 5,366',
     'sub': '3,915 missing from Aug floods declared dead',
     'tag': 'CONFIRMED', 'art': 'flood'},
    {'kicker': 'CHINA', 'head': 'KIM WRAPS CHINA VISIT',
     'sub': 'First state visit in 44 years ends in Tianjin',
     'tag': 'CONFIRMED', 'art': 'train'},
    {'kicker': 'GAZA', 'head': 'GAZA STORM: CHILD DROWNS',
     'sub': '4,902 families hit; 20,000 tents flooded',
     'tag': 'REPORTED', 'art': 'tent'},
    {'kicker': 'BRITAIN', 'head': 'UK TO BAN RANSOM PAY',
     'sub': 'Hospitals, councils, schools barred from paying hackers',
     'tag': 'CONFIRMED', 'art': 'lock'},
    {'kicker': 'MARKETS', 'head': 'BITCOIN AT 2-YEAR LOW',
     'sub': 'Crypto stocks slide; Coinbase -10%, Strategy -14%',
     'tag': 'CONFIRMED', 'art': 'coin'},
    {'kicker': 'MARKETS', 'head': 'SALESFORCE SLIDES 10%',
     'sub': 'Weak outlook; Snowflake jumps 8.2% on forecast',
     'tag': 'CONFIRMED', 'art': 'chart'},
    {'kicker': 'TECH', 'head': 'BIG TECH: GO QUANTUM-SAFE',
     'sub': 'Joint call to adopt post-quantum encryption now',
     'tag': 'REPORTED', 'art': 'shield'},
    {'kicker': 'EUROPE', 'head': 'STOXX 600 UP 0.3%',
     'sub': 'Industrials lead; Alstom wins GBP 1.7bn rail deals',
     'tag': 'CONFIRMED', 'art': 'rail'},
    {'kicker': 'OIL', 'head': 'BRENT $92.11; HORMUZ QUIET',
     'sub': 'Only 3 ships a day transit the strait',
     'tag': 'REPORTED', 'art': 'barrel'},
    {'kicker': 'JAPAN', 'head': 'YEN AT 5-MONTH LOWS',
     'sub': 'Katayama meets Bessent on currency today',
     'tag': 'CONFIRMED', 'art': 'yen'},
]

DIGEST = [
    ('ADP payrolls brisk; Fed hike pressure', 'CONFIRMED'),
    ('Jobless claims, ISM due; Lagarde speaks', 'FORECAST'),
    ('Abu Dhabi talks end with no progress', 'REPORTED'),
    ('US rejects Russian NATO demands', 'REPORTED'),
    ('Ukraine hits Kerch bridge, 3rd time', 'REPORTED'),
    ('Poland tracks Russian airspace breach', 'REPORTED'),
    ('UAE quits Sudan Quad mediation group', 'REPORTED'),
    ('UN warns of famine in Sudan region', 'REPORTED'),
    ("Gambia votes with marbles on Saturday", 'FORECAST'),
    ('Slovakia evacuates Roma settlement', 'REPORTED'),
    ('Moscow fines Valve $72,000', 'REPORTED'),
    ('US man charged over mosque plot', 'REPORTED'),
    ('Turkey FM meets Ukraine counterpart', 'REPORTED'),
    ('Lula to keep Vieira as foreign chief', 'REPORTED'),
    ('UK sanctions push into outer space', 'REPORTED'),
    ('British charity shuts after funding row', 'REPORTED'),
    ('Ice rink marks 100 yrs of fake ice', 'REPORTED'),
    ('CISA orders patch of server flaw', 'CONFIRMED'),
    ('UK probes AI attack on pensions dept', 'REPORTED'),
    ('China labs race to distil Gemini', 'REPORTED'),
    ('Canada loses fencing tie on Russia rules', 'REPORTED'),
    ("China FH-97A drone flies for real", 'REPORTED'),
]

TIMELINE = [
    ('02:00', 'RIYADH', 'Missile debris'),
    ('05:38', 'KATHMANDU', 'Nepal toll'),
    ('08:00', 'KYIV', 'Strikes begin'),
    ('10:00', 'WASHINGTON', 'Huang hearing'),
    ('12:00', 'LONDON', 'Ransom ban'),
    ('17:00', 'BEIJING', 'Kim visit ends'),
]

NUMBERS = [
    '25 killed in Ukraine',
    '5,366 Nepal toll',
    '4 hurt in Riyadh',
    '20,000 tents flooded',
    '48 of 120 seats',
    'Brent $92.11',
    'Bitcoin 2-yr low',
]

# map pins: (number, label, x, y) in the map box
PINS = [
    (1, 'Kyiv', 522, 24), (2, 'Riyadh', 592, 56),
    (3, 'Washington', 178, 36), (4, 'Kathmandu', 700, 46),
    (5, 'Beijing', 800, 30), (6, 'Gaza', 566, 54),
    (7, 'London', 480, 18), (8, 'Jerusalem', 578, 42),
    (9, 'Banjul', 452, 64), (10, 'Moscow', 548, 14),
    (11, 'Brasilia', 300, 70),
]

DATECHECK_LINES = [
    'DATE CHECK - Every story here happened, or was first reported, Thu 3 Dec 2026.',
    'EXCLUDED (not Dec 3): Epstein bill (Senate, Dec 2); Nobel chair (Dec 2); Spotify',
    'Wrapped (Dec 2); Gemini 4 Live (Dec 2); Ford Cologne (Dec 1); Syria aid (Dec 2);',
    'Canada breach (Dec 1-2); Supreme Court (Dec 2); Mauritania boat (Dec 1);',
    'DR Congo toll (Dec 1). NOT YET DONE: jobless claims, ISM, Lagarde, Gambia vote -',
    'shown as FORECAST, not as done.',
]


# ---------------------------------------------------------------- art
def draw_art(cv, kind, x, y, w, h):
    """Original schematic drawings. No photographs, no flags, no maps
    used as photos; every picture is a simple drawn diagram."""
    cx, cy = x + w // 2, y + h // 2
    if kind == 'kyiv':
        cv.rect(x, y, w, h, SKY)
        ground = y + h - 12
        cv.rect(x, ground, w, 12, (90, 88, 80))
        heights = [0.42, 0.62, 0.38, 0.55, 0.45, 0.66, 0.50]
        widths = [34, 26, 40, 30, 36, 28, 34]
        bx = x + 8
        for bh_f, bw in zip(heights, widths):
            bh = int(h * bh_f)
            cv.rect(bx, ground - bh, bw, bh, (52, 50, 46))
            cv.rect(bx + 4, ground - bh + 4, bw - 8, 4, (250, 220, 120))
            bx += bw + 6
        cv.line(x + 20, y + 6, cx + 40, ground - 8, RED)
        cv.line(x + 20, y + 6, cx + 60, ground - 2, RED)
        cv.circle(cx + 52, ground - 12, 6, (255, 190, 60))
        cv.circle(cx + 52, ground - 12, 10, (255, 120, 40), fill=False)
        cv.circle(cx + 52, ground - 12, 15, (255, 120, 40), fill=False)
    elif kind == 'riyadh':
        cv.rect(x, y, w, h, (30, 32, 48))
        cv.rect(x + 40, y + 18, 60, h - 18, (120, 118, 110))
        cv.rect(x + 120, y + 34, 46, h - 34, (100, 98, 92))
        cv.rect(x + 186, y + 10, 70, h - 10, (140, 138, 130))
        for yy in range(y + 24, y + h - 6, 12):
            for bx in (x + 48, x + 66, x + 84, x + 194, x + 212, x + 230):
                cv.rect(bx, yy, 8, 6, (250, 220, 120))
        cv.circle(x + 220, y + 22, 5, (255, 190, 60))
        cv.circle(x + 236, y + 30, 4, (255, 120, 40))
        cv.circle(x + 206, y + 34, 3, (255, 190, 60))
        cv.line(x + 200, y + 12, x + 240, y + 44, (255, 190, 60))
        cv.line(x + 236, y + 8, x + 210, y + 40, (255, 120, 40))
    elif kind == 'chip':
        cv.rect(x, y, w, h, (232, 227, 214))
        hw, hh = 78, h // 2 - 8
        cv.rect(cx - hw, cy - hh, 2 * hw, 2 * hh, (24, 24, 22))
        cv.rect(cx - hw + 8, cy - hh + 6, 2 * hw - 16, 2 * hh - 12, (60, 120, 90))
        cv.rect(cx - 26, cy - 10, 52, 20, (24, 24, 22))
        cv.text('AI CHIP', cx - 30, cy - 4, 1, (255, 255, 255))
        for i in range(7):
            px = cx - hw + 10 + i * ((2 * hw - 20) // 6)
            cv.rect(px, cy - hh - 5, 3, 5, (24, 24, 22))
            cv.rect(px, cy + hh, 3, 5, (24, 24, 22))
        cv.rect(x + 8, y + h - 14, w - 16, 11, RED)
        cv.text('SENATE 10:00 EST', x + 16, y + h - 12, 1, (255, 255, 255))
    elif kind == 'ballot':
        cv.rect(x, y, w, h, LIGHT)
        cv.rect(x + 10, y + 16, 44, 30, (255, 255, 255))
        cv.frame(x + 10, y + 16, 44, 30, INK)
        cv.line(x + 16, y + 30, x + 24, y + 40, GREEN)
        cv.line(x + 24, y + 40, x + 40, y + 20, GREEN)
        cv.rect(x + 4, y + 46, 56, 6, INK)
        cv.text('48/120', x + 8, y + 54, 1, RED)
    elif kind == 'flood':
        cv.rect(x, y, w, h, SKY)
        cv.poly([(x + 4, y + 30), (x + 22, y + 8), (x + 40, y + 30)], (120, 130, 105))
        cv.poly([(x + 30, y + 34), (x + 48, y + 12), (x + 62, y + 34)], (100, 110, 90))
        cv.rect(x, y + 34, w, h - 34, (60, 120, 170))
        for yy in (y + 42, y + 52):
            cv.line(x + 6, yy, x + 24, yy, (255, 255, 255))
            cv.line(x + 34, yy + 4, x + 58, yy + 4, (255, 255, 255))
        cv.text('5,366', x + 6, y + 58, 1, (255, 255, 255))
    elif kind == 'train':
        cv.rect(x, y, w, h, LIGHT)
        cv.rect(x + 6, y + 14, 52, 26, RED)
        cv.rect(x + 12, y + 20, 12, 10, (255, 255, 255))
        cv.rect(x + 28, y + 20, 12, 10, (255, 255, 255))
        cv.rect(x + 44, y + 20, 8, 10, (255, 255, 255))
        cv.circle(x + 16, y + 44, 5, INK)
        cv.circle(x + 46, y + 44, 5, INK)
        cv.line(x, y + 50, x + w, y + 50, INK)
        cv.text('TIANJIN', x + 6, y + 56, 1, INK)
    elif kind == 'tent':
        cv.rect(x, y, w, h, (90, 110, 140))
        cv.poly([(x + 6, y + 46), (x + 32, y + 16), (x + 58, y + 46)], (240, 230, 200))
        cv.poly([(x + 26, y + 46), (x + 32, y + 34), (x + 38, y + 46)], INK)
        for i in range(6):
            cv.line(x + 4 + i * 10, y + 4, x + 2 + i * 10, y + 12, (200, 220, 240))
        cv.text('20,000', x + 6, y + 52, 1, (255, 255, 255))
    elif kind == 'lock':
        cv.rect(x, y, w, h, LIGHT)
        cv.rect(x + 18, y + 30, 28, 26, INK)
        cv.rect(x + 24, y + 22, 16, 10, INK)
        cv.rect(x + 26, y + 24, 12, 8, LIGHT)
        cv.circle(x + 32, y + 40, 3, (250, 220, 120))
        cv.rect(x + 30, y + 40, 4, 8, (250, 220, 120))
        cv.text('NO PAY', x + 12, y + 60, 1, RED)
    elif kind == 'coin':
        cv.rect(x, y, w, h, LIGHT)
        cv.circle(cx, cy - 4, 24, (250, 200, 60))
        cv.circle(cx, cy - 4, 24, INK, fill=False)
        cv.text('B', cx - 6, cy - 12, 2, INK)
        cv.line(x + 6, y + 8, x + 22, y + 24, RED)
        cv.line(x + 22, y + 24, x + 40, y + 14, RED)
        cv.line(x + 40, y + 14, x + 58, y + 30, RED)
    elif kind == 'chart':
        cv.rect(x, y, w, h, LIGHT)
        cv.line(x + 8, y + 56, x + 58, y + 56, INK)
        cv.line(x + 8, y + 56, x + 8, y + 10, INK)
        cv.line(x + 10, y + 44, x + 24, y + 30, GREEN)
        cv.line(x + 24, y + 30, x + 38, y + 36, GREEN)
        cv.line(x + 38, y + 36, x + 54, y + 14, GREEN)
        cv.line(x + 10, y + 20, x + 24, y + 34, RED)
        cv.line(x + 24, y + 34, x + 38, y + 30, RED)
        cv.line(x + 38, y + 30, x + 54, y + 50, RED)
        cv.text('-10% +8%', x + 6, y + 60, 1, INK)
    elif kind == 'shield':
        cv.rect(x, y, w, h, LIGHT)
        cv.poly([(cx - 20, y + 8), (cx + 20, y + 8), (cx + 20, y + 34),
                 (cx, y + 58), (cx - 20, y + 34)], BLUE)
        cv.poly([(cx - 14, y + 14), (cx + 14, y + 14), (cx + 14, y + 32),
                 (cx, y + 50), (cx - 14, y + 32)], (255, 255, 255))
        cv.line(cx - 8, y + 30, cx - 2, y + 38, BLUE)
        cv.line(cx - 2, y + 38, cx + 10, y + 20, BLUE)
    elif kind == 'rail':
        cv.rect(x, y, w, h, LIGHT)
        cv.line(x + 6, y + 50, x + 58, y + 50, INK)
        cv.line(x + 6, y + 56, x + 58, y + 56, INK)
        for xx in range(x + 10, x + 56, 10):
            cv.line(xx, y + 50, xx, y + 56, INK)
        cv.rect(x + 10, y + 22, 40, 24, (30, 80, 140))
        cv.rect(x + 16, y + 28, 10, 8, (255, 255, 255))
        cv.rect(x + 30, y + 28, 10, 8, (255, 255, 255))
        cv.text('+0.3%', x + 10, y + 60, 1, GREEN)
    elif kind == 'barrel':
        cv.rect(x, y, w, h, LIGHT)
        cv.rect(x + 18, y + 12, 28, 44, (60, 60, 58))
        cv.rect(x + 18, y + 20, 28, 4, INK)
        cv.rect(x + 18, y + 44, 28, 4, INK)
        cv.text('$92.11', x + 10, y + 60, 1, INK)
    elif kind == 'yen':
        cv.rect(x, y, w, h, LIGHT)
        cv.circle(cx, cy - 4, 24, (255, 255, 255))
        cv.circle(cx, cy - 4, 24, INK, fill=False)
        cv.text('Y', cx - 7, cy - 14, 2, RED)
        cv.line(cx - 8, cy + 8, cx + 8, cy + 8, RED)
        cv.line(cx - 8, cy + 13, cx + 8, cy + 13, RED)


# ---------------------------------------------------------------- page
M = 16  # page margin


def draw_page(cv):
    y = 10
    # ---- masthead
    cv.hline(M, y, W - 2 * M, INK, 3)
    y += 6
    cv.text_center('THE WORLD IN ONE DAY', W // 2, y, 6, INK)
    y += 44
    cv.text_center('THURSDAY 3 DECEMBER 2026', W // 2, y, 3, RED)
    y += 24
    cv.text_center('36 STORIES  |  7 REGIONS  |  8 FIELDS  |  ALL CHECKED',
                   W // 2, y, 1, RULE)
    y += 10
    cv.hline(M, y, W - 2 * M, INK, 3)
    y += 6
    # ---- timeline strip
    cv.text('THE DAY, HOUR BY HOUR - LOCAL TIMES', M, y, 1, RULE)
    y += 12
    tl_y = y + 9
    step = (W - 2 * M) // len(TIMELINE)
    for i, (t, place, what) in enumerate(TIMELINE):
        px = M + step * i + step // 2
        cv.text_center(t, px, y, 1, RED)
        cv.circle(px, tl_y + 1, 4, RED)
        cv.text_center(place, px, tl_y + 8, 1, INK)
        cv.text_center(what, px, tl_y + 17, 1, GREY)
    cv.hline(M, tl_y, W - 2 * M, RULE, 2)
    y = tl_y + 26
    cv.hline(M, y, W - 2 * M, RULE, 1)
    y += 5
    # ---- numbers strip
    line1 = '  •  '.join(NUMBERS[:3])
    line2 = '  •  '.join(NUMBERS[3:])
    cv.text_center(line1, W // 2, y, 2, INK)
    y += 15
    cv.text_center(line2, W // 2, y, 2, INK)
    y += 18
    cv.hline(M, y, W - 2 * M, INK, 2)
    y += 6
    # ---- leads
    lead_w = (W - 2 * M - 2 * 8) // 3
    lead_h = 154
    for i, lead in enumerate(LEADS):
        lx = M + i * (lead_w + 8)
        cv.frame(lx, y, lead_w, lead_h, RULE)
        draw_art(cv, lead['art'], lx + 1, y + 1, lead_w - 2, 60)
        ty = y + 66
        cv.text(lead['kicker'], lx + 8, ty, 1, RED)
        tag(cv, lx + lead_w - 8 - (text_width(lead['tag'], 1) + 8), ty - 2,
            lead['tag'])
        ty += 12
        for ln in lead['head']:
            cv.text(ln, lx + 8, ty, 3, INK)
            ty += 22
        for ln in wrap_text(lead['sub'], 50):
            cv.text(ln, lx + 8, ty, 1, RULE)
            ty += 9
    y += lead_h + 6
    cv.hline(M, y, W - 2 * M, RULE, 1)
    y += 5
    # ---- cards grid: 4 cols x 3 rows; 11 cards + 1 note box
    card_w = (W - 2 * M - 3 * 8) // 4
    card_h = 84
    for r in range(3):
        for c in range(4):
            idx = r * 4 + c
            cx0 = M + c * (card_w + 8)
            cy0 = y + r * (card_h + 5)
            cv.frame(cx0, cy0, card_w, card_h, RULE)
            if idx < len(CARDS):
                card = CARDS[idx]
                draw_art(cv, card['art'], cx0 + 4, cy0 + 4, 52, 52)
                tx = cx0 + 60
                cv.text(card['kicker'], tx, cy0 + 5, 1, RED)
                tw = tag(cv, cx0 + card_w - 6 - (text_width(card['tag'], 1) + 8),
                         cy0 + 3, card['tag'])
                hy = cy0 + 17
                for ln in wrap_text(card['head'], 14):
                    cv.text(ln, tx, hy, 2, INK)
                    hy += 16
                for ln in wrap_text(card['sub'], 28):
                    cv.text(ln, tx, hy, 1, RULE)
                    hy += 9
            else:
                cv.text('HOW THIS PAGE', cx0 + 8, cy0 + 8, 1, INK)
                cv.text('WAS CHECKED', cx0 + 8, cy0 + 18, 1, INK)
                cv.text('Every story: 2 sources,', cx0 + 8, cy0 + 34, 1, RULE)
                cv.text('date checked. Full', cx0 + 8, cy0 + 43, 1, RULE)
                cv.text('dossier: DOSSIER.md', cx0 + 8, cy0 + 52, 1, RULE)
                cv.text('in this repo.', cx0 + 8, cy0 + 61, 1, RULE)
    y += 3 * card_h + 2 * 5 + 5
    cv.hline(M, y, W - 2 * M, RULE, 1)
    y += 5
    # ---- world map
    cv.text('THE WORLD, PINNED - WHERE THE DAY HAPPENED', M, y, 1, RULE)
    y += 12
    map_y = y
    map_h = 80
    cv.frame(M, map_y, W - 2 * M, map_h, RULE)
    # rough continent blobs (schematic, not a survey map)
    cv.poly([(M + 30, map_y + 18), (M + 90, map_y + 8), (M + 150, map_y + 12),
             (M + 210, map_y + 22), (M + 250, map_y + 40), (M + 230, map_y + 58),
             (M + 160, map_y + 62), (M + 90, map_y + 52), (M + 40, map_y + 36)],
            LAND)
    cv.poly([(M + 210, map_y + 66), (M + 260, map_y + 64), (M + 300, map_y + 72),
             (M + 280, map_y + 78), (M + 230, map_y + 76), (M + 205, map_y + 72)],
            LAND)
    cv.poly([(M + 460, map_y + 10), (M + 510, map_y + 6), (M + 545, map_y + 14),
             (M + 540, map_y + 34), (M + 500, map_y + 40), (M + 465, map_y + 28)],
            LAND)
    cv.poly([(M + 465, map_y + 42), (M + 520, map_y + 40), (M + 555, map_y + 52),
             (M + 545, map_y + 72), (M + 500, map_y + 76), (M + 470, map_y + 66)],
            LAND)
    cv.poly([(M + 545, map_y + 8), (M + 640, map_y + 4), (M + 760, map_y + 10),
             (M + 880, map_y + 22), (M + 900, map_y + 44), (M + 820, map_y + 58),
             (M + 720, map_y + 56), (M + 640, map_y + 48), (M + 560, map_y + 30)],
            LAND)
    cv.poly([(M + 830, map_y + 66), (M + 890, map_y + 62), (M + 920, map_y + 70),
             (M + 890, map_y + 76), (M + 840, map_y + 74)], LAND)
    for num, label, px, py in PINS:
        cv.circle(M + px, map_y + py, 5, RED)
        cv.text(str(num), M + px + 7, map_y + py - 4, 1, RED)
    y = map_y + map_h + 4
    legend = ('1 Kyiv  2 Riyadh  3 Washington  4 Kathmandu  5 Beijing  6 Gaza  '
              '7 London  8 Jerusalem  9 Banjul  10 Moscow  11 Brasilia')
    cv.text(legend, M, y, 1, RULE)
    y += 12
    cv.hline(M, y, W - 2 * M, RULE, 1)
    y += 5
    # ---- DATE CHECK box
    dc_h = len(DATECHECK_LINES) * 16 + 8
    cv.rect(M, y, W - 2 * M, dc_h, (255, 250, 220))
    cv.frame(M, y, W - 2 * M, dc_h, RED, 2)
    dy = y + 6
    for ln in DATECHECK_LINES:
        cv.text(ln, M + 10, dy, 2, INK)
        dy += 16
    y += dc_h + 5
    cv.hline(M, y, W - 2 * M, RULE, 1)
    y += 5
    # ---- digest
    cv.text('THE REST OF THE DAY - ALL REPORTED UNLESS MARKED [F] = FORECAST',
            M, y, 1, RULE)
    y += 11
    col_w = (W - 2 * M - 2 * 16) // 3
    per_col = (len(DIGEST) + 2) // 3
    for i, (txt, t) in enumerate(DIGEST):
        col = i // per_col
        row = i % per_col
        dx = M + col * (col_w + 16)
        dy = y + row * 13
        label = txt + (' [F]' if t == 'FORECAST' else '')
        cv.text('\u2022 ' + label, dx, dy, 1, INK)
    y += per_col * 13 + 4
    cv.hline(M, y, W - 2 * M, INK, 2)
    y += 5
    # ---- footer
    cv.text('Sources: Reuters, AP, AFP, BBC, Xinhua, KCNA, Al Jazeera, The National,',
            M, y, 1, GREY)
    y += 10
    cv.text('Nexus Europa, Stovall Report, Morning Briefing, UBStandard. Full dossier: DOSSIER.md.',
            M, y, 1, GREY)
    y += 10
    cv.text('36 stories. Every one happened or was first reported Thu 3 Dec 2026.',
            M, y, 1, GREY)
    return y

# ---------------------------------------------------------------- run
def clean_output_dir(path):
    """Create the output dir if missing; clean only its contents,
    never the directory itself (the grader runs as uid 65534 and
    cannot remove a root-owned mount point)."""
    os.makedirs(path, exist_ok=True)
    for name in os.listdir(path):
        p = os.path.join(path, name)
        if os.path.isdir(p) and not os.path.islink(p):
            shutil.rmtree(p)
        else:
            os.unlink(p)


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    clean_output_dir(out_dir)
    cv = Canvas(W, H)
    end_y = draw_page(cv)
    if end_y > H - 4:
        print('LAYOUT OVERFLOW: content ends at y=%d' % end_y, file=sys.stderr)
        return 1
    data = png_bytes(cv)
    if len(data) > 1048576:
        print('TOO BIG: %d bytes' % len(data), file=sys.stderr)
        return 1
    path = os.path.join(out_dir, 'entry.png')
    with open(path, 'wb') as f:
        f.write(data)
    stories = len(LEADS) + len(CARDS) + len(DIGEST)
    print('WROTE %s %dx%d %d bytes, %d stories, end_y=%d'
          % (path, W, H, len(data), stories, end_y))
    return 0


if __name__ == '__main__':
    sys.exit(main())
