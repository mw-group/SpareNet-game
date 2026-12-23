"""Things that only make the island nicer; the player buys them for coins.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P decor.py -- [name ...] [--look folder]

Writes assets/x-<name>.glb in metres; the front is +z, y = 0 is the ground.
"""

import math
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
from kit import run  # noqa: E402
from props import CORAL, CREAM, LAMP, PALE, SEA, SEA2, STONE, STONE2, STONE3, WOOD, WOOD2, WOOD3, blades, ring, rnd  # noqa: E402

PINK, GOLD, GREEN = '#ff9fc0', '#f6c044', '#4f9e4b'


def flowers(f, c):
    f.block((0, 0.16, 0), (2.5, 0.3, 0.8), WOOD, 0.04, color2=WOOD2)
    f.block((0, 0.3, 0), (2.3, 0.06, 0.62), '#6e4a34', 0.02)
    r = rnd(8)
    for i in range(15):
        x, z = -1.05 + (i % 8) * 0.3 + r.uniform(-0.05, 0.05), -0.16 if i < 8 else 0.16
        h = r.uniform(0.2, 0.36)
        f.pipe([(x, 0.3, z), (x, 0.32 + h, z)], 0.02, GREEN, 4)
        col = [CORAL, GOLD, '#ffffff', PINK][i % 4]
        f.lathe((x, 0.3 + h, z), [(0.03, 0), (0.12, 0.05), (0.09, 0.1), (0, 0.12)], col, 8)
        f.lathe((x, 0.38 + h, z), [(0.045, 0), (0, 0.05)], '#ffe27a' if i % 4 != 1 else '#c9803a', 6)
    for i in range(6):
        blades(f, -1.0 + i * 0.4, 0.3, 0.02, 4, 0.2, GREEN, 0.05, 0.12, i)


def pond(f, c):
    for i, (x, z) in enumerate(ring(16, 1)):
        f.block((x * 1.12, 0.1, z * 0.82), (0.46, 0.26, 0.36), [STONE, STONE3, STONE2][i % 3], 0.08, (0, math.degrees(math.atan2(x, z)), 0), rough=0.02)
    f.lathe((0, 0.05, 0), [(0.86, 0), (0.86, 0.06), (0, 0.07)], '#5fc3d6', 20, shine=True)
    for x, z, s in ((0.4, 0.2, 0.2), (0.1, -0.35, 0.16), (-0.42, 0.1, 0.18)):
        f.lathe((x, 0.125, z), [(s, 0), (s, 0.015), (0, 0.02)], GREEN, 10)
    f.lathe((0.4, 0.14, 0.2), [(0.03, 0), (0.12, 0.06), (0.06, 0.12), (0, 0.13)], PINK, 8)
    for x, z in ((-0.95, -0.6), (-0.8, -0.72)):
        f.pipe([(x, 0, z), (x + 0.03, 0.7, z)], 0.02, '#7a9a4a', 4)
        f.pipe([(x + 0.03, 0.62, z), (x + 0.03, 0.84, z)], 0.045, '#8a5a36', 6)


def scarecrow(f, c):
    f.block((0, 0.7, 0), (0.1, 1.5, 0.1), WOOD2, 0.02)
    f.block((0, 1.14, 0), (1.3, 0.08, 0.08), WOOD2, 0.02)
    f.block((0, 0.96, 0.02), (0.56, 0.62, 0.28), SEA, 0.08, color2=SEA2)
    f.block((0.1, 0.86, 0.17), (0.18, 0.18, 0.03), GOLD, 0.01, (0, 0, 8))
    for s in (-1, 1):
        f.block((s * 0.42, 1.13, 0.01), (0.36, 0.2, 0.2), SEA, 0.05)
        for k in range(4):
            f.pipe([(s * 0.6, 1.13, 0), (s * 0.76, 1.06 + k * 0.05, (k % 2) * 0.06)], 0.016, GOLD, 4)
    f.lathe((0, 1.27, 0), [(0.1, 0), (0.22, 0.1), (0.23, 0.22), (0.15, 0.36), (0, 0.4)], CREAM, 12)
    for x in (-0.09, 0.09):
        f.block((x, 1.5, 0.215), (0.05, 0.05, 0.02), '#3b2f3a', 0.01)
    f.pipe([(-0.08, 1.4, 0.21), (0, 1.375, 0.225), (0.08, 1.4, 0.21)], 0.012, CORAL, 4)
    f.lathe((0, 1.58, 0), [(0.42, 0), (0.4, 0.04), (0.2, 0.08), (0.14, 0.3), (0, 0.36)], '#e3bd6a', 14)
    f.lathe((0, 1.645, 0), [(0.21, 0), (0.19, 0.07)], CORAL, 14)


def swing(f, c):
    for s in (-1, 1):
        for z in (-0.5, 0.5):
            f.pipe([(s * 1.15, 0, z), (s * 1.0, 2.15, 0)], 0.06, WOOD, 7)
    f.pipe([(-1.15, 2.13, 0), (1.15, 2.13, 0)], 0.07, WOOD2, 8)
    for x in (-0.42, 0.42):
        f.pipe([(x, 2.1, 0), (x, 0.62, 0)], 0.022, '#e6d4a8', 5)
    f.block((0, 0.58, 0), (1.06, 0.07, 0.4), CORAL, 0.02)
    for i in range(7):
        x = -0.9 + i * 0.3
        f.lathe((x, 2.12, 0.06), [(0.03, 0), (0.1, 0.05), (0, 0.11)], [PINK, '#ffffff', GOLD][i % 3], 7)


def parasol(f, c):
    f.pipe([(0, 0, 0), (0, 2.1, 0)], 0.04, PALE, 7)
    n = 10
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for k in range(3):
            t = (k + 0.5) / 3
            m = (a + b) / 2
            f.block((math.sin(m) * 1.12 * t, 2.12 - 0.4 * t * t, math.cos(m) * 1.12 * t), (0.71 * t + 0.03, 0.035, 0.42), [CORAL, CREAM][i % 2], 0.008, (17 * t + 5, math.degrees(m), 0), vary=0)
    f.lathe((0, 2.1, 0), [(0.07, 0), (0, 0.1)], GOLD, 8)
    for s in (-1, 1):
        f.block((s * 0.75, 0.3, 0.45), (0.56, 0.05, 0.9), [SEA, GOLD][s > 0], 0.015, (4, 0, 0))
        f.block((s * 0.75, 0.6, -0.2), (0.56, 0.05, 0.75), [SEA, GOLD][s > 0], 0.015, (58, 0, 0))
        for x in (-0.28, 0.28):
            f.block((s * 0.75 + x, 0.27, 0.35), (0.05, 0.05, 1.15), WOOD, 0.01)
            for z in (0.85, -0.1):
                f.block((s * 0.75 + x, 0.13, z), (0.05, 0.28, 0.05), WOOD2, 0.01)


def hammock(f, c):
    for s in (-1, 1):
        f.pipe([(s * 1.5, 0, 0), (s * 1.62, 1.5, 0)], 0.075, WOOD2, 8)
        f.lathe((s * 1.62, 1.48, 0), [(0.1, 0), (0, 0.09)], WOOD3, 8)
        for z in (-0.3, 0, 0.3):
            f.pipe([(s * 1.6, 1.32, 0), (s * 1.12, 0.92, z)], 0.014, '#e6d4a8', 4)
    n = 9
    for i in range(n):
        x = -1.12 + 2.24 * (i + 0.5) / n
        y = 0.5 + 0.42 * (x / 1.12) ** 2
        f.block((x, y, 0), (0.27, 0.05, 0.86), [SEA, CREAM][i % 2], 0.012, (0, 0, math.degrees(math.atan(0.75 * x / 1.12))), vary=0)
    f.block((-0.75, 0.8, 0), (0.34, 0.14, 0.5), CORAL, 0.06, (0, 0, -24))


def garland(f, c):
    for s in (-1, 1):
        f.pipe([(s * 2.1, 0, 0), (s * 2.1, 2.7, 0)], 0.06, WOOD2, 8)
        f.lathe((s * 2.1, 2.68, 0), [(0.1, 0), (0, 0.12)], GOLD, 8)
    pts = [(-2.1 + i * 0.35, 2.6 - 0.42 * (1 - ((i - 6) / 6) ** 2), 0) for i in range(13)]
    f.pipe(pts, 0.014, '#5b4a3a', 4)
    for i in range(1, 12, 2):
        x, y, _ = pts[i]
        col = [LAMP, CORAL, '#9fd6c8'][(i // 2) % 3]
        f.lathe((x, y - 0.42, 0), [(0.07, 0), (0.17, 0.08), (0.19, 0.18), (0.17, 0.28), (0.07, 0.36)], col, 10, shine=True)
        f.lathe((x, y - 0.07, 0), [(0.08, 0), (0.05, 0.05)], WOOD3, 8)


def telescope(f, c):
    for x, z in ring(3, 0.42, 0.5):
        f.pipe([(x, 0, z), (0, 1.0, 0)], 0.04, WOOD2, 6)
    f.lathe((0, 0.98, 0), [(0.09, 0), (0.09, 0.12)], '#b98a3c', 9)
    d = (0.0, 0.42, 0.9)
    at = lambda t: (0, 1.16 + d[1] * t, d[2] * t)  # noqa: E731
    f.pipe([at(-0.55), at(-0.1)], 0.07, '#b98a3c', 10)
    f.pipe([at(-0.12), at(0.42)], 0.1, SEA, 10)
    f.pipe([at(0.4), at(0.72)], 0.13, SEA2, 10)
    f.pipe([at(0.7), at(0.76)], 0.15, '#b98a3c', 10)


def birdbath(f, c):
    f.lathe((0, 0, 0), [(0.3, 0), (0.24, 0.1), (0.11, 0.18), (0.1, 0.62), (0.2, 0.72)], STONE3, 12)
    f.lathe((0, 0.7, 0), [(0.2, 0), (0.5, 0.12), (0.52, 0.18), (0.44, 0.18), (0.4, 0.12)], STONE, 16)
    f.lathe((0, 0.845, 0), [(0.43, 0), (0.43, 0.006), (0, 0.012)], '#7fd3e2', 16, shine=True)
    for x, z, a, col in ((0.34, 0.24, -40, SEA), (-0.4, 0.05, 60, CORAL)):
        f.lathe((x, 0.87, z), [(0.03, 0), (0.1, 0.05), (0.1, 0.12), (0.04, 0.18)], col, 8)
        f.lathe((x, 1.02, z), [(0.05, 0), (0.075, 0.05), (0.05, 0.11), (0, 0.13)], col, 8)
        s, q = math.sin(math.radians(a)), math.cos(math.radians(a))
        f.pipe([(x - s * 0.06, 1.07, z + q * 0.05), (x - s * 0.13, 1.06, z + q * 0.13)], 0.02, GOLD, 5)
        f.pipe([(x + s * 0.05, 0.97, z - q * 0.07), (x + s * 0.16, 1.03, z - q * 0.2)], 0.03, col, 5)


def signpost(f, c):
    f.pipe([(0, 0, 0), (0.03, 1.9, 0)], 0.075, WOOD2, 8)
    f.lathe((0.03, 1.88, 0), [(0.11, 0), (0, 0.12)], CORAL, 8)
    for y, s, col, a in ((1.55, 1, SEA, 6), (1.22, -1, CORAL, -4), (0.9, 1, GOLD, 3)):
        f.block((s * 0.36, y, 0.07), (0.8, 0.24, 0.05), col, 0.02, (0, 0, a))
        f.block((s * 0.78, y + s * math.sin(math.radians(a)) * 0.42, 0.07), (0.17, 0.17, 0.05), col, 0.015, (0, 0, a + 45))
        for k in range(3):
            f.block((s * (0.16 + k * 0.17), y + s * math.sin(math.radians(a)) * (0.16 + k * 0.17) - s * 0.0, 0.1), (0.1, 0.035, 0.015), CREAM, 0.005, (0, 0, a))


def pinwheels(f, c):
    for i, (x, h) in enumerate(((-0.75, 0.95), (-0.25, 1.25), (0.28, 1.0), (0.78, 1.2))):
        f.pipe([(x, 0, 0), (x, h, 0)], 0.025, PALE, 6)
        for k in range(6):
            a = 60 * k + i * 14
            s, q = math.sin(math.radians(a)), math.cos(math.radians(a))
            f.block((x + s * 0.17, h + q * 0.17, 0.05), (0.15, 0.28, 0.025), [CORAL, GOLD, SEA, PINK, '#ffffff', GREEN][(k * (1 + i % 2) + i) % 6], 0.008, (0, 24, -a))
        f.lathe((x, h - 0.035, 0.07), [(0.05, 0), (0.05, 0.07)], GOLD, 8)


def castle(f, c):
    sand, dark = '#efcf92', '#d8b272'
    f.block((0, 0.12, 0), (1.4, 0.26, 1.2), sand, 0.08, color2=dark)
    f.block((0, 0.42, -0.05), (0.8, 0.4, 0.7), sand, 0.05, color2=dark)
    for x, z in ((-0.52, 0.42), (0.52, 0.42), (-0.52, -0.42), (0.52, -0.42)):
        f.lathe((x, 0.2, z), [(0.22, 0), (0.19, 0.42), (0.23, 0.46), (0.23, 0.54), (0, 0.55)], sand, 10)
    f.lathe((0, 0.58, -0.05), [(0.24, 0), (0.21, 0.5), (0.26, 0.54), (0, 0.86)], sand, 10)
    f.block((0, 0.36, 0.31), (0.24, 0.32, 0.04), '#a8814c', 0.02)
    f.pipe([(0, 1.36, -0.05), (0, 1.85, -0.05)], 0.018, PALE, 5)
    f.block((0.16, 1.73, -0.05), (0.3, 0.2, 0.02), CORAL, 0.006)
    for x, z in ((0.0, 0.62), (-0.35, 0.6), (0.36, 0.6)):
        f.lathe((x, 0.23, z), [(0.09, 0), (0.05, 0.05), (0, 0.06)], '#fff3e0', 7)
    f.lathe((0.95, 0, 0.3), [(0.15, 0), (0.2, 0.3)], SEA, 10)
    f.lathe((0.95, 0.24, 0.3), [(0.18, 0), (0, 0.06)], sand, 10)


ALL = {'x-' + fn.__name__: (fn, 0, s) for fn, s in ((flowers, 3), (pond, 3), (scarecrow, 2.6), (swing, 3.2), (parasol, 3.4), (hammock, 4), (garland, 5), (telescope, 2.6), (birdbath, 2), (signpost, 2.8), (pinwheels, 2.6), (castle, 2.8))}

if __name__ == '__main__':
    run(ALL, os.path.join(here, '..', 'assets'), 1.0, view=25, high=5)
