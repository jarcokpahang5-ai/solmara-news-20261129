#!/usr/bin/env python3
"""Front page of THE SOLMARA DAILY for Sunday 29 November 2026.

A single 1024x1024 PNG that sums up the day's world news, produced by
pure Python 3 standard-library code: a hand-rolled PNG writer plus a tiny
5x7 dot-matrix font. No network access, no randomness, no wall clock, so
two runs of this program emit exactly the same bytes.
"""

import os
import struct
import zlib

W = 1024
H = 1024
FG = (20, 20, 20)
BG = (250, 248, 240)
RED = (150, 30, 30)

# ------------------------------------------------------------ dot font -----
# One entry per printable character: seven rows of five cells each, where
# '#' marks an inked cell and '.' a blank one.
GLYPHS = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".###."),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    "j": (".....", "...#.", ".....", "..##.", "...#.", "...#.", "##..."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".###."),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", "#...#", ".#.#.", "#####", ".#.#.", "#...#", "....."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    "?_fallback": ("#####", "#...#", "#...#", "#...#", "#...#", "#...#", "#####"),
}

MISSING = GLYPHS["?_fallback"]


def glyph_for(ch):
    return GLYPHS.get(ch, MISSING)


# -------------------------------------------------------------- canvas -----
class Canvas:
    """An RGB pixel buffer with tiny drawing helpers."""

    def __init__(self, width, height, paper):
        self.w = width
        self.h = height
        self.buf = bytearray(paper * width * height)

    def set_px(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            pos = (y * self.w + x) * 3
            self.buf[pos:pos + 3] = bytes(colour)

    def fill(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set_px(xx, yy, colour)

    def rule(self, x, y, w, colour, thick=1):
        self.fill(x, y, w, thick, colour)

    def draw_text(self, x, y, text, scale, colour=FG):
        cursor = x
        for ch in text:
            glyph = glyph_for(ch)
            for row_i in range(7):
                row = glyph[row_i]
                for col_i in range(5):
                    if row[col_i] == "#":
                        base_x = cursor + col_i * scale
                        base_y = y + row_i * scale
                        for dy in range(scale):
                            for dx in range(scale):
                                self.set_px(base_x + dx, base_y + dy,
                                            colour)
            cursor += 6 * scale
        return cursor

    def measure(self, text, scale):
        return len(text) * 6 * scale - scale

    def center_line(self, y, text, scale, colour=FG):
        width = self.measure(text, scale)
        self.draw_text((self.w - width) // 2, y, text, scale, colour)

    def paragraph(self, x, y, text, scale, max_w, colour=FG, leading=None):
        """Word-wrap text into lines; returns the y below the last line."""
        if leading is None:
            leading = 9 * scale
        words = text.split(" ")
        lines = []
        current = ""
        for word in words:
            candidate = word if not current else current + " " + word
            if self.measure(candidate, scale) <= max_w or not current:
                current = candidate
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        for line in lines:
            self.draw_text(x, y, line, scale, colour)
            y += leading
        return y


# ------------------------------------------------------------------ png -----
def chunk_bytes(kind, payload):
    body = kind + payload
    return (struct.pack(">I", len(payload)) + body
            + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))


def save_png(canvas, path):
    header = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    row_bytes = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.buf[y * row_bytes:(y + 1) * row_bytes]
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n")
        fh.write(chunk_bytes(b"IHDR", header))
        fh.write(chunk_bytes(b"IDAT", zlib.compress(bytes(raw), 9)))
        fh.write(chunk_bytes(b"IEND", b""))


# -------------------------------------------------------------- layout -----
MARGIN = 40
CONTENT = W - 2 * MARGIN

LEAD = (
    "SPAIN",
    "SPAIN VOTES TODAY IN SNAP ELECTION",
    "38.7 million voters choose 350 seats in Congress, 176 for a "
    "majority. Polls tip the conservative People's Party, with the far "
    "right set to enter government for the first time.",
)

ROWS = [
    (
        ("TAIWAN",
         "KMT WINS LOCAL VOTE AS NUCLEAR POWER RETURNS",
         "The KMT takes 11 of 22 mayor and magistrate races; the DPP "
         "takes 10. The nuclear referendum passes: 7.4 million yes "
         "votes, 62 percent, against 4.6 million no."),
        ("AFGHANISTAN",
         "KUNAR SCHOOL BLAST KILLS 10, WOUNDS 110",
         "Most of the hurt are children. Officials say the blast at a "
         "school near Asadabad came from a depot holding mining "
         "explosives."),
    ),
    (
        ("UKRAINE WAR",
         "DRONE NIGHT KILLS 10 CIVILIANS ACROSS UKRAINE",
         "Seven die in Nizhyn alone. Russia says it downed 1,246 "
         "Ukrainian drones, more than 460 of them headed for Moscow."),
        ("ISRAEL",
         "NETANYAHU OFFERS RIVAL EISENKOT PM FIRST",
         "The prime minister is reported ready to let the former "
         "military chief lead a unity government first in a rotation "
         "deal. Coalition talks are set for today."),
    ),
]

ALSO_TODAY = (
    "Myanmar airstrikes kill about 60 in three days, 21 at a wedding in "
    "Moe Bye - A 5.0 quake shakes Los Angeles, no major damage - Spain "
    "beat Britain 2-0 to reach the Davis Cup final - Hackers breach the "
    "US Air Force cloud platform, Reuters reports - New Zealand election "
    "ends in deadlock, outsider is kingmaker."
)

NUMBERS = [
    ("38.7M", "SPANISH VOTERS"),
    ("62%", "TAIWAN YES VOTE"),
    ("1,246", "DRONES DOWNED"),
    ("5.0", "LA QUAKE"),
]


def one_story(canvas, x, top, width, kicker, headline, body):
    canvas.draw_text(x, top, kicker, 2, RED)
    y = top + 22
    y = canvas.paragraph(x, y, headline, 3, width, leading=30)
    y += 4
    return canvas.paragraph(x, y, body, 2, width, leading=20)


def render(canvas):
    canvas.fill(14, 14, W - 28, H - 28, FG)
    canvas.fill(18, 18, W - 36, H - 36, BG)

    canvas.center_line(34, "THE SOLMARA DAILY", 7)
    canvas.rule(MARGIN, 96, CONTENT, FG, 3)
    canvas.rule(MARGIN, 102, CONTENT, FG, 1)
    canvas.center_line(112, "SUNDAY, 29 NOVEMBER 2026", 2)
    canvas.center_line(132, "WORLD NEWS IN ONE IMAGE", 2, RED)
    canvas.rule(MARGIN, 154, CONTENT, FG, 1)

    y = 170
    kicker, headline, body = LEAD
    canvas.draw_text(MARGIN, y, kicker, 2, RED)
    y += 22
    y = canvas.paragraph(MARGIN, y, headline, 4, CONTENT, leading=38)
    y += 6
    y = canvas.paragraph(MARGIN, y, body, 2, CONTENT, leading=20)
    y += 10
    canvas.rule(MARGIN, y, CONTENT, FG, 2)
    y += 18

    col = (CONTENT - 24) // 2
    for left, right in ROWS:
        left_end = one_story(canvas, MARGIN, y, col, *left)
        right_end = one_story(canvas, MARGIN + col + 24, y, col, *right)
        y = max(left_end, right_end) + 14
        thick = 2 if left is ROWS[-1][0] else 1
        canvas.rule(MARGIN, y, CONTENT, FG, thick)
        y += 16

    canvas.draw_text(MARGIN, y, "ALSO TODAY:", 2, RED)
    y += 22
    y = canvas.paragraph(MARGIN, y, ALSO_TODAY, 2, CONTENT, leading=20)
    y += 12
    canvas.rule(MARGIN, y, CONTENT, FG, 1)
    y += 16

    cell = CONTENT // 4
    for i, (num, label) in enumerate(NUMBERS):
        sx = MARGIN + i * cell
        canvas.draw_text(sx, y, num, 3)
        canvas.draw_text(sx, y + 28, label, 2)
    y += 52
    canvas.rule(MARGIN, y, CONTENT, FG, 1)
    canvas.center_line(y + 8, "SOLMARA DAILY  -  29 NOVEMBER 2026", 2)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    canvas = Canvas(W, H, BG)
    render(canvas)
    save_png(canvas, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
