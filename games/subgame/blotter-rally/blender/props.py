"""Everything that stands on the desk, big beside a kart: books, mugs, pencils, dice, the lamp.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P props.py -- [names] [--look folder]

Writes ../assets/<name>.glb. One metre is six millimetres of desk. Fronts look along +z; things.py says where they stand.
"""

import math
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "..", "art-tool", "blender"))
import forge  # noqa: E402
import sculpt  # noqa: E402
from kit import run  # noqa: E402

forge.FRONT = sculpt.FRONT = -1
CREAM, STEEL, DARK, RED, GOLD, BLUE, GREEN, PINK, WOOD = "#fbf3e0", "#c3c9d2", "#343844", "#e8574a", "#f2b33d", "#3f7fc4", "#4aa06c", "#f3b6b4", "#ecc796"
TAU = 2 * math.pi


def stick(f, at, long, r, color, turn=(0, 0, 0), sharp=True):
    """A pencil that points up before it is turned."""
    f.lathe(at, [(r, 0), (r, long * 0.8 if sharp else long)], color, 6, turn=turn, smooth=False, vary=0.02)
    if sharp:
        f.lathe(at, [(r, long * 0.8), (r * 0.3, long * 0.955)], WOOD, 6, turn=turn, smooth=False)
        f.lathe(at, [(r * 0.3, long * 0.955), (0, long)], color, 6, turn=turn)
    f.lathe(at, [(r * 1.04, 0), (r * 1.04, long * 0.05)], STEEL, 6, turn=turn)
    f.lathe(at, [(0, -long * 0.05), (r * 0.95, -long * 0.045), (r * 0.95, 0)], PINK, 6, turn=turn)


def mug(f, c):
    f.lathe((0, 0, 0), [(0, 0), (4.6, 0), (5.2, 0.7), (5.4, 12), (5.7, 12.4), (5.2, 12.4), (4.9, 10.6), (0, 10.6)], "#e9745c", 18, color2="#f08a70")
    f.lathe((0, 0, 0), [(5.36, 4), (5.46, 4), (5.5, 7), (5.4, 7)], CREAM, 18)
    f.lathe((0, 10.7, 0), [(4.9, 0), (0, 0.02)], "#5a3423", 18)
    f.pipe([(5, 10, 0), (7.6, 10, 0), (8.6, 7.4, 0), (7.8, 4.2, 0), (5, 3.2, 0)], 0.8, "#e9745c", 7)


def jar(f, c):
    f.lathe((0, 0, 0), [(0, 0), (4.8, 0), (5, 0.5), (5, 12), (5.4, 12.4), (4.8, 12.4), (4.6, 1)], "#3f7f8c", 16, color2="#5fa3ac")
    for i, (col, tall) in enumerate(((RED, 27), (GOLD, 30), (GREEN, 25), ("#8a63c4", 28), (BLUE, 24))):
        a = i * TAU / 5 + 0.4
        stick(f, (math.sin(a) * 2, 1, math.cos(a) * 2), tall, 0.95, col, (math.cos(a) * 9, 0, -math.sin(a) * 9))
    f.block((0, 21, 0), (2.6, 22, 0.4), "#f0d9a0", 0.1, turn=(4, 20, -6))


def book(f, at, w, h, d, color, turn=0.0, band=GOLD):
    """Lying, its back along x at +z."""
    x, y, z = at
    t = (0, turn, 0)
    k = math.radians(turn)
    p = lambda a, b, e: (x + a * math.cos(k) + e * math.sin(k), y + b, z - a * math.sin(k) + e * math.cos(k))  # noqa: E731
    f.block(p(0, 0.2, 0), (w, 0.4, d), color, 0.08, turn=t)
    f.block(p(0, h - 0.2, 0), (w, 0.4, d), color, 0.08, turn=t)
    f.block(p(0, h / 2, -0.4), (w - 0.9, h - 0.7, d - 0.9), "#f4e8cc", 0, turn=t, color2="#e2d2ac")
    f.block(p(0, h / 2, d / 2 - 0.2), (w, h - 0.1, 0.5), color, 0.15, turn=t)
    for s in (-1, 1):
        f.block(p(s * w * 0.36, h / 2, d / 2 + 0.06), (w * 0.05, h - 0.3, 0.12), band, 0, turn=t)
    f.block(p(0, h / 2, d / 2 + 0.06), (w * 0.4, h * 0.4, 0.1), band, 0, turn=t)


def bookpile(f, c):
    book(f, (0, 0, 0), 27, 3.6, 19, "#2f5f8a", 4)
    book(f, (0.5, 3.6, 0), 24, 2.6, 17, "#c0483f", -7, CREAM)
    book(f, (-0.6, 6.2, 0.4), 22, 3.2, 16, "#3f7a55", 10)
    book(f, (0.4, 9.4, 0), 17, 2.2, 13, "#e0a03a", -14, "#8a4a2e")


def bookrow(f, c):
    x = -15.5
    for w, h, d, col, lean in ((4, 24, 17, "#a83f3a", 0), (3, 21, 16, "#3f7a55", 0), (5, 26, 18, "#2f5f8a", 0), (2.6, 20, 15, "#e0a03a", 0), (4.4, 23, 17, "#5b4a86", 0), (3.4, 25, 18, "#d9d0bc", 0), (4, 21, 16, "#c96a3a", 0), (3, 23, 16, "#2f7a80", -9)):
        t = (0, 0, lean)
        x += w / 2 + (2.2 if lean else 0)
        f.block((x, h / 2, 0), (w, h, d), col, 0.25, turn=t, color2=col)
        f.block((x, h - 0.05, -0.5), (w - 0.8, 0.4, d - 0.8), "#f4e8cc", 0, turn=t)
        band = CREAM if col in ("#a83f3a", "#2f5f8a", "#5b4a86") else "#5a3a2a"
        for y in (h * 0.2, h * 0.8):
            f.block((x + (h / 2 - y) * math.radians(lean), y, d / 2 + 0.05), (w * 0.98, 0.7, 0.12), band, 0, turn=t)
        x += w / 2 + 0.06


def tape(standing):
    def make(f, c):
        at, turn = ((0, 5, 0), (90, 0, 0)) if standing else ((0, 1.6, 0), (0, 0, 0))
        f.lathe(at, [(3.4, -1.6), (5, -1.6), (5, 1.6), (3.4, 1.6), (3.4, -1.6)], "#f2b33d" if standing else "#57a5a0", 22, turn=turn)
        f.lathe(at, [(3.3, -1.7), (3.6, -1.7), (3.6, 1.7), (3.3, 1.7), (3.3, -1.7)], "#e8dcc0", 22, turn=turn)
        for i in range(9):
            a = i * TAU / 9
            if standing:
                f.lathe((math.sin(a) * 4.98, 5 + math.cos(a) * 4.98, 0), [(0, -0.05), (0.8, 0), (0, 0.08)], CREAM, 7, turn=(math.degrees(math.atan2(0, 1)), 0, -math.degrees(a)))
    return make


def scissors(f, c):
    for s in (-1, 1):
        f.plate((0, 0.5 + 0.35 * (s > 0), 0), [(-0.9 * s, -2), (0.9 * s, -2), (1.7 * s, 6), (2.6 * s, 15), (0.6 * s, 7)], 0.4, STEEL, 0.05, turn=(90, 0, 0))
        f.pipe([(-0.4 * s, 0.7, 2), (-1.6 * s, 0.8, 5), (-1.9 * s, 0.8, 7)], 0.8, RED, 6)
        f.pipe([(-3.9 * s + 2.3 * math.sin(a), 0.8, 10.4 + 3.9 * math.cos(a)) for a in (i * TAU / 12 for i in range(12))], 0.8, RED, 6, closed=True)
    f.lathe((0, 0.9, 0), [(0.9, 0), (0.7, 0.4), (0, 0.5)], "#8a909c", 8)


def stapler(f, c):
    f.block((0, 0.7, 0), (4.4, 1.4, 17), DARK, 0.4)
    f.plate((0, 2.6, 0.5), [(-8, -0.9), (8, -0.9), (8.2, 1.2), (6, 2.8), (-6.5, 1.6)], 3.8, "#3f9bd0", 0.4, turn=(-6, -90, 0))
    f.block((0, 1.9, -7), (3, 2, 2.4), STEEL, 0.2)


def globe(f, c):
    f.lathe((0, 0, 0), [(8, 0), (8.2, 0.9), (4, 1.8), (1.1, 2.8), (0.9, 6)], "#8a5a34", 16, color2="#a8703f")
    f.lathe((0, 18.5, 0), [(11 * math.cos(a), 11 * math.sin(a)) if abs(a) < 1.57 else (0, 11 * math.sin(a)) for a in (math.radians(-90 + i * 18) for i in range(11))], "#6fb3c9", 18)
    for i, (up, way, r) in enumerate(((60, 20, 4.4), (75, 60, 3.6), (100, 35, 3.4), (70, 130, 4.8), (110, 150, 3.4), (65, 215, 4.2), (95, 235, 3.8), (125, 200, 3), (75, 300, 4.6), (110, 320, 3.6), (28, 90, 3), (125, 80, 3))):
        d = math.sqrt(121 - r * r) - 0.1
        u, w = math.radians(up), math.radians(way)
        f.lathe((d * math.sin(u) * math.sin(w), 18.5 + d * math.cos(u), d * math.sin(u) * math.cos(w)), [(r, 0), (r * 0.7, (11 - d) * 0.75), (0, 11.4 - d)], "#b9c878" if i % 3 else "#d9c48a", 8, turn=(up, way, 0))
    f.pipe([(13 * math.sin(a), 18.5 + 13 * math.cos(a), 0) for a in (math.radians(20 + i * 20) for i in range(9))], 0.5, GOLD, 6)
    f.pipe([(4.5, 31, 0), (-4.5, 6, 0)], 0.35, GOLD, 5)


def lamp(f, c):
    f.lathe((0, 0, 0), [(8.5, 0), (8.7, 0.8), (7.6, 1.8), (1.6, 2.4)], "#2f6f6a", 20, color2="#3f8a80")
    f.pipe([(0, 2, 0), (0, 20, -7.5)], 0.7, GOLD, 7)
    f.lathe((0, 20, -7.5), [(1.4, -0.8), (1.4, 0.8)], "#2f6f6a", 10, turn=(0, 0, 90))
    f.pipe([(0, 20, -7.5), (0, 37, 5)], 0.7, GOLD, 7)
    f.lathe((0, 37, 6), [(1.6, 2.2), (2.6, 1.4), (7.6, -6), (7.9, -6.4), (7.2, -6), (2, 0.8)], "#2f6f6a", 18, turn=(-22, 0, 0), color2="#4a9a8e")
    f.lathe((0, 37, 6), [(0, -5.6), (2.4, -4.6), (2.2, -2)], "#fff0b8", 10, turn=(-22, 0, 0), shine=True)


def plant(f, c):
    f.lathe((0, 0, 0), [(0, 0), (4.2, 0), (5.6, 7), (6.2, 7), (6.2, 8.6), (5.4, 8.6), (5.2, 7.6), (0, 7.6)], "#d0784e", 14, color2="#e08f62")
    f.lathe((0, 7.6, 0), [(5.2, 0), (0, 0.5)], "#5b4030", 12)
    for i in range(11):
        a, k = i * 2.4, 0.5 + 0.5 * ((i * 7) % 5) / 4
        s, o = math.sin(a), math.cos(a)
        f.pipe([(0, 7.6, 0), (s * 2.4, 13 + 4 * k, o * 2.4), (s * 6.5 * k, 17 + 6 * k, o * 6.5 * k)], [0.3, 0.28, 0.15], "#5f8f4a", 4)
        f.plate((s * 6.5 * k, 17 + 6 * k, o * 6.5 * k), [(0, -2.6), (1.9, -0.6), (1.6, 1.6), (0, 3.6), (-1.6, 1.6), (-1.9, -0.6)], 0.2, "#5fae5a" if i % 2 else "#7cc06a", 0, turn=(50 + 20 * k, math.degrees(a), 0))


def die(body, dot):
    def make(f, c):
        f.block((0, 1.5, 0), (3, 3, 3), body, 0.35)
        d = lambda p, n: f.lathe(p, [(0.36, -0.03), (0.32, 0.05), (0, 0.06)], dot, 7, turn=n)  # noqa: E731
        d((0, 3, 0), (0, 0, 0))
        for a in (-0.75, 0.75):
            for b in (-0.8, 0, 0.8):
                d((a, 1.5 + b, 1.5), (90, 0, 0))
            d((1.5, 1.5 + a, a), (0, 0, -90))
            d((-1.5, 1.5 + a, a), (0, 0, 90))
            d((-1.5, 1.5 - a, a), (0, 0, 90))
            for b in (-0.75, 0.75):
                d((a, 1.5 + b, -1.5), (-90, 0, 0))
        d((0, 1.5, -1.5), (-90, 0, 0))
        d((-1.5, 1.5, 0), (0, 0, 90))
    return make


def eraser(f, c):
    f.block((0, 1.2, 0), (3.6, 2.4, 7.4), "#fafafa", 0.35)
    f.block((0, 1.2, -1), (3.75, 2.55, 4.6), BLUE, 0.1)
    f.block((0, 1.2, -1), (3.82, 2.6, 1.2), CREAM, 0)


def coins(f, c):
    for i, (x, z, n, col) in enumerate(((0, 0, 5, GOLD), (2.6, 1.6, 2, STEEL), (-1.6, 2.6, 1, "#d08a5a"))):
        for k in range(n):
            f.lathe((x + 0.2 * math.sin(k * 2), k * 0.52, z + 0.2 * math.cos(k * 3)), [(0, 0), (1.9, 0), (2, 0.1), (2, 0.4), (1.9, 0.5), (1.6, 0.42), (0, 0.42)], col, 14)


def clip(f, c):
    p = [(-1.1, -2.2), (-1.1, 2.4), (-0.7, 3.2), (0, 3.5), (0.7, 3.2), (1.1, 2.4), (1.1, -2.8), (0.8, -3.5), (0.1, -3.8), (-0.5, -3.5), (-0.7, -2.8), (-0.6, 1.8), (0, 2.4), (0.6, 1.8), (0.6, -2)]
    f.pipe([(x, 0.3, z) for x, z in p], 0.26, "#4aa0d8", 6)


def stamp(f, c):
    f.block((0, 0.12, 0), (4.4, 0.16, 5.4), CREAM, 0)
    f.block((0, 0.22, 0), (3.6, 0.08, 4.6), "#5f9ac0", 0)
    f.lathe((0.3, 0.27, -0.6), [(1.1, 0), (0, 0.03)], GOLD, 10)
    f.plate((0, 0.3, 1), [(-1.8, -1.2), (1.8, -1.2), (0.7, 1), (-0.2, 0), (-0.9, 0.8)], 0.05, "#3f7a55", 0, turn=(90, 0, 0))


def envelope(f, c):
    f.block((0, 0.25, 0), (25, 0.5, 17), "#f0e2c2", 0.1)
    f.plate((0, 0.56, -3.4), [(-12.4, -5), (12.4, -5), (0, 5.6)], 0.12, "#e4d2a8", 0, turn=(90, 0, 0))
    f.lathe((0, 0.6, 1.6), [(2, 0), (1.8, 0.45), (1.2, 0.35), (0, 0.4)], "#c23a34", 11)


def inkwell(f, c):
    f.lathe((0, 0, 0), [(0, 0), (4.8, 0), (5.2, 1), (5, 5.4), (2.4, 7), (2.2, 8.6), (2.6, 9)], "#31418c", 14, color2="#4c60b8")
    f.lathe((0, 9, 0), [(2.9, 0), (2.9, 2), (0, 2.3)], DARK, 12)
    f.block((0, 3.6, 5), (4.6, 2.8, 0.3), CREAM, 0.05)


def sharpener(f, c):
    f.plate((0, 1.7, 0), [(-2.4, -1.7), (2.4, -1.7), (1.8, 1.7), (-1.8, 1.7)], 3.2, RED, 0.2)
    f.block((0.2, 3.5, 0), (3.4, 0.2, 2), STEEL, 0.03, turn=(0, 0, -4))
    f.lathe((0.2, 3.6, 0), [(0.4, 0), (0.3, 0.3), (0, 0.35)], "#7d8490", 7)
    f.lathe((2.2, 1.6, 0), [(1.1, 0), (0.9, 0.06), (0, -0.4)], DARK, 10, turn=(0, 0, -90))


def pan(color, light):
    def make(f, c):
        f.lathe((0, 0, 0), [(0, 0), (3.8, 0), (4.1, 1.7), (3.7, 1.8), (3.5, 1.1), (0, 1)], CREAM, 16)
        f.lathe((0, 1.1, 0), [(3.5, 0), (2.4, 0.35), (1.4, 0.12), (0, 0.2)], color, 14, color2=light)
        f.lathe((1.1, 1.36, -1), [(0.8, 0), (0, 0.12)], light, 8)
    return make


def tube(f, c):
    f.lathe((0, 1.7, 0), [(1.9, -7), (1.9, 4), (0.8, 5.4), (0.8, 6)], STEEL, 12, turn=(90, 0, 0), squash=0.85)
    f.lathe((0, 1.7, 0), [(1.98, -4), (1.98, 2.6)], "#e8574a", 12, turn=(90, 0, 0), squash=0.85)
    f.block((0, 1.2, -7.4), (4.6, 0.7, 1.6), STEEL, 0.1)
    f.lathe((0, 1.7, 6), [(1.2, 0), (1.05, 2), (0, 2.1)], DARK, 9, turn=(90, 0, 0))
    f.lathe((2.5, 0, 8.5), [(2.4, 0), (1.9, 0.5), (0.8, 0.8), (0, 1.3)], "#e8574a", 10)


def brushes(f, c):
    f.lathe((0, 0, 0), [(0, 0), (5, 0), (5.6, 13), (5.2, 13), (4.8, 1)], "#e6eef2", 15, color2="#c8d8e0")
    f.lathe((0, 3, 0), [(5.16, 0), (5.36, 5.4)], "#7fb8d4", 15)
    for i, col in enumerate((RED, BLUE, GOLD, GREEN)):
        a = i * TAU / 4 + 0.6
        t = (math.cos(a) * 11, 0, -math.sin(a) * 11)
        at = (math.sin(a) * 1.6, 1, math.cos(a) * 1.6)
        h = 19 + 3 * (i % 3)
        f.lathe(at, [(0.35, 0), (0.6, h)], "#b9824e", 6, turn=t)
        f.lathe(at, [(0.7, h), (0.8, h + 2.6)], STEEL, 7, turn=t)
        f.lathe(at, [(0.75, h + 2.6), (1.25, h + 4.2), (0.9, h + 6.6), (0, h + 8.6)], col, 8, turn=t)


def marble(a, b):
    def make(f, c):
        f.lathe((0, 1.5, 0), [(0, -1.5), (1.06, -1.06), (1.5, 0), (1.06, 1.06), (0, 1.5)], a, 12, color2=b, shine=True)
        f.lathe((-0.5, 2.55, -0.5), [(0.36, 0), (0, 0.1)], "#ffffff", 7, turn=(-28, 0, 28), shine=True)
    return make


def notes(color, light):
    def make(f, c):
        for i in range(4):
            f.block((0, 0.45 + i * 0.8, 0), (10, 0.8, 10), color, 0.03, turn=(0, (i * 37 % 7) - 3, 0), vary=0.1)
        f.plate((0, 3.9, 0.6), [(-5, -5), (5, -5), (5, 3.4), (-5, 3.4)], 0.12, light, 0, turn=(98, 2, 0))
        for k in range(3):
            f.block((-0.6 + 0.4 * k, 3.75 + 0.1 * k, -2.6 + k * 2), (6 - k, 0.1, 0.35), "#7a6a4a", 0, turn=(8, 2, 0))
    return make


def button(f, c):
    f.lathe((0, 0, 0), [(0, 0), (2.2, 0), (2.4, 0.4), (2.2, 0.9), (1.7, 0.75), (0, 0.7)], "#e07a9a", 14)
    for x in (-0.5, 0.5):
        for z in (-0.5, 0.5):
            f.lathe((x, 0.72, z), [(0.28, 0), (0, 0.02)], "#8a3a56", 6)


def cookie(f, c):
    c.egg((0, 0.9, 0), (5.4, 1.2, 5.4), "#d59a55", "b")
    for i in range(12):
        a, r = i * 2.4, 1 + 3.4 * ((i * 5) % 7) / 6
        f.lathe((math.sin(a) * r, 1.8 - r * 0.08, math.cos(a) * r), [(0.75, -0.2), (0.6, 0.3), (0, 0.45)], "#5a3423", 6)


def pin(f, c):
    t = (14, 0, 10)
    f.lathe((0, 0, 0), [(0.08, -0.4), (0.12, 2)], STEEL, 5, turn=t)
    f.lathe((0, 0, 0), [(1, 2), (1.05, 2.3), (0.5, 2.7), (0.45, 3.9), (0.95, 4.4), (0.9, 4.8), (0, 4.9)], GOLD, 10, turn=t)


def clock(f, c):
    f.lathe((0, 7.6, 0), [(0, -2.2), (5.6, -2.2), (6.4, -1.4), (6.4, 1.6), (6, 2.2), (5.5, 2.2), (5.4, 1.7)], "#e8574a", 20, turn=(90, 0, 0))
    f.lathe((0, 7.6, 0), [(5.5, 1.7), (0, 1.75)], CREAM, 20, turn=(90, 0, 0))
    for i in range(12):
        a = i * TAU / 12
        f.block((math.sin(a) * 4.6, 7.6 + math.cos(a) * 4.6, 1.85), (0.3, 0.9 if i % 3 == 0 else 0.5, 0.1), DARK, 0, turn=(0, 0, -math.degrees(a)))
    f.block((0.9, 8.6, 1.95), (0.5, 2.9, 0.12), DARK, 0, turn=(0, 0, -42))
    f.block((-1.1, 9.1, 2.05), (0.4, 3.8, 0.12), DARK, 0, turn=(0, 0, 36))
    for s in (-1, 1):
        f.lathe((s * 3.6, 13.8, 0), [(2.4, 0), (2.1, 1.2), (0, 2.1)], GOLD, 11, turn=(0, 0, -s * 28))
        f.pipe([(s * 3.4, 2.6, 0), (s * 5.2, 0, 0)], [0.6, 0.45], GOLD, 6)
    f.pipe([(-1.6, 14.4, 0), (-1.6, 16.6, 0), (1.6, 16.6, 0), (1.6, 14.4, 0)], 0.35, STEEL, 5)


def calc(f, c):
    f.block((0, 1, 0), (13, 2, 20), "#efe6d2", 0.4)
    f.block((0, 2.05, -7), (10.8, 0.3, 3.6), "#7f9a72", 0.05)
    f.block((2.2, 2.25, -7), (5, 0.05, 1.6), "#41543a", 0)
    for i in range(4):
        for k in range(5):
            f.block((-4.2 + i * 2.8, 2.2, -2.6 + k * 2.6), (2.1, 0.7, 1.8), RED if i == 3 and k < 4 else "#6b7280" if i < 3 else GOLD, 0.15)


def crane(f, c):
    paper, back = "#fff8ee", "#e88a76"
    f.plate((0, 1.9, 0), [(-1.7, -0.5), (0, -1.9), (1.7, -0.5), (0, 1.1)], 0.9, back, 0, turn=(0, 90, 0))
    for s in (-1, 1):
        f.plate((s * 0.4, 2.6, 0), [(0, -1), (s * 4.4, 2), (s * 0.4, 1.3)], 0.12, paper, 0, turn=(0, 0, 0), color2=back)
    f.plate((0, 3, 1.9), [(-0.4, -1.4), (0.5, -1.2), (1.6, 2.2), (2.6, 1.5), (1.5, 2.8)], 0.3, paper, 0, turn=(0, -90, 0))
    f.plate((0, 3, -1.9), [(0.4, -1.4), (-0.5, -1.2), (-1.8, 2.6)], 0.3, paper, 0, turn=(0, -90, 0))


def pencil(color):
    def make(f, c):
        stick(f, (0, 1.05, -15), 31, 1.15, color, (90, 0, 0))
    return make


def lens(f, c):
    f.lathe((0, 0.9, 4), [(7.2, -0.6), (8, -0.5), (8, 0.6), (7.2, 0.6), (7.2, -0.6)], GOLD, 22)
    f.lathe((0, 0.9, 4), [(7.2, 0), (0, 0.4)], "#d4ecf2", 18, shine=True)
    f.pipe([(0, 0.9, -4), (0, 0.9, -6.4)], 0.8, GOLD, 8)
    f.pipe([(0, 1, -6.2), (0, 1, -15)], [1.1, 1.5], "#7a4a2c", 9)


def keyboard(f, c):
    f.block((0, 0.5, 0), (46, 1, 17), "#dfe3ea", 0.4, color2="#c9ced8")
    for row in range(5):
        x, k = -21.6, 0
        wide = [[2.4] * 14 + [5], [3.6] + [2.4] * 13, [4.2] + [2.4] * 11 + [5], [5.4] + [2.4] * 10 + [5.6], [3, 3, 3, 14.4, 3, 3, 3, 2.4]][row]
        for w in wide:
            col = RED if row == 0 and k == 0 else GOLD if k == len(wide) - 1 and row == 2 else "#8f9ab0" if w > 2.5 and row != 4 else "#fbfaf6"
            f.block((x + w / 2, 1.5, -6.2 + row * 3.1), (w, 1.5, 2.6), col, 0, color2=col)
            x += w + 0.48
            k += 1


def phone(f, c):
    f.block((0, 0.6, 0), (12.6, 1.2, 25), DARK, 0.5)
    f.block((0, 1.22, 0), (11.4, 0.08, 23), "#2b5f9a", 0, color2="#59a5d8")
    for i in range(12):
        f.block((-3.9 + (i % 4) * 2.6, 1.3, -7.6 + (i // 4) * 3.4), (1.8, 0.06, 1.8), (RED, GOLD, GREEN, CREAM, PINK, "#8a63c4")[(i * 5) % 6], 0)
    f.block((0, 1.3, 9.4), (10, 0.05, 2.8), "#cfe6f5", 0)


def arch(f, c):
    """A pencil across the road on two piles of books; twenty metres from the middle to each pile."""
    for s in (-1, 1):
        for k, (w, h, d, col) in enumerate(((13, 3.2, 17, "#2f5f8a"), (12, 2.8, 15, "#c0483f"), (11.4, 3, 14, "#e0a03a"))):
            book(f, (s * 20 + 0.4 * (k % 2), k * 3 + 0.0, 0), w, h, d, (col, "#3f7a55", "#5b4a86", col)[(k * s) % 3] if s > 0 else col, s * (4 - 5 * k))
    stick(f, (-26, 10.4, 0), 53, 1.5, GOLD, (0, 0, -90))


def star(f, c):
    f.plate((0, 0, 0), [(r * math.sin(a), r * math.cos(a)) for r, a in ((0.62 if i % 2 == 0 else 0.29, i * TAU / 10) for i in range(10))], 0.16, "#ffd23c", 0.03, turn=(0, 0, 0), color2="#ffb01f", vary=0)


def arrow(way):
    def make(f, c):
        f.block((0, 1.5, 0.1), (3, 3, 0.12), "#ffe066", 0, turn=(-9, 0, 0), color2="#ffd23c", vary=0)
        for i in (-0.62, 0.32):
            f.plate((i * way, 1.55, -0.02), [(x * way, y) for x, y in ((-0.42, -0.85), (0.05, -0.85), (0.8, 0), (0.05, 0.85), (-0.42, 0.85), (0.25, 0))], 0.06, "#e0452f", 0, turn=(-9, 0, 0), vary=0)
        f.lathe((0, 2.8, -0.02), [(0.28, 0), (0.24, 0.2), (0, 0.26)], BLUE, 7, turn=(-99, 0, 0))
    return make


def gate(f, c):
    """Over the start, for a road sixteen metres wide: two pencils stuck in erasers and a ruler with flags."""
    for s, col in ((-1, RED), (1, BLUE)):
        f.block((s * 9.1, 0.5, 0), (3, 2.4, 4.4), "#fafafa", 0.3)
        f.block((s * 9.1, 0.5, 0), (3.1, 2.5, 2), GREEN if s > 0 else GOLD, 0.05)
        stick(f, (s * 9.1, 1.4, 0), 16.5, 0.75, col)
    f.block((0, 11.6, 0), (20.4, 2.6, 0.4), "#f0c878", 0.08)
    for i in range(41):
        f.block((-9.8 + i * 0.49, 12.6, -0.22), (0.08, 0.9 if i % 5 == 0 else 0.5, 0.05), "#6b4a22", 0, vary=0)
    for i in range(14):
        f.block((-3.9 + i * 0.6, 11.0 + 0.6 * (i % 2), -0.24), (0.6, 0.6, 0.06), CREAM, 0, vary=0)
        f.block((-3.9 + i * 0.6, 11.6 - 0.6 * (i % 2), -0.24), (0.6, 0.6, 0.06), DARK, 0, vary=0)
    for s in (-1, 1):
        for k in range(4):
            f.plate((s * (5 + k * 1.05), 9.95, 0), [(-0.5, 0.4), (0.5, 0.4), (0, -0.8)], 0.05, (RED, GOLD, GREEN, BLUE)[k], 0)


def parcel(f, c):
    f.block((0, 0.62, 0), (1.15, 1.1, 1.15), "#d9a86c", 0.09, turn=(0, 0, 0), color2="#e8bd84")
    f.block((0, 0.62, 0), (0.17, 1.14, 1.19), "#e8574a", 0)
    f.block((0, 0.62, 0), (1.19, 1.14, 0.17), "#e8574a", 0)
    for s in (-1, 1):
        f.pipe([(0, 1.2, 0), (s * 0.3, 1.5, 0.05), (s * 0.42, 1.3, 0.05), (0, 1.2, 0)], 0.06, "#e8574a", 5)


def flyer(f, c):
    a, b = "#fffaf0", "#e8574a"
    for s in (-1, 1):
        f.plate((0, 0, 0), [(0, 1.1), (s * 0.95, -0.8), (s * 0.12, -0.62)], 0.05, a, 0, turn=(90, 0, s * 6))
        f.plate((s * 0.02, 0.03, 0), [(s * 0.52, -0.1), (s * 0.72, -0.76), (s * 0.5, -0.72), (s * 0.36, 0.2)], 0.05, b, 0, turn=(90, 0, s * 6))
    f.plate((0, -0.16, 0), [(-0.7, 0.14), (1.1, 0.14), (-0.62, -0.22)], 0.05, "#e6dccb", 0, turn=(0, -90, 0))


def sticky(f, c):
    f.plate((0, 0, 0), [(-0.4, -0.4), (0.22, -0.4), (0.4, -0.22), (0.4, 0.4), (-0.4, 0.4)], 0.03, "#ffe066", 0, vary=0)
    for z in (-0.02, 0.02):
        for x in (-0.13, 0.13):
            f.block((x, 0.1, z), (0.07, 0.11, 0.01), "#3f55b0", 0, vary=0)
        for i in range(5):
            f.block((-0.16 + i * 0.08, -0.16 + 0.035 * abs(i - 2), z), (0.09, 0.05, 0.01), "#3f55b0", 0, turn=(0, 0, (i - 2) * 18), vary=0)


def windup(f, c):
    f.lathe((0, 0, 0), [(0.07, -0.5), (0.07, 0.1)], GOLD, 7, turn=(-90, 0, 0))
    for s in (-1, 1):
        f.hoop((s * 0.32, 0, 0), 0.25, 0.085, GOLD, (90, 0, 0), 12, 6)
    f.block((0, 0, 0), (0.2, 0.2, 0.14), GOLD, 0.04)


TABLE = {
    "parcel": (parcel, 0, 3), "flyer": (flyer, 0, 3), "sticky": (sticky, 0, 2), "windup": (windup, 0, 2),
    "mug": (mug, 0, 24), "jar": (jar, 0, 44), "bookpile": (bookpile, 0, 36), "bookrow": (bookrow, 0, 40), "tapeup": (tape(True), 0, 14), "tape": (tape(False), 0, 14), "scissors": (scissors, 0, 36), "stapler": (stapler, 0, 22),
    "globe": (globe, 0, 40), "lamp": (lamp, 0, 56), "plant": (plant, 0, 34), "die": (die(CREAM, DARK), 0, 6), "die2": (die(RED, CREAM), 0, 6), "eraser": (eraser, 0, 10), "coins": (coins, 0, 9), "clip": (clip, 0, 10), "stamp": (stamp, 0, 8),
    "envelope": (envelope, 0, 30), "inkwell": (inkwell, 0, 16), "sharpener": (sharpener, 0, 8), "pan": (pan("#e8574a", "#f58a76"), 0, 12), "pan2": (pan("#3f7fc4", "#7ab0e6"), 0, 12), "pan3": (pan("#f2b33d", "#ffd98a"), 0, 12), "tube": (tube, 0, 22),
    "brushes": (brushes, 0, 40), "marble": (marble("#3f9a72", "#a8e6c0"), 0, 5), "marble2": (marble("#4a7fd0", "#bcd6ff"), 0, 5), "notes": (notes("#f7d85a", "#fff0a0"), 0, 15), "notes2": (notes("#f29ab0", "#ffd0da"), 0, 15), "button": (button, 0, 7),
    "cookie": (cookie, 420, 14), "pin": (pin, 0, 7), "clock": (clock, 0, 22), "calc": (calc, 0, 26), "crane": (crane, 0, 12), "pencil": (pencil(RED), 0, 36), "pencil2": (pencil(GREEN), 0, 36), "lens": (lens, 0, 32),
    "keyboard": (keyboard, 0, 50), "phone": (phone, 0, 30), "arch": (arch, 0, 60), "star": (star, 0, 2),
    "arrow-l": (arrow(-1), 0, 5), "arrow-r": (arrow(1), 0, 5), "gate": (gate, 0, 26),
}
run(TABLE, os.path.join(here, "..", "assets"), high=8)
