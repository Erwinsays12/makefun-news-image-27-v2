#!/usr/bin/env python3
"""news-image-20261127 -- front page of the world on Friday 27 November 2026.

Draws a 1024x1024 newspaper front page (masthead + six story cards +
footer) with pure-stdlib Python: own rasteriser, own 5x7 bitmap font,
own PNG encoder. Fully deterministic: no time, no randomness, no
network, no external files. Writes $MAKEFUN_OUTPUT_DIR/entry.png
(default /output/entry.png).
"""

import os
import struct
import zlib

W, H = 1024, 1024

CREAM = (247, 243, 234)   # newspaper paper
NAVY = (20, 33, 61)       # masthead / headlines / borders
GOLD = (201, 162, 39)     # accent
RED = (179, 57, 46)       # accent
WHITE = (255, 255, 255)
INK = (34, 34, 34)
GREY = (110, 110, 105)

# ---------------------------------------------------------------- font 5x7
# Each glyph: 7 rows of 5 bits. Uppercase only; text() folds case.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "\u2014": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "\u2013": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "\u2019": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
}

BLANK = ("00000",) * 7


def glyph(ch):
    if ch in FONT:
        return FONT[ch]
    if ch.islower():
        return FONT.get(ch.upper(), BLANK)
    return BLANK


def char_w(scale):
    return 5 * scale + scale  # 5 px glyph + 1 px gap


def text_w(s, scale):
    return len(s) * char_w(scale) - scale if s else 0


def wrap(s, scale, max_w):
    """Greedy word wrap; returns list of lines, each <= max_w wide."""
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.fill_rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dxo = int((r * r - dy * dy) ** 0.5)
            ri = r - t
            dxi = int((ri * ri - dy * dy) ** 0.5) if abs(dy) < ri else -1
            if dxi < 0:
                self.fill_rect(cx - dxo, yy, 2 * dxo + 1, 1, c)
            else:
                self.fill_rect(cx - dxo, yy, dxo - dxi, 1, c)
                self.fill_rect(cx + dxi + 1, yy, dxo - dxi, 1, c)

    def triangle(self, p0, p1, p2, c):
        """Filled triangle via scanline over its bounding box."""
        xs = [p0[0], p1[0], p2[0]]
        ys = [p0[1], p1[1], p2[1]]
        x0, x1 = min(xs), max(xs)
        y0, y1 = min(ys), max(ys)

        def edge(a, b, x, y):
            return (x - a[0]) * (b[1] - a[1]) - (y - a[1]) * (b[0] - a[0])

        d = edge(p0, p1, p2[0], p2[1])
        if d == 0:
            return
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                w0 = edge(p1, p2, xx, yy)
                w1 = edge(p2, p0, xx, yy)
                w2 = edge(p0, p1, xx, yy)
                if (d > 0 and w0 >= 0 and w1 >= 0 and w2 >= 0) or (
                    d < 0 and w0 <= 0 and w1 <= 0 and w2 <= 0
                ):
                    self.set(xx, yy, c)

    # ------------------------------------------------------------ text
    def text(self, s, x, y, scale, c):
        cx = x
        for ch in s:
            g = glyph(ch)
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(
                            cx + col * scale, y + row * scale, scale, scale, c
                        )
            cx += char_w(scale)
        return cx

    def text_centered(self, s, cx, y, scale, c):
        self.text(s, cx - text_w(s, scale) // 2, y, scale, c)

    def para(self, s, x, y, scale, max_w, c, line_h=None, max_lines=None):
        """Wrapped paragraph; returns y after last line."""
        lh = line_h if line_h is not None else 7 * scale + scale + 1
        lines = wrap(s, scale, max_w)
        if max_lines is not None:
            lines = lines[:max_lines]
        for i, ln in enumerate(lines):
            self.text(ln, x, y + i * lh, scale, c)
        return y + len(lines) * lh


# ---------------------------------------------------------------- icons
# Each icon is drawn inside a 76x76 box at (x, y). Simple geometric
# shapes, navy + gold + red on white, readable at ~300 px page width.
def icon_ballot(cv, x, y):
    cv.fill_rect(x + 8, y + 34, 60, 30, NAVY)          # ballot box
    cv.fill_rect(x + 30, y + 30, 16, 4, WHITE)         # slot
    cv.fill_rect(x + 26, y + 6, 24, 26, WHITE)         # ballot paper
    cv.rect(x + 26, y + 6, 24, 26, NAVY, 2)
    cv.line(x + 30, y + 18, x + 35, y + 24, RED, 3)    # check mark
    cv.line(x + 35, y + 24, x + 46, y + 10, RED, 3)


def icon_bag(cv, x, y):
    cv.fill_rect(x + 12, y + 26, 52, 40, GOLD)         # shopping bag
    cv.line(x + 26, y + 28, x + 26, y + 14, NAVY, 3)   # handle
    cv.line(x + 50, y + 28, x + 50, y + 14, NAVY, 3)
    cv.line(x + 26, y + 14, x + 50, y + 14, NAVY, 3)
    cv.circle(x + 56, y + 52, 13, RED)                 # sale tag
    cv.text("%", x + 50, y + 45, 2, WHITE)


def icon_storm(cv, x, y):
    cv.circle(x + 24, y + 34, 12, NAVY)                # cloud
    cv.circle(x + 40, y + 26, 16, NAVY)
    cv.circle(x + 56, y + 36, 12, NAVY)
    cv.fill_rect(x + 14, y + 34, 54, 12, NAVY)
    cv.triangle((x + 34, y + 46), (x + 44, y + 46), (x + 36, y + 60), GOLD)
    cv.triangle((x + 40, y + 52), (x + 50, y + 52), (x + 40, y + 68), GOLD)


def icon_flags(cv, x, y):
    # three small flags on poles: Pakistan green-ish navy, Saudi gold,
    # Turkey red -- abstracted as navy / gold / red pennants.
    for i, col in enumerate((NAVY, GOLD, RED)):
        px = x + 12 + i * 20
        cv.fill_rect(px, y + 10, 3, 52, INK)
        cv.fill_rect(px + 3, y + 10, 15, 12, col)
    cv.line(x + 10, y + 62, x + 66, y + 62, INK, 2)


def icon_rocket(cv, x, y):
    cv.triangle((x + 38, y + 6), (x + 28, y + 24), (x + 48, y + 24), NAVY)
    cv.fill_rect(x + 28, y + 24, 20, 26, NAVY)         # body
    cv.triangle((x + 28, y + 30), (x + 18, y + 50), (x + 28, y + 50), RED)
    cv.triangle((x + 48, y + 30), (x + 58, y + 50), (x + 48, y + 50), RED)
    cv.circle(x + 38, y + 32, 5, GOLD)                 # window
    cv.triangle((x + 33, y + 52), (x + 43, y + 52), (x + 38, y + 68), GOLD)
    cv.circle(x + 60, y + 12, 3, RED)                  # star
    cv.circle(x + 14, y + 16, 2, GOLD)


def icon_cricket(cv, x, y):
    # bat: blade + handle, ball beside it
    cv.line(x + 30, y + 8, x + 46, y + 40, NAVY, 7)    # handle
    cv.line(x + 46, y + 40, x + 58, y + 64, GOLD, 11)  # blade
    cv.circle(x + 20, y + 56, 11, RED)                 # ball
    cv.line(x + 12, y + 50, x + 28, y + 62, WHITE, 2)  # seam


ICONS = {
    "ballot": icon_ballot,
    "bag": icon_bag,
    "storm": icon_storm,
    "flags": icon_flags,
    "rocket": icon_rocket,
    "cricket": icon_cricket,
}

# ---------------------------------------------------------------- stories
# Six stories of Friday 27 November 2026, verified from reports of that
# day (Newstalk ZB morning bulletin; Reuters 27 Nov; BBC 27 Nov; NYT
# 27 Nov). Headlines are capped at 2 lines, sublines at 3 lines.
CARDS = [
    ("ballot", "NEW ZEALAND DECIDES",
     "FINAL COUNT DUE TODAY; COALITION LEADS 67 OF 131",
     "POLITICS \u2014 WELLINGTON"),
    ("bag", "BLACK FRIDAY",
     "STORES OPEN 6AM FOR BLACK FRIDAY'S BIGGEST DEALS",
     "RETAIL \u2014 UNITED STATES"),
    ("storm", "STORM HITS THANKSGIVING",
     "MACY'S PARADE POSTPONED; 800,000+ WITHOUT POWER",
     "WEATHER \u2014 UNITED STATES"),
    ("flags", "ISLAMABAD TALKS",
     "PAKISTAN, SAUDI ARABIA, TURKEY OPEN DEFENCE TALKS",
     "DEFENCE \u2014 ISLAMABAD"),
    ("rocket", "KIM VOWS MORE NUKES",
     "NORTH KOREA TO BUILD MORE NUCLEAR WEAPONS",
     "ASIA \u2014 PYONGYANG"),
    ("cricket", "SPORT: CRICKET",
     "SECOND TEST BEGINS IN CHRISTCHURCH TODAY",
     "SPORT \u2014 CHRISTCHURCH"),
]

FOOTER_ALSO = ("ALSO: RAMAPHOSA WINS COURT BID \u2014 "
               "SINNER OUT OF AUSTRALIAN OPEN 2027")
FOOTER_SRC = "DRAWN FROM REPORTS OF FRIDAY 27 NOVEMBER 2026"


def draw(cv):
    # ---- masthead
    cv.fill_rect(0, 0, W, 150, NAVY)
    cv.fill_rect(0, 150, W, 4, GOLD)
    cv.text_centered("THE WORLD IN ONE PICTURE", W // 2, 16, 6, WHITE)
    cv.text_centered("FRIDAY 27 NOVEMBER 2026", W // 2, 66, 5, GOLD)
    cv.text_centered(
        "SIX STORIES THAT DEFINED THE DAY \u2014 AS REPORTED ON 27 NOVEMBER 2026",
        W // 2, 114, 2, WHITE,
    )

    # ---- story grid: 2 cols x 3 rows
    margin, gap = 16, 12
    cw = (W - 2 * margin - gap) // 2          # 490
    ch = (918 - 162 - 2 * gap) // 3            # 244
    for i, (icon, head, sub, tag) in enumerate(CARDS):
        cx = margin + (i % 2) * (cw + gap)
        cy = 162 + (i // 2) * (ch + gap)
        cv.fill_rect(cx, cy, cw, ch, WHITE)
        cv.rect(cx, cy, cw, ch, NAVY, 2)
        cv.fill_rect(cx, cy, cw, 5, GOLD)     # gold top rule
        ICONS[icon](cv, cx + 14, cy + 16)
        hx = cx + 104
        cv.para(head, hx, cy + 18, 4, cw - 104 - 14, NAVY,
                line_h=34, max_lines=2)
        cv.fill_rect(cx + 14, cy + 100, cw - 28, 2, GOLD)
        cv.para(sub, cx + 14, cy + 112, 3, cw - 28, INK,
                line_h=26, max_lines=3)
        # category tag chip pinned to the card's bottom edge
        tw = text_w(tag, 2) + 18
        cv.fill_rect(cx + 14, cy + ch - 36, tw, 22, NAVY)
        cv.text(tag, cx + 23, cy + ch - 31, 2, GOLD)

    # ---- footer
    cv.fill_rect(margin, 928, W - 2 * margin, 2, NAVY)
    cv.text_centered(FOOTER_ALSO, W // 2, 940, 2, INK)
    cv.text_centered(FOOTER_SRC, W // 2, 966, 2, GREY)


# ---------------------------------------------------------------- png
def png_bytes(cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)  # filter None
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas(W, H, CREAM)
    draw(cv)
    data = png_bytes(cv)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
