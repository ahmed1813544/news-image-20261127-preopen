#!/usr/bin/env python3
"""One image summing up the world news of Friday 27 November 2026.

Draws a 1024x1024 newspaper front page with six illustrated stories,
using only the Python standard library. Writes the PNG to
$MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png). Deterministic:
no time, no randomness, no network, no file reads.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 229)
INK = (26, 26, 46)
NAVY = (20, 38, 77)
NAVY_D = (13, 25, 52)
GOLD = (232, 160, 32)
RED = (192, 57, 43)
RED_L = (224, 92, 70)
TEAL = (14, 124, 123)
TEAL_L = (46, 160, 159)
SKY = (127, 179, 213)
SKY_D = (74, 120, 165)
GREY = (120, 124, 138)
GREY_D = (70, 74, 88)
WHITE = (255, 255, 255)
CREAM = (255, 244, 214)
ORANGE = (230, 126, 34)
FLAME = (243, 156, 18)
SMOKE = (44, 44, 52)
GREEN = (39, 174, 96)
BLUE_L = (93, 173, 226)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 chars, '#' = ink, '.' = clear.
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
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '$': ("00100", "01111", "10101", "01110", "10101", "11110", "00100"),
}
BLANK = ("00000",) * 7


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap_text(s, max_width, scale):
    """Greedy word wrap; returns a list of lines."""
    words = s.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = w if not cur else cur + " " + w
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for t in range(thick):
                self.set(x0 + t, y0, c)
                self.set(x0, y0 + t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def ellipse(self, cx, cy, rx, ry, c):
        # Filled ellipse via horizontal scanlines.
        for yy in range(cy - ry, cy + ry + 1):
            dy = (yy - cy) / ry
            if abs(dy) > 1:
                continue
            dx = int(rx * (1 - dy * dy) ** 0.5)
            self.rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def poly(self, pts, c):
        # Filled polygon via scanline fill.
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    t = (yy - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(int(xs[k]), yy, int(xs[k + 1]) - int(xs[k]) + 1, 1, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            g = FONT.get(ch, BLANK)
            for gy in range(7):
                row = g[gy]
                for gx in range(5):
                    if row[gx] == '1':
                        self.rect(cx + gx * scale, y + gy * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)


# ---------------------------------------------------------------- scenes
def cloud(cv, x, y, s, c):
    cv.ellipse(x, y, 46 * s // 10, 18 * s // 10, c)
    cv.ellipse(x - 30 * s // 10, y + 6 * s // 10, 26 * s // 10, 13 * s // 10, c)
    cv.ellipse(x + 32 * s // 10, y + 6 * s // 10, 28 * s // 10, 14 * s // 10, c)


def lightning(cv, x, y, s, c):
    pts = [(x, y), (x - 14 * s, y + 34 * s), (x - 2 * s, y + 34 * s),
           (x - 16 * s, y + 68 * s), (x + 10 * s, y + 26 * s),
           (x - 2 * s, y + 26 * s)]
    cv.poly(pts, c)


def scene_storm(cv, x, y, w, h):
    # US Thanksgiving storm: dark sky, rain, a sagging parade balloon.
    cv.rect(x, y, w, h, NAVY_D)
    cv.rect(x, y + h - 46, w, 46, (28, 52, 96))
    cloud(cv, x + 80, y + 42, 10, GREY_D)
    cloud(cv, x + 235, y + 30, 10, GREY)
    cloud(cv, x + 170, y + 70, 10, (88, 92, 108))
    # rain
    for i in range(26):
        rx = x + 12 + (i * 37) % (w - 24)
        ry = y + 96 + (i * 23) % 90
        cv.line(rx, ry, rx - 8, ry + 16, SKY, 2)
    # sagging balloon (deflated, drooping) with basket
    cv.ellipse(x + 160, y + 124, 72, 44, RED_L)
    cv.ellipse(x + 160, y + 114, 72, 34, RED)
    cv.poly([(x + 96, y + 130), (x + 132, y + 166), (x + 116, y + 138)], RED_L)
    cv.poly([(x + 224, y + 130), (x + 196, y + 168), (x + 208, y + 138)], RED_L)
    cv.line(x + 146, y + 162, x + 146, y + 182, (220, 220, 220), 2)
    cv.line(x + 174, y + 162, x + 174, y + 182, (220, 220, 220), 2)
    cv.rect(x + 142, y + 182, 36, 16, (150, 110, 60))
    lightning(cv, x + 268, y + 96, 1, GOLD)
    # flood water at bottom
    cv.rect(x, y + h - 18, w, 18, SKY_D)
    cv.hline(x + 20, y + h - 10, 60, WHITE)
    cv.hline(x + 220, y + h - 12, 70, WHITE)


def scene_ukraine(cv, x, y, w, h):
    # Night skyline, power pylon, lightning strike on the grid.
    cv.rect(x, y, w, h, (16, 24, 48))
    # stars
    for sx, sy in [(30, 22), (90, 14), (150, 30), (210, 18), (260, 34),
                   (300, 20), (60, 44), (180, 12), (240, 48)]:
        cv.set(x + sx, y + sy, WHITE)
        cv.set(x + sx + 1, y + sy, WHITE)
    # skyline
    for bx, bw, bh in [(0, 44, 60), (48, 36, 90), (88, 52, 70), (144, 40, 100),
                       (188, 44, 64), (236, 36, 88), (276, 44, 58)]:
        cv.rect(x + bx, y + h - 40 - bh, bw, bh + 40, (8, 12, 26))
        for wy in range(y + h - 40 - bh + 8, y + h - 44, 16):
            for wx in range(x + bx + 7, x + bx + bw - 6, 14):
                cv.rect(wx, wy, 5, 6, GOLD)
    # power pylon
    px, py = x + 160, y + 78
    cv.line(px - 26, py + 96, px, py, GREY, 3)
    cv.line(px + 26, py + 96, px, py, GREY, 3)
    cv.line(px - 34, py + 26, px + 34, py + 26, GREY, 3)
    cv.line(px - 22, py + 44, px + 22, py + 44, GREY, 3)
    cv.line(px - 34, py + 26, px - 22, py + 44, GREY, 2)
    cv.line(px + 34, py + 26, px + 22, py + 44, GREY, 2)
    cv.line(px - 70, py + 26, px - 34, py + 26, GREY, 2)
    cv.line(px + 34, py + 26, px + 70, py + 26, GREY, 2)
    lightning(cv, x + 250, y + 60, 1, GOLD)
    # warning triangle
    tx, ty = x + 52, y + 96
    cv.poly([(tx, ty), (tx + 34, ty + 56), (tx - 34, ty + 56)], GOLD)
    cv.poly([(tx, ty + 10), (tx + 25, ty + 48), (tx - 25, ty + 48)], INK)
    cv.rect(tx - 3, ty + 22, 6, 18, GOLD)
    cv.rect(tx - 3, ty + 44, 6, 6, GOLD)


def scene_bangkok(cv, x, y, w, h):
    # Refinery towers, flame, black smoke column.
    cv.rect(x, y, w, h, (233, 179, 120))
    cv.rect(x, y + h - 30, w, 30, (94, 64, 40))
    # towers
    for tx, tw, th in [(18, 34, 120), (60, 26, 150), (96, 40, 96),
                       (250, 30, 130), (288, 22, 100)]:
        cv.rect(x + tx, y + h - 30 - th, tw, th, (120, 84, 52))
        cv.rect(x + tx + 4, y + h - 30 - th + 8, tw - 8, 6, (160, 120, 80))
        cv.rect(x + tx + 4, y + h - 30 - th + 26, tw - 8, 6, (160, 120, 80))
    # pipes
    cv.rect(x + 140, y + h - 90, 106, 12, (120, 84, 52))
    cv.rect(x + 150, y + h - 130, 12, 42, (120, 84, 52))
    # flame
    fx, fy = x + 190, y + h - 30
    cv.poly([(fx - 42, fy), (fx, fy - 118), (fx + 42, fy)], FLAME)
    cv.poly([(fx - 24, fy), (fx, fy - 82), (fx + 24, fy)], RED)
    cv.poly([(fx - 12, fy), (fx, fy - 48), (fx + 12, fy)], GOLD)
    # smoke column
    for i, (sx, sy, sr) in enumerate([(168, 60, 16), (150, 38, 20),
                                      (176, 18, 24), (150, 4, 18)]):
        cv.circle(x + sx, y + sy, sr, SMOKE)
    cv.circle(x + 196, y + 30, 14, SMOKE)


def scene_cairo(cv, x, y, w, h):
    # Highway, fuel tanker, flames and smoke.
    cv.rect(x, y, w, h, (238, 196, 140))
    cv.rect(x, y + h - 66, w, 66, (74, 74, 82))
    cv.rect(x, y + h - 66, w, 4, WHITE)
    for dx in range(0, w, 44):
        cv.rect(x + dx, y + h - 34, 24, 5, (220, 200, 120))
    # tanker
    tx, ty = x + 60, y + h - 118
    cv.rect(tx, ty, 150, 44, (200, 200, 205))
    cv.ellipse(tx + 75, ty + 22, 75, 22, (215, 215, 220))
    cv.rect(tx + 150, ty + 6, 42, 38, RED)
    cv.rect(tx + 158, ty + 14, 26, 14, SKY)
    cv.circle(tx + 36, ty + 48, 13, INK)
    cv.circle(tx + 120, ty + 48, 13, INK)
    cv.circle(tx + 176, ty + 48, 13, INK)
    # flames behind cab
    fx = tx + 196
    cv.poly([(fx - 22, ty + 44), (fx + 8, ty - 34), (fx + 34, ty + 44)], FLAME)
    cv.poly([(fx - 10, ty + 44), (fx + 8, ty - 12), (fx + 24, ty + 44)], RED)
    # smoke
    cv.circle(x + 240, y + 46, 20, SMOKE)
    cv.circle(x + 262, y + 26, 24, SMOKE)
    cv.circle(x + 236, y + 10, 16, SMOKE)
    # sun
    cv.circle(x + 44, y + 40, 24, GOLD)


def scene_blackfriday(cv, x, y, w, h):
    # Sale tags, shopping bags, big 50%.
    cv.rect(x, y, w, h, (178, 34, 34))
    cv.rect(x, y, w, 26, (140, 20, 20))
    for dx in range(0, w, 32):
        cv.poly([(x + dx, y + 26), (x + dx + 16, y + 44),
                 (x + dx + 32, y + 26)], (140, 20, 20))
    # big tag
    cv.poly([(x + 40, y + 70), (x + 200, y + 70), (x + 240, y + 118),
             (x + 200, y + 166), (x + 40, y + 166)], GOLD)
    cv.circle(x + 62, y + 118, 9, RED)
    cv.text(x + 92, y + 92, "50%", 7, INK)
    cv.text(x + 96, y + 142, "OFF", 3, RED)
    # shopping bags
    for bx, bc in [(236, TEAL), (272, BLUE_L)]:
        cv.poly([(x + bx, y + 128), (x + bx + 46, y + 128),
                 (x + bx + 40, y + 196), (x + bx + 6, y + 196)], bc)
        cv.line(x + bx + 12, y + 128, x + bx + 23, y + 104, WHITE, 3)
        cv.line(x + bx + 34, y + 128, x + bx + 23, y + 104, WHITE, 3)
    # small price tags
    cv.rect(x + 24, y + 178, 70, 24, WHITE)
    cv.text(x + 32, y + 184, "$60", 2, RED)
    cv.rect(x + 110, y + 178, 70, 24, WHITE)
    cv.text(x + 118, y + 184, "$25", 2, RED)


def scene_migration(cv, x, y, w, h):
    # Falling bars chart, big down arrow, suitcase.
    cv.rect(x, y, w, h, (232, 243, 243))
    cv.rect(x, y + h - 34, w, 34, TEAL)
    # chart bars, descending
    base = y + h - 34
    bars = [(28, 150), (78, 118), (128, 88), (178, 56), (228, 30)]
    for bx, bh in bars:
        cv.rect(x + bx, base - bh, 34, bh, TEAL_L if bh > 60 else TEAL)
    # down arrow
    cv.line(x + 40, y + 26, x + 262, y + 150, RED, 7)
    cv.poly([(x + 262, y + 150), (x + 224, y + 138), (x + 252, y + 112)], RED)
    cv.poly([(x + 262, y + 150), (x + 224, y + 162), (x + 252, y + 150)], RED)
    # suitcase
    sx, sy = x + 226, y + 26
    cv.rect(sx, sy, 66, 44, (150, 90, 40))
    cv.rect(sx + 4, sy + 4, 58, 36, (176, 112, 54))
    cv.rect(sx + 24, sy - 8, 18, 10, INK)
    cv.rect(sx + 30, sy + 18, 6, 8, GOLD)


# ---------------------------------------------------------------- page
STORIES = [
    ("STORM STOPS", "MACY'S PARADE",
     "100TH PARADE POSTPONED; 550,000 LOSE POWER",
     scene_storm),
    ("UKRAINE GRID", "WARNING",
     "ZELENSKYY WARNS OF NEW MASS STRIKE",
     scene_ukraine),
    ("BANGKOK", "REFINERY BLAST",
     "BLAST AT BANGCHAK PLANT; 9 HURT, RESIDENTS FLEE",
     scene_bangkok),
    ("CAIRO TANKER", "FIRE: 31 DEAD",
     "TANKER OVERTURNS AND BURNS; DRIVER DETAINED",
     scene_cairo),
    ("BLACK FRIDAY", "SALES RUSH",
     "126M SHOPPERS EXPECTED; $12.9BN ONLINE FORECAST",
     scene_blackfriday),
    ("UK MIGRATION", "AT 30-YEAR LOW",
     "NET 77,000, LOWEST SINCE 1997; DOWN 90% FROM PEAK",
     scene_migration),
]


def build():
    cv = Canvas(W, H, PAPER)
    # Masthead
    cv.rect(0, 0, W, 150, NAVY)
    cv.rect(0, 150, W, 4, GOLD)
    cv.text_center(W // 2, 14, "THE WORLD IN ONE DAY", 3, GOLD)
    cv.text_center(W // 2, 44, "27 NOVEMBER 2026", 8, WHITE)
    cv.text_center(W // 2, 116, "FRIDAY - SIX STORIES THAT SUMMED UP THE DAY", 2, (200, 210, 235))

    # Panels: 3 cols x 2 rows
    px0, py0, pw, ph, gap = 20, 166, 320, 385, 12
    scene_h = 248
    for i, (h1, h2, cap, scene) in enumerate(STORIES):
        col, row = i % 3, i // 3
        x = px0 + col * (pw + gap)
        y = py0 + row * (ph + gap)
        cv.rect(x, y, pw, ph, WHITE)
        cv.rect(x, y, pw, 3, NAVY)
        cv.rect(x, y, 3, ph, NAVY)
        cv.rect(x + pw - 3, y, 3, ph, NAVY)
        cv.rect(x, y + ph - 3, pw, 3, NAVY)
        scene(cv, x + 3, y + 3, pw - 6, scene_h)
        # headline
        hy = y + 3 + scene_h + 14
        cv.text_center(x + pw // 2, hy, h1, 3, INK)
        cv.text_center(x + pw // 2, hy + 26, h2, 3, INK)
        # caption
        lines = wrap_text(cap, pw - 28, 2)
        cy = hy + 60
        for ln in lines[:2]:
            cv.text_center(x + pw // 2, cy, ln, 2, GREY_D)
            cy += 17

    # Footer ticker
    fy = py0 + 2 * ph + gap
    cv.rect(0, fy, W, H - fy, NAVY)
    cv.text_center(
        W // 2, fy + 12,
        "ALSO TODAY: EU SPLIT ON 45BN EURO UKRAINE LOAN - STEELERS RELEASE AARON RODGERS",
        2, (200, 210, 235))
    cv.text_center(
        W // 2, fy + 34,
        "SOURCES: AP, REUTERS, CNN, AL JAZEERA, ONS, NRF - 27 NOV 2026",
        2, GOLD)
    return cv


# ---------------------------------------------------------------- PNG out
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(build(), path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))


if __name__ == "__main__":
    main()
