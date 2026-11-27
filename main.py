#!/usr/bin/env python3
"""THE WORLD TODAY -- Friday 27 November 2026.

A one-page newspaper front page summing up the world's news of
Friday 27 November 2026, drawn entirely with the Python standard
library (no PIL on the grader) and written out as a PNG.

News slate (all first reported Friday 27 November 2026):
  LEAD 1  Kuwait drone strike kills two Italian workers; Iran denies it.
  LEAD 2  Trump tells Putin to pull back / end the aggression in Europe.
  LEAD 3  New Zealand decides: final count, ~400,000 special votes.
  GRID    Gaza response, Black Friday after the storm, EU 45bn loan,
          Jazan refinery attack, Depardieu trial, Musk SpaceX shares.
  ALSO    Vietnam tariffs, BBC appeal, Batumi halt, Steelers-Broncos,
          Mecca alliance, Ramaphosa, Sooryavanshi 204*, Ebola 12,000,
          Ibiza tanker, chess Game 3, Kim vows more nukes.
  LEFT OUT (older news, deliberately excluded): Bangkok refinery fire
          (26 Nov), Hormuz tanker hits (21-22 Nov), Gaza ceasefire
          stall (24 Nov), Cairo tanker fire (25 Nov), Shenzhou-24 (26 Nov).

Layout follows the proven daily-newspaper pattern: giant dated
masthead, three illustrated leads, a big-numbers strip, a story grid,
a world map with numbered pins, an ALSO list, a DATE CHECK and a
LEFT OUT box. Deterministic: no time, no randomness, no I/O except
writing entry.png, so two runs are byte-identical.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 232)   # warm newsprint
INK = (18, 18, 18)       # near-black ink
RED = (176, 32, 32)      # headline red
BLUE = (28, 68, 128)     # map sea / accents
GREY = (110, 108, 100)   # secondary ink
LIGHT = (232, 226, 210)  # panel fill
SKY = (196, 216, 232)    # illustration sky
GOLD = (184, 134, 11)    # accent gold

# ---------------------------------------------------------------- canvas

buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def fill_rect(x, y, w, h, c):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(c) * (x1 - x0)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        buf[i:i + len(row)] = row


def hline(x, y, w, c, t=1):
    fill_rect(x, y, w, t, c)


def vline(x, y, h, c, t=1):
    fill_rect(x, y, t, h, c)


def line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def disc(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                px(xx, yy, c)


def ring(cx, cy, r, c, t=2):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d2 = (xx - cx) ** 2 + (yy - cy) ** 2
            if (r - t) ** 2 <= d2 <= r * r:
                px(xx, yy, c)


def poly(points, c):
    """Scanline-filled polygon."""
    if not points:
        return
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill_rect(int(xs[i]), y, int(xs[i + 1]) - int(xs[i]) + 1, 1, c)


def burst(cx, cy, r1, r2, n, c):
    """Starburst polygon (explosion / sun)."""
    import math
    pts = []
    for i in range(2 * n):
        r = r1 if i % 2 == 0 else r2
        a = math.pi * i / n
        pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
    poly(pts, c)


# ---------------------------------------------------------------- PNG out

def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- 5x7 font

# Each glyph: 7 rows of 5 bits, '#' = ink. Uppercase + digits + punctuation.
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
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c):
    """Draw uppercase text; returns width drawn."""
    s = s.upper()
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT["?"])
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == "1":
                    fill_rect(cx + col * scale, y + r * scale, scale, scale, c)
        cx += 6 * scale
    return cx - x - scale


def text_cx(cx, y, s, scale, c):
    return draw_text(cx - text_w(s, scale) // 2, y, s, scale, c)


def wrap(s, scale, max_w):
    """Greedy word wrap; returns list of lines."""
    words = s.upper().split()
    lines = []
    cur = ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(x, y, s, scale, max_w, c, leading=None):
    """Draw wrapped paragraph; returns y after last line."""
    lh = (leading if leading is not None else 9 * scale)
    for ln in wrap(s, scale, max_w):
        draw_text(x, y, ln, scale, c)
        y += lh
    return y


def kicker(x, y, s, scale=2, c=RED):
    draw_text(x, y, s, scale, c)
    return y + 9 * scale

# ---------------------------------------------------------------- illustrations

def draw_drone_panel(x, y, w, h):
    """Lead 1 art: drone over a skyline, blast starburst, KUWAIT pin."""
    fill_rect(x, y, w, h, SKY)
    # skyline
    for i, bh in enumerate((46, 70, 52, 88, 60, 76, 44)):
        bx = x + 8 + i * 34
        fill_rect(bx, y + h - bh - 26, 26, bh, (70, 74, 84))
        fill_rect(bx + 8, y + h - bh - 32, 10, 6, (70, 74, 84))
    fill_rect(x, y + h - 26, w, 26, (52, 54, 62))
    # blast starburst
    burst(x + w - 62, y + 52, 40, 20, 8, GOLD)
    disc(x + w - 62, y + 52, 14, RED)
    # drone: body + arms + rotors
    dx, dy = x + 78, y + 46
    fill_rect(dx - 26, dy - 5, 52, 12, INK)
    fill_rect(dx - 10, dy - 12, 20, 26, INK)
    for sx in (-1, 1):
        line(dx - 30 * sx, dy, dx - 52 * sx, dy - 18, INK)
        line(dx + 30 * sx, dy, dx + 52 * sx, dy - 18, INK)
        fill_rect(dx - 62 * sx - 12, dy - 24, 24, 4, INK)
        fill_rect(dx + 42 * sx - 12, dy - 24, 24, 4, INK)
    disc(dx, dy + 1, 4, RED)
    # location pin
    px0, py0 = x + w - 108, y + h - 58
    disc(px0, py0, 10, RED)
    poly([(px0 - 10, py0), (px0 + 10, py0), (px0, py0 + 16)], RED)
    disc(px0, py0, 4, PAPER)
    draw_text(px0 + 14, py0 - 6, "KUWAIT", 2, INK)
    hline(x, y + h - 1, w, INK, 2)


def draw_flags_panel(x, y, w, h):
    """Lead 2 art: compact strip -- US stripes + star field, arrow, red square."""
    fill_rect(x, y, w, h, PAPER)
    # US flag, left
    fx, fy, fw = x + 6, y + 6, 190
    for i in range(7):
        fill_rect(fx, fy + i * 5, fw, 5, RED if i % 2 == 0 else PAPER)
    fill_rect(fx, fy, 76, 17, BLUE)
    for r in range(2):
        for c in range(8):
            disc(fx + 6 + c * 9, fy + 5 + r * 8, 2, PAPER)
    # arrow
    line(x + 206, y + h // 2, x + 226, y + h // 2, INK)
    poly([(x + 226, y + h // 2 - 7), (x + 226, y + h // 2 + 7),
          (x + 240, y + h // 2)], INK)
    # red square (Moscow), right
    fill_rect(x + 248, y + 6, 34, 34, RED)
    draw_text(x + 249, y + 15, "RU", 3, PAPER)
    draw_text(x + 292, y + h // 2 - 7, "USA - RUSSIA", 2, GREY)
    hline(x, y + h - 1, w, INK, 2)


def draw_ballot_panel(x, y, w, h):
    """Lead 3 art: compact strip -- ballot box, paper slip, tick, count."""
    fill_rect(x, y, w, h, LIGHT)
    bx, by = x + 14, y + h - 26
    fill_rect(bx, by, 120, 22, BLUE)
    fill_rect(bx - 6, by - 6, 132, 7, BLUE)
    fill_rect(bx + 42, by - 3, 36, 4, INK)
    # paper slip going in
    poly([(bx + 48, y + 2), (bx + 86, y + 2), (bx + 86, by - 3),
          (bx + 48, by - 3)], PAPER)
    hline(bx + 53, y + 8, 28, INK, 2)
    # big tick
    line(x + 168, y + 14, x + 184, y + 32, RED)
    line(x + 184, y + 32, x + 214, y + 4, RED)
    draw_text(x + 226, y + 6, "67 OF 131", 3, INK)
    draw_text(x + 226, y + 29, "400,000 SPECIAL VOTES", 2, GREY)
    hline(x, y + h - 1, w, INK, 2)


def draw_storm(x, y, w, h):
    fill_rect(x, y, w, h, (58, 64, 78))
    disc(x + 22, y + 18, 14, PAPER)
    disc(x + 38, y + 12, 18, PAPER)
    disc(x + 56, y + 20, 13, PAPER)
    fill_rect(x + 12, y + 22, 58, 12, PAPER)
    poly([(x + 34, y + 34), (x + 26, y + 58), (x + 36, y + 58),
          (x + 28, y + h - 4), (x + 48, y + 56), (x + 38, y + 56)],
         GOLD)
    draw_text(x + 6, y + h - 2, "", 1, PAPER)


def draw_gaza(x, y, w, h):
    fill_rect(x, y, w, h, LIGHT)
    poly([(x + 8, y + h - 8), (x + 8, y + 22), (x + 22, y + 10),
          (x + 34, y + 26), (x + 46, y + 14), (x + 58, y + h - 8)], GREY)
    line(x + 14, y + 30, x + 30, y + 52, INK)
    line(x + 40, y + 26, x + 52, y + 50, INK)
    disc(x + w - 16, y + 12, 7, RED)


def draw_eu(x, y, w, h):
    import math
    fill_rect(x, y, w, h, BLUE)
    cx, cy = x + w // 2, y + h // 2
    for i in range(12):
        a = 2 * math.pi * i / 12
        disc(int(cx + 24 * math.cos(a)), int(cy + 18 * math.sin(a)), 2, GOLD)
    draw_text(cx - 12, cy - 8, "EU", 3, PAPER)


def draw_refinery(x, y, w, h):
    fill_rect(x, y, w, h, SKY)
    fill_rect(x + 10, y + 24, 14, h - 24, INK)
    fill_rect(x + 30, y + 14, 18, h - 14, INK)
    fill_rect(x + 54, y + 30, 12, h - 30, INK)
    poly([(x + 36, y + 2), (x + 30, y + 14), (x + 42, y + 14)], RED)
    poly([(x + 58, y + 18), (x + 53, y + 30), (x + 63, y + 30)], GOLD)
    fill_rect(x, y + h - 6, w, 6, INK)


def draw_court(x, y, w, h):
    fill_rect(x, y, w, h, LIGHT)
    poly([(x + 8, y + 26), (x + w // 2, y + 6), (x + w - 8, y + 26)], INK)
    for i in range(3):
        fill_rect(x + 14 + i * 22, y + 28, 8, h - 34, INK)
    fill_rect(x + 8, y + h - 8, w - 16, 6, INK)


def draw_rocket(x, y, w, h):
    fill_rect(x, y, w, h, (24, 24, 48))
    poly([(x + w // 2, y + 6), (x + w // 2 - 10, y + 30),
          (x + w // 2 + 10, y + 30)], PAPER)
    fill_rect(x + w // 2 - 10, y + 30, 20, 22, PAPER)
    disc(x + w // 2, y + 40, 4, BLUE)
    poly([(x + w // 2 - 10, y + 52), (x + w // 2 + 10, y + 52),
          (x + w // 2, y + h - 4)], GOLD)
    for i in range(4):
        disc(x + 10 + i * 4, y + 12 + i * 5, 1, PAPER)
        disc(x + w - 12 - i * 4, y + 20 + i * 5, 1, PAPER)


# Rough continent outlines for the mini world map (300 x 120 box).
CONTINENTS = [
    [(15, 20), (45, 12), (75, 15), (85, 30), (70, 45), (55, 40), (40, 55),
     (20, 50), (8, 35)],
    [(55, 62), (75, 60), (85, 75), (75, 95), (62, 88), (52, 72)],
    [(140, 18), (165, 12), (180, 20), (172, 35), (155, 38), (142, 30)],
    [(140, 45), (170, 42), (185, 55), (178, 80), (160, 92), (145, 75),
     (138, 60)],
    [(185, 15), (250, 10), (285, 20), (280, 45), (250, 55), (220, 50),
     (200, 40), (188, 28)],
    [(255, 85), (285, 82), (290, 95), (262, 98)],
]
# (pin number, map x, map y, label)
PINS = [
    (1, 208, 48, "KUWAIT"),
    (2, 166, 56, "GAZA"),
    (3, 60, 30, "USA"),
    (4, 152, 28, "EU"),
    (5, 268, 88, "NZ"),
    (6, 246, 28, "ASIA"),
]


def draw_map(x, y, w, h):
    fill_rect(x, y, w, h, (214, 228, 238))
    for cont in CONTINENTS:
        pts = [(x + int(px * w / 300), y + int(py * h / 120))
               for px, py in cont]
        poly(pts, (120, 140, 110))
    for n, mx, my, _lab in PINS:
        px = x + int(mx * w / 300)
        py = y + int(my * h / 120)
        disc(px, py, 9, RED)
        draw_text(px - 3, py - 5, str(n), 2, PAPER)
    hline(x, y + h - 1, w, INK, 2)

# ---------------------------------------------------------------- layout

M = 28            # page margin
CW = W - 2 * M    # content width: 968


def rule(y, c=INK, t=2):
    hline(M, y, CW, c, t)


def build():
    fill_rect(0, 0, W, H, PAPER)

    # ---- top bar
    draw_text(M, 14, "THE WORLD IN ONE PAGE", 2, INK)
    r = "NO. 331"
    draw_text(W - M - text_w(r, 2), 14, r, 2, INK)
    hline(M, 36, CW, INK, 2)

    # ---- masthead + date
    text_cx(W // 2, 44, "THE WORLD TODAY", 10, INK)
    hline(M, 120, CW, RED, 4)
    text_cx(W // 2, 130, "FRIDAY 27 NOVEMBER 2026", 5, RED)
    hline(M, 171, CW, INK, 3)

    # ---- LEAD 1: Kuwait drone strike
    kicker(M, 182, "1 - KUWAIT - DRONE STRIKE")
    draw_text(M, 202, "DRONE STRIKE KILLS", 5, INK)
    draw_text(M, 248, "2 ITALIANS IN KUWAIT", 5, INK)
    para(M, 300,
         "Iran denies it launched the drone that hit Kuwait, killing "
         "two Italian workers. Kuwait calls it an attack on its soil. "
         "(NYT - BBC - NDTV)",
         2, 620, INK)
    draw_drone_panel(660, 182, 336, 188)
    rule(378)

    # ---- LEADS 2 + 3
    # Lead 2: Trump to Putin
    x2 = M
    kicker(x2, 388, "2 - USA - TRUMP TO PUTIN")
    draw_text(x2, 408, "TRUMP TO PUTIN:", 3, INK)
    draw_text(x2, 435, "PULL BACK, END", 3, INK)
    draw_text(x2, 462, "THE AGGRESSION", 3, INK)
    draw_flags_panel(x2, 494, 464, 46)
    para(x2, 546, "Trump urges Putin to end the war. Also: 'fake' GDP probe.",
         2, 464, INK)
    # Lead 3: New Zealand decides
    x3 = 532
    kicker(x3, 388, "3 - NEW ZEALAND DECIDES")
    draw_text(x3, 408, "FINAL COUNT DUE", 3, INK)
    draw_text(x3, 435, "TODAY - 67 OF 131", 3, INK)
    draw_text(x3, 462, "HANGS ON SPECIALS", 3, INK)
    draw_ballot_panel(x3, 494, 464, 46)
    para(x3, 546, "400,000 special votes could force a deal with the "
         "Opportunity Party.", 2, 464, INK)
    rule(586)

    # ---- THE DAY IN NUMBERS
    fill_rect(M, 594, CW, 66, (246, 232, 224))
    hline(M, 594, CW, RED, 2)
    hline(M, 658, CW, RED, 2)
    nums = [("2", "KUWAIT DEAD"), ("45", "EURO LOAN"),
            ("67", "NZ SEATS"), ("400K", "SPEC VOTES"),
            ("100", "MACY PARADE"), ("12K", "EBOLA CASES")]
    slot = CW // 6
    for i, (n, lab) in enumerate(nums):
        cx = M + i * slot + slot // 2
        text_cx(cx, 600, n, 5, RED)
        text_cx(cx, 640, lab, 2, INK)
    rule(666)

    # ---- GRID: six more stories
    grid = [
        ("GAZA", "HAMAS WEIGHS", "RESPONSE", "ISRAEL KILLS 10", draw_gaza),
        ("USA", "BLACK FRIDAY", "AFTER STORM", "500,000 IN DARK", draw_storm),
        ("BRUSSELS", "EU SPLIT ON", "45BN LOAN", "BELGIUM OBJECTS", draw_eu),
        ("SAUDI ARABIA", "REFINERY HIT,", "1 KILLED", "HOUTHI DRONE",
         draw_refinery),
        ("FRANCE", "DEPARDIEU TO", "STAND TRIAL", "2018 RAPE CASE",
         draw_court),
        ("USA", "MUSK: 2 SPACEX", "SHARES PER CHILD", "EVERY US CHILD",
         draw_rocket),
    ]
    for i, (kick, h1, h2, deck, art) in enumerate(grid):
        gx = M + (i % 3) * 328
        gy = 674 + (i // 3) * 84
        art(gx, gy, 64, 78)
        tx = gx + 72
        draw_text(tx, gy + 2, kick, 2, RED)
        draw_text(tx, gy + 20, h1, 2, INK)
        draw_text(tx, gy + 38, h2, 2, INK)
        draw_text(tx, gy + 58, deck, 2, GREY)
    rule(842)

    # ---- ALSO + MAP
    draw_text(M, 850, "ALSO IN THE WORLD", 2, RED)
    also = ["VIETNAM: US TRADE RACE", "BBC APPEALS TRUMP CASE",
            "BATUMI GAME HALTED", "STEELERS V BRONCOS",
            "MECCA ALLIANCE MEETS", "RAMAPHOSA WINS IN COURT",
            "SOORYAVANSHI 204* OFF 53", "EBOLA PASSES 12,000",
            "IBIZA TANKER SINKS", "CHESS: GAME 3 DRAW"]
    for i, item in enumerate(also):
        ax = M + (i % 2) * 300
        ay = 872 + (i // 2) * 18
        fill_rect(ax, ay + 2, 8, 8, RED)
        draw_text(ax + 14, ay, item, 2, INK)
    draw_text(648, 850, "THE DAY ON THE MAP", 2, RED)
    draw_map(648, 868, 348, 102)

    # ---- footer: date check + left out + sources
    draw_text(M, 972, "DATE CHECK: EVERY STORY ABOVE WAS FIRST REPORTED "
              "FRIDAY 27 NOVEMBER 2026.", 2, INK)
    draw_text(M, 990, "LEFT OUT: BANGKOK FIRE (26 NOV) - HORMUZ HITS "
              "(21-22 NOV) - GAZA STALL (24 NOV)", 2, GREY)
    draw_text(M, 1008, "CAIRO FIRE (25 NOV) - SHENZHOU-24 (26 NOV) - "
              "SOURCES: NYT, BBC, REUTERS, NDTV.", 2, GREY)


def main():
    build()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out, exist_ok=True)
    n = write_png(os.path.join(out, "entry.png"))
    print("wrote entry.png: %d bytes" % n)


if __name__ == "__main__":
    main()
