#!/usr/bin/env python3
"""One page of Sunday 6 December 2026, drawn as a newspaper front page.

The program renders 36 date-checked stories into a single 1024x1024 PNG
using only the Python standard library. Running it twice produces
byte-identical output: no timestamps, no randomness, no network.

Composition, top to bottom: masthead, gold summary strip, the lead story
with a drawn Bitcoin chart scene, two second stories, a world map with
twelve numbered pins and its key, eight mid stories with flat icons, the
day's timeline in UTC, the numbered ALSO list, the day in numbers, the
stories-by-region bar, and a date-check footer naming what was left out.

Revision (reviser session): items 20-24, 32, 33 were re-verified against
live 6 Dec 2026 sources. Item 20 reframed on the Dec 6 deadline itself;
items 21, 22, 23, 24, 32, 33 replaced with stories pinned to 6 Dec
(Burgas Eurovision briefing, two CAF Champions League ties, FIBA 3x3
Africa Cup final day, Saudi Division 1 fixtures, LaLiga). The seven
superseded framings moved to LEFT OUT with their true dates. The region
bar moved up 4px so its overflow label clears the footer rule.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

PAL = {
    "paper": (247, 243, 232),
    "ink": (20, 20, 20),
    "soft": (107, 101, 88),
    "rule": (216, 210, 192),
    "red": (176, 30, 36),
    "gold": (200, 162, 74),
    "goldbg": (232, 214, 160),
    "navy": (30, 58, 95),
    "teal": (42, 127, 127),
    "green": (46, 107, 52),
    "sky": (186, 214, 232),
    "sea": (148, 184, 208),
    "land": (196, 205, 170),
    "sand": (226, 208, 170),
    "white": (255, 255, 255),
    "brown": (120, 82, 40),
    "orange": (214, 116, 40),
}

# --------------------------------------------------------------- 5x7 font
# One glyph per block: a header line with the character, then seven rows
# of five cells ('#' on, '.' off). Parsed once into GLYPH below.
FONT_SRC = """
A
..#..
.#.#.
#...#
#####
#...#
#...#
#...#

B
####.
#...#
#...#
####.
#...#
#...#
####.

C
.####
#....
#....
#....
#....
#....
.####

D
####.
#...#
#...#
#...#
#...#
#...#
####.

E
#####
#....
#....
####.
#....
#....
#####

F
#####
#....
#....
####.
#....
#....
#....

G
.####
#....
#....
#.###
#...#
#...#
.###.

H
#...#
#...#
#...#
#####
#...#
#...#
#...#

I
.###.
..#..
..#..
..#..
..#..
..#..
.###.

J
..###
...#.
...#.
...#.
...#.
#..#.
.##..

K
#...#
#..#.
#.#..
##...
#.#..
#..#.
#...#

L
#....
#....
#....
#....
#....
#....
#####

M
#...#
##.##
#.#.#
#.#.#
#...#
#...#
#...#

N
#...#
##..#
#.#.#
#..##
#...#
#...#
#...#

O
.###.
#...#
#...#
#...#
#...#
#...#
.###.

P
####.
#...#
#...#
####.
#....
#....
#....

Q
.###.
#...#
#...#
#...#
#.#.#
#..#.
.##.#

R
####.
#...#
#...#
####.
#.#..
#..#.
#...#

S
.####
#....
#....
.###.
....#
....#
####.

T
#####
..#..
..#..
..#..
..#..
..#..
..#..

U
#...#
#...#
#...#
#...#
#...#
#...#
.###.

V
#...#
#...#
#...#
#...#
#...#
.#.#.
..#..

W
#...#
#...#
#...#
#.#.#
#.#.#
##.##
#...#

X
#...#
#...#
.#.#.
..#..
.#.#.
#...#
#...#

Y
#...#
#...#
.#.#.
..#..
..#..
..#..
..#..

Z
#####
....#
...#.
..#..
.#...
#....
#####

0
.###.
#..##
#.#.#
##..#
#...#
#...#
.###.

1
..#..
.##..
..#..
..#..
..#..
..#..
.###.

2
.###.
#...#
....#
...#.
..#..
.#...
#####

3
####.
....#
....#
.###.
....#
....#
####.

4
...#.
..##.
.#.#.
#..#.
#####
...#.
...#.

5
#####
#....
####.
....#
....#
#...#
.###.

6
.###.
#....
####.
#...#
#...#
#...#
.###.

7
#####
....#
...#.
..#..
.#...
.#...
.#...

8
.###.
#...#
#...#
.###.
#...#
#...#
.###.

9
.###.
#...#
#...#
.####
....#
....#
.###.

space
.....
.....
.....
.....
.....
.....
.....

.
.....
.....
.....
.....
.....
.##..
.##..

,
.....
.....
.....
.....
.##..
.##..
.#...

:
.....
.##..
.##..
.....
.##..
.##..
.....

;
.....
.##..
.##..
.....
.##..
.##..
.#...

!
..#..
..#..
..#..
..#..
..#..
.....
..#..

?
.###.
#...#
....#
...#.
..#..
.....
..#..

-
.....
.....
.....
#####
.....
.....
.....

(
...#.
..#..
.#...
.#...
.#...
..#..
...#.

)
.#...
..#..
...#.
...#.
...#.
..#..
.#...

/
....#
....#
...#.
..#..
.#...
#....
#....

%
#...#
#..#.
...#.
..#..
.#...
#..#.
#...#

$
..#..
.####
#.#.#
.###.
..#.#
####.
..#..

&
.##..
#..#.
#.#..
.#...
#.#.#
#..#.
.##.#

+
.....
..#..
..#..
#####
..#..
..#..
.....

=
.....
.....
#####
.....
#####
.....
.....

*
.....
.#.#.
..#..
#####
..#..
.#.#.
.....

'
..#..
..#..
.#...
.....
.....
.....
.....

"
.#.#.
.#.#.
.....
.....
.....
.....
.....

#
.#.#.
.#.#.
#####
.#.#.
#####
.#.#.
.#.#.

[
.###.
.#...
.#...
.#...
.#...
.#...
.###.

]
.###.
...#.
...#.
...#.
...#.
...#.
.###.

_
.....
.....
.....
.....
.....
.....
#####

<
....#
...#.
..#..
.#...
..#..
...#.
....#

>
#....
.#...
..#..
...#.
..#..
.#...
#....

|
..#..
..#..
..#..
..#..
..#..
..#..
..#..

@
.###.
#...#
#.###
#.#.#
#.##.
#....
.###.
"""


def _parse_font(src):
    out = {}
    blocks = src.strip().split("\n\n")
    for block in blocks:
        rows = block.split("\n")
        if len(rows) < 8:
            continue
        key = rows[0]
        if key == "space":
            key = " "
        out[key] = tuple(rows[1:8])
    return out


GLYPH = _parse_font(FONT_SRC)
EMPTY_GLYPH = (".....",) * 7


def glyph_rows(ch):
    return GLYPH.get(ch.upper(), EMPTY_GLYPH)


def measure(text, scale):
    return len(text) * 6 * scale - scale


def wrap_text(text, width):
    """Greedy word wrap into lines of at most `width` characters."""
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for word in words:
            if cur == "":
                cur = word
            elif len(cur) + 1 + len(word) <= width:
                cur = cur + " " + word
            else:
                lines.append(cur)
                cur = word
        if cur != "" or len(lines) == 0:
            lines.append(cur)
    return lines

# ------------------------------------------------------------ canvas


class Canvas:
    def __init__(self):
        self.buf = bytearray(PAL["paper"] * W * H)

    def put(self, x, y, rgb):
        if 0 <= x < W and 0 <= y < H:
            off = (y * W + x) * 3
            self.buf[off] = rgb[0]
            self.buf[off + 1] = rgb[1]
            self.buf[off + 2] = rgb[2]

    def rect(self, x, y, w, h, rgb):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(W, x + w)
        y1 = min(H, y + h)
        for yy in range(y0, y1):
            base = (yy * W + x0) * 3
            for xx in range(x0, x1):
                off = base + (xx - x0) * 3
                self.buf[off] = rgb[0]
                self.buf[off + 1] = rgb[1]
                self.buf[off + 2] = rgb[2]

    def hrule(self, x, y, w, rgb):
        self.rect(x, y, w, 1, rgb)

    def vrule(self, x, y, h, rgb):
        self.rect(x, y, 1, h, rgb)

    def border(self, x, y, w, h, rgb, thick=1):
        self.rect(x, y, w, thick, rgb)
        self.rect(x, y + h - thick, w, thick, rgb)
        self.rect(x, y, thick, h, rgb)
        self.rect(x + w - thick, y, thick, h, rgb)

    def seg(self, x0, y0, x1, y1, rgb):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, rgb)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ball(self, cx, cy, r, rgb):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.put(xx, yy, rgb)

    def halo(self, cx, cy, r, rgb, thick=2):
        for yy in range(cy - r - thick, cy + r + thick + 1):
            for xx in range(cx - r - thick, cx + r + thick + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - thick) ** 2 <= d <= (r + thick) ** 2:
                    self.put(xx, yy, rgb)

    def poly(self, pts, rgb):
        ys = [q[1] for q in pts]
        for yy in range(min(ys), max(ys) + 1):
            cuts = []
            for i in range(len(pts)):
                ax, ay = pts[i]
                bx, by = pts[(i + 1) % len(pts)]
                if ay == by:
                    continue
                if min(ay, by) <= yy <= max(ay, by):
                    cuts.append(ax + (bx - ax) * (yy - ay) / (by - ay))
            if len(cuts) >= 2:
                lo = int(min(cuts))
                hi = int(max(cuts))
                self.rect(lo, yy, hi - lo + 1, 1, rgb)

    def draw_text(self, x, y, s, scale, rgb):
        cx = x
        for ch in s:
            rows = glyph_rows(ch)
            for r in range(7):
                bits = rows[r]
                for c in range(5):
                    if bits[c] == "#":
                        self.rect(cx + c * scale, y + r * scale,
                                  scale, scale, rgb)
            cx += 6 * scale
        return cx

    def draw_text_c(self, cx, y, s, scale, rgb):
        self.draw_text(cx - measure(s, scale) // 2, y, s, scale, rgb)

    def draw_text_r(self, rx, y, s, scale, rgb):
        self.draw_text(rx - measure(s, scale), y, s, scale, rgb)


# -------------------------------------------------------------- PNG out


def _png_chunk(tag, data):
    blob = struct.pack(">I", len(data)) + tag + data
    blob += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return blob


def write_png(cv, path):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += cv.buf[yy * W * 3:(yy + 1) * W * 3]
    header = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n"
    blob += _png_chunk(b"IHDR", header)
    blob += _png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    blob += _png_chunk(b"IEND", b"")
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(blob)
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)

# -------------------------------------------------------------- pictures
# Flat drawings. The lead scene fills a 584x88 box; the mid icons each
# fit in a 44x44 box at (x, y).


def draw_bitcoin(cv, x, y, w, h):
    # Bitcoin steadies: a gold coin on the left, a red chart line that
    # crashes down and then flattens, a green tick up at the end, and a
    # small "SATOSHI?" tag crossed out above the flat line.
    cv.rect(x, y, w, h, PAL["navy"])
    cv.rect(x, y + h - 18, w, 18, (24, 46, 76))
    # gold coin with a B
    cv.ball(x + 52, y + 44, 34, PAL["gold"])
    cv.halo(x + 52, y + 44, 34, (140, 108, 40), 2)
    cv.ball(x + 52, y + 44, 27, (224, 178, 84))
    cv.draw_text(x + 43, y + 32, "B", 3, (120, 84, 20))
    # chart frame
    cv.rect(x + 110, y + 10, w - 130, h - 30, (24, 46, 76))
    cv.border(x + 110, y + 10, w - 130, h - 30, (70, 100, 140), 1)
    # gridlines
    for gy in (y + 24, y + 38, y + 52):
        for gx in range(x + 114, x + w - 24, 6):
            cv.put(gx, gy, (70, 100, 140))
    # crash line: high, down hard, flat, small bounce
    pts = [(x + 116, y + 18), (x + 190, y + 22), (x + 250, y + 30),
           (x + 310, y + 52), (x + 360, y + 58), (x + 420, y + 58),
           (x + 480, y + 56), (x + 540, y + 58)]
    for i in range(len(pts) - 1):
        cv.seg(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
               PAL["red"])
        cv.seg(pts[i][0], pts[i][1] + 1, pts[i + 1][0],
               pts[i + 1][1] + 1, PAL["red"])
    # green tick up at the end of the flat line
    cv.seg(x + 480, y + 56, x + 520, y + 48, PAL["green"])
    cv.seg(x + 520, y + 48, x + 556, y + 52, PAL["green"])
    cv.draw_text(x + 116, y + 62, "$59,642 DEC 3", 1, (160, 180, 200))
    cv.draw_text(x + 300, y + 62, "$42,000 FRI", 1, PAL["red"])
    cv.draw_text(x + 452, y + 62, "$44,242 SUN", 1, (120, 220, 140))
    # crossed-out Satoshi tag
    cv.draw_text(x + 118, y + 12, "SATOSHI?", 1, PAL["white"])
    cv.seg(x + 116, y + 16, x + 168, y + 16, PAL["red"])


def draw_boat(cv, x, y):
    # small boat on three waves
    cv.rect(x + 6, y + 14, 32, 10, PAL["brown"])
    cv.poly([(x + 6, y + 14), (x + 38, y + 14), (x + 36, y + 24)],
            PAL["brown"])
    cv.rect(x + 20, y + 2, 3, 12, PAL["ink"])
    cv.poly([(x + 23, y + 3), (x + 34, y + 12), (x + 23, y + 12)],
            PAL["white"])
    for k, yy in enumerate((y + 28, y + 34, y + 40)):
        c = PAL["teal"] if k % 2 == 0 else PAL["navy"]
        for xx in range(x + 2, x + 42, 4):
            cv.rect(xx, yy + (2 if (xx // 4) % 2 else 0), 3, 3, c)


def draw_gavel(cv, x, y):
    cv.rect(x + 8, y + 6, 26, 9, PAL["brown"])
    cv.rect(x + 6, y + 4, 30, 3, (90, 60, 28))
    cv.rect(x + 20, y + 15, 5, 20, PAL["brown"])
    cv.rect(x + 10, y + 36, 26, 4, PAL["gold"])
    cv.rect(x + 8, y + 40, 30, 2, PAL["gold"])


def draw_plane(cv, x, y):
    cv.rect(x + 4, y + 18, 36, 6, PAL["navy"])
    cv.poly([(x + 38, y + 18), (x + 44, y + 21), (x + 38, y + 24)],
            PAL["navy"])
    cv.poly([(x + 18, y + 18), (x + 26, y + 4), (x + 30, y + 18)],
            PAL["navy"])
    cv.poly([(x + 20, y + 24), (x + 28, y + 38), (x + 32, y + 24)],
            PAL["navy"])
    cv.poly([(x + 4, y + 18), (x + 10, y + 8), (x + 12, y + 18)],
            PAL["navy"])
    cv.rect(x + 30, y + 20, 6, 2, PAL["white"])
    # leaflets falling behind
    cv.rect(x + 2, y + 30, 5, 7, PAL["white"])
    cv.rect(x + 10, y + 36, 5, 7, PAL["white"])


def draw_megaphone(cv, x, y):
    cv.poly([(x + 6, y + 16), (x + 38, y + 4), (x + 38, y + 28)],
            PAL["red"])
    cv.rect(x + 2, y + 14, 8, 10, PAL["red"])
    cv.rect(x + 10, y + 24, 6, 12, PAL["ink"])
    cv.rect(x + 38, y + 4, 4, 24, PAL["gold"])
    cv.seg(x + 24, y + 32, x + 30, y + 40, PAL["soft"])
    cv.seg(x + 30, y + 32, x + 36, y + 40, PAL["soft"])


def draw_target(cv, x, y):
    cv.ball(x + 22, y + 22, 19, PAL["white"])
    cv.halo(x + 22, y + 22, 19, PAL["red"], 2)
    cv.ball(x + 22, y + 22, 13, PAL["red"])
    cv.ball(x + 22, y + 22, 7, PAL["white"])
    cv.ball(x + 22, y + 22, 3, PAL["red"])
    cv.seg(x + 34, y + 8, x + 22, y + 22, PAL["ink"])
    cv.poly([(x + 38, y + 4), (x + 42, y + 10), (x + 34, y + 10)],
            PAL["ink"])


def draw_football(cv, x, y):
    cv.ball(x + 22, y + 22, 19, PAL["white"])
    cv.halo(x + 22, y + 22, 19, PAL["ink"], 2)
    cv.ball(x + 22, y + 22, 5, PAL["ink"])
    for px, py in ((x + 22, y + 4), (x + 8, y + 14), (x + 36, y + 14),
                   (x + 10, y + 34), (x + 34, y + 34)):
        cv.ball(px, py, 3, PAL["ink"])
    cv.seg(x + 22, y + 9, x + 22, y + 17, PAL["ink"])
    cv.seg(x + 11, y + 16, x + 17, y + 20, PAL["ink"])
    cv.seg(x + 33, y + 16, x + 27, y + 20, PAL["ink"])
    cv.seg(x + 13, y + 31, x + 18, y + 25, PAL["ink"])
    cv.seg(x + 31, y + 31, x + 26, y + 25, PAL["ink"])


def draw_chess(cv, x, y):
    # 4x4 board + a red pawn
    for r in range(4):
        for c in range(4):
            shade = PAL["white"] if (r + c) % 2 == 0 else PAL["ink"]
            cv.rect(x + 2 + c * 10, y + 2 + r * 10, 10, 10, shade)
    cv.border(x + 2, y + 2, 40, 40, PAL["ink"], 1)
    cv.ball(x + 33, y + 13, 5, PAL["red"])
    cv.rect(x + 28, y + 18, 10, 6, PAL["red"])
    cv.rect(x + 26, y + 24, 14, 4, PAL["red"])


def draw_sun(cv, x, y):
    cv.ball(x + 22, y + 20, 12, PAL["gold"])
    for k in range(8):
        ang = k * math.pi / 4
        dx = math.cos(ang)
        dy = math.sin(ang)
        cv.seg(int(x + 22 + dx * 15), int(y + 20 + dy * 15),
               int(x + 22 + dx * 21), int(y + 20 + dy * 21), PAL["gold"])
    # thermometer
    cv.rect(x + 6, y + 30, 6, 12, PAL["white"])
    cv.border(x + 6, y + 30, 6, 12, PAL["ink"], 1)
    cv.ball(x + 9, y + 42, 4, PAL["red"])
    cv.rect(x + 8, y + 34, 2, 8, PAL["red"])


ICONS = {
    "boat": draw_boat,
    "gavel": draw_gavel,
    "plane": draw_plane,
    "megaphone": draw_megaphone,
    "target": draw_target,
    "football": draw_football,
    "chess": draw_chess,
    "sun": draw_sun,
}

# ------------------------------------------------------------------ data

LEAD = {
    "num": 1, "region": "WORLD", "kicker": "LEAD - BITCOIN",
    "head": "BITCOIN HOLDS $44K AFTER $3.9BN WIPEOUT",
    "deck": "Bitcoin steadies near $44,242 on Sunday after a brutal week: "
            "Friday's crash to $42,000 wiped out $3.92bn of leveraged "
            "bets and 530,461 traders. US spot ETFs bled $715m on 4 Dec. "
            "A false 'Satoshi is back' alarm on Saturday briefly sent the "
            "price back to $42,000; Arkham said it was not Satoshi.",
    "src": "Finnhub / TradingView",
}

SECOND = [
    {
        "num": 2, "region": "ASIA", "kicker": "SIEGE ENDS OVERNIGHT",
        "head": "REKO DIQ SIEGE ENDS OVERNIGHT",
        "deck": "Eight hostages killed, three of them foreigners, as "
                "Pakistan ends the operation at the Barrick copper-gold "
                "mine; seven attackers dead and more than 1,000 staff "
                "evacuated.",
        "src": "Al Jazeera",
    },
    {
        "num": 3, "region": "AFRICA", "kicker": "RESULTS DUE TONIGHT",
        "head": "GAMBIA AWAITS THE VERDICT",
        "deck": "Counting under way after Saturday's marble vote; "
                "results due tonight. Barrow is favoured for a third "
                "term; 1.15m voters, 1,773 stations, seven candidates.",
        "src": "Reuters",
    },
]

MID = [
    {"num": 4, "region": "MID EAST", "kicker": "HORMUZ STANDOFF",
     "head": "IRAN CLAIMS US DRONE BOAT SEIZED",
     "deck": "Tehran says it seized the Corsair that rescued the F-16 "
             "pilot; the US probes the loss and has not confirmed it.",
     "src": "Anadolu / CNN", "icon": "plane"},
    {"num": 5, "region": "INDIA", "kicker": "POLICE CHIEFS' MEET",
     "head": "MODI CLOSES POLICE CHIEFS' MEET",
     "deck": "DGP conference ends in Tirupati; Modi visits Madurai "
             "temple at 16:45 and pays tribute to Ambedkar.",
     "src": "PIB / Daily Jagran", "icon": "megaphone"},
    {"num": 6, "region": "INDIA", "kicker": "ELECTION LAW",
     "head": "SC BENCH TO HEAR CEC LAW PLEAS",
     "deck": "Five-judge bench to hear pleas on 8 Dec against the 2023 "
             "law on election commissioner appointments.",
     "src": "Hindustan Times", "icon": "gavel"},
    {"num": 7, "region": "INDIA", "kicker": "CRICKET",
     "head": "RAHUL NAMED ODI VICE-CAPTAIN",
     "deck": "KL Rahul to deputise in the Sri Lanka ODI series, "
             "replacing Shreyas Iyer.",
     "src": "Daily Jagran", "icon": "football"},
    {"num": 8, "region": "INDIA", "kicker": "CULTURE",
     "head": "HENNA JOINS UNESCO LIST",
     "deck": "Henna recognised as Intangible Cultural Heritage; "
             "India's total now 17.",
     "src": "Daily Jagran", "icon": "sun"},
    {"num": 9, "region": "ENGLAND", "kicker": "DERBY DAY",
     "head": "SPURS VS ARSENAL: DERBY DAY",
     "deck": "North London derby 16:30 GMT; Arsenal lead the table on "
             "30 points, four clear of Man City.",
     "src": "Premier League", "icon": "football"},
    {"num": 10, "region": "USA", "kicker": "G20 MIAMI",
     "head": "TRUMP INVITES TINUBU, RUTO TO G20",
     "deck": "Both invited as guests to the Miami G20 summit on 14-15 "
             "Dec.",
     "src": "ThisDay", "icon": "target"},
    {"num": 11, "region": "INDIA", "kicker": "DIPLOMACY",
     "head": "INDIA, ANGOLA INK SEVEN MOUS",
     "deck": "Seven pacts signed after the Joint Commission meeting.",
     "src": "Daily Jagran", "icon": "boat"},
]

ALSO = [
    (12, "Modi to visit Canada 11-12 Dec to seal trade deal",
     "Daily Jagran"),
    (13, "India 52nd in first governance index", "Daily Jagran"),
    (14, "Modi pays tribute to Ambedkar on death anniv.", "UPSC Zone"),
    (15, "Modi to visit Madurai temple at 16:45 today", "PIB"),
    (16, "DGP meet: drug-free India by 2029 on agenda", "Inshorts"),
    (17, "Everton vs Fulham, 14:00 GMT today", "Premier League"),
    (18, "Newcastle vs Sunderland, Tyne-Wear derby", "Premier League"),
    (19, "Arsenal lead table on 30 pts, 4 clear of City", "OG"),
    (20, "Eisenkot faces Dec 6 deadline to form govt", "AP"),
    (21, "Burgas to unveil Eurovision 2027 plans", "EurovisionFun"),
    (22, "Colombe host Simba in Yaounde, CAF CL",
     "Voice of Nigeria"),
    (23, "FIBA 3x3 Africa Cup ends Sunday in Madagascar",
     "Freela News"),
    (24, "Saudi Division 1: four ties on Sunday", "Flashscore"),
    (25, "India rebuts Bangladesh interference claims",
     "Times News Now"),
    (26, "Finland marks Independence Day", "Calendar"),
    (27, "St Nicholas Day observed across Europe", "Calendar"),
    (28, "Second Sunday of Advent", "Calendar"),
    (29, "Beach Soccer AFCON final: Senegal vs Morocco", "CAF"),
    (30, "Modi confers President's Medals for service", "PIB"),
    (31, "DGP meet weighs AI, space tech, cyber security",
     "Hindu BusinessLine"),
    (32, "Luanda derby: Wiliete host Petro, CAF CL",
     "Voice of Nigeria"),
    (33, "Atletico vs Real Betis, Sunday 20:00 GMT", "SNA"),
    (34, "Gukesh vs Sindarov: Sindarov leads 5.5-3.5", "The Hindu"),
    (35, "Bitcoin ETFs bled $6.2bn in November", "TradingView"),
    (36, "Bitcoin down 24% in December's first 4 days", "TradingView"),
]

NUMBERS = [
    ("$44,242", "BTC HOLDS SUNDAY"),
    ("$3.92BN", "LIQUIDATIONS 24H"),
    ("530,461", "TRADERS LIQUIDATED"),
    ("$715M", "ETF OUTFLOWS 4 DEC"),
    ("8", "HOSTAGES KILLED"),
    ("1,000+", "EVACUATED REKO DIQ"),
    ("1.15M", "GAMBIA VOTERS"),
    ("1,773", "POLLING STATIONS"),
    ("30 PTS", "ARSENAL LEAD TABLE"),
    ("17", "INDIA UNESCO LISTINGS"),
]

REGIONS = [
    ("ASIA", 14, "navy"), ("EUROPE", 8, "red"),
    ("AFRICA", 5, "green"), ("WORLD", 5, "soft"),
    ("AMERICAS", 1, "teal"), ("MID EAST", 3, "gold"),
]

# name, lon, lat, pin number, nudge (dx, dy) to dodge a neighbour
PINS = [
    ("NEW YORK", -74.0060, 40.7128, 1, (0, 0)),
    ("REKO DIQ", 62.0000, 29.0000, 2, (-18, 14)),
    ("BANJUL", -16.5790, 13.4549, 3, (0, 0)),
    ("HORMUZ", 56.5000, 26.6000, 4, (0, -16)),
    ("TIRUPATI", 79.4192, 13.6288, 5, (20, 6)),
    ("NEW DELHI", 77.2090, 28.6139, 6, (12, -14)),
    ("PARIS", 2.3522, 48.8566, 8, (-16, -10)),
    ("LONDON", -0.1278, 51.5074, 9, (16, -8)),
    ("WASHINGTON", -77.0369, 38.9072, 10, (-14, 12)),
    ("OTTAWA", -75.6972, 45.4215, 12, (16, -12)),
    ("MADURAI", 78.1198, 9.9252, 15, (0, 14)),
    ("YAOUNDE", 11.5167, 3.8667, 22, (0, 0)),
]

MAP_X, MAP_Y, MAP_W, MAP_H = 16, 302, 632, 122


def lonlat_to_xy(lon, lat):
    px = MAP_X + int((lon + 180.0) / 360.0 * MAP_W)
    py = MAP_Y + int((75.0 - lat) / 130.0 * MAP_H)
    return px, py


# -------------------------------------------------------------- map


def render_map(cv):
    cv.rect(MAP_X, MAP_Y, MAP_W, MAP_H, PAL["sea"])
    cv.border(MAP_X, MAP_Y, MAP_W, MAP_H, PAL["ink"], 2)
    # coarse continents, my own simplified polygons (map-local coords)
    continents = [
        [(60, 330), (110, 315), (170, 312), (210, 318), (225, 335),
         (200, 355), (180, 360), (170, 375), (150, 385), (120, 380),
         (90, 375), (60, 355)],
        [(210, 375), (240, 370), (265, 378), (270, 395), (250, 415),
         (230, 405)],
        [(330, 322), (355, 315), (380, 318), (395, 330), (385, 345),
         (360, 348), (340, 338)],
        [(340, 355), (370, 352), (400, 360), (415, 380), (400, 405),
         (375, 412), (355, 395), (340, 375)],
        [(400, 320), (480, 312), (560, 318), (600, 330), (590, 348),
         (540, 355), (480, 352), (430, 345), (405, 332)],
        [(555, 390), (595, 385), (605, 398), (580, 408), (560, 400)],
    ]
    for shape in continents:
        cv.poly(shape, PAL["land"])
    # graticule
    for gx in range(MAP_X + 105, MAP_X + MAP_W, 105):
        for yy in range(MAP_Y + 4, MAP_Y + MAP_H - 4, 8):
            cv.put(gx, yy, (170, 200, 220))
    for gy in range(MAP_Y + 24, MAP_Y + MAP_H, 24):
        for xx in range(MAP_X + 4, MAP_X + MAP_W - 4, 8):
            cv.put(xx, gy, (170, 200, 220))
    cv.draw_text(MAP_X + 6, MAP_Y + 5, "THE WORLD AT A GLANCE", 1,
                 PAL["navy"])
    for _name, lon, lat, num, (dx, dy) in PINS:
        tx, ty = lonlat_to_xy(lon, lat)
        px, py = tx + dx, ty + dy
        if dx or dy:
            cv.put(tx, ty, PAL["red"])
            cv.seg(tx, ty, px, py, PAL["red"])
        cv.ball(px, py, 8, PAL["red"])
        cv.halo(px, py, 8, PAL["white"], 1)
        label = str(num)
        cv.draw_text(px - measure(label, 1) // 2, py - 3, label, 1,
                     PAL["white"])


def render_pin_key(cv, x, y, w):
    cv.draw_text(x, y, "PIN KEY", 1, PAL["red"])
    col_w = w // 2
    for i, (name, _lon, _lat, num, _off) in enumerate(PINS):
        cx = x + (i // 6) * col_w
        cy = y + 14 + (i % 6) * 17
        cv.ball(cx + 7, cy + 3, 7, PAL["red"])
        cv.draw_text(cx + 4, cy, str(num), 1, PAL["white"])
        cv.draw_text(cx + 18, cy, name, 1, PAL["ink"])


# ------------------------------------------------------------ sections


def kicker(cv, x, y, num, region, tag):
    cv.draw_text(x, y, "%d  %s  |  %s" % (num, region, tag), 1, PAL["red"])


def render_lead(cv):
    x, y, w = 16, 100, 584
    kicker(cv, x, y, LEAD["num"], LEAD["region"], LEAD["kicker"])
    cv.draw_text_r(x + w, y, LEAD["src"], 1, PAL["soft"])
    head_lines = wrap_text(LEAD["head"], 32)
    yy = y + 12
    for ln in head_lines:
        cv.draw_text(x, yy, ln, 3, PAL["ink"])
        yy += 22
    deck_lines = wrap_text(LEAD["deck"], 92)
    yy += 6
    for ln in deck_lines:
        cv.draw_text(x, yy, ln, 1, PAL["ink"])
        yy += 9
    draw_bitcoin(cv, x, yy + 6, w, 88)
    cv.draw_text(x, yy + 98, "Bitcoin steadies near $44,242 on Sunday "
                             "after Friday's crash to $42,000.", 1,
                 PAL["soft"])


def render_second(cv, st, x, y, w, h):
    cv.border(x, y, w, h, PAL["rule"], 1)
    cv.rect(x, y, w, 3, PAL["gold"])
    kicker(cv, x + 10, y + 10, st["num"], st["region"], st["kicker"])
    head_lines = wrap_text(st["head"], 30)
    yy = y + 24
    for ln in head_lines:
        cv.draw_text(x + 10, yy, ln, 2, PAL["ink"])
        yy += 16
    for ln in wrap_text(st["deck"], 60):
        cv.draw_text(x + 10, yy, ln, 1, PAL["ink"])
        yy += 9
    cv.draw_text_r(x + w - 10, y + h - 12, st["src"], 1, PAL["soft"])


def render_mid(cv, st, x, y, w, h):
    cv.border(x, y, w, h, PAL["rule"], 1)
    kicker(cv, x + 8, y + 6, st["num"], st["region"], st["kicker"])
    head_lines = wrap_text(st["head"], 29)
    hy = y + 16
    for ln in head_lines:
        cv.draw_text(x + 56, hy, ln, 1, PAL["ink"])
        hy += 9
    body_y = y + 16 + 9 * len(head_lines) + 5
    ICONS[st["icon"]](cv, x + 8, body_y)
    yy = body_y
    for ln in wrap_text(st["deck"], 29)[:4]:
        cv.draw_text(x + 56, yy, ln, 1, PAL["ink"])
        yy += 9
    cv.draw_text_r(x + w - 8, y + h - 12, st["src"], 1, PAL["soft"])


def render_utc(cv):
    y, h = 640, 30
    cv.rect(16, y, 992, h, PAL["goldbg"])
    cv.border(16, y, 992, h, PAL["gold"], 1)
    cv.draw_text(26, y + 4, "THE DAY IN UTC:  11:15 MADURAI TEMPLE VISIT "
                            "(16:45 IST)  |  14:00 EVERTON VS FULHAM, "
                            "NEWCASTLE VS SUNDERLAND",
                 1, PAL["ink"])
    cv.draw_text(26, y + 16, "16:30 SPURS VS ARSENAL, NORTH LONDON DERBY  "
                             "|  EVENING: GAMBIA RESULTS DUE TONIGHT",
                 1, PAL["ink"])


def render_also(cv):
    cv.draw_text(16, 676, "ALSO ON 6 DECEMBER", 2, PAL["ink"])
    cv.hrule(16, 692, 992, PAL["ink"])
    cols = [ALSO[0:9], ALSO[9:17], ALSO[17:25]]
    for ci, col in enumerate(cols):
        cx = 16 + ci * 336
        for ri, (num, head, src) in enumerate(col):
            cy = 698 + ri * 20
            cv.draw_text(cx, cy, "%d %s" % (num, head), 1, PAL["ink"])
            cv.draw_text(cx + 18, cy + 9, src, 1, PAL["soft"])


def render_numbers(cv):
    y, h = 880, 48
    cv.border(16, y, 992, h, PAL["ink"], 2)
    cv.rect(16, y, 992, 2, PAL["gold"])
    for i, (big, label) in enumerate(NUMBERS):
        cx = 16 + i * 99
        if i:
            cv.vrule(cx, y + 4, h - 8, PAL["rule"])
        cv.draw_text_c(cx + 49, y + 7, big, 2, PAL["red"])
        for li, ln in enumerate(wrap_text(label, 15)[:2]):
            cv.draw_text_c(cx + 49, y + 25 + li * 9, ln, 1, PAL["ink"])


def render_regions(cv):
    y = 930
    cv.draw_text(16, y + 6, "STORIES BY REGION", 1, PAL["ink"])
    bx, bw, bh = 140, 868, 18
    total = sum(n for _name, n, _c in REGIONS)
    x = bx
    overflow = []
    for name, n, colour in REGIONS:
        wseg = int(round(bw * n / total))
        cv.rect(x, y, wseg, bh, PAL[colour])
        tag = "%s %d" % (name, n)
        if measure(tag, 1) <= wseg - 6:
            cv.draw_text_c(x + wseg // 2, y + 6, tag, 1, PAL["white"])
        else:
            overflow.append((x, wseg, tag, colour))
        x += wseg
    cv.border(bx, y, bw, bh, PAL["ink"], 1)
    for sx, sw, tag, colour in overflow:
        cv.draw_text_c(sx + sw // 2, y + bh + 2, tag, 1, PAL[colour])


def render_footer(cv):
    y = 958
    cv.hrule(16, y, 992, PAL["ink"])
    cv.draw_text(16, y + 4, "DATE CHECK: Every story on this page is a "
                            "Sunday 6 December 2026 development, first "
                            "reported on 6 December, or scheduled for "
                            "6 December.",
                 1, PAL["ink"])
    cv.draw_text(16, y + 12, "HOW SURE: CONFIRMED = 2+ MAJOR OUTLETS  |  "
                             "OFFICIAL = ON THE RECORD  |  REPORTED = 1 "
                             "OUTLET", 1, PAL["ink"])
    cv.draw_text(16, y + 20, "Sources: Finnhub, TradingView, Reuters, Al "
                             "Jazeera, AP, Anadolu, CNN, Daily Jagran, PIB, "
                             "Prem League, Hindu, ThisDay, CAF, Eurovision, "
                             "VON, SNA, Freela, Flashscore.", 1, PAL["soft"])
    left_out = ("LEFT OUT AS OTHER DAYS' NEWS: Buffett 1 Dec; Caine 1 "
                "Dec; Havana leaflets 1 Dec; billionaires 3,000 3 Dec; "
                "El Nino warning 3 Dec; Nepal toll 5,366 3 Dec; "
                "Gonzalez returns 3 Dec; Gaza force 3 Dec; Vatican "
                "abuse report 3 Dec; Eisenkot close 3 Dec; Waltz press "
                "secretary 4 Dec; Bolton jailed 4 Dec; F-16 crash 4 "
                "Dec; UN nuclear call 4 Dec; BTC crash $42,000 4 Dec; "
                "shadow-fleet vow 4 Dec; Congo violence 4 Dec; Kenya "
                "chopper crash 4 Dec; Fujairah tanker fire 4 Dec; Reko "
                "Diq attack begins 5 Dec; Gambia votes 5 Dec; Fujian "
                "fire 5 Dec; Satoshi 50 BTC 5 Dec; Indonesia $194bn 5 "
                "Dec; MI6 AI warning 5 Dec; Monet centenary 5 Dec; "
                "Somalia committee named 5 Dec.")
    for i, ln in enumerate(wrap_text(left_out, 165)):
        cv.draw_text(16, y + 28 + i * 8, ln, 1, PAL["soft"])


# -------------------------------------------------------------- compose


def compose():
    cv = Canvas()
    cv.rect(0, 0, W, 4, PAL["ink"])
    cv.draw_text_c(W // 2, 10, "THE WORLD IN ONE DAY", 5, PAL["ink"])
    cv.draw_text_c(W // 2, 52, "SUNDAY 6 DECEMBER 2026", 2, PAL["ink"])
    cv.rect(16, 70, 992, 24, PAL["goldbg"])
    cv.border(16, 70, 992, 24, PAL["gold"], 1)
    cv.draw_text_c(W // 2, 77, "36 DATE-CHECKED STORIES | 10 DRAWN | "
                               "RANKED BY CONSEQUENCE | DAY 340 OF 2026",
                   1, PAL["ink"])
    cv.draw_text_r(1000, 77, "No. 340", 1, PAL["ink"])
    render_lead(cv)
    render_second(cv, SECOND[0], 616, 100, 392, 96)
    render_second(cv, SECOND[1], 616, 204, 392, 96)
    render_map(cv)
    render_pin_key(cv, 664, 306, 344)
    for r in range(2):
        for c in range(4):
            st = MID[r * 4 + c]
            render_mid(cv, st, 16 + c * 250, 430 + r * 104, 242, 100)
    render_utc(cv)
    render_also(cv)
    render_numbers(cv)
    render_regions(cv)
    render_footer(cv)
    cv.rect(0, 1020, W, 4, PAL["ink"])
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        write_png(compose(), os.path.join(out_dir, "entry.png"))
    except OSError:
        write_png(compose(), "entry.png")


if __name__ == "__main__":
    main()
