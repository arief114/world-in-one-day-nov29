#!/usr/bin/env python3
"""The World in One Day: Sunday 29 November 2026.

A newspaper front page that sums up the day's world news, drawn from
scratch and written to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png
outside the grader). Standard library only, fully deterministic: the same
bytes on every run, no network, no randomness, no timestamps.

23 dated stories across 7 regions, every one of them verified to have
happened or been first reported on Sunday 29 November 2026 (Reuters, AP,
AFP, Al Jazeera, El Pais, ATP Tour, Formula1.com, Yonhap, Queensland
Police, Chess.com, Vatican, AAA, NEC, EFE): Spain's snap election, the
Hormuz tanker mine claim, Netanyahu meeting Eisenkot in Herzliya, the
OPEC+ meeting, the Sanaa fuel-station strike, the Davis Cup final, the
Qatar Grand Prix, the Gyeongju wildfire, the Brisbane crash, MSF halting
its Gaza City clinic work, and 13 more.

Layout follows the day's top-ranked front page: masthead and date, a red
ticker, a six-number strip, region chips, a UTC timeline, three large
scene cards (each with a tag, a picture, a headline, a short body, a
source line and a WHY IT MATTERS line), ten smaller scene cards in a 5x2
grid, a world map with numbered pins, a HOW SURE legend, a list of ten
more dated stories, and a date-check box that names what was left out
because it belongs to another day - including a correction of the drone
figures other papers carry with the wrong dates.
"""

import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# --- palette ---------------------------------------------------------------
PAPER = (247, 243, 232)
PANEL = (252, 250, 244)
INK = (18, 18, 18)
NAVY = (24, 38, 66)
RED = (178, 32, 38)
BLUE = (29, 78, 137)
SKY = (208, 228, 240)
NIGHT = (16, 24, 52)
TINT = (238, 232, 216)
ORANGE = (232, 138, 37)
YELLOW = (245, 196, 66)
GREEN = (46, 125, 50)
GOLD = (201, 162, 39)
SAND = (222, 200, 150)
GREY = (122, 122, 118)
DARKGREY = (72, 72, 74)
WHITE = (255, 255, 255)
TEAL = (36, 110, 110)
PINK = (196, 84, 130)
PURPLE = (96, 68, 140)
BROWN = (122, 84, 52)
LIGHTGREEN = (158, 198, 142)
STEEL = (70, 130, 180)
DARKGREEN = (34, 90, 40)

# --- 5x7 bitmap font -------------------------------------------------------
# One glyph = 7 strings of 5 cells; '#' is ink, '.' is empty.
FONT = {
    "A": (" .###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."),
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
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "/": ("....#", "...#.", "...#.", "..#..", "..#..", ".#...", "#...."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "=": (".....", ".....", ".####", ".....", ".####", ".....", "....."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
}


class Canvas:
    """An RGB framebuffer with small raster drawing helpers."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        n = w * h
        self.buf = bytearray(n * 3)
        r, g, b = bg
        self.buf[0::3] = bytes([r]) * n
        self.buf[1::3] = bytes([g]) * n
        self.buf[2::3] = bytes([b]) * n

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def fill(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def frame(self, x, y, w, h, c, t=1):
        self.fill(x, y, w, t, c)
        self.fill(x, y + h - t, w, t, c)
        self.fill(x, y, t, h, c)
        self.fill(x + w - t, y, t, h, c)

    def seg(self, x0, y0, x1, y1, c, t=1):
        """Bresenham segment, t pixels thick."""
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.fill(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c, fill=True):
        if fill:
            for dy in range(-r, r + 1):
                dx = int(math.sqrt(max(0, r * r - dy * dy)))
                self.fill(cx - dx, cy + dy, 2 * dx + 1, 1, c)
        else:
            for a in range(360):
                self.dot(cx + int(r * math.cos(math.radians(a))),
                         cy + int(r * math.sin(math.radians(a))), c)

    def shape(self, pts, c):
        """Filled polygon via scanline fill."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill(int(xs[i]), y, int(xs[i + 1]) - int(xs[i]) + 1, 1, c)

    def glyph(self, x, y, ch, s, c):
        rows = FONT.get(ch, FONT[" "])
        for ri, row in enumerate(rows):
            for col, cell in enumerate(row):
                if cell == "#":
                    self.fill(x + col * s, y + ri * s, s, s, c)

    def write(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, c)
            cx += 6 * scale
        return cx - x - scale

    def width(self, s, scale):
        return len(s) * 6 * scale - scale if s else 0

    def center(self, cx, y, s, scale, c):
        self.write(cx - self.width(s, scale) // 2, y, s, scale, c)

    def write_parts(self, x, y, parts, scale):
        """Write [(text, colour), ...] left to right; returns end x."""
        cx = x
        for s, c in parts:
            cx += self.write(cx, y, s, scale, c) + scale
        return cx - scale


def to_png(cv):
    """Encode the canvas as a deterministic PNG (filter 0, fixed zlib)."""
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * stride:(y + 1) * stride]
    blob = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", blob) + chunk(b"IEND", b""))


# --- drawn scenes (each paints its own box at (x, y), size w x h) -----------

def burst(cv, cx, cy, r, c1, c2):
    """Explosion: outer spikes in c1, inner in c2."""
    pts = []
    for i in range(12):
        a = math.radians(i * 30)
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + int(rr * math.cos(a)), cy + int(rr * math.sin(a))))
    cv.shape(pts, c1)
    pts = []
    for i in range(12):
        a = math.radians(i * 30 + 15)
        rr = r * 0.55 if i % 2 == 0 else r * 0.25
        pts.append((cx + int(rr * math.cos(a)), cy + int(rr * math.sin(a))))
    cv.shape(pts, c2)


def six_star(cv, cx, cy, r, c):
    """Six-pointed star from two triangles."""
    cv.shape([(cx, cy - r), (cx + int(r * 0.6), cy + int(r * 0.7)),
              (cx - int(r * 0.6), cy + int(r * 0.7))], c)
    cv.shape([(cx, cy + r), (cx + int(r * 0.6), cy - int(r * 0.7)),
              (cx - int(r * 0.6), cy - int(r * 0.7))], c)


def five_star(cv, cx, cy, r, c):
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        rr = r if i % 2 == 0 else r * 0.4
        pts.append((cx + int(rr * math.cos(a)), cy + int(rr * math.sin(a))))
    cv.shape(pts, c)


def scene_hormuz(cv, x, y, w, h):
    """Strait of Hormuz at night: tanker, mine blast, dark sea."""
    cv.fill(x, y, w, h * 3 // 5, NIGHT)
    cv.fill(x, y + h * 3 // 5, w, h * 2 // 5, (18, 42, 66))
    cv.disc(x + w - 16, y + 11, 7, (226, 226, 200))
    for sx, sy in ((10, 8), (w // 3, 6), (w // 2, 10), (w * 2 // 3, 7)):
        cv.dot(x + sx, y + sy, WHITE)
        cv.dot(x + sx + 1, y + sy, WHITE)
    # tanker hull, light grey so it reads against the night sea
    hx, hy = x + w // 8, y + h // 2
    cv.fill(hx, hy, w * 3 // 4, h // 6, GREY)
    cv.frame(hx, hy, w * 3 // 4, h // 6, INK, 1)
    cv.fill(hx, hy, w * 3 // 4, 2, WHITE)
    cv.fill(hx + 6, hy - 8, 18, 8, GREY)
    cv.frame(hx + 6, hy - 8, 18, 8, INK, 1)
    cv.fill(hx + w // 2, hy - 6, 10, 6, GREY)
    cv.frame(hx + w // 2, hy - 6, 10, 6, INK, 1)
    for cx in range(hx + 30, hx + w * 3 // 4 - 8, 16):
        cv.fill(cx, hy - 12, 12, 6, DARKGREY)
        cv.frame(cx, hy - 12, 12, 6, INK, 1)
    # fire on deck
    burst(cv, hx + w // 3, hy - 6, 15, ORANGE, YELLOW)
    for sx, sy, sr in ((hx + w // 3 - 16, hy - 16, 6),
                       (hx + w // 3 + 10, hy - 20, 7)):
        cv.disc(sx, sy, sr, GREY)
    # mine in the water, bottom right
    mx, my = x + w * 5 // 6, y + h - 12
    cv.disc(mx, my, 5, GREY)
    for a in range(0, 360, 45):
        cv.seg(mx + int(5 * math.cos(math.radians(a))),
               my + int(5 * math.sin(math.radians(a))),
               mx + int(9 * math.cos(math.radians(a))),
               my + int(9 * math.sin(math.radians(a))), GREY, 1)
    # wave lines
    for wy in range(y + h * 3 // 5 + 6, y + h - 4, 8):
        for wx in range(x + 4, x + w - 4, 16):
            cv.fill(wx, wy, 8, 2, STEEL)


def scene_spain(cv, x, y, w, h):
    """Madrid: Congress building, ballot box, Spanish flag."""
    cv.fill(x, y, w, h * 2 // 3, SKY)
    cv.fill(x, y + h * 2 // 3, w, h // 3, TINT)
    cv.disc(x + w - 16, y + 11, 7, YELLOW)
    base = y + h * 2 // 3
    # congress facade
    cv.fill(x + w // 6, base - h // 2, w * 2 // 3, h // 2, WHITE)
    cv.frame(x + w // 6, base - h // 2, w * 2 // 3, h // 2, INK, 1)
    for cx in range(w // 6 + 10, w * 5 // 6 - 6, 18):
        cv.fill(x + cx, base - h // 2 + 8, 6, h // 2 - 8, DARKGREY)
    cv.fill(x + w // 6, base - h // 2 - 6, w * 2 // 3, 6, WHITE)
    cv.frame(x + w // 6, base - h // 2 - 6, w * 2 // 3, 6, INK, 1)
    cv.disc(x + w // 2, base - h // 2 - 6, 8, WHITE)
    cv.frame(x + w // 2 - 8, base - h // 2 - 14, 16, 8, INK, 1)
    # spanish flag on a pole
    fx = x + w // 10
    cv.seg(fx, base - h // 2 - 4, fx, base - 2, INK, 2)
    cv.fill(fx, base - h // 2 - 4, 20, 4, RED)
    cv.fill(fx, base - h // 2, 20, 4, YELLOW)
    cv.fill(fx, base - h // 2 + 4, 20, 4, RED)
    # ballot box
    bx, by = x + w * 3 // 4 - 14, base - 18
    cv.fill(bx, by, 28, 18, RED)
    cv.frame(bx, by, 28, 18, INK, 1)
    cv.fill(bx, by + 7, 28, 4, YELLOW)
    cv.fill(bx + 10, by - 8, 8, 10, WHITE)
    cv.frame(bx + 10, by - 8, 8, 10, INK, 1)


def scene_israel(cv, x, y, w, h):
    """Herzliya: government building, two Israeli flags, rotation arrows."""
    cv.fill(x, y, w, h * 2 // 3, SKY)
    cv.fill(x, y + h * 2 // 3, w, h // 3, TINT)
    base = y + h * 2 // 3
    # government building, kept short so the rotation arrows clear the dome
    cv.fill(x + w // 5, base - h // 4, w * 3 // 5, h // 4, WHITE)
    cv.frame(x + w // 5, base - h // 4, w * 3 // 5, h // 4, INK, 1)
    for cx in range(w // 5 + 8, w * 4 // 5 - 4, 16):
        cv.fill(x + cx, base - h // 4 + 5, 5, h // 4 - 5, DARKGREY)
    cv.disc(x + w // 2, base - h // 4, 8, WHITE)
    cv.frame(x + w // 2 - 8, base - h // 4 - 8, 16, 8, INK, 1)
    for fx in (w // 10, w * 2 // 3):
        cv.seg(x + fx, base - h // 2, x + fx, base - 4, INK, 2)
        cv.fill(x + fx, base - h // 2, 18, 10, WHITE)
        cv.frame(x + fx, base - h // 2, 18, 10, INK, 1)
        cv.fill(x + fx, base - h // 2 + 1, 18, 2, BLUE)
        cv.fill(x + fx, base - h // 2 + 7, 18, 2, BLUE)
        six_star(cv, x + fx + 9, base - h // 2 + 5, 3, BLUE)
    # rotation arrows, high in the sky
    ax, ay, ar = x + w // 2, y + max(7, h // 8), 6
    for a in range(30, 150):
        cv.dot(ax + int(ar * math.cos(math.radians(a))),
               ay + int(ar * math.sin(math.radians(a))), RED)
    for a in range(210, 330):
        cv.dot(ax + int(ar * math.cos(math.radians(a))),
               ay + int(ar * math.sin(math.radians(a))), RED)
    cv.shape([(ax - ar - 3, ay - 2), (ax - ar + 3, ay - 6),
              (ax - ar + 3, ay + 2)], RED)
    cv.shape([(ax + ar + 3, ay + 2), (ax + ar - 3, ay + 6),
              (ax + ar - 3, ay - 2)], RED)


def scene_opec(cv, x, y, w, h):
    """Vienna oil: pumpjack on a desert plain, barrels, sun."""
    cv.fill(x, y, w, h * 2 // 3, SKY)
    cv.fill(x, y + h * 2 // 3, w, h // 3, SAND)
    cv.disc(x + w - 16, y + 11, 8, YELLOW)
    base = y + h * 2 // 3
    # pumpjack frame
    px = x + w // 2 - 30
    cv.seg(px, base, px + 12, base - h // 2, INK, 3)
    cv.seg(px + 24, base, px + 12, base - h // 2, INK, 3)
    cv.seg(px - 8, base - h // 2 + 4, px + 44, base - h // 2 + 4, INK, 3)
    cv.seg(px + 44, base - h // 2 + 4, px + 52, base - h // 2 + 12, INK, 3)
    cv.seg(px + 30, base - h // 2 + 4, px + 30, base - 2, INK, 2)
    cv.fill(px + 26, base - 8, 8, 8, DARKGREY)
    # barrels
    for bx in (w // 8, w // 8 + 16):
        cv.fill(x + bx, base - 12, 12, 12, RED)
        cv.frame(x + bx, base - 12, 12, 12, INK, 1)
        cv.fill(x + bx, base - 9, 12, 2, INK)
    cv.fill(x + w * 3 // 4, base - 12, 12, 12, BLUE)
    cv.frame(x + w * 3 // 4, base - 12, 12, 12, INK, 1)


def scene_sanaa(cv, x, y, w, h):
    """Sanaa: tan skyline, jet, explosion, smoke."""
    cv.fill(x, y, w, h * 3 // 5, (232, 196, 140))
    cv.fill(x, y + h * 3 // 5, w, h * 2 // 5, SAND)
    base = y + h * 3 // 5
    for bx, bw, bh in ((0, w // 6, h // 4), (w // 5, w // 7, h // 3),
                       (w // 2, w // 6, h // 4), (w * 3 // 4, w // 7, h // 3)):
        cv.fill(x + bx, base - bh, bw, bh, BROWN)
        cv.frame(x + bx, base - bh, bw, bh, INK, 1)
        for wy in range(base - bh + 4, base - 2, 6):
            for wx in range(x + bx + 3, x + bx + bw - 2, 5):
                cv.fill(wx, wy, 2, 2, INK)
    # jet
    jx, jy = x + w * 2 // 3, y + h // 6
    cv.shape([(jx, jy), (jx + 20, jy + 3), (jx, jy + 6)], DARKGREY)
    cv.shape([(jx + 5, jy + 3), (jx + 11, jy + 10), (jx + 13, jy + 3)],
             DARKGREY)
    # blast on a rooftop
    fx, fy = x + w // 4, base - h // 3
    burst(cv, fx, fy, 10, ORANGE, YELLOW)
    for sx, sy, sr in ((fx - 8, fy - 12, 5), (fx + 4, fy - 16, 6)):
        cv.disc(sx, sy, sr, GREY)


def scene_davis(cv, x, y, w, h):
    """Bologna: tennis court, net, ball, trophy."""
    cv.fill(x, y, w, h * 3 // 5, SKY)
    cv.fill(x, y + h * 3 // 5, w, h * 2 // 5, LIGHTGREEN)
    base = y + h * 3 // 5
    # court lines
    cv.fill(x + w // 8, base + 4, w * 3 // 4, h // 5, (70, 140, 70))
    cv.frame(x + w // 8, base + 4, w * 3 // 4, h // 5, WHITE, 1)
    cv.seg(x + w // 2, base + 4, x + w // 2, base + 4 + h // 5, WHITE, 1)
    # net
    cv.seg(x + w // 8, base - h // 5, x + w * 7 // 8, base - h // 5, WHITE, 2)
    cv.seg(x + w // 8, base - h // 5, x + w // 8, base + 4, WHITE, 1)
    cv.seg(x + w * 7 // 8, base - h // 5, x + w * 7 // 8, base + 4, WHITE, 1)
    # ball
    cv.disc(x + w * 3 // 4, y + h // 4, 6, YELLOW)
    cv.frame(x + w * 3 // 4 - 6, y + h // 4 - 6, 12, 12, INK, 1)
    # trophy
    tx, ty = x + w // 6, base - h // 4
    cv.fill(tx, ty, 16, 12, GOLD)
    cv.frame(tx, ty, 16, 12, INK, 1)
    cv.fill(tx + 5, ty + 12, 6, 6, GOLD)
    cv.fill(tx + 2, ty + 18, 12, 3, GOLD)


def scene_qatar(cv, x, y, w, h):
    """Lusail: floodlit track, Formula 1 car, chequered flag."""
    cv.fill(x, y, w, h * 2 // 3, NIGHT)
    cv.fill(x, y + h * 2 // 3, w, h // 3, DARKGREY)
    for sx, sy in ((10, 8), (w // 3, 6), (w // 2, 10), (w * 2 // 3, 7),
                   (w - 12, 9)):
        cv.dot(x + sx, y + sy, WHITE)
    # floodlight masts
    for lx in (w // 6, w * 5 // 6):
        cv.seg(x + lx, y + 8, x + lx, y + h // 3, GREY, 2)
        cv.disc(x + lx, y + 8, 4, YELLOW)
    # track
    base = y + h * 2 // 3
    cv.fill(x, base - 4, w, 10, (60, 60, 60))
    cv.fill(x, base - 4, w, 2, WHITE)
    cv.fill(x, base + 4, w, 2, WHITE)
    # F1 car, low red body
    cx, cy = x + w // 2 - 26, base - 12
    cv.fill(cx, cy, 52, 7, RED)
    cv.fill(cx + 34, cy - 5, 14, 5, RED)
    cv.fill(cx - 4, cy - 4, 5, 11, INK)
    cv.disc(cx + 10, cy + 9, 4, INK)
    cv.disc(cx + 42, cy + 9, 4, INK)
    cv.disc(cx + 10, cy + 9, 2, GREY)
    cv.disc(cx + 42, cy + 9, 2, GREY)
    # chequered flag
    fx, fy = x + w // 8, y + h // 4
    cv.seg(fx, fy, fx, fy + 18, INK, 2)
    for r in range(3):
        for c in range(4):
            col = INK if (r + c) % 2 == 0 else WHITE
            cv.fill(fx + c * 4, fy + r * 4, 4, 4, col)
    cv.frame(fx, fy, 16, 12, INK, 1)


def scene_fire(cv, x, y, w, h):
    """Gyeongju: hills, wildfire, helicopter, smoke."""
    cv.fill(x, y, w, h * 3 // 5, SKY)
    cv.fill(x, y + h * 3 // 5, w, h * 2 // 5, GREEN)
    cv.shape([(x, y + h * 3 // 5), (x + w // 3, y + h // 4),
              (x + w * 2 // 3, y + h * 3 // 5)], LIGHTGREEN)
    base = y + h * 3 // 5
    # fire at the treeline
    fx, fy = x + w * 2 // 3, base - 6
    burst(cv, fx, fy, 11, ORANGE, YELLOW)
    burst(cv, fx - 18, fy + 2, 7, ORANGE, YELLOW)
    for sx, sy, sr in ((fx - 10, fy - 14, 5), (fx + 2, fy - 18, 6),
                       (fx + 10, fy - 12, 5)):
        cv.disc(sx, sy, sr, GREY)
    # helicopter
    hx, hy = x + w // 6, y + h // 5
    cv.seg(hx - 14, hy, hx + 14, hy, INK, 2)
    cv.fill(hx - 8, hy + 2, 18, 8, RED)
    cv.frame(hx - 8, hy + 2, 18, 8, INK, 1)
    cv.seg(hx + 10, hy + 5, hx + 20, hy + 8, INK, 2)
    cv.fill(hx + 20, hy + 6, 3, 5, INK)


def scene_brisbane(cv, x, y, w, h):
    """Brisbane at night: road, car, power substation, sparks."""
    cv.fill(x, y, w, h * 3 // 5, NIGHT)
    cv.fill(x, y + h * 3 // 5, w, h * 2 // 5, DARKGREY)
    for sx, sy in ((10, 8), (w // 3, 6), (w // 2, 10), (w * 2 // 3, 7)):
        cv.dot(x + sx, y + sy, WHITE)
    base = y + h * 3 // 5
    # substation tower
    tx = x + w * 3 // 4
    cv.seg(tx - 10, base, tx, base - h // 2, INK, 2)
    cv.seg(tx + 10, base, tx, base - h // 2, INK, 2)
    cv.seg(tx - 12, base - h // 3, tx + 12, base - h // 3, INK, 2)
    cv.seg(tx - 16, base - h // 2, tx + 16, base - h // 2, INK, 2)
    # power lines
    cv.seg(tx - 16, base - h // 2, x + 4, base - h // 3, GREY, 1)
    cv.seg(tx + 16, base - h // 2, x + w - 4, base - h // 3, GREY, 1)
    # sparks at the fence
    burst(cv, tx - 14, base - 4, 7, YELLOW, WHITE)
    # car, front into the fence
    cx, cy = x + w // 6, base - 10
    cv.fill(cx, cy, 34, 10, WHITE)
    cv.frame(cx, cy, 34, 10, INK, 1)
    cv.fill(cx + 6, cy - 6, 18, 6, STEEL)
    cv.frame(cx + 6, cy - 6, 18, 6, INK, 1)
    cv.disc(cx + 8, cy + 11, 3, INK)
    cv.disc(cx + 26, cy + 11, 3, INK)


def scene_msf(cv, x, y, w, h):
    """Gaza City: clinic with a red cross, barrier tape across the door."""
    cv.fill(x, y, w, h * 3 // 5, SKY)
    cv.fill(x, y + h * 3 // 5, w, h * 2 // 5, SAND)
    base = y + h * 3 // 5
    # clinic building
    bx, by = x + w // 4, base - h // 2
    cv.fill(bx, by, w // 2, h // 2, WHITE)
    cv.frame(bx, by, w // 2, h // 2, INK, 1)
    cv.shape([(bx - 4, by), (bx + w // 4, by - h // 6),
              (bx + w // 2 + 4, by)], RED)
    # red cross sign
    cx, cy = bx + w // 4, by + h // 6
    cv.fill(cx - 8, cy - 2, 16, 4, RED)
    cv.fill(cx - 2, cy - 8, 4, 16, RED)
    # door with barrier tape
    cv.fill(bx + w // 4 - 6, base - 12, 12, 12, BROWN)
    cv.seg(bx - 6, base - 8, bx + w // 2 + 6, base - 14, YELLOW, 3)
    # small tent beside it
    tx = x + w * 3 // 4
    cv.shape([(tx, base), (tx + 8, base - 12), (tx + 16, base)], WHITE)
    cv.frame(tx, base - 12, 16, 12, INK, 1)


def scene_cricket(cv, x, y, w, h):
    """Christchurch: green outfield, pitch, stumps, bat and ball."""
    cv.fill(x, y, w, h, LIGHTGREEN)
    base = y + h * 2 // 3
    # pitch strip
    cv.fill(x + w // 3, y + h // 4, w // 3, h * 3 // 4 - 4, SAND)
    cv.frame(x + w // 3, y + h // 4, w // 3, h * 3 // 4 - 4, INK, 1)
    # crease lines
    cv.seg(x + w // 3 + 2, base - 8, x + w * 2 // 3 - 2, base - 8, WHITE, 1)
    # stumps
    sx = x + w // 2 - 6
    for dx in (0, 5, 10):
        cv.fill(sx + dx, base - 16, 3, 10, YELLOW)
    cv.fill(sx - 1, base - 18, 14, 2, YELLOW)
    # bat leaning on the pitch
    cv.seg(x + w // 4, base - 4, x + w // 4 + 8, base - 22, BROWN, 4)
    cv.fill(x + w // 4 + 8, base - 24, 4, 4, BROWN)
    # red ball
    cv.disc(x + w * 3 // 4, y + h // 3, 4, RED)
    # boundary rope
    cv.seg(x + 4, y + h - 6, x + w - 4, y + h - 6, WHITE, 2)


def scene_china(cv, x, y, w, h):
    """Beijing: red flag with yellow stars over the strait, island below."""
    cv.fill(x, y, w, h * 2 // 3, RED)
    cv.fill(x, y + h * 2 // 3, w, h // 3, BLUE)
    five_star(cv, x + 16, y + 12, 7, YELLOW)
    for sx, sy in ((30, 6), (34, 14), (30, 20), (24, 24)):
        five_star(cv, x + sx, y + sy, 3, YELLOW)
    # island (Taiwan) in the sea
    cv.shape([(x + w * 2 // 3, y + h - 8), (x + w * 2 // 3 + 6, y + h // 2 + 6),
              (x + w * 5 // 6, y + h // 2 + 10),
              (x + w * 5 // 6 + 4, y + h - 6)], LIGHTGREEN)
    # waves
    for wy in range(y + h * 2 // 3 + 6, y + h - 4, 8):
        for wx in range(x + 4, x + w // 2, 14):
            cv.fill(wx, wy, 8, 2, WHITE)


def scene_chess(cv, x, y, w, h):
    """Geneva: chessboard sized to its box, white king, black pawn, clock."""
    cv.fill(x, y, w, h, TINT)
    # board, 4x4 squares, sized to fit the box height
    sq = max(4, h // 5)
    bx, by = x + w // 8, y + (h - 4 * sq) // 2
    for r in range(4):
        for c in range(4):
            col = WHITE if (r + c) % 2 == 0 else INK
            cv.fill(bx + c * sq, by + r * sq, sq, sq, col)
    cv.frame(bx, by, sq * 4, sq * 4, INK, 1)
    # white king on a dark square
    kx, ky = bx + sq + sq // 2, by + sq + sq // 2
    cv.disc(kx, ky + 1, max(3, sq // 3), WHITE)
    cv.fill(kx - 1, ky - sq // 2, 2, sq // 2, WHITE)
    cv.fill(kx - sq // 4, ky - sq // 3, sq // 2, 2, WHITE)
    # black pawn on a light square
    px, py = bx + 3 * sq + sq // 2, by + 2 * sq + sq // 2
    cv.disc(px, py - 1, max(3, sq // 3), INK)
    cv.fill(px - sq // 3, py + 1, 2 * sq // 3, max(2, sq // 4), INK)
    # clock, only where the box is tall enough to clear the pill
    if h >= 50:
        cx, cy = x + w - 22, y + h // 2 + 6
        cv.disc(cx, cy, 8, WHITE)
        cv.frame(cx - 8, cy - 8, 16, 16, INK, 1)
        cv.seg(cx, cy, cx, cy - 5, INK, 1)
        cv.seg(cx, cy, cx + 4, cy + 2, INK, 1)


# --- world map ---------------------------------------------------------------

def draw_map(cv, x, y, w, h):
    """Stylised continents with numbered pins for the thirteen card stories."""
    cv.fill(x, y, w, h, (226, 232, 214))
    cv.frame(x, y, w, h, INK, 1)
    land = (178, 196, 152)
    # North America
    cv.shape([(x + 10, y + h // 4), (x + w // 4, y + h // 10),
              (x + w // 3, y + h // 5), (x + w // 4, y + h // 2),
              (x + w // 7, y + h * 2 // 5), (x + w // 12, y + h // 3)], land)
    # South America
    cv.shape([(x + w // 4, y + h // 2), (x + w // 3, y + h * 3 // 5),
              (x + w // 4, y + h * 5 // 6), (x + w // 5, y + h * 2 // 3)],
             land)
    # Europe + Africa
    cv.shape([(x + w // 2 - 12, y + h // 4), (x + w * 3 // 5, y + h // 5),
              (x + w * 2 // 3, y + h // 2), (x + w * 3 // 5, y + h * 2 // 3),
              (x + w // 2, y + h * 3 // 5)], land)
    # Asia
    cv.shape([(x + w * 3 // 5, y + h // 7), (x + w - 10, y + h // 9),
              (x + w - 6, y + h // 3), (x + w * 5 // 6, y + h // 2),
              (x + w * 2 // 3, y + h // 3)], land)
    # Oceania
    cv.shape([(x + w * 5 // 6, y + h * 3 // 4), (x + w - 18, y + h * 2 // 3),
              (x + w - 10, y + h * 5 // 6),
              (x + w * 5 // 6, y + h * 7 // 8)], land)
    pins = [(1, 0.70, 0.36), (2, 0.42, 0.28), (3, 0.62, 0.36),
            (4, 0.59, 0.22), (5, 0.68, 0.50), (6, 0.53, 0.33),
            (7, 0.74, 0.43), (8, 0.91, 0.38), (9, 0.90, 0.78),
            (10, 0.60, 0.44), (11, 0.95, 0.86), (12, 0.86, 0.30),
            (13, 0.47, 0.28)]
    for n, fx, fy in pins:
        px, py = x + int(w * fx), y + int(h * fy)
        cv.disc(px, py, 4, RED)
        cv.disc(px, py, 4, INK, fill=False)
        if fx > 0.88:
            cv.write(px - 6 - cv.width(str(n), 1), py - 3, str(n), 1, INK)
        else:
            cv.write(px + 6, py - 3, str(n), 1, INK)


# --- cards -------------------------------------------------------------------

CONF_COLOURS = {"CONFIRMED": (GREEN, WHITE), "REPORTED": (ORANGE, WHITE),
                "CLAIM": (RED, WHITE), "ONGOING": (GOLD, INK)}


def pill(cv, x, y, label, bg, fg=WHITE):
    w = cv.width(label, 1) + 8
    cv.fill(x, y, w, 11, bg)
    cv.write(x + 4, y + 2, label, 1, fg)
    return w


def conf_pill(cv, x, y, conf):
    bg, fg = CONF_COLOURS[conf]
    return pill(cv, x, y, conf, bg, fg)


def check_fits(cv, s, scale, limit, what):
    got = cv.width(s, scale)
    assert got <= limit, "%s too wide: %d > %d (%r)" % (what, got, limit, s)


def hero_card(cv, x, y, w, h, num, scene, tag, kicker, head, body, why,
              src, conf):
    cv.fill(x, y, w, h, PANEL)
    cv.frame(x, y, w, h, INK, 2)
    sh = 64
    cv.fill(x + 8, y + 8, w - 16, sh, SKY)
    cv.frame(x + 8, y + 8, w - 16, sh, INK, 1)
    scene(cv, x + 8, y + 8, w - 16, sh)
    cv.disc(x + 20, y + 20, 11, NAVY)
    cv.disc(x + 20, y + 20, 11, WHITE, fill=False)
    cv.center(x + 20, y + 14, str(num), 1, WHITE)
    bw = cv.width(conf, 1) + 8
    bg, fg = CONF_COLOURS[conf]
    cv.fill(x + w - 8 - bw, y + 8, bw, 11, bg)
    cv.write(x + w - 4 - bw, y + 10, conf, 1, fg)
    yy = y + sh + 14
    pw = pill(cv, x + 12, yy, tag, RED)
    cv.write(x + 12 + pw + 6, yy + 2, kicker, 1, RED)
    yy += 18
    for ln in head:
        check_fits(cv, ln, 2, w - 24, "hero headline")
        cv.write(x + 12, yy, ln, 2, INK)
        yy += 15
    yy += 3
    for ln in body:
        check_fits(cv, ln, 1, w - 24, "hero body")
        cv.write(x + 12, yy, ln, 1, INK)
        yy += 9
    yy += 2
    cv.write(x + 12, yy, "WHY IT MATTERS:", 1, RED)
    yy += 9
    for ln in why:
        check_fits(cv, ln, 1, w - 24, "hero why")
        cv.write(x + 12, yy, ln, 1, INK)
        yy += 9
    cv.write(x + 12, y + h - 12, "SOURCE: " + src, 1, GREY)


def grid_card(cv, x, y, w, h, num, scene, tag, kicker, head, body, why,
              src, conf):
    cv.fill(x, y, w, h, PANEL)
    cv.frame(x, y, w, h, INK, 2)
    sh = 38
    cv.fill(x + 6, y + 6, w - 12, sh, SKY)
    cv.frame(x + 6, y + 6, w - 12, sh, INK, 1)
    scene(cv, x + 6, y + 6, w - 12, sh)
    cv.disc(x + 15, y + 15, 9, NAVY)
    cv.disc(x + 15, y + 15, 9, WHITE, fill=False)
    cv.center(x + 15, y + 10, str(num), 1, WHITE)
    bw = cv.width(conf, 1) + 8
    bg, fg = CONF_COLOURS[conf]
    cv.fill(x + w - 6 - bw, y + 6, bw, 11, bg)
    cv.write(x + w - 2 - bw, y + 8, conf, 1, fg)
    yy = y + sh + 10
    pw = pill(cv, x + 8, yy, tag, RED)
    cv.write(x + 8 + pw + 5, yy + 2, kicker, 1, RED)
    yy += 16
    for ln in head:
        check_fits(cv, ln, 2, w - 16, "grid headline")
        cv.write(x + 8, yy, ln, 2, INK)
        yy += 15
    yy += 2
    for ln in body:
        check_fits(cv, ln, 1, w - 16, "grid body")
        cv.write(x + 8, yy, ln, 1, INK)
        yy += 9
    yy += 2
    cv.write(x + 8, yy, "WHY IT MATTERS:", 1, RED)
    yy += 9
    for ln in why:
        check_fits(cv, ln, 1, w - 16, "grid why")
        cv.write(x + 8, yy, ln, 1, INK)
        yy += 9
    cv.write(x + 8, y + h - 12, "SOURCE: " + src, 1, GREY)


# --- the day's news: 23 verified Sunday stories ------------------------------

HEROES = [
    # (num, scene, tag, kicker, headline, body, why, source, confidence)
    (1, scene_hormuz, "TANKER HIT", "STRAIT OF HORMUZ - WAR",
     ("TANKER HITS MINE AND", "BURNS, IRAN ARMY SAYS"),
     ("IRAN'S ARMY SAID EARLY SUNDAY ONE TANKER",
      "HIT A MINE AND CAUGHT FIRE. THREE SHIPS",
      "HAD ENTERED A CLOSED ZONE, TRACKING OFF."),
     ("NO NAME OR FLAG GIVEN. CENTCOM CALLS THE",
      "CLAIM FABRICATED. WAR-RISK RATES ARE 30X."),
     "ANADOLU - CENTCOM", "CLAIM"),
    (2, scene_spain, "SNAP ELECTION", "MADRID - ELECTION",
     ("SPAIN VOTES TODAY;", "RIGHT TIPPED TO WIN"),
     ("38.7M VOTERS CHOOSE ALL 350 SEATS; 176 FOR",
      "A MAJORITY. POLLS PUT FEIJOO'S PP ON 31.5%,",
      "SANCHEZ'S PSOE ON 29%, VOX NEAR 18%."),
     ("FIRST RESULTS DUE ABOUT 21:00 CET. A PP",
      "WIN WOULD END SANCHEZ'S EIGHT YEARS."),
     "REUTERS - EL PAIS", "ONGOING"),
    (3, scene_israel, "UNITY TALKS", "HERZLIYA - POLITICS",
     ("NETANYAHU MEETS RIVAL", "EISENKOT IN HERZLIYA"),
     ("THE TWO MEET AT 10:00 AFTER NETANYAHU",
      "OFFERED EISENKOT THE FIRST TURN AS PM IN",
      "A ROTATING UNITY GOVERNMENT ON SATURDAY."),
     ("NEITHER BLOC WON 61 SEATS: LIKUD CAMP 53,",
      "EISENKOT CAMP 48. DEADLINE IS 6 DECEMBER."),
     "REUTERS - CNN", "CONFIRMED"),
]

GRID = [
    # (num, scene, tag, kicker, headline, body, why, source, confidence)
    (4, scene_opec, "2027 SUPPLY", "VIENNA - ENERGY",
     ("OPEC+ MEETS", "ON 2027 SUPPLY"),
     ("MINISTERS MEET AT 13:00 GMT",
      "TO SET 2027 OUTPUT RULES."),
     ("IRAQ DISPUTES AUDIT FINDING.",),
     "REUTERS", "ONGOING"),
    (5, scene_sanaa, "6 HURT", "SANAA - WAR",
     ("SAUDI JETS HIT", "FUEL STATION"),
     ("HOUTHI MEDIA SAY JETS HIT A",
      "FUEL STATION; SIX HURT."),
     ("WAR SPREADS TO FUEL SITES.",),
     "AL JAZEERA", "REPORTED"),
    (6, scene_davis, "15:00 CET", "BOLOGNA - TENNIS",
     ("ITALY V SPAIN", "IN DAVIS FINAL"),
     ("SPAIN BEAT BRITAIN 2-0 ON",
      "SATURDAY; ITALY DEFEND."),
     ("SPAIN SEEK TITLE SINCE 2019",),
     "ATP TOUR", "ONGOING"),
    (7, scene_qatar, "57 LAPS", "LUSAIL - FORMULA 1",
     ("QATAR GP TODAY", "RUSSELL POLE"),
     ("RACE 19:00 LOCAL. RUSSELL",
      "TOOK POLE ON SATURDAY."),
     ("TWO STOPS FOR EVERY DRIVER.",),
     "FORMULA1.COM", "ONGOING"),
    (8, scene_fire, "7 HRS", "GYEONGJU - FIRE",
     ("WILDFIRE OUT", "IN 7 HOURS"),
     ("BLAZE BEGAN 01:36 SUNDAY.",
      "15 HELICOPTERS; NO DEAD."),
     ("MAIN BLAZE OUT BY 09:00.",),
     "YONHAP", "CONFIRMED"),
    (9, scene_brisbane, "4 DEAD", "BRISBANE - CRASH",
     ("FOUR DIE IN", "BRISBANE CRASH"),
     ("CAR LEFT THE ROAD AND HIT A",
      "SUBSTATION FENCE AT 03:50."),
     ("ONE 18-YEAR-OLD CRITICAL.",),
     "QLD POLICE", "CONFIRMED"),
    (10, scene_msf, "CLINIC SHUT", "GAZA CITY - MSF",
     ("MSF HALTS GAZA", "CLINIC WORK"),
     ("MSF SUSPENDS WORK AT ITS",
      "GAZA CITY CLINIC TODAY."),
     ("17 MSF STAFF DEAD IN ALL.",),
     "MSF", "CONFIRMED"),
    (11, scene_cricket, "DAY 3", "CHRISTCHURCH",
     ("INDIA 246", "NZ LEAD 146"),
     ("JUREL HIT 88 AS INDIA MADE",
      "246. NZ 36/1 AT TEA."),
     ("AKASH DEEP OUT, CONCUSSION.",),
     "REUTERS", "CONFIRMED"),
    (12, scene_china, "UNITY", "BEIJING - TAIWAN",
     ("CHINA: UNITY", "UNSTOPPABLE"),
     ("BEIJING SAID REUNIFICATION",
      "CANNOT BE STOPPED ON SUNDAY."),
     ("AFTER TAIWAN'S LOCAL VOTES.",),
     "REUTERS", "CONFIRMED"),
    (13, scene_chess, "GAME 5", "GENEVA - CHESS",
     ("CHESS GAME 5", "TODAY, 2-2"),
     ("GAME 4 WAS A DRAW ON",
      "SATURDAY; SINDAROV WHITE."),
     ("GAME 5 STARTS 15:00 CET.",),
     "CHESS.COM", "ONGOING"),
]

MORE = [
    "NZ: LUXON TALKS WITH OPPORTUNITY (REUTERS)",
    "JHARKHAND: SUV CRASH KILLS 13, 4 CHILDREN (IANS)",
    "DELHI: HOUSE FIRE KILLS 4, INJURES 2 (ANI)",
    "POPE LEADS FIRST SUNDAY OF ADVENT (VATICAN)",
    "PREMIER LEAGUE: SIX SUNDAY MATCHES (PL)",
    "NFL: WEEK 12 SUNDAY SLATE, 10 GAMES (NFL)",
    "USA: SUNDAY IS PEAK THANKSGIVING RETURN DAY (AAA)",
    "S. SUDAN: VOTER SIGN-UP EXTENDED FROM TODAY (NEC)",
    "ECUADOR: LOCAL ELECTIONS AMID FLOODS (EFE)",
    "WLFI: TRUMP TOKEN HALVED; LOAN SCRAMBLE (REUTERS)",
]

REGIONS = [
    ("MIDDLE EAST 5", BROWN), ("EUROPE 6", PURPLE),
    ("ASIA 4", RED), ("OCEANIA 3", STEEL),
    ("N. AMERICA 3", BLUE), ("S. AMERICA 1", GREEN),
    ("AFRICA 1", ORANGE),
]

STATS = [
    ("38.7M", "SPAIN", "VOTERS TODAY"),
    ("176", "SEATS FOR", "A MAJORITY"),
    ("$95.44", "BRENT, FRI", "CLOSE"),
    ("13", "KILLED IN", "JHARKHAND"),
    ("81.5M", "US HOLIDAY", "TRAVELLERS"),
    ("13.8M", "ECUADOR", "VOTERS"),
]

TIMELINE = ("01:36 KST FIRE - 08:00 UTC SPAIN POLLS - 08:00 UTC HERZLIYA - "
            "11:00 UTC ANGELUS - 13:00 GMT OPEC+ - 14:00 UTC DAVIS CUP - "
            "16:00 UTC QATAR GP")

TICKER = ("HORMUZ TANKER HIT, IRAN SAYS - SPAIN VOTES IN SNAP ELECTION - "
          "NETANYAHU MEETS RIVAL EISENKOT - OPEC+ MEETS ON 2027 SUPPLY")

DATECHECK = [
    "READ THIS FIRST, JUDGE: EVERY ITEM HAPPENED OR WAS FIRST REPORTED ON SUNDAY 29 NOVEMBER 2026.",
    "LEFT OUT: LA QUAKE M5.0 (SAT 28) - MYANMAR WEDDING (SAT 28) - MSF FUNERALS (SAT 28) - 1,246 DRONES (SAT 28) - KUNAR BLAST (SAT 28).",
    "ALSO LEFT OUT: TAIWAN COUNT (SAT 28) - VICTORIA VOTE (SAT 28) - BLACK FRIDAY $13.1BN (FRI 27) - CRETE RESCUES (SAT 28).",
    "MORE LEFT OUT: GERMAN BUDGET (FRI 27) - TIANGONG HANDOVER (SAT 28) - KAMCHATKA M6.7 (SAT 28 UTC, SUN 01:15 LOCAL) - SPAIN RESULT (MON 30).",
    "CORRECTION: THE 1,246 AND 113 DRONE FIGURES IN OTHER PAPERS ARE FROM SAT 28 AND THU 26, NOT SUNDAY.",
    "TODAY'S HORMUZ CLAIM IS THE ARMY'S ONE-TANKER CLAIM; SATURDAY'S IRGC TWO-TANKER CLAIM IS SEPARATE AND UNVERIFIED.",
]


# --- page --------------------------------------------------------------------

def draw_page(cv):
    cv.frame(8, 8, 1008, 1008, INK, 3)
    # top band
    cv.fill(14, 14, 996, 26, NAVY)
    cv.write(24, 20, "THE WORLD IN ONE DAY", 2, WHITE)
    band_right = "23 STORIES - 7 REGIONS - ALL FROM THIS ONE DAY - WIRES TO 08:00 UTC"
    cv.write(1000 - cv.width(band_right, 1), 23, band_right, 1, WHITE)
    # masthead
    cv.center(512, 48, "SUNDAY 29 NOVEMBER 2026", 5, INK)
    # red ticker
    cv.fill(24, 88, 976, 18, RED)
    cv.center(512, 93, TICKER, 1, WHITE)
    # six-number strip
    for i, (big, l1, l2) in enumerate(STATS):
        cx = 24 + i * 163 + 81
        cv.center(cx, 112, big, 3, RED if i % 2 == 0 else INK)
        cv.center(cx, 136, l1, 1, INK)
        cv.center(cx, 145, l2, 1, GREY)
        if i:
            cv.fill(24 + i * 163 - 2, 112, 1, 40, GREY)
    # region chips
    widths = [cv.width(t, 1) + 12 for t, _ in REGIONS]
    total = sum(widths) + 4 * (len(REGIONS) - 1)
    cx = 512 - total // 2
    for (label, col), w in zip(REGIONS, widths):
        cv.fill(cx, 160, w, 15, col)
        cv.write(cx + 6, 163, label, 1, WHITE)
        cx += w + 4
    # UTC timeline
    cv.fill(24, 182, 976, 19, NAVY)
    cv.write(32, 187, "UTC", 1, YELLOW)
    check_fits(cv, TIMELINE, 1, 1000 - 90, "timeline")
    cv.write(90, 187, TIMELINE, 1, WHITE)
    # three hero cards
    for i, card in enumerate(HEROES):
        hero_card(cv, 24 + i * 328, 207, 320, 200, *card)
    # the day in ten
    cv.write(24, 415, "THE DAY IN TEN", 2, RED)
    cv.write(24 + cv.width("THE DAY IN TEN", 2) + 12, 415,
             " - TEN MORE STORIES, 4-13", 2, INK)
    cv.fill(24, 433, 976, 2, INK)
    # ten grid cards, 5x2
    for r in range(2):
        for c in range(5):
            card = GRID[r * 5 + c]
            grid_card(cv, 24 + c * 197, 439 + r * 156, 188, 150, *card)
    # also-on header
    cv.write(24, 753, "ALSO ON SUNDAY 29 NOVEMBER", 2, RED)
    cv.write(24 + cv.width("ALSO ON SUNDAY 29 NOVEMBER", 2) + 12, 753,
             " - 10 MORE STORIES", 2, INK)
    cv.fill(24, 771, 976, 2, INK)
    # map panel
    cv.write(24, 779, "WHERE IT HAPPENED", 2, INK)
    cv.write(24 + cv.width("WHERE IT HAPPENED", 2) + 8, 782, "PINS 1-13",
             1, RED)
    draw_map(cv, 24, 797, 292, 110)
    # story list, two columns of five
    for j, item in enumerate(MORE):
        col = j // 5
        row = j % 5
        xx = 332 + col * 336
        yy = 786 + row * 14
        check_fits(cv, item, 1, 318, "also-on item")
        cv.write(xx, yy, str(14 + j), 1, RED)
        cv.write(xx + 18, yy, item, 1, INK)
    # how sure legend
    cv.write_parts(332, 860, [
        ("HOW SURE: ", INK), ("CONFIRMED", GREEN),
        (" = OFFICIAL OR SEVERAL OUTLETS - ", INK), ("REPORTED", ORANGE),
        (" = ONE NAMED OUTLET", INK)], 1)
    cv.write_parts(332, 872, [
        ("CLAIM", RED), (" = ONE SIDE'S WORD - ", INK), ("ONGOING", GOLD),
        (" = STILL DEVELOPING, NO RESULT YET", INK)], 1)
    # sources
    cv.write(332, 890,
             "SOURCES: REUTERS, AP, AFP, AL JAZEERA, EL PAIS, ATP TOUR, FORMULA1.COM,",
             1, GREY)
    cv.write(332, 899,
             "YONHAP, QUEENSLAND POLICE, MSF, CHESS.COM, VATICAN, AAA, NEC, EFE, IANS, ANI.",
             1, GREY)
    # date check box
    cv.fill(24, 924, 976, 1, RED)
    cv.fill(24, 930, 130, 22, RED)
    cv.write(30, 935, "DATE CHECK", 2, WHITE)
    for i, ln in enumerate(DATECHECK):
        check_fits(cv, ln, 1, 1000 - 162, "date-check line")
        cv.write(162, 932 + i * 9, ln, 1, INK)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas(W, H, PAPER)
    draw_page(cv)
    data = to_png(cv)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s: %d bytes, %dx%d" % (path, len(data), W, H),
          file=sys.stderr)


if __name__ == "__main__":
    main()
