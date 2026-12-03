#!/usr/bin/env python3
"""The World in One Day -- Thursday 3 December 2026.

Draws a newspaper-style broadsheet summing up 3 December 2026 world news
and writes it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Pure Python 3.13 standard library only (struct, zlib, os, sys).  The PNG is
encoded by hand and every glyph is drawn from a small built-in bitmap font,
so the program needs no network, no fonts on disk and no third-party code.
Running it twice produces byte-identical output.
"""

import os
import struct
import sys
import zlib

# --------------------------------------------------------------------------
# 5x7 bitmap font.  Each glyph is 7 rows of 5 characters ('#' = ink).
# Written from scratch for this entry.
# --------------------------------------------------------------------------

FONT = {
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "$": ("..#..", ".####", "#.#...", ".###.", "..#.#", "####.", "..#.."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#..#", "#..##"),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "*": (".....", "..#..", "#.#.#", ".###.", "#.#.#", "..#..", "....."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    ",": (".....", ".....", ".....", ".....", "..#..", "..#..", ".#..."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": ("..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", "..#..", ".#..."),
    "<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    ">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."),
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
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
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "^": ("..#..", ".#.#.", "#...#", ".....", ".....", ".....", "....."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "`": (".#...", "..#..", "...#.", ".....", ".....", ".....", "....."),
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".###.", "#...#", "#....", "#...#", ".###."),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#..#", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "{": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", "..##."),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "}": (".##..", "...#.", "...#.", ".####", "...#.", "...#.", ".##.."),
    "~": (".....", ".....", ".#..#", "#.##.", ".....", ".....", "....."),
    "\u2022": (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
}

# --------------------------------------------------------------------------
# Hand-drawn 24x24 glyphs for the Chinese date line (2026年12月3日).
# Only the three characters needed are included.
# --------------------------------------------------------------------------

CJK = {
    "\u5e74": (  # 年
        "...............##.......",
        "..............###.......",
        ".............###........",
        "............###.........",
        "...........###..........",
        "..........###...........",
        ".........###............",
        "....###############.....",
        "....###############.....",
        "..........####..........",
        "..........####..........",
        ".......#########........",
        ".......#########........",
        "..........####..........",
        "..........####..........",
        "..........####..........",
        ".........######.........",
        "........########........",
        ".......####..####.......",
        "......###......###......",
        ".....###........###.....",
        "....###..........###....",
        "...###............###...",
        "..###..............###..",
    ),
    "\u6708": (  # 月
        "........##..............",
        ".......###..............",
        "......###...............",
        ".....###................",
        "....###.................",
        "...###..................",
        "...###..................",
        "...#############........",
        "...##.........##........",
        "...##.........##........",
        "...##.........##........",
        "...##.........##........",
        "...#########............",
        "...##.........##........",
        "...##.........##........",
        "...##.........##........",
        "...##.........##........",
        "...#########............",
        "...##.........##........",
        "...##.........##........",
        "...##.........##........",
        "...#############........",
        "........................",
        "........................",
    ),
    "\u65e5": (  # 日
        "........................",
        "....############........",
        "....##........##........",
        "....##........##........",
        "....##........##........",
        "....##........##........",
        "....##........##........",
        "....##........##........",
        "....############........",
        "....##........##........",
        "....##........##........",
        "....##........##........",
        "....##........##........",
        "....##........##........",
        "....##........##........",
        "....##........##........",
        "....##........##........",
        "....############........",
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
    ),
}

# --------------------------------------------------------------------------
# Canvas: an RGB framebuffer with simple vector drawing.
# --------------------------------------------------------------------------

W = 1024
H = 1024

PAPER = (247, 243, 232)
INK = (26, 26, 26)
RED = (178, 32, 42)
BLUE = (31, 78, 121)
GOLD = (176, 141, 58)
GREY = (110, 105, 95)
LIGHT = (233, 227, 212)
DARKBLUE = (24, 52, 82)
GREEN = (46, 110, 66)
ORANGE = (198, 102, 24)
TEAL = (18, 110, 110)
PURPLE = (96, 62, 120)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)


class Canvas:
    def __init__(self, w=W, h=H, bg=PAPER):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        # Filled circle.
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            self.rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, color, t=2):
        for a in range(0, 360):
            import math
            rad = math.radians(a)
            for k in range(t):
                self.set(cx + int((r - k) * math.cos(rad)),
                         cy + int((r - k) * math.sin(rad)), color)

    def ellipse(self, cx, cy, rx, ry, color):
        for yy in range(cy - ry, cy + ry + 1):
            t = 1.0 - ((yy - cy) / ry) ** 2
            if t < 0:
                continue
            dx = int(rx * (t ** 0.5))
            self.rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def poly(self, pts, color):
        # Scanline fill of a simple polygon.
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.rect(int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), 1, color)

    def starburst(self, cx, cy, r1, r2, n, color):
        import math
        pts = []
        for i in range(2 * n):
            r = r1 if i % 2 == 0 else r2
            a = math.pi * i / n - math.pi / 2
            pts.append((cx + int(r * math.cos(a)), cy + int(r * math.sin(a))))
        self.poly(pts, color)

    # -- text -------------------------------------------------------------
    def glyph(self, ch, x, y, scale, color, bold=False):
        g = FONT.get(ch)
        if g is None:
            g = FONT["?"]
        for r, row in enumerate(g):
            for c, bit in enumerate(row):
                if bit == "#":
                    self.rect(x + c * scale, y + r * scale, scale, scale, color)
                    if bold:
                        self.rect(x + c * scale + 1, y + r * scale,
                                  scale, scale, color)

    def cjk(self, ch, x, y, scale, color, bold=False):
        g = CJK.get(ch)
        if g is None:
            return 0
        for r, row in enumerate(g):
            for c, bit in enumerate(row):
                if bit == "#":
                    self.rect(x + c * scale, y + r * scale, scale, scale, color)
                    if bold:
                        self.rect(x + c * scale + 1, y + r * scale,
                                  scale, scale, color)
        return len(g) * scale

    def text(self, s, x, y, scale=2, color=INK, bold=False):
        cx = x
        for ch in s:
            if ch in CJK:
                cx += self.cjk(ch, cx, y, scale, color, bold) + scale
            else:
                self.glyph(ch, cx, y, scale, color, bold)
                cx += 6 * scale
        return cx

    def text_w(self, s, scale=2):
        w = 0
        for ch in s:
            if ch in CJK:
                w += 25 * scale
            else:
                w += 6 * scale
        return w - scale if s else 0

    def text_center(self, s, cx, y, scale=2, color=INK, bold=False):
        self.text(s, cx - self.text_w(s, scale) // 2, y, scale, color, bold)

    def wrap(self, s, max_chars):
        """Greedy word wrap; returns list of lines, each <= max_chars."""
        words = s.split(" ")
        lines = []
        cur = ""
        for wd in words:
            if len(cur) + (1 if cur else 0) + len(wd) <= max_chars:
                cur = (cur + " " + wd) if cur else wd
            else:
                if cur:
                    lines.append(cur)
                cur = wd
                while len(cur) > max_chars:
                    lines.append(cur[:max_chars])
                    cur = cur[max_chars:]
        if cur:
            lines.append(cur)
        return lines


def write_png(cv, path):
    """Encode the framebuffer as a PNG (filter 0, zlib level 9)."""
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# --------------------------------------------------------------------------
# The day's news.  Every item was checked against reporting dated
# 3 December 2026 (or first reported that day in an Asian time zone).
# --------------------------------------------------------------------------

HEROES = [
    {
        "tag": "WASHINGTON",
        "cat": "POLITICS",
        "color": BLUE,
        "head": "EPSTEIN BILL GOES TO TRUMP",
        "body": "Senate votes unanimously; victims may sue.",
        "art": "capitol",
    },
    {
        "tag": "BEIJING",
        "cat": "DIPLOMACY",
        "color": RED,
        "head": "KIM HEADS HOME AFTER CHINA VISIT",
        "body": "Xi pledges steadfast support in Beijing.",
        "art": "train",
    },
    {
        "tag": "KYIV",
        "cat": "WAR IN UKRAINE",
        "color": ORANGE,
        "head": "DRONES HIT KYIV; EMBASSY DAMAGED",
        "body": "24 killed across Ukraine; Kharkiv bus station hit.",
        "art": "kyiv",
    },
]

# Grid items: (category, color, headline, detail).  Headline is bold.
GRID = [
    ("POLITICS", BLUE, "TRUMP OPENS US ARMS AID TO SYRIA",
     "Eligibility order published; step to normalise ties."),
    ("EUROPE", BLUE, "UK SUMMONS ENVOY OVER KYIV ATTACK",
     "Shrapnel struck ambassador's residence on Tuesday."),
    ("MIDDLE EAST", RED, "ITALY WARNS ISRAEL OF SANCTIONS",
     "After attacks on churches in the West Bank."),
    ("MIDDLE EAST", RED, "LEBANON HARDENS LINE ON HEZBOLLAH",
     "Government stands firm despite street protests."),
    ("MIDDLE EAST", RED, "EISENKOT CLOSE TO FORMING GOVERNMENT",
     "Ex-army chief nears deal to lead Israel."),
    ("EUROPE", BLUE, "POPE CONFIRMS SSPX BISHOPS OUT",
     "Excommunication of traditionalist bishops stands."),
    ("PACIFIC", TEAL, "PNG REJECTS BOUGAINVILLE BID",
     "Parliament votes 81-25 to reject the 2019 referendum result."),
    ("AMERICAS", GREEN, "PARAGUAY CHARGES EX-FIRST LADY",
     "Ocampos faces laundering counts in Ueno bank case."),
    ("AMERICAS", GREEN, "HAITI REOPENS MAIN PUBLIC HOSPITAL",
     "Port-au-Prince facility shut by gangs since 2024."),
    ("WORLD", GREY, "UN HALTS HELP FOR US DEPORTEES",
     "Migration agency stops aid for those sent to Cameroon."),
    ("AMERICAS", GREEN, "CARTEL BOMBS SHAKE MEXICO",
     "Blasts rock north-central states in turf war."),
    ("USA", BLUE, "NJ GUNMAN KILLS 2 CHILDREN, OFFICER",
     "Gunman dies in shoot-out with police."),
    ("USA", BLUE, "SOCAL COUNTS COST OF RECORD STORM",
     "One missing in mudslide; 10 inches fell in a day."),
    ("SPORT", PURPLE, "GUKESH DRAWS GAME 7; SINDAROV LEADS",
     "World chess: challenger ahead 4.5-2.5 in Geneva."),
    ("SPORT", PURPLE, "INDIA-NZ TEST DRAWN; SERIES 0-0",
     "Rain-hit second Test ends level; Rahul top scorer."),
    ("SPORT", PURPLE, "FOUR INDIAN BOXERS REACH CUP FINALS",
     "Women's World Cup finals await in Tashkent."),
    ("SPORT", PURPLE, "WILCOX LEAVES MAN UTD",
     "Football director departs Old Trafford."),
    ("INDIA", ORANGE, "LOK SABHA PASSES DELIMITATION BILL",
     "850 seats, 33% women's quota; 363 votes in favour."),
    ("INDIA", ORANGE, "INDIA, US WRAP UP TRADE TALKS",
     "Three days on first phase of pact; tariffs loom."),
    ("INDIA", ORANGE, "INDIA TO BUILD NEW NUCLEAR SUBS",
     "Navy chief confirms next generation of SSBNs."),
    ("INDIA", ORANGE, "RAWATBHATA REACTOR GOES CRITICAL",
     "Indigenous 700 MW unit starts up in Rajasthan."),
    ("INDIA", ORANGE, "NAYAK NAMED NEW DRDO CHIEF",
     "Scientist Jagannath Nayak to lead defence research."),
    ("BUSINESS", GOLD, "TATA INFUSES AIR INDIA",
     "Rs 11,500 cr after carrier posts Rs 22,238 cr loss."),
    ("MARKETS", GOLD, "SENSEX FALLS 852 POINTS",
     "Second day of losses; Nifty closes at 25,670."),
    ("MARKETS", GOLD, "BRENT CRUDE TOPS $96 A BARREL",
     "Hormuz shipping fears lift oil prices."),
    ("BUSINESS", GOLD, "RBI POLICY MEET BEGINS",
     "Rate decision awaited amid inflation worries."),
    ("MARKETS", GOLD, "FED SET TO RAISE RATES ON DEC 9",
     "Reuters poll: hike to 4.00-4.25%, then again in Q1."),
    ("USA", BLUE, "PENTAGON: CHINA SPACE WEAPON",
     "October test in low orbit, US officials say."),
    ("BUSINESS", GOLD, "AMAZON ENDS KINDLE SALES IN INDIA",
     "E-book store closes from 2027; UPI payments stop."),
    ("ASIA", TEAL, "EVA AIR FLIES TAIPEI-DELHI",
     "Air link restored after six years."),
    ("SCIENCE", TEAL, "NASA TESTS SPACE CROPS",
     "Strawberries, cucumbers grown in ISS-like chambers."),
    ("ASIA", TEAL, "THAILAND PASSES CLEAN AIR BILL",
     "UN hails milestone for the region."),
    ("ASIA", TEAL, "THAKSIN ACQUITTAL UPHELD",
     "Court confirms ruling in lese-majeste case."),
    ("ASIA", TEAL, "MALAYSIA DRUG BUST NETS 22",
     "Military officers among those arrested."),
    ("MIDDLE EAST", RED, "FOUR BANGLADESHIS EXECUTED IN SAUDI",
     "Convicted of kidnap, robbery and assault."),
    ("WORLD", GREY, "UN LAUNCHES FORESIGHT HUB",
     "New unit to help states prepare for the future."),
]

ALSO = ("ALSO: Solomon Islands plans free schooling; UN rights chief reports on "
        "Lebanon; students march to end animal testing.")

# Map dots: (lon, lat, label, dx, dy) -- label offset in px.
MAP_DOTS = [
    (-77, 39, "WASHINGTON", -30, -14),
    (-0.1, 51.5, "LONDON", -44, -14),
    (12.5, 41.9, "ROME", -30, -22),
    (30.5, 50.4, "KYIV", -6, -14),
    (35.5, 33.9, "BEIRUT", 8, -14),
    (35.2, 31.8, "JERUSALEM", -40, 10),
    (46.7, 24.7, "RIYADH", 8, 6),
    (-57.6, -25.3, "ASUNCION", -14, 10),
    (-72.3, 18.5, "PORT-AU-PRINCE", -40, -14),
    (77.2, 28.6, "NEW DELHI", -20, 12),
    (100.5, 13.8, "BANGKOK", 10, 6),
    (101.7, 3.1, "KUALA LUMPUR", -30, 12),
    (121.6, 25.0, "TAIPEI", -8, -14),
    (147.2, -9.5, "PORT MORESBY", -44, 12),
    (159.9, -9.6, "HONIARA", -10, -14),
    (6.1, 46.2, "GENEVA", 8, 12),
    (-118.2, 34.0, "LOS ANGELES", -30, 12),
    (69.2, 41.3, "TASHKENT", -12, -14),
]

# Rough continent outlines (lon, lat) for the locator map.
CONTINENTS = [
    # North America
    [(-168, 66), (-158, 71), (-140, 70), (-130, 71), (-125, 66), (-124, 49),
     (-120, 34), (-110, 24), (-105, 20), (-97, 16), (-92, 15), (-86, 12),
     (-83, 9), (-79, 9), (-77, 7), (-75, 10), (-72, 18), (-70, 20),
     (-75, 25), (-80, 32), (-76, 36), (-70, 42), (-65, 45), (-60, 47),
     (-65, 50), (-55, 52), (-60, 55), (-65, 58), (-68, 62), (-75, 62),
     (-85, 66), (-95, 69), (-110, 68), (-125, 70), (-140, 70), (-158, 71),
     (-168, 66)],
    # South America
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -33), (-72, -44), (-74, -53), (-66, -55), (-68, -50),
     (-62, -41), (-58, -34), (-52, -32), (-48, -28), (-41, -23), (-39, -15),
     (-35, -8), (-35, -5), (-42, -3), (-48, 0), (-52, 4), (-58, 6),
     (-62, 9), (-68, 11), (-72, 12), (-76, 10), (-79, 9)],
    # Africa
    [(-17, 15), (-16, 20), (-10, 31), (-5, 35), (0, 36), (10, 37),
     (11, 34), (19, 33), (25, 32), (30, 31), (33, 28), (35, 24),
     (37, 20), (39, 16), (43, 12), (48, 11), (51, 10), (46, 5),
     (41, -2), (39, -7), (37, -12), (36, -18), (33, -26), (28, -33),
     (20, -35), (16, -28), (13, -20), (12, -15), (13, -10), (9, -1),
     (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 12), (-17, 15)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 46),
     (2, 49), (4, 53), (8, 55), (10, 59), (18, 56), (21, 59),
     (24, 60), (30, 60), (30, 70), (40, 68), (50, 69), (60, 70),
     (70, 72), (80, 73), (90, 75), (100, 77), (110, 74), (120, 73),
     (130, 72), (140, 72), (150, 70), (160, 69), (170, 66), (178, 65),
     (170, 60), (162, 58), (158, 52), (150, 59), (142, 55), (140, 50),
     (135, 43), (130, 42), (127, 40), (122, 38), (120, 32), (115, 23),
     (109, 18), (105, 9), (100, 7), (97, 15), (94, 17), (91, 22),
     (88, 22), (85, 19), (80, 15), (77, 8), (74, 15), (72, 20),
     (68, 23), (66, 25), (61, 25), (57, 26), (52, 28), (50, 30),
     (48, 29), (44, 29), (40, 31), (36, 36), (33, 36), (30, 36),
     (26, 38), (23, 36), (20, 39), (16, 40), (12, 42), (10, 44),
     (8, 44), (3, 42), (0, 38), (-2, 37), (-6, 36), (-9, 37), (-10, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (118, -35), (124, -33), (130, -32),
     (132, -32), (136, -35), (138, -35), (140, -38), (145, -38), (147, -39),
     (150, -37), (153, -32), (153, -27), (150, -22), (146, -19), (142, -11),
     (140, -17), (136, -15), (135, -12), (132, -11), (129, -14), (126, -14),
     (122, -17), (118, -20), (113, -22)],
]


def draw_masthead(cv):
    cv.rect(0, 0, W, 10, INK)
    cv.rect(0, 10, W, 3, RED)
    # Small globe icon left.
    gx, gy, gr = 62, 62, 34
    cv.ring(gx, gy, gr, INK, 3)
    cv.line(gx - gr, gy, gx + gr, gy, INK)
    cv.line(gx, gy - gr, gx, gy + gr, INK)
    cv.poly([(gx - 14, gy - 22), (gx + 2, gy - 26), (gx + 18, gy - 14),
             (gx + 6, gy - 2), (gx - 18, gy - 6)], GREEN)
    cv.poly([(gx - 20, gy + 8), (gx - 2, gy + 4), (gx + 12, gy + 16),
             (gx - 4, gy + 24), (gx - 22, gy + 18)], GREEN)
    cv.text_center("THE WORLD IN ONE DAY", 512, 22, scale=4, color=INK, bold=True)
    cv.text_center("THURSDAY  3  DECEMBER  2026", 512, 56, scale=3,
                   color=RED, bold=True)
    # Chinese date line, centred with the English tagline.
    # CJK glyphs are 24 px tall; digits sit on the same baseline.
    w_total = (cv.text_w("2026", 2) + 26 + cv.text_w("12", 2) + 26
               + cv.text_w("3", 2) + 26 + 6 + cv.text_w("THURSDAY", 2))
    cx = 512 - w_total // 2
    y = 88
    cx = cv.text("2026", cx, y, scale=2, color=INK, bold=True)
    cx += cv.cjk("\u5e74", cx, 80, 1, INK, bold=True) + 2
    cx = cv.text("12", cx, y, scale=2, color=INK, bold=True)
    cx += cv.cjk("\u6708", cx, 80, 1, INK, bold=True) + 2
    cx = cv.text("3", cx, y, scale=2, color=INK, bold=True)
    cx += cv.cjk("\u65e5", cx, 80, 1, INK, bold=True) + 6
    cv.text("THURSDAY", cx, y, scale=2, color=INK, bold=True)
    cv.hline(24, 106, W - 48, INK, 3)
    cv.hline(24, 111, W - 48, INK, 1)


def draw_capitol(cv, x, y, w, h):
    cv.rect(x, y, w, h, (214, 226, 238))
    # Sky.
    cv.rect(x, y, w, h // 2, (200, 216, 232))
    # Dome: filled top half of an ellipse with a darker arc outline,
    # so it reads against the sky without a blob below the roofline.
    import math
    cx = x + w // 2
    base = y + h - 18
    arc = []
    for a in range(180, 361, 6):
        rad = math.radians(a)
        arc.append((cx + int(52 * math.cos(rad)),
                    base + int(34 * math.sin(rad))))
    cv.poly(arc, (226, 230, 234))
    for i in range(len(arc) - 1):
        cv.line(arc[i][0], arc[i][1], arc[i + 1][0], arc[i + 1][1],
                (120, 124, 132))
    cv.rect(cx - 52, base - 10, 104, 12, (226, 230, 234))
    cv.rect(cx - 34, base - 34, 68, 26, (226, 230, 234))
    cv.rect(cx - 3, base - 52, 6, 20, (226, 230, 234))
    cv.circle(cx, base - 54, 4, GOLD)
    # Wings.
    cv.rect(x + 8, base - 16, 66, 18, (228, 230, 234))
    cv.rect(x + w - 74, base - 16, 66, 18, (228, 230, 234))
    # Columns.
    for i in range(5):
        xx = cx - 40 + i * 20
        cv.rect(xx, base - 30, 5, 32, (200, 202, 208))
    # Ground + flag.
    cv.rect(x, base + 2, w, h - (base + 2 - y), (120, 150, 110))
    cv.line(x + w - 22, y + 8, x + w - 22, y + 34, INK)
    cv.poly([(x + w - 22, y + 8), (x + w - 4, y + 13), (x + w - 22, y + 18)],
            (178, 32, 42))


def draw_train(cv, x, y, w, h):
    cv.rect(x, y, w, h, (250, 226, 214))
    cv.rect(x, y, w, h // 2 + 8, (236, 214, 190))
    # Great Hall columns behind.
    for i in range(6):
        xx = x + 14 + i * 46
        cv.rect(xx, y + 18, 16, h - 40, (196, 172, 140))
    cv.rect(x + 6, y + 12, w - 12, 8, (178, 150, 112))
    # Train front.
    tx, ty = x + w // 2 - 78, y + h - 62
    cv.rect(tx, ty, 156, 52, (30, 60, 110))
    cv.rect(tx, ty, 156, 10, (200, 30, 30))
    cv.poly([(tx + 20, ty + 14), (tx + 66, ty + 14), (tx + 66, ty + 34),
             (tx + 20, ty + 34)], (200, 226, 240))
    cv.poly([(tx + 90, ty + 14), (tx + 136, ty + 14), (tx + 136, ty + 34),
             (tx + 90, ty + 34)], (200, 226, 240))
    cv.circle(tx + 34, ty + 52, 7, INK)
    cv.circle(tx + 122, ty + 52, 7, INK)
    cv.circle(tx + 34, ty + 52, 3, GREY)
    cv.circle(tx + 122, ty + 52, 3, GREY)
    # Headlights and track.
    cv.circle(tx + 26, ty + 40, 4, (250, 210, 60))
    cv.circle(tx + 130, ty + 40, 4, (250, 210, 60))
    cv.hline(x + 10, ty + 60, w - 20, (90, 80, 70), 2)
    # Flags above the train.
    cv.line(x + 30, y + 30, x + 30, y + 66, INK)
    cv.rect(x + 30, y + 30, 34, 20, (222, 32, 32))
    cv.starburst(x + 40, y + 40, 5, 2, 5, GOLD)
    cv.line(x + w - 30, y + 30, x + w - 30, y + 66, INK)
    # DPRK flag: blue-white-red-white-blue, red star in a white disc.
    cv.rect(x + w - 64, y + 30, 34, 3, (36, 80, 180))
    cv.rect(x + w - 64, y + 33, 34, 2, WHITE)
    cv.rect(x + w - 64, y + 35, 34, 10, (222, 32, 32))
    cv.rect(x + w - 64, y + 45, 34, 2, WHITE)
    cv.rect(x + w - 64, y + 47, 34, 3, (36, 80, 180))
    cv.circle(x + w - 55, y + 40, 5, WHITE)
    cv.starburst(x + w - 55, y + 40, 4, 2, 5, (222, 32, 32))


def draw_kyiv(cv, x, y, w, h):
    cv.rect(x, y, w, h, (226, 214, 200))
    cv.rect(x, y, w, h // 2, (240, 200, 160))
    # Sun / smoke sky.
    cv.circle(x + w - 40, y + 26, 14, (230, 140, 40))
    # Skyline silhouettes.
    base = y + h - 14
    cv.rect(x + 10, base - 46, 30, 46, (90, 84, 78))
    cv.rect(x + 44, base - 66, 24, 66, (70, 64, 60))
    cv.poly([(x + 44, base - 66), (x + 56, base - 82), (x + 68, base - 66)],
            (70, 64, 60))
    cv.rect(x + 72, base - 38, 34, 38, (100, 94, 86))
    cv.rect(x + 110, base - 58, 26, 58, (80, 74, 68))
    cv.rect(x + 140, base - 30, 40, 30, (100, 94, 86))
    cv.rect(x + 184, base - 52, 28, 52, (70, 64, 60))
    cv.rect(x + 216, base - 40, 34, 40, (90, 84, 78))
    cv.rect(x + 254, base - 62, 24, 62, (80, 74, 68))
    # Windows.
    for wx in (x + 18, x + 50, x + 80, x + 116, x + 148, x + 192, x + 224, x + 260):
        for wy in (base - 40, base - 26, base - 12):
            cv.rect(wx, wy, 5, 6, (250, 210, 120))
    # Drone.
    dx, dy = x + w // 2 + 30, y + 30
    cv.line(dx - 18, dy - 8, dx + 18, dy + 8, INK)
    cv.line(dx - 18, dy + 8, dx + 18, dy - 8, INK)
    cv.circle(dx, dy, 7, INK)
    cv.circle(dx - 18, dy - 8, 5, GREY)
    cv.circle(dx + 18, dy + 8, 5, GREY)
    cv.circle(dx - 18, dy + 8, 5, GREY)
    cv.circle(dx + 18, dy - 8, 5, GREY)
    # Explosion starburst.
    cv.starburst(x + 52, y + 34, 26, 10, 8, (240, 120, 20))
    cv.starburst(x + 52, y + 34, 14, 6, 8, (250, 210, 60))
    cv.circle(x + 52, y + 34, 5, (120, 30, 20))
    # Ground fires.
    cv.starburst(x + 250, base - 8, 12, 5, 6, (240, 120, 20))
    cv.starburst(x + 120, base - 6, 9, 4, 6, (240, 120, 20))

ART = {"capitol": draw_capitol, "train": draw_train, "kyiv": draw_kyiv}


def draw_heroes(cv, y0=120, h=176):
    gap = 12
    pw = (W - 48 - 2 * gap) // 3
    for i, hero in enumerate(HEROES):
        x = 24 + i * (pw + gap)
        cv.rect(x, y0, pw, h, WHITE)
        cv.rect(x, y0, pw, 2, hero["color"])
        ART[hero["art"]](cv, x + 2, y0 + 2, pw - 4, 78)
        cv.text(hero["tag"] + "  \u2022  " + hero["cat"], x + 10, y0 + 88,
                scale=1, color=hero["color"], bold=True)
        lines = cv.wrap(hero["head"], 17)
        yy = y0 + 102
        for ln in lines[:2]:
            cv.text(ln, x + 10, yy, scale=3, color=INK, bold=True)
            yy += 22
        blines = cv.wrap(hero["body"], 25)
        for ln in blines[:2]:
            cv.text(ln, x + 10, yy, scale=2, color=INK)
            yy += 15

def draw_map(cv, y0=304, h=136):
    cv.text("WHERE THE NEWS HAPPENED", 24, y0, scale=2, color=INK, bold=True)
    cv.text("42 STORIES FROM EVERY CONTINENT", 1000 - cv.text_w(
        "42 STORIES FROM EVERY CONTINENT", 1), y0 + 3, scale=1,
        color=GREY, bold=True)
    top = y0 + 18
    x0 = 80
    lon_s = 2.4
    lat_s = 0.88
    lat_top = 78.0

    def mx(lon):
        return int(x0 + (lon + 180) * lon_s)

    def my(lat):
        return int(top + (lat_top - lat) * lat_s)

    for cont in CONTINENTS:
        pts = [(mx(lon), my(lat)) for lon, lat in cont]
        cv.poly(pts, (186, 198, 206))
    # Graticule.
    for lon in range(-150, 151, 30):
        cv.vline(mx(lon), top, int(134 * lat_s), (220, 214, 200), 1)
    for lat in (60, 30, 0, -30):
        cv.hline(x0, my(lat), int(360 * lon_s), (220, 214, 200), 1)
    for lon, lat, label, dx, dy in MAP_DOTS:
        x, y = mx(lon), my(lat)
        cv.circle(x, y, 5, WHITE)
        cv.circle(x, y, 4, RED)
        cv.text(label, x + dx, y + dy, scale=1, color=INK, bold=True)


def draw_grid(cv, y0=448):
    cols = 4
    rows = 9
    cw = 238
    ch = 57
    gapx = 8
    for idx, (cat, color, head, detail) in enumerate(GRID):
        r, c = divmod(idx, cols)
        x = 24 + c * (cw + gapx)
        y = y0 + r * ch
        if r > 0:
            cv.hline(x, y, cw, (214, 206, 190), 1)
        if c > 0:
            cv.vline(x - 4, y + 4, ch - 8, (214, 206, 190), 1)
        cv.text(cat, x + 6, y + 2, scale=1, color=color, bold=True)
        lines = cv.wrap(head, 18)
        yy = y + 12
        for ln in lines[:2]:
            cv.text(ln, x + 6, yy, scale=2, color=INK, bold=True)
            yy += 15
        dlines = cv.wrap(detail, 37)
        yy = y + 42
        for ln in dlines[:2]:
            cv.text(ln, x + 6, yy, scale=1, color=(64, 60, 54))
            yy += 8


def draw_footer(cv, y0=969):
    cv.hline(24, y0, W - 48, INK, 2)
    cv.text(ALSO, 24, y0 + 8, scale=1, color=INK)
    cv.text("SOURCES: AP, REUTERS, BBC, AFP, AL JAZEERA, YONHAP, XINHUA, "
            "THE HINDU, PTI, NASA, OXFORD UNIVERSITY PRESS.",
            24, y0 + 20, scale=1, color=GREY)
    cv.text_center("42 STORIES  \u2022  DRAWN ENTIRELY BY CODE  \u2022  "
                   "3 DECEMBER 2026", 512, y0 + 32, scale=1, color=GREY,
                   bold=True)


def main():
    cv = Canvas()
    draw_masthead(cv)
    draw_heroes(cv, y0=120, h=176)
    draw_map(cv, y0=304, h=136)
    draw_grid(cv, y0=448)
    draw_footer(cv, y0=969)
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    n = write_png(cv, path)
    print("WROTE %s %d bytes" % (path, n))


if __name__ == "__main__":
    main()
