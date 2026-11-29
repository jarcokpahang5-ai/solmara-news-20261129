#!/usr/bin/env python3
"""Solmara Daily - a one-image newspaper front page for 29 November 2026.

Pure Python 3 standard library only (struct, zlib, os).  No network, no
randomness, no clock: running it twice writes byte-identical output.

The picture is a 1024x1024 newspaper front page summing up the world news
of Sunday 29 November 2026, drawn with a hand-written PNG encoder and a
small 5x7 bitmap font.
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

# ---------------------------------------------------------------- font -----
# Each glyph is seven rows of five cells; '#' is ink, '.' is paper.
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

INK = (20, 20, 20)
PAPER = (250, 248, 240)
RULE = (20, 20, 20)
ACCENT = (150, 30, 30)


# ------------------------------------------------------------- canvas ------
class Page:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.pixels = bytearray(PAPER * width * height)

    def put(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = bytes(colour)

    def rect(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, colour)

    def hline(self, x, y, w, colour, thick=1):
        self.rect(x, y, w, thick, colour)

    def text(self, x, y, s, scale, colour=INK):
        cx = x
        for ch in s:
            glyph = GLYPHS.get(ch, GLYPHS["?_fallback"])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "#":
                        for dy in range(scale):
                            for dx in range(scale):
                                self.put(cx + col * scale + dx,
                                         y + row * scale + dy, colour)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def centred(self, y, s, scale, colour=INK):
        w = self.text_width(s, scale)
        self.text((self.width - w) // 2, y, s, scale, colour)

    def wrapped(self, x, y, s, scale, max_w, colour=INK, gap=None):
        """Draw word-wrapped text; returns the y just below the last line."""
        if gap is None:
            gap = 9 * scale
        words = s.split(" ")
        lines = []
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if self.text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        for line in lines:
            self.text(x, y, line, scale, colour)
            y += gap
        return y


# -------------------------------------------------------------- png -------
def png_chunk(kind, data):
    chunk = kind + data
    return struct.pack(">I", len(data)) + chunk + struct.pack(
        ">I", zlib.crc32(chunk) & 0xFFFFFFFF)


def write_png(page, path):
    sig = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(">IIBBBBB", page.width, page.height, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = page.width * 3
    for y in range(page.height):
        raw.append(0)
        raw += page.pixels[y * stride:(y + 1) * stride]
    idat = zlib.compress(bytes(raw), 9)
    with open(path, "wb") as fh:
        fh.write(sig)
        fh.write(png_chunk(b"IHDR", ihdr))
        fh.write(png_chunk(b"IDAT", idat))
        fh.write(png_chunk(b"IEND", b""))


# ------------------------------------------------------------ layout -------
MARGIN = 40
CONTENT_W = WIDTH - 2 * MARGIN


def draw_front_page(page):
    # Outer frame.
    page.rect(14, 14, WIDTH - 28, HEIGHT - 28, INK)
    page.rect(18, 18, WIDTH - 36, HEIGHT - 36, PAPER)

    # Masthead.
    page.centred(34, "THE SOLMARA DAILY", 7)
    page.hline(MARGIN, 96, CONTENT_W, RULE, 3)
    page.hline(MARGIN, 102, CONTENT_W, RULE, 1)
    page.centred(112, "SUNDAY, 29 NOVEMBER 2026", 2)
    page.centred(132, "WORLD NEWS IN ONE IMAGE", 2, ACCENT)
    page.hline(MARGIN, 154, CONTENT_W, RULE, 1)

    y = 170
    # Lead story: Spain votes today.
    page.text(MARGIN, y, "SPAIN", 2, ACCENT)
    y += 22
    y = page.wrapped(MARGIN, y,
                     "SPAIN VOTES TODAY IN SNAP ELECTION",
                     4, CONTENT_W, gap=38)
    y += 6
    y = page.wrapped(
        MARGIN, y,
        "38.7 million voters choose 350 seats in Congress, 176 for a "
        "majority. Polls tip the conservative People's Party, with the "
        "far right set to enter government for the first time.",
        2, CONTENT_W, gap=20)
    y += 10
    page.hline(MARGIN, y, CONTENT_W, RULE, 2)
    y += 18

    col_w = (CONTENT_W - 24) // 2
    left_x = MARGIN
    right_x = MARGIN + col_w + 24

    def story(x, top, kicker, headline, body):
        yy = top
        page.text(x, yy, kicker, 2, ACCENT)
        yy += 22
        yy = page.wrapped(x, yy, headline, 3, col_w, gap=30)
        yy += 4
        yy = page.wrapped(x, yy, body, 2, col_w, gap=20)
        return yy

    y1 = story(left_x, y, "TAIWAN",
               "KMT WINS LOCAL VOTE AS NUCLEAR POWER RETURNS",
               "The KMT takes 11 of 22 mayor and magistrate races; the DPP "
               "takes 10. The nuclear referendum passes: 7.4 million yes "
               "votes, 62 percent, against 4.6 million no.")
    y2 = story(right_x, y, "AFGHANISTAN",
               "KUNAR SCHOOL BLAST KILLS 10, WOUNDS 110",
               "Most of the hurt are children. Officials say the blast at a "
               "school near Asadabad came from a depot holding mining "
               "explosives.")
    y = max(y1, y2) + 14
    page.hline(MARGIN, y, CONTENT_W, RULE, 1)
    y += 16

    y1 = story(left_x, y, "UKRAINE WAR",
               "DRONE NIGHT KILLS 10 CIVILIANS ACROSS UKRAINE",
               "Seven die in Nizhyn alone. Russia says it downed 1,246 "
               "Ukrainian drones, more than 460 of them headed for Moscow.")
    y2 = story(right_x, y, "ISRAEL",
               "NETANYAHU OFFERS RIVAL EISENKOT PM FIRST",
               "The prime minister is reported ready to let the former "
               "military chief lead a unity government first in a rotation "
               "deal. Coalition talks are set for today.")
    y = max(y1, y2) + 14
    page.hline(MARGIN, y, CONTENT_W, RULE, 2)
    y += 16

    # Also-today strip.
    page.text(MARGIN, y, "ALSO TODAY:", 2, ACCENT)
    y += 22
    y = page.wrapped(
        MARGIN, y,
        "Myanmar airstrikes kill about 60 in three days, 21 at a wedding "
        "in Moe Bye - A 5.0 quake shakes Los Angeles, no major damage - "
        "Spain beat Britain 2-0 to reach the Davis Cup final - Hackers "
        "breach the US Air Force cloud platform, Reuters reports - New "
        "Zealand election ends in deadlock, outsider is kingmaker.",
        2, CONTENT_W, gap=20)
    y += 12
    page.hline(MARGIN, y, CONTENT_W, RULE, 1)
    y += 16

    # The day in numbers.
    stats = [
        ("38.7M", "SPANISH VOTERS"),
        ("62%", "TAIWAN YES VOTE"),
        ("1,246", "DRONES DOWNED"),
        ("5.0", "LA QUAKE"),
    ]
    stat_w = CONTENT_W // 4
    for i, (num, label) in enumerate(stats):
        sx = MARGIN + i * stat_w
        page.text(sx, y, num, 3)
        page.text(sx, y + 28, label, 2)
    y += 52
    page.hline(MARGIN, y, CONTENT_W, RULE, 1)
    page.centred(y + 8, "SOLMARA DAILY  -  29 NOVEMBER 2026", 2)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    page = Page(WIDTH, HEIGHT)
    draw_front_page(page)
    write_png(page, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
