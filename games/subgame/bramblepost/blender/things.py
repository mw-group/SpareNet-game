"""Everything that stands on the land of Bramblepost: trees, rocks, houses, ruins, tools, signs.

    Blender -b --factory-startup -P things.py -- [name ...] [--look folder]

The front (doors) looks to +z. Sizes follow SHAPES in ../things.ts: what is walked into there must look so here.
"""

import math
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
from kit import run  # noqa: E402
from sculpt import turn  # noqa: E402

BARK, WOOD, PLANK, DARK = '#6b4a35', '#8a6240', '#b08555', '#4a3428'
PLASTER, STONE, STONE2, SLATE = '#f0e2c2', '#a9a79b', '#c2bfae', '#5f7486'
LEAF, LEAF2, PINE, PINE2 = '#4f8f3c', '#9cc552', '#2c6350', '#5d9a68'
THORN, THORN2, ROSE = '#4b2b40', '#7d4660', '#e8508a'
RED, GOLD, CREAM, BRASS = '#d9482b', '#f2c14a', '#fff3d6', '#d9a441'
sin, cos, pi = math.sin, math.cos, math.pi


# ── plants ──
def crown(c, blobs, low=LEAF, high=LEAF2):
    for x, y, z, r in blobs:
        c.egg((x, y, z), (r, r * 0.86, r), low, 'a', 0.25, color2=high)


def oak(f, c):
    c.rod((0, -0.4, 0), (0.05, 2.6, 0), 0.42, 0.26, BARK, 'a', 0.1)
    c.rod((0, 1.9, 0), (1.0, 3.1, 0.2), 0.2, 0.12, BARK, 'a', 0.1)
    crown(c, [(0, 4.3, 0, 1.75), (1.35, 3.6, 0.3, 1.15), (-1.25, 3.7, -0.3, 1.25), (0.1, 3.7, 1.2, 1.1), (0.2, 3.6, -1.25, 1.1)])


def pine(f, c):
    f.lathe((0, 0, 0), [(0.36, -0.4), (0.22, 2.2)], BARK, 6)
    for i, (y, r, h) in enumerate([(1.5, 1.75, 2.3), (2.9, 1.4, 2.1), (4.2, 1.05, 2.0), (5.5, 0.66, 1.9)]):
        f.lathe((0.04 * i, y, 0), [(r * 0.35, 0.28), (r, 0), (0, h)], PINE2, 8, (0, i * 20, 0), PINE, smooth=False)


def birch(f, c):
    c.rod((0, -0.4, 0), (0.12, 3.4, 0.05), 0.2, 0.13, '#ece6d6', 'a', 0.05)
    for y, s in ((0.7, 1), (1.4, -1), (2.0, 1)):
        c.egg((0.1 * s, y, 0.12), (0.1, 0.05, 0.1), '#4a4542', 'a', 0.01)
    crown(c, [(0.1, 4.6, 0, 1.15), (0.5, 3.7, 0.2, 0.9), (-0.5, 3.6, -0.1, 0.95), (0.1, 5.4, 0, 0.7)], '#7fae3f', '#d6dd6a')


def old(f, c):
    """The giant whose hollow trunk was a post office once."""
    c.rod((0, -0.6, 0), (0.2, 6.5, 0), 1.45, 0.85, BARK, 'a', 0.4)
    for i in range(6):
        a = i * 1.05
        c.rod((0.7 * sin(a), 0.5, 0.7 * cos(a)), (2.3 * sin(a), -0.3, 2.3 * cos(a)), 0.5, 0.2, BARK, 'a', 0.5)
        c.rod((0.2, 5.8 + 0.2 * i, 0), (3.6 * sin(a + 0.4), 8 + 0.4 * (i % 3), 3.6 * cos(a + 0.4)), 0.42, 0.18, BARK, 'a', 0.3)
    crown(c, [(3.4 * sin(i * 1.05 + 0.4), 8.8 + 0.5 * (i % 3), 3.4 * cos(i * 1.05 + 0.4), 2.1) for i in range(6)] + [(0.2, 10.2, 0, 2.7)], '#6a8a3a', '#d8b84e')
    c.hole((0, 1.2, 1.25), (0.55, 0.95, 0.6), '#2a1c18', 0.1)


def bush(f, c):
    crown(c, [(0, 0.45, 0, 0.7), (0.55, 0.35, 0.15, 0.48), (-0.5, 0.35, -0.1, 0.5)], '#3f7d3c', '#8fbd50')


def fern(f, c):
    for i in range(6):
        a = i * 60
        f.plate((0.36 * sin(a * pi / 180), 0.3, 0.36 * cos(a * pi / 180)), [(-0.13, 0), (0.13, 0), (0.06, 0.6), (0, 0.8), (-0.06, 0.6)], 0.012, '#5c9a45', 0, (52, a, 0), '#3b7238')


def reed(f, c):
    for i in range(7):
        a, r = i * 2.4, 0.12 + 0.07 * i
        h = 1.2 + 0.13 * ((i * 5) % 4)
        f.plate((r * sin(a), -0.3, r * cos(a)), [(-0.035, 0), (0.035, 0), (0, h)], 0.02, '#a9b75a', 0, (6 * cos(a), i * 50, 6 * sin(a)), '#5a7a3c')
        if i % 2 == 0:
            f.block((r * sin(a), h - 0.42, r * cos(a)), (0.07, 0.24, 0.07), '#7a4a2c', 0)


def blade(f, x, z, h, w, lean, way, low, high):
    """One blade of grass with three sides: three faces, seen from everywhere."""
    f.lathe((x, -0.04, z), [(w, 0), (0, h)], low, 3, (lean * cos(way), way * 57, -lean * sin(way)), high, smooth=False)


def wheat(f, c):
    for i in range(7):
        a, d = i * 2.4, 0.1 + 0.065 * i
        x, z, h = d * sin(a), d * cos(a), 0.8 + 0.09 * ((i * 5) % 4)
        blade(f, x, z, h, 0.035, 5, a, '#b8973f', '#ddb850')
        f.lathe((x + 0.07 * h * sin(a), h * 0.8, z + 0.07 * h * cos(a)), [(0, -0.12), (0.062, 0.02), (0, 0.24)], '#f3cf62', 3, (8 * cos(a), 0, -8 * sin(a)), '#ffe48a', smooth=False)


def cabbage(f, c):
    c.egg((0, 0.22, 0), (0.26, 0.24, 0.26), '#b9d873', 'a', 0.02)
    for i in range(5):
        a = i * 1.257
        c.egg((0.23 * sin(a), 0.17, 0.23 * cos(a)), (0.2, 0.17, 0.2), '#5f9f56', 'a', 0.02, color2='#8cc56a')


def tuft(f, c):
    for i in range(8):
        a, d = i * 2.4, 0.03 + 0.022 * i
        blade(f, d * sin(a), d * cos(a), 0.3 + 0.07 * (i % 3), 0.036, 16, a, '#5c8f3e', '#a8cb5c')


def mead(f, c):
    """Long grass, a broad clump that leans outward."""
    for i in range(12):
        a, d = i * 2.4, 0.06 + 0.045 * i
        blade(f, d * sin(a), d * cos(a), 0.34 + 0.08 * ((i * 5) % 4), 0.047, 10 + (i * 7) % 9, a + 0.4 * (i % 3), '#4f8a42', ('#9fc956', '#8cbf52', '#b9d062')[i % 3])


def flower(petal, heart):
    def make(f, c):
        for i in range(3):
            a, h = i * 2.1, 0.3 + 0.08 * i
            x, z = 0.16 * sin(a), 0.16 * cos(a)
            blade(f, x, z, h + 0.04, 0.022, 0, 0, '#4f8438', '#6fa548')
            f.lathe((x, h - 0.02, z), [(0.11, 0.05), (0, 0.075)], petal, 5, (18, a * 57, 0), smooth=False)
            f.lathe((x, h + 0.02, z), [(0.04, 0.02), (0, 0.06)], heart, 3, smooth=False)
    return make


def briar(f, c):
    """Brambles as high as a house, seen from everywhere: great hoops with thorns."""
    for i, (x, z, r, h, a) in enumerate([(0, 0, 7.5, 17, 0.2), (3, 2, 5.5, 12, 1.3), (-4, -1, 6, 14, 2.3), (6, -2, 4, 8, 0.7), (-7, 2, 3.5, 7, 2.8)]):
        p = [(x + r * cos(t) * cos(a), -2 + (h + 2) * sin(t) ** 0.8 + 0.0, z + r * cos(t) * sin(a) + 1.2 * sin(3 * t + i)) for t in (pi * k / 9 for k in range(10))]
        w = 0.36 + 0.035 * h
        f.pipe(p, [w * (1.0 - 0.45 * sin(pi * k / 9)) for k in range(10)], THORN2 if i % 2 == 0 else '#66375a', 5)
        for k in range(1, 9):
            f.lathe(p[k], [(w * 0.42, 0), (0, w * 2.1)], '#c27a9a', 3, (70 * cos(k * 2 + i), 0, 80 * sin(k * 3 + i)), smooth=False)
    for i in range(7):
        t = pi * (1 + i) / 8
        f.lathe((7.2 * cos(t) * cos(0.2), 17.6 * sin(t) ** 0.8 - 1.4, 7.2 * cos(t) * sin(0.2) + 1.4), [(0.1, -0.3), (0.8, 0.2), (0, 0.45)], ROSE, 6, (50, i * 50, 0), smooth=False)


def dummy(f, c):
    """A man of straw to try the blade on."""
    f.pipe([(0, -0.4, 0), (0, 1.5, 0)], 0.06, WOOD, 6)
    f.pipe([(-0.55, 1.12, 0), (0.55, 1.12, 0)], 0.05, WOOD, 6)
    c.egg((0, 0.95, 0), (0.27, 0.36, 0.22), '#d9b455', 'a', 0.05, color2='#f0d684')
    c.egg((0, 1.52, 0.01), (0.2, 0.2, 0.19), '#e6c56a', 'a', 0.03)
    for q in (-1, 1):
        c.rod((0.2 * q, 1.12, 0), (0.5 * q, 1.12, 0), 0.1, 0.12, '#e6c56a', 'a', 0.04)
        c.egg((0.07 * q, 1.55, 0.18), (0.025, 0.03, 0.02), '#4a3428', 'a', 0.004)
    c.egg((0, 0.72, 0), (0.29, 0.05, 0.24), RED, 'a', 0.01)
    c.egg((0, 1.66, 0), (0.3, 0.035, 0.3), '#8a6240', 'a', 0.01)
    c.egg((0, 1.73, 0), (0.17, 0.12, 0.17), '#8a6240', 'a', 0.02)


def snag(f, c):
    """A thicket of brambles: thick hoops with thorns, darker than anything else on the land."""
    for i in range(6):
        a, r = i * 1.05, 0.95 + 0.12 * (i % 3)
        x, z = 0.5 * sin(a * 2.3), 0.5 * cos(a * 2.3)
        h = 1.25 + 0.25 * (i % 3)
        p = [(x + r * cos(t) * cos(a), -0.3 + h * sin(t) * 1.25, z + r * cos(t) * sin(a)) for t in (pi * k / 5 for k in range(6))]
        f.pipe(p, [0.17, 0.15, 0.12, 0.11, 0.13, 0.16], THORN2 if i % 3 == 0 else THORN, 4)
        for k in (1, 3, 4):
            q = p[k]
            f.lathe(q, [(0.08, 0), (0, 0.34)], '#b8708a', 3, (40 * cos(k * 2 + i), 0, 60 * sin(k * 3 + i)), smooth=False)
    for i in range(4):
        a = i * 1.6
        f.lathe((0.7 * sin(a), 0.9 + 0.2 * (i % 2), 0.7 * cos(a)), [(0.03, -0.06), (0.17, 0.04), (0, 0.1)], ROSE, 5, (20, a * 57, 0), smooth=False)


# ── rocks ──
def rock(size, high, seed):
    def make(f, c):
        for i in range(5):
            a = i * 1.3 + seed
            r = size * (0.55 if i else 0.8)
            d = 0 if not i else size * 0.45
            c.box((d * sin(a), high * (0.32 if i else 0.45), d * cos(a)), (r, high * (0.4 if i else 0.52), r * 0.85), '#8d8f8a', 'a', 0.12, 0.1 * size, turn(12 * sin(seed + i), 50 * i, 14 * cos(seed * 2 + i)), '#aebb7c' if i % 2 == 0 else '#c3c2b2')
    return make


# ── houses ──
def roof(f, a, b, y0, ridge, color, color2, gable=PLASTER, rows=4):
    """A ridge along x, half sizes a and b, from y0 up to `ridge`; each side is laid in rows."""
    f.plate((0, 0, 0), [(-b + 0.35, y0), (b - 0.35, y0), (0, ridge - 0.3)], 2 * a - 0.7, gable, 0, (0, 90, 0))
    slope, lean = math.hypot(b, ridge - y0), math.degrees(math.atan2(ridge - y0, b))
    for s in (-1, 1):
        for i in range(rows):
            t = (i + 0.5) / rows
            f.block((0, y0 + (ridge - y0) * t + 0.03, s * b * (1 - t)), (2 * a - 0.06 * i, 0.13, slope / rows + 0.1), color if i % 2 else color2, 0.0, (s * (lean - 4), 0, 0))
    f.block((0, ridge + 0.05, 0), (2 * a + 0.1, 0.2, 0.3), color2, 0.04)


def window(f, x, y, z, w=0.8, h=0.9, turned=0, lit=True, shutters=RED):
    a = turned * pi / 180
    n = lambda u, d: (x + u * cos(a) + d * sin(a), y, z - u * sin(a) + d * cos(a))  # noqa: E731
    f.block(n(0, 0.02), (w + 0.2, h + 0.2, 0.12), WOOD, 0, (0, turned, 0))
    f.block(n(0, 0.07), (w, h, 0.06), '#ffd98a' if lit else '#54607a', 0, (0, turned, 0), shine=lit)
    f.block(n(0, 0.1), (0.07, h, 0.06), WOOD, 0, (0, turned, 0))
    if shutters:
        for s in (-1, 1):
            f.block(n(s * (w / 2 + 0.27), 0.06), (0.38, h + 0.1, 0.08), shutters, 0, (0, turned, 0))


def frame(f, a, b, h, color=WOOD):
    """Beams of a timber house."""
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.block((sx * a, h / 2 - 0.3, sz * b), (0.26, h + 0.6, 0.26), color, 0)
    for s in (-1, 1):
        for y in (0.12, h - 0.1):
            f.block((0, y, s * b), (2 * a, 0.2, 0.2), color, 0)
            f.block((s * a, y, 0), (0.2, 0.2, 2 * b), color, 0)


def door(f, x, z, color, w=1.1, h=2.0):
    f.block((x, h / 2, z + 0.03), (w + 0.26, h + 0.16, 0.12), DARK, 0)
    f.block((x, h / 2 - 0.03, z + 0.1), (w, h - 0.06, 0.08), color, 0)
    f.block((x + w * 0.32, h * 0.48, z + 0.17), (0.09, 0.09, 0.08), BRASS, 0)
    f.block((x, 0.0, z + 0.4), (w + 0.6, 0.24, 0.8), STONE, 0.03)


def house(a, b, h, ridge, color, color2, doors, shut, chimney=1):
    def make(f, c):
        f.block((0, 0, 0), (2 * a + 0.24, 0.9, 2 * b + 0.24), STONE, 0.05)
        f.block((0, h / 2, 0), (2 * a, h + 1, 2 * b), PLASTER, 0)
        frame(f, a, b, h)
        roof(f, a + 0.4, b + 0.5, h - 0.15, ridge, color, color2)
        door(f, -a * 0.42, b, doors)
        window(f, a * 0.42, 1.5, b, shutters=shut)
        window(f, 0, 1.5, -b, turned=180, shutters=shut)
        window(f, a, 1.5, 0, turned=90, shutters=None)
        if h > 4:
            window(f, a * 0.42, 3.3, b, 0.7, 0.8, shutters=shut)
            window(f, -a * 0.42, 3.3, b, 0.7, 0.8, shutters=shut)
            f.block((0, 2.45, b), (2 * a, 0.2, 0.2), WOOD, 0)
        f.block((chimney * a * 0.55, ridge - 0.5, -b * 0.35), (0.65, 1.9, 0.65), '#a0705a', 0.03)
        f.block((chimney * a * 0.55, ridge + 0.5, -b * 0.35), (0.8, 0.2, 0.8), STONE, 0.02)
    return make


def plain(a, b, y0, ridge, wall, color):
    """A house as it looks from afar: walls and a roof, nothing else."""
    def make(f, c):
        f.block((0, y0 / 2 - 0.4, 0), (2 * a, y0 + 0.9, 2 * b), wall, 0)
        f.plate((0, 0, 0), [(-b - 0.5, y0 - 0.15), (b + 0.5, y0 - 0.15), (0, ridge)], 2 * a + 0.8, color, 0, (0, 90, 0))
    return make


def station(f, c):
    """The post station: blue roof, a letter as its sign, a counter window."""
    house(4, 2.8, 3, 6, '#3f78a8', '#33638e', '#e2a43a', GOLD, -1)(f, c)
    f.block((1.9, 3.35, 3.2), (2.0, 1.25, 0.14), CREAM, 0.03)
    f.plate((1.9, 3.42, 3.29), [(-0.95, 0.52), (0.95, 0.52), (0, -0.2)], 0.05, '#e8d3a4', 0)
    f.lathe((1.9, 3.3, 3.32), [(0.2, -0.05), (0.2, 0.05)], RED, 10, (90, 0, 0), smooth=False)
    f.block((1.9, 1.0, 3.05), (1.9, 0.14, 0.6), PLANK, 0.02)
    for s in (-1, 1):
        f.block((4.6 * s, 1.2, 3.6), (0.16, 2.6, 0.16), WOOD, 0)
        f.lathe((4.6 * s, 2.55, 3.6), [(0.14, 0), (0.2, 0.3), (0, 0.46)], '#ffd98a', 6, shine=True)


def mill(f, c):
    f.lathe((0, 0, 0), [(3.15, -1), (3.1, 0.5), (2.95, 0.6), (2.35, 8.2)], PLASTER, 14)
    f.lathe((0, 0, 0), [(3.25, -1), (3.2, 0.7), (3.0, 0.8)], STONE, 14)
    f.lathe((0, 8.0, 0), [(2.75, 0), (2.5, 0.5), (0, 3.0)], '#b8573a', 12, smooth=False, color2='#d98050')
    door(f, 0, 3.0, '#3f78a8')
    window(f, 0, 4.6, 2.62, 0.6, 0.8, shutters=None)
    window(f, 2.75, 3, 0, 0.6, 0.8, 90, shutters=None)
    f.pipe([(0, 8.6, 1.5), (0, 8.6, 3.4)], 0.2, DARK, 6)


def sails(f, c):
    f.lathe((0, 0, 0), [(0.36, -0.15), (0.36, 0.2), (0, 0.35)], BRASS, 8, (90, 0, 0))
    for i in range(4):
        a = i * 90 + 20
        q = lambda u, v: (u * cos(a * pi / 180) - v * sin(a * pi / 180), u * sin(a * pi / 180) + v * cos(a * pi / 180))  # noqa: E731,B023
        x, y = q(0, 3.0)
        f.block((x, y, 0), (0.16, 6.0, 0.14), DARK, 0, (0, 0, a))
        x, y = q(0.62, 3.6)
        f.block((x, y, 0.04), (1.05, 4.2, 0.04), CREAM, 0, (0, 0, a))
        for k in range(4):
            x, y = q(0.55, 1.6 + 1.3 * k)
            f.block((x, y, 0.09), (1.25, 0.09, 0.06), WOOD, 0, (0, 0, a))


def bricks(f, w, h, d, at=(0, 0, 0), color=STONE, seed=0, step=1.0):
    """A wall as rows of rough stone: the rows stand out by turns, so it reads from afar."""
    x, y, z = at
    n = max(1, round(h / step))
    for i in range(n):
        k = 0.06 if (i + seed) % 2 else 0.0
        f.block((x, y + h * (i + 0.5) / n, z), (w + k, h / n + 0.01, d + k), color if i % 2 else STONE2, 0.05, vary=0.08)


def tower(f, c):
    bricks(f, 8, 9, 8, (0, -2, 0), step=1.5)
    bricks(f, 6, 7, 6, (0, 7, 0), step=1.4, seed=1)
    bricks(f, 4.1, 6.4, 4.1, (0, 14, 0), step=1.3)
    for y, r in ((7, 4.1), (14, 3.1), (20.35, 2.15)):
        f.block((0, y - 0.12, 0), (2 * r, 0.26, 2 * r), '#8e8b80', 0.03)
    # Arches as deep shadows, ivy, and the banner of the old post.
    for a in range(4):
        s, k = sin(a * pi / 2), cos(a * pi / 2)
        f.plate((s * 4.05, 0, k * 4.05), [(-0.9, -0.2), (0.9, -0.2), (0.9, 2.4), (0.5, 3.1), (0, 3.4), (-0.5, 3.1), (-0.9, 2.4)], 0.1, '#5c574f', 0, (0, a * 90, 0))
        f.plate((s * 3.05, 8.6, k * 3.05), [(-0.4, 0), (0.4, 0), (0.4, 1.7), (0, 2.2), (-0.4, 1.7)], 0.1, '#5c574f', 0, (0, a * 90, 0))
        f.plate((s * 2.12, 15.4, k * 2.12), [(-0.6, 4), (0.6, 4), (0.6, 0.4), (0, 0), (-0.6, 0.4)], 0.06, '#3f78a8', 0, (0, a * 90, 0))
        f.lathe((s * 2.17, 18.2, k * 2.17), [(0.3, -0.03), (0.3, 0.03)], GOLD, 8, (90, a * 90, 0), smooth=False)
    for i in range(5):
        a = i * 1.7
        c.egg((4.05 * (1 if i % 2 else -1), 1 + 1.1 * i, 2.6 * sin(a)), (0.25, 1.2, 0.9), '#4f8f3c', 'a', 0.2, color2='#86b54c')


def light(f, c):
    f.lathe((0, 0, 0), [(2.75, -1), (2.7, 5)], PLASTER, 14)
    f.lathe((0, 0, 0), [(2.85, -1), (2.82, 0.8), (2.7, 0.9)], STONE, 14)
    f.lathe((0, 5, 0), [(2.8, -0.12), (2.8, 0.1), (1.7, 0.12)], STONE2, 14)
    for i in range(4):
        f.lathe((0, 5 + 1.45 * i, 0), [(1.7 - 0.05 * i, 0), (1.65 - 0.05 * i, 1.45)], RED if i % 2 == 0 else CREAM, 12)
    f.lathe((0, 10.8, 0), [(1.4, 0), (2.0, 0.15), (2.0, 0.35), (1.0, 0.4)], DARK, 12, smooth=False)
    for i in range(6):
        a = i * pi / 3
        f.block((0.95 * sin(a), 12, 0.95 * cos(a)), (0.1, 1.7, 0.1), DARK, 0)
    f.lathe((0, 12.8, 0), [(1.35, 0), (0, 1.3)], '#3f78a8', 10, smooth=False)
    door(f, 0, 2.62, '#e2a43a')
    window(f, 0, 3.6, 2.66, 0.6, 0.7, shutters=None)


def wall(w, h, d=1.0, teeth=2):
    def make(f, c):
        bricks(f, w, h - 0.5 + 1, d, (0, -1, 0), step=0.85)
        n = teeth
        for i in range(n):
            f.block((-w / 2 + w * (i + 0.5) / n, h - 0.35 - 0.22 * (i % 2), 0), (w / n - 0.08, 0.75, d), STONE if i % 2 else STONE2, 0.06, rough=0.05)
    return make


def pillar(h, broken):
    def make(f, c):
        f.block((0, 0.1, 0), (1.5, 0.5, 1.5), STONE2, 0.05)
        f.lathe((0, 0, 0), [(0.62, -1), (0.6, 0.4), (0.5, 0.5), (0.47, h - 0.4)], STONE, 9)
        if broken:
            f.block((0.05, h - 0.35, 0), (0.8, 0.6, 0.75), STONE2, 0.08, (8, 20, 6), rough=0.08)
        else:
            f.lathe((0, h - 0.45, 0), [(0.47, 0), (0.72, 0.25), (0.72, 0.45)], STONE2, 9, smooth=False)
    return make


def plinth(f, c):
    f.block((0, -0.2, 0), (3.2, 1.6, 3.2), STONE, 0.06)
    f.block((0, 0.95, 0), (3.0, 0.32, 3.0), STONE2, 0.05)


def hall(f, c):
    """The sorting hall: thick walls, a doorway to the south, pigeonholes for letters along the inside. The roof is a model of its own."""
    # In the file the doorway is at -z as in the rules: the yard lies to the south.
    for x, z, w, d in ((-4.5, 0, 1.2, 10), (4.5, 0, 1.2, 10), (0, 5, 10.2, 1.2), (-3.05, -5, 4.1, 1.2), (3.05, -5, 4.1, 1.2)):
        bricks(f, w, 6, d, (x, -1, z), step=1.2, seed=int(x) % 2)
    f.block((0, 4.75, -5), (2.2, 0.5, 1.3), STONE2, 0.04)
    f.plate((0, 5.1, -5.7), [(-1.4, 0), (1.4, 0), (1.4, 1.1), (0, 1.9), (-1.4, 1.1)], 0.2, CREAM, 0.03)
    f.lathe((0, 5.9, -5.85), [(0.34, -0.05), (0.34, 0.05)], RED, 10, (90, 0, 0), smooth=False)
    for i in range(5):
        for k in range(3):
            f.block((-3 + 1.5 * i, 0.8 + 1.05 * k, 4.42), (1.3, 0.9, 0.12), DARK if (i * 2 + k) % 3 else '#e6d8b4', 0)
    f.block((0, 0.05, 0), (8, 0.12, 9), '#7f7a6e', 0)


def hall_roof(f, c):
    f.block((0, 5.25, 0), (10.4, 0.5, 11.4), STONE, 0.05)
    f.block((0, 5.55, 0), (9.6, 0.2, 10.6), '#6d8a4a', 0.04)


def menhir(f, c):
    c.box((0, 1.2, 0), (0.6, 1.95, 0.42), '#8f938c', 'a', 0.1, 0.25, turn(3, 10, 4), '#c6c8b6')
    c.egg((0, 1.9, 0.42), (0.24, 0.24, 0.06), '#5a7f8c', 'a', 0.01)


def well(f, c):
    f.lathe((0, 0, 0), [(1.1, -1), (1.05, 0.85), (1.12, 0.95), (0.8, 0.95), (0.78, 0.3), (0, 0.3)], STONE, 10, smooth=False, color2='#7d8a92')
    for s in (-1, 1):
        f.block((0.95 * s, 1.5, 0), (0.14, 1.9, 0.14), WOOD, 0)
    f.pipe([(-1.1, 2.0, 0), (1.1, 2.0, 0)], 0.07, WOOD, 6)
    roof(f, 1.3, 0.9, 2.3, 3.1, '#b8573a', '#d07048', WOOD, 2)


def cart(f, c):
    f.block((0, 0.85, 0), (1.5, 0.14, 2.9), PLANK, 0.02)
    for s in (-1, 1):
        f.block((0.75 * s, 1.1, 0), (0.1, 0.42, 2.9), WOOD, 0.02)
        for z in (-0.8, 0.8):
            f.hoop((0.92 * s, 0.5, z), 0.46, 0.07, DARK, (0, 0, 90), 12, 5)
            f.block((0.92 * s, 0.5, z), (0.06, 0.86, 0.08), WOOD, 0)
            f.block((0.92 * s, 0.5, z), (0.06, 0.08, 0.86), WOOD, 0)
    for x, z, k in ((0.2, 0.7, 0.5), (-0.3, -0.1, 0.6), (0.25, -0.8, 0.45)):
        f.block((x, 0.92 + k / 2, z), (k * 1.25, k, k), '#c9a368' if k < 0.55 else '#e0c48e', 0.03, (0, 30 * x, 0))


def stall(f, c):
    f.block((0, 0.5, 0), (3, 1.05, 1.5), PLANK, 0.02, color2=WOOD)
    f.block((0, 1.07, 0), (3.2, 0.1, 1.7), WOOD, 0.02)
    for sx in (-1, 1):
        f.block((1.45 * sx, 1.4, -0.7), (0.12, 2.8, 0.12), WOOD, 0)
        f.block((1.45 * sx, 1.25, 0.75), (0.12, 2.5, 0.12), WOOD, 0)
    for i in range(6):
        f.block((-1.4 + 0.56 * i, 2.65, 0), (0.56, 0.06, 2.2), RED if i % 2 else CREAM, 0, (12, 0, 0))
    for i, k in enumerate(('#d9482b', '#e8a13a', '#7fae3f')):
        for j in range(4):
            c.egg((-1.0 + i + 0.22 * (j % 2), 1.2, -0.2 + 0.24 * (j // 2)), (0.13, 0.12, 0.13), k, 'a', 0.002)


def fence(f, c):
    for x in (-1.45, 0, 1.45):
        f.block((x, 0.4, 0), (0.16, 1.4, 0.16), WOOD, 0.02)
    for y in (0.45, 0.85):
        f.block((0, y, 0.09), (3.1, 0.14, 0.07), PLANK, 0, (0, 0, 1.5))


def hut(f, c):
    f.lathe((0, 0, 0), [(2.35, -1), (2.3, 1.9)], '#b9a88a', 12)
    f.lathe((0, 1.7, 0), [(2.9, 0), (2.7, 0.3), (1.5, 1.7), (0, 2.5)], '#d9b65e', 12, color2='#a98438', smooth=False)
    door(f, 0, 2.2, '#5f8f6a', 1.0, 1.75)
    window(f, 2.18, 1.1, 0.6, 0.5, 0.5, 75, shutters=None)


def crate(f, c):
    f.block((0, 0.5, 0), (0.94, 0.94, 0.94), PLANK, 0)
    for y in (0.08, 0.92):
        for s in (-1, 1):
            f.block((0, y, 0.45 * s), (1.0, 0.16, 0.12), WOOD, 0)
            f.block((0.45 * s, y, 0), (0.12, 0.16, 1.0), WOOD, 0)


def hay(f, c):
    c.egg((0, 0.45, 0), (0.85, 0.95, 0.85), '#d3a944', 'a', 0.05, color2='#f2d574')


def letterbox(f, c):
    """The one thing that is this red: seen from far it means rest."""
    f.block((0, -0.1, 0), (0.75, 0.5, 0.75), STONE, 0.05)
    f.lathe((0, 0.1, 0), [(0.34, 0), (0.3, 0.12), (0.3, 1.15), (0.38, 1.18), (0.38, 1.3), (0.2, 1.5), (0, 1.55)], RED, 12)
    f.block((0, 1.02, 0.3), (0.36, 0.09, 0.06), DARK, 0)
    f.block((0, 0.72, 0.3), (0.34, 0.26, 0.04), CREAM, 0)
    f.lathe((0, 1.62, 0), [(0.05, 0), (0.09, 0.1), (0, 0.2)], GOLD, 6)


def sign(f, c):
    f.block((0, 0.9, 0), (0.16, 2.4, 0.16), WOOD, 0.02)
    f.plate((0.35, 1.75, 0.1), [(-0.6, -0.18), (0.45, -0.18), (0.7, 0), (0.45, 0.18), (-0.6, 0.18)], 0.08, PLANK, 0)
    f.plate((-0.3, 1.3, 0.1), [(0.55, -0.16), (-0.4, -0.16), (-0.62, 0), (-0.4, 0.16), (0.55, 0.16)], 0.08, PLANK, 0)


def bridge(f, c):
    for i in range(15):
        f.block((0, 1.68, -7 + i), (3.0, 0.14, 0.9), PLANK if i % 2 else '#a0774a', 0)
    for s in (-1, 1):
        f.block((1.35 * s, 1.5, 0), (0.22, 0.3, 15), WOOD, 0)
        for z in (-6.8, -2.3, 2.3, 6.8):
            f.block((1.45 * s, 0.8, z), (0.24, 4.4, 0.24), DARK, 0)
        f.block((1.45 * s, 2.75, 0), (0.12, 0.12, 14), WOOD, 0)


def pier(f, c):
    for i in range(10):
        f.block((0, 0.83, -4.5 + i), (2.4, 0.14, 0.9), PLANK if i % 2 else '#a0774a', 0)
    for s in (-1, 1):
        for z in (-4.6, 0, 4.6):
            f.lathe((1.15 * s, -2, z), [(0.15, 0), (0.15, 3.4)], DARK, 6)


def chest(open):
    def make(f, c):
        f.block((0, 0.26, 0), (1.05, 0.52, 0.7), PLANK, 0.02)
        for x in (-0.42, 0.42):
            f.block((x, 0.26, 0), (0.12, 0.56, 0.75), BRASS, 0.01)
        tip, y, z = ((-62, 0, 0), 0.86, -0.36) if open else ((0, 0, 0), 0.52, 0)
        f.lathe((-0.52, y, z), [(0.36, 0), (0.36, 1.04)], '#a5673c', 10, (tip[0], 0, -90), smooth=False)
        if not open:
            f.block((0, 0.56, 0.37), (0.2, 0.24, 0.08), GOLD, 0.01)
        else:
            f.block((0, 0.5, 0.0), (0.85, 0.06, 0.5), '#ffe08a', 0, shine=True)
    return make


def bell(f, c):
    """Hangs in a frame; its foot is where it stands."""
    for s in (-1, 1):
        f.block((0.75 * s, 0.9, 0), (0.18, 2.0, 0.24), WOOD, 0.02)
    f.block((0, 1.92, 0), (1.9, 0.2, 0.3), WOOD, 0.03)


def bell_cup(f, c):
    """Its hinge is the origin."""
    f.lathe((0, 0, 0), [(0.0, -0.98), (0.5, -1.0), (0.56, -0.98), (0.42, -0.7), (0.34, -0.3), (0.16, -0.08), (0, -0.04)], BRASS, 12, color2='#b07c2c')
    f.lathe((0, -1.12, 0), [(0, 0), (0.12, 0.1), (0.05, 0.25)], DARK, 6)


def heart(f, c):
    """A bulb of brambles; what glows in it is the letters nobody brought."""
    for i in range(8):
        a = i * pi / 4
        p = [(r * sin(a + k * 0.28), y, r * cos(a + k * 0.28)) for k, (r, y) in enumerate(((1.3, -0.4), (0.95, 0.3), (0.85, 1.0), (0.62, 1.7), (0.22, 2.3), (0.35, 2.75)))]
        f.pipe(p, [0.24, 0.2, 0.18, 0.15, 0.1, 0.04], THORN if i % 2 else THORN2, 5)
        f.lathe(p[2], [(0.08, 0), (0, 0.42)], '#b8708a', 4, (0, 0, 0) if i % 2 else (70, a * 57, 0), smooth=False)
        f.lathe(p[1], [(0.09, 0), (0, 0.45)], '#b8708a', 4, (80, a * 57, 0), smooth=False)
    f.lathe((0, 0.2, 0), [(0, 0), (0.55, 0.5), (0.5, 1.2), (0, 1.8)], '#ff7fb0', 8, shine=True)


def bloom(f, c):
    """What stands in the place of a broken heart."""
    for i in range(9):
        a, r = i * 0.7, 0.5 + 0.16 * (i % 3) * 2
        x, z, h = r * sin(a), r * cos(a), 0.45 + 0.2 * (i % 3)
        f.plate((x, -0.05, z), [(-0.03, 0), (0.03, 0), (0.02, h), (-0.02, h)], 0.04, '#5c8f3e', 0)
        f.lathe((x, h - 0.05, z), [(0.04, 0), (0.24, 0.12), (0.12, 0.14), (0, 0.07)], ROSE if i % 2 else CREAM, 7, (14 * cos(a), a * 57, 14 * sin(a)), smooth=False)
    c.egg((0, 0.1, 0), (0.9, 0.24, 0.9), '#5c9a45', 'a', 0.05, color2='#a4cc5c')


def door_hall(f, c):
    f.block((0, 1.9, 0), (2.5, 5.7, 0.5), '#8b8472', 0.05)
    for y in (0.6, 2.2, 3.8):
        f.block((0, y, -0.28), (2.3, 0.2, 0.12), BRASS, 0.02)
    for i in range(3):
        f.lathe((-0.7 + 0.7 * i, 3.0, -0.3), [(0.22, -0.06), (0.3, 0.02), (0.1, 0.1)], '#6aa7b8', 8, (-90, 0, 0), smooth=False)


def gate(f, c):
    """A wall of brambles across the pass, as wide as the gap."""
    for i in range(16):
        x = -13 + 26 * i / 15
        h = 10 + 3 * sin(i * 1.9)
        s = 1 if i % 2 else -1
        p = [(x + s * 1.8 * sin(k * 0.9 + i), -4 + (h + 4) * k / 6, 0.9 * cos(k * 1.3 + i)) for k in range(7)]
        f.pipe(p, [0.6, 0.55, 0.5, 0.42, 0.34, 0.24, 0.08], THORN if i % 3 else THORN2, 6)
        for k in (2, 3, 4, 5):
            f.lathe(p[k], [(0.2, 0), (0, 1.0)], '#b8708a', 4, (-60 if k % 2 else 60, 40 * i, 50 * s), smooth=False)
    for i in range(6):
        y = 0.5 + 1.7 * i
        f.pipe([(-13, y, 0.5), (-6, y + 1.4, -0.7), (0, y + 0.2, 0.8), (6, y + 1.6, -0.6), (13, y, 0.4)], [0.35, 0.3, 0.32, 0.3, 0.35], THORN2 if i % 2 else THORN, 6)
    for i in range(11):
        f.lathe((-11 + 2.2 * i, 2 + (i * 37 % 7), -1.0), [(0.1, -0.1), (0.5, 0.05), (0.3, 0.3), (0, 0.15)], ROSE, 7, (-70, 0, 0), smooth=False)


def horn(f, c):
    """The post horn: one round and a bell, brass with a red cord."""
    n = 16
    p = [(0.17 * sin(a), 0.17 * cos(a), 0.05 * i / n) for i, a in ((i, 2 * pi * i / n * 1.18 - 0.5) for i in range(n + 1))]
    f.pipe([(-0.36, 0.17, -0.02)] + p + [(p[-1][0] + 0.12, p[-1][1] - 0.02, 0.06), (p[-1][0] + 0.26, p[-1][1] - 0.05, 0.06)], [0.016] + [0.018 + 0.001 * i for i in range(n + 1)] + [0.05, 0.11], BRASS, 7)
    f.pipe([(-0.12, 0.12, 0.03), (-0.05, -0.02, 0.05), (0.06, -0.3, 0.05)], 0.012, RED, 5)


def bird(f, c):
    """A letter that folded itself: body and head; the wings are models of their own."""
    f.plate((0, 0, 0), [(-0.26, -0.02), (0.1, -0.07), (0.22, 0.02), (0.36, 0.13), (0.2, 0.09), (-0.1, 0.07), (-0.36, 0.14)], 0.05, CREAM, 0, (0, -90, 0), color2='#f0dcae')
    f.block((0, 0.0, 0.0), (0.09, 0.05, 0.05), RED, 0)


def wing(f, c):
    """Hinge at the origin, to +x."""
    f.plate((0, 0, 0), [(0, -0.12), (0.12, -0.17), (0.46, 0.02), (0.2, 0.14), (0, 0.13)], 0.012, '#ffffff', 0, (90, 0, 0), color2=CREAM)


def leafbit(f, c):
    f.plate((0, 0, 0), [(-0.07, 0), (0, -0.05), (0.09, 0), (0, 0.05)], 0.01, '#9a5a78', 0)


def far_tree(low, high, w, h):
    def make(f, c):
        f.lathe((0, 0, 0), [(w * 0.6, h * 0.22), (w, h * 0.5), (0, h)], high, 5, smooth=False, color2=low)
    return make


def far_snag(f, c):
    f.lathe((0, 0, 0), [(1.5, 0), (1.25, 1.1), (0.4, 1.7), (0, 1.5)], THORN2, 6, smooth=False, color2=THORN)
    f.lathe((0.5, 0, 0.4), [(0.12, 1), (0, 2.3)], "#b8708a", 3, smooth=False)


def kite(f, c):
    """The mail kite over the courier's head: cloth on two spars."""
    for s in (-1, 1):
        f.plate((0, 0, 0), [(0, 0.55), (1.35 * s, 0.1), (1.2 * s, -0.28), (0.55 * s, -0.36), (0, -0.62)], 0.03, '#e8553a' if s < 0 else '#f2c14a', 0, (90, 0, -13 * s))
        f.pipe([(0, 0.02, 0.5), (1.3 * s, -0.3, -0.05)], 0.022, WOOD, 5)
        f.pipe([(0.34 * s, -0.07, 0.1), (0.24 * s, -0.42, 0.06)], 0.018, WOOD, 5)
    f.pipe([(0, 0.03, -0.62), (0, 0.03, 0.6)], 0.024, WOOD, 5)
    f.pipe([(-0.3, -0.42, 0.06), (0.3, -0.42, 0.06)], 0.022, WOOD, 6)
    f.block((0, 0.05, -0.1), (0.42, 0.03, 0.28), CREAM, 0)


if __name__ == "__main__":
    run({
    'oak': (oak, 230, 6, dict(soft=True)), 'pine': (pine, 0, 8), 'birch': (birch, 200, 7, dict(soft=True)), 'old': (old, 1100, 16, dict(soft=True)),
    'bush': (bush, 90, 2.4, dict(soft=True)), 'fern': (fern, 0, 2), 'reed': (reed, 0, 2.6), 'wheat': (wheat, 0, 2), 'cabbage': (cabbage, 90, 1.2), 'tuft': (tuft, 0, 1), 'mead': (mead, 0, 1.6), 'briar': (briar, 0, 20), 'dummy': (dummy, 170, 2.4, dict(soft=True)),
    'flower-a': (flower('#fff6e0', '#f2c14a'), 0, 1), 'flower-b': (flower('#f0b93a', '#c9603c'), 0, 1), 'flower-c': (flower('#8fa8ec', '#fff3d6'), 0, 1), 'snag': (snag, 0, 3.6),
    'rock-a': (rock(1.2, 1.5, 1), 90, 3.4, dict(soft=True)), 'rock-b': (rock(0.8, 1.0, 2), 70, 2.4, dict(soft=True)), 'rock-c': (rock(2.0, 3.4, 4), 150, 6, dict(soft=True)),
    'house-a': (house(3.5, 2.7, 2.9, 5.7, '#c9603c', '#b14f30', '#3f78a8', '#4f8f6a'), 0, 9), 'house-b': (house(2.8, 2.5, 4.3, 6.9, '#7a5a94', '#694b82', '#d9a441', RED, -1), 0, 9), 'house-c': (house(4.4, 2.6, 2.6, 5.2, '#4f8f82', '#417a70', '#a5482f', GOLD), 0, 10.5),
    'far-house-a': (plain(3.5, 2.7, 2.9, 5.7, PLASTER, '#c9603c'), 0, 9), 'far-house-b': (plain(2.8, 2.5, 4.3, 6.9, PLASTER, '#7a5a94'), 0, 9), 'far-house-c': (plain(4.4, 2.6, 2.6, 5.2, PLASTER, '#4f8f82'), 0, 9), 'station': (station, 0, 11), 'mill': (mill, 0, 13), 'sails': (sails, 0, 13), 'tower': (tower, 420, 25, dict(soft=True)), 'light': (light, 0, 17),
    'wall-long': (wall(6, 3.4, 1, 5), 0, 7), 'wall-low': (wall(5, 1.5, 1, 4), 0, 6), 'wall-end': (wall(3.2, 4.6, 1, 2), 0, 6.5), 'pillar': (pillar(4.4, False), 0, 6), 'stub': (pillar(1.6, True), 0, 3), 'plinth': (plinth, 0, 4),
    'hall': (hall, 0, 16), 'hall-roof': (hall_roof, 0, 16), 'menhir': (menhir, 130, 4, dict(soft=True)), 'well': (well, 0, 4.6), 'cart': (cart, 0, 4), 'stall': (stall, 260, 4.4), 'fence': (fence, 0, 3.6), 'hut': (hut, 0, 6.5), 'crate': (crate, 0, 1.7), 'hay': (hay, 90, 2.4, dict(soft=True)),
    'letterbox': (letterbox, 0, 2.4), 'sign': (sign, 0, 2.8), 'bridge': (bridge, 0, 17), 'pier': (pier, 0, 12), 'chest': (chest(False), 0, 1.6), 'chest-open': (chest(True), 0, 2), 'bell': (bell, 0, 2.6), 'bell-cup': (bell_cup, 0, 1.6), 'heart': (heart, 0, 4), 'bloom': (bloom, 160, 2.4, dict(soft=True)),
    'door-hall': (door_hall, 0, 6), 'gate': (gate, 0, 30), 'horn': (horn, 0, 0.9), 'bird': (bird, 0, 0.9), 'wing': (wing, 0, 1), 'leafbit': (leafbit, 0, 0.3), 'kite': (kite, 0, 3.2),
    'far-snag': (far_snag, 0, 4), 'far-oak': (far_tree('#437c38', '#7dab48', 2.1, 5.6), 0, 7), 'far-pine': (far_tree('#275a4a', '#4f8a5e', 1.7, 7.4), 0, 8), 'far-birch': (far_tree('#7fae3f', '#c3cf60', 1.4, 5.8), 0, 7),
}, os.path.join(here, '..', 'assets'))
