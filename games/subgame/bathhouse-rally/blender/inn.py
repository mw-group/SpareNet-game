"""Everything of the inn that does not move by itself: the table, the two bats and the four places.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P inn.py -- [name ...] [--look folder]

Writes assets/table.glb, bat0.glb, bat1.glb, room0-3.glb. One unit is one metre, the net stands at z = 0. Both players look
at the other end, so every room is the same from both sides: half of it is made and set down twice, turned round.
"""

import math
import os
import sys

import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
import forge  # noqa: E402
import sculpt  # noqa: E402
from kit import run  # noqa: E402

forge.FRONT = sculpt.FRONT = -1
sin, cos, pi = math.sin, math.cos, math.pi


def table(f, c):
    top, w, l = 0.76, 0.7625, 1.37
    f.block((0, top - 0.015, 0), (w * 2, 0.03, l * 2), '#1f6a78', 0, vary=0)
    for s in (-1, 1):
        f.block((s * (w - 0.011), top + 0.001, 0), (0.022, 0.003, l * 2), '#fff6e4', 0, vary=0)
        f.block((0, top + 0.001, s * (l - 0.011)), (w * 2, 0.003, 0.022), '#fff6e4', 0, vary=0)
        f.block((s * (w + 0.012), top - 0.025, 0), (0.026, 0.05, l * 2 + 0.05), '#b9824d', 0.006)
        f.block((0, top - 0.025, s * (l + 0.012)), (w * 2 + 0.05, 0.05, 0.026), '#b9824d', 0.006)
        f.block((0, top - 0.09, s * (l - 0.16)), (w * 2 - 0.1, 0.1, 0.05), '#8f5e36', 0.008)
        for x in (-1, 1):
            f.block((x * (w - 0.1), 0.35, s * (l - 0.2)), (0.075, 0.7, 0.075), '#a66f3f', 0.012, taper=1.25)
            f.block((x * (w - 0.1), 0.02, s * (l - 0.2)), (0.1, 0.04, 0.1), '#5d3a24', 0.01)
        f.block((s * (w - 0.1), 0.24, 0), (0.05, 0.06, l * 2 - 0.4), '#8f5e36', 0.01)
        # Holders of the net.
        f.block((s * (w + 0.055), top + 0.055, 0), (0.03, 0.2, 0.03), '#3a3340', 0.006)
        f.block((s * (w + 0.03), top - 0.03, 0), (0.09, 0.05, 0.05), '#3a3340', 0.008)
    f.block((0, top + 0.001, 0), (0.008, 0.003, l * 2), '#d8ecec', 0, vary=0)


def bat(rubber, back):
    def make(f, c):
        n = 18
        def disc(r, z0, z1, color, dy=0.0):  # noqa: E306
            f.plate((0, 0.115 + dy, (z0 + z1) / 2), [(r * sin(2 * pi * i / n), r * 1.04 * cos(2 * pi * i / n)) for i in range(n)], z1 - z0, color, 0.002, vary=0)
        disc(0.083, -0.006, 0.006, '#e2b57e')
        disc(0.08, 0.006, 0.011, rubber, 0.004)
        disc(0.08, -0.011, -0.006, back, 0.004)
        f.block((0, 0.036, 0), (0.05, 0.03, 0.024), '#d39d62', 0.006, vary=0)
        f.block((0, -0.018, 0), (0.028, 0.1, 0.026), '#c98b50', 0.007, vary=0)
        f.block((0, -0.018, 0), (0.0285, 0.012, 0.0265), '#8f3a2c', 0.004, vary=0)
    return make


# ── parts of the rooms ──
class Half:
    """Hands every piece on twice: as it is, and turned round to the other end."""

    def __init__(self, f):
        self.f = f

    def _both(self, name, at, args, k, turn=None):
        for d in (1, -1):
            t = k.get('turn', (0, 0, 0))
            q = dict(k)
            if d < 0:
                q['turn'] = (t[0], t[1] + 180, t[2])
            getattr(self.f, name)((at[0] * d, at[1], at[2] * d), *args, **q)

    def block(self, at, *a, **k):
        self._both('block', at, a, k)

    def lathe(self, at, *a, **k):
        self._both('lathe', at, a, k)

    def plate(self, at, *a, **k):
        self._both('plate', at, a, k)

    def pipe(self, pts, *a, **k):
        for d in (1, -1):
            self.f.pipe([(x * d, y, z * d) for x, y, z in pts], *a, **k)


def boards(f, x0, x1, z0, z1, wide, colors, long=2.2, top=0.0, gap=0.008):
    n, k, x = 0, 0, x0
    while x < x1 - 0.01:
        z = z0 - (k % 3) * long / 3
        while z < z1:
            a, b = max(z, z0), min(z + long, z1)
            if b - a > 0.05:
                f.block((x + wide / 2, top - 0.05, (a + b) / 2), (wide - gap, 0.1, b - a - gap), colors[(n * 7 + k * 3) % len(colors)], 0, vary=0.07)
            z += long
            n += 1
        x += wide
        k += 1


def paper_lamp(h, x, z, y=0.0, r=0.2, tall=0.5, light='#ffe3a6'):
    """A standing lamp of paper and thin wood."""
    h.block((x, y + 0.04, z), (r * 2 + 0.08, 0.08, r * 2 + 0.08), '#5d3a24', 0.01)
    h.block((x, y + 0.08 + tall / 2, z), (r * 2, tall, r * 2), light, 0.01, shine=True, vary=0)
    for a in (-1, 1):
        for b in (-1, 1):
            h.block((x + a * r, y + 0.08 + tall / 2, z + b * r), (0.03, tall, 0.03), '#5d3a24', 0)
    h.block((x, y + 0.08 + tall * 0.6, z), (r * 2 + 0.012, 0.022, r * 2 + 0.012), '#5d3a24', 0)
    h.block((x, y + 0.1 + tall, z), (r * 2 + 0.08, 0.05, r * 2 + 0.08), '#5d3a24', 0.01)


def round_lamp(h, x, y, z, r=0.24, light='#ffdf9c', cord=0.8):
    h.lathe((x, y - r, z), [(0.09, 0)] + [(r * sin(pi * i / 8), r - r * cos(pi * i / 8)) for i in range(1, 8)] + [(0.09, 2 * r)], light, 12, shine=True, vary=0)
    h.lathe((x, y - r - 0.02, z), [(0.1, 0), (0.1, 0.035)], '#3a2620', 10)
    h.lathe((x, y + r - 0.02, z), [(0.1, 0), (0.1, 0.035)], '#3a2620', 10)
    h.pipe([(x, y + r, z), (x, y + r + cord, z)], 0.008, '#3a2620', 4)


def bucket(h, x, z, y=0.0, r=0.16, tall=0.17, tilt=0):
    h.lathe((x, y + (r if tilt else 0), z), [(r * 0.88, 0), (r, tall), (r * 0.88, tall), (r * 0.8, 0.04), (0, 0.04)], '#d9a870', 14, turn=(tilt, 20, 0))
    if not tilt:
        for k in (0.22, 0.74):
            h.lathe((x, y + tall * k, z), [(r * 0.94 + 0.006, 0), (r * 0.96 + 0.006, 0.02)], '#b0622e', 14)


def towels(h, x, z, y):
    for i, color in enumerate(('#fdfbf4', '#8fb4d8', '#fdfbf4', '#e2948a')):
        h.block((x, y + 0.035 + i * 0.06, z), (0.36, 0.055, 0.26), color, 0.02)


def rug(f, color, edge, inner):
    f.block((0, 0.008, 0), (3.0, 0.024, 7.0), color, 0, vary=0)
    for s in (-1, 1):
        f.block((s * 1.38, 0.018, 0), (0.07, 0.01, 6.76), edge, 0, vary=0)
        f.block((0, 0.018, s * 3.345), (2.76, 0.01, 0.07), edge, 0, vary=0)
        for i in range(9):
            f.block((s * 1.17, 0.018, -3.0 + i * 0.75), (0.2, 0.01, 0.2), inner, 0, turn=(0, 45, 0), vary=0)


def lounge(f, c):
    h = Half(f)
    boards(f, -4.4, 4.4, -7.6, 7.6, 0.24, ['#a5693c', '#9b6137', '#ad7143', '#94592f'], 2.4)
    rug(f, '#4a2436', '#c9995a', '#5e3044')
    for s in (-1, 1):
        # A raised floor with straw mats, posts and a low wall behind it.
        f.block((s * 3.55, 0.12, 0), (2.0, 0.24, 9.0), '#6b4226', 0.02)
        for i in range(5):
            f.block((s * 3.55, 0.25, -3.56 + i * 1.78), (1.86, 0.04, 1.7), '#c9c07a' if i % 2 else '#bdb56e', 0.004, vary=0.03)
            f.block((s * 3.55, 0.252, -4.42 + i * 1.78), (1.88, 0.045, 0.05), '#3d5a4a', 0)
        for z in (-6.2, -3.1, 0, 3.1, 6.2):
            f.block((s * 2.72, 1.6, z), (0.17, 3.2, 0.17), '#5f3a22', 0.02)
            f.block((s * 2.72, 0.05, z), (0.24, 0.1, 0.24), '#8a7f76', 0.02)
        f.block((s * 2.72, 3.0, 0), (0.15, 0.22, 12.6), '#6b4226', 0.02)
        f.block((s * 4.5, 0.7, 0), (0.08, 0.9, 9), '#8f5a35', 0.01)
    # At the end: a counter with milk bottles, a bench, the wall clock, lamps.
    h.block((-1.95, 0.42, 6.3), (1.1, 0.84, 0.5), '#8a4f2c', 0.02)
    h.block((-1.95, 0.87, 6.3), (1.2, 0.06, 0.58), '#c08a55', 0.012)
    for i in range(6):
        x = -2.35 + i * 0.16
        h.lathe((x, 0.9, 6.22 + 0.07 * (i % 2)), [(0.045, 0), (0.047, 0.11), (0.026, 0.16), (0.03, 0.19), (0, 0.19)], ['#fffaf0', '#fffaf0', '#e8b98a', '#fffaf0', '#f6c0c4', '#fffaf0'][i], 9)
        h.lathe((x, 1.085, 6.22 + 0.07 * (i % 2)), [(0.032, 0), (0.028, 0.02), (0, 0.022)], ['#4a7fc0', '#d8483c'][i % 2], 8)
    towels(h, -1.6, 6.3, 0.9)
    h.block((1.95, 0.4, 6.2), (1.3, 0.07, 0.42), '#c08a55', 0.012)
    for x in (1.45, 2.45):
        h.block((x, 0.19, 6.2), (0.07, 0.38, 0.36), '#8a4f2c', 0.01)
    bucket(h, 1.6, 6.2, 0.435)
    towels(h, 2.2, 6.2, 0.43)
    for z in (1.6, 4.7):
        paper_lamp(h, 3.0, z, 0.27, 0.15, 0.46)
    round_lamp(h, -2.35, 2.5, 5.6)
    h.block((3.6, 0.42, 3.1), (0.7, 0.05, 0.7), '#7a4527', 0.02)
    h.block((3.6, 0.34, 3.1), (0.5, 0.14, 0.5), '#5f3a22', 0.01)
    h.lathe((3.6, 0.445, 3.1), [(0.06, 0), (0.1, 0.05), (0.09, 0.1), (0.03, 0.12), (0.03, 0.14), (0, 0.14)], '#4d6e8c', 10)
    # Short curtains between the posts, split like the ones at a door.
    for z in (-1.55, 1.55):
        for i in range(5):
            h.block((2.72, 2.66, z - 1.08 + i * 0.54), (0.02, 0.5 + 0.03 * (i % 2), 0.51), '#2f4f8f' if i % 2 else '#2a4783', 0.006)


def rock(f, h, x, z, r, tall, seed):
    rng = np.random.default_rng(seed)
    pts = [(r * (1 + rng.uniform(-0.12, 0.12)), 0)] + [(r * k * (1 + rng.uniform(-0.1, 0.1)), tall * y) for k, y in ((1.04, 0.3), (0.86, 0.66), (0.5, 0.92))] + [(0, tall)]
    h.lathe((x, 0, z), pts, '#5f6470', 9, turn=(0, int(rng.integers(0, 360)), 0), smooth=False, color2='#3d424e', vary=0.1)
    h.lathe((x, tall * 0.7, z), [(r * 0.84, 0), (r * 0.7, tall * 0.22), (r * 0.36, tall * 0.36), (0, tall * 0.4)], '#f4f9ff', 9, turn=(0, int(rng.integers(0, 360)), 0), color2='#cfe0f2')


def snowbath(f, c):
    h = Half(f)
    boards(f, -2.6, 2.6, -5.4, 5.4, 0.26, ['#7d6a5e', '#75635a', '#857166', '#6d5b53'], 2.7)
    # Snow all round, the pool behind each end with its rim of stones.
    for s in (-1, 1):
        f.block((s * 4.2, -0.02, 0), (3.2, 0.16, 16), '#e6f0fb', 0.05, color2='#b9cfe6')
        for i in range(9):
            f.lathe((s * (2.7 + 0.08 * (i % 3)), -0.03, -4.9 + i * 1.22), [(0.42, 0), (0.36, 0.1), (0.2, 0.17), (0, 0.19)], '#f4f9ff', 9, squash=1.7)
    h.block((0, -0.03, 6.9), (6.6, 0.04, 3.0), '#4fc0c8', 0, color2='#2f8f9e')
    h.block((0, -0.008, 6.9), (5.4, 0.01, 2.2), '#8fe6e2', 0)
    for i in range(9):
        rock(f, h, -2.6 + i * 0.65, 5.55 + 0.12 * math.sin(i * 2.1), 0.36 + 0.07 * (i % 3), 0.3 + 0.09 * ((i * 5) % 3), i + 3)
    for i, z in enumerate((0.6, 2.4, 4.3)):
        rock(f, h, 3.5 + 0.3 * (i % 2), z, 0.5 + 0.1 * i, 0.55 + 0.12 * i, 20 + i)
    # A bamboo fence, stone lanterns, a pine with snow, buckets.
    for i in range(26):
        z = -5.0 + i * 0.4
        for s in (-1, 1):
            f.pipe([(s * 4.7, 0, z), (s * 4.7, 1.75 + 0.05 * (i % 3), z)], 0.075, ['#8aa06a', '#7d935f', '#97ab74'][i % 3], 6)
    for s in (-1, 1):
        for y in (0.5, 1.35):
            f.pipe([(s * 4.6, y, -5.2), (s * 4.6, y, 5.3)], 0.045, '#5f4a36', 6)
        f.block((s * 4.7, 1.82, 0), (0.26, 0.1, 10.6), '#f4f9ff', 0.04)
    for x, z in ((-2.95, 3.4), (3.05, 1.5)):
        h.lathe((x, 0, z), [(0.2, 0), (0.2, 0.08), (0.09, 0.12), (0.08, 0.62), (0.2, 0.7), (0.2, 0.76)], '#7d838e', 8, smooth=False)
        h.block((x, 0.9, z), (0.25, 0.27, 0.25), '#ffd58a', 0.01, shine=True, vary=0)
        for a in (-1, 1):
            for b in (-1, 1):
                h.block((x + a * 0.13, 0.9, z + b * 0.13), (0.05, 0.29, 0.05), '#6d737e', 0.004)
        h.lathe((x, 1.04, z), [(0.33, 0), (0.12, 0.17), (0, 0.24)], '#7d838e', 4, turn=(0, 45, 0), smooth=False)
        h.lathe((x, 1.09, z), [(0.31, 0), (0.13, 0.15), (0, 0.21)], '#f6fbff', 4, turn=(0, 45, 0), smooth=False)
    for x, z, k in ((-4.0, 5.2, 1.2), (4.1, 6.1, 1.0)):
        h.pipe([(x, 0, z), (x + 0.1 * k, 1.0 * k, z), (x, 1.9 * k, z)], [0.13 * k, 0.1 * k, 0.05 * k], '#5a4438', 7)
        for i, (r, y) in enumerate(((0.95, 0.9), (0.74, 1.45), (0.48, 1.95))):
            h.lathe((x + 0.03 * i, y * k, z), [(r * k, 0), (r * 0.55 * k, 0.28 * k), (0, 0.5 * k)], '#2f6a5a', 9, smooth=False, color2='#1f4a44')
            h.lathe((x + 0.03 * i, (y + 0.09) * k, z), [(r * 0.8 * k, 0), (r * 0.45 * k, 0.24 * k), (0, 0.45 * k)], '#f1f8ff', 9, smooth=False)
    bucket(h, 2.2, 4.2); bucket(h, 2.2, 4.2, 0.17); bucket(h, 1.85, 4.5, 0, 0.16, 0.17, 78)
    towels(h, -2.2, 4.5, 0.0)


def boiler(f, c):
    h = Half(f)
    rng = np.random.default_rng(4)
    for i in range(-9, 9):
        for j in range(-15, 15):
            f.block((i * 0.5 + 0.25, -0.05, j * 0.5 + 0.25), (0.488, 0.1, 0.488), ['#8c5a48', '#96624e', '#815243'][(i * 5 + j * 3) % 3], 0, vary=0.08)
    for s in (-1, 1):
        # Brick walls, low, with pipes running along.
        for k in range(5):
            for j in range(15):
                f.block((s * 4.3, 0.13 + k * 0.25, -7 + j + (k % 2) * 0.5), (0.3, 0.235, 0.97), ['#9a4f3a', '#a85a42', '#8c4433'][(j + k * 2) % 3], 0.02)
        for y, r, color in ((0.45, 0.13, '#c9753f'), (0.85, 0.09, '#d98a4c'), (2.5, 0.16, '#b86434')):
            x = s * (3.85 if y < 2 else 3.2)
            f.pipe([(x, y, -7), (x, y, 7)], r, color, 10)
            for z in (-5.2, -2.6, 0, 2.6, 5.2):
                f.pipe([(x, y, z - 0.08), (x, y, z + 0.08)], r * 1.3, '#8f4a26', 10)
        for z in (-3.9, 3.9):
            f.pipe([(s * 3.2, 2.5, z), (s * 3.75, 2.5, z), (s * 3.85, 2.3, z), (s * 3.85, 0.85, z)], 0.075, '#d98a4c', 8)
        for z in (-1.3, 1.3):
            # A gauge and a wheel.
            f.lathe((s * 3.72, 1.32, z), [(0.2, 0), (0.2, 0.06), (0.17, 0.075), (0, 0.075)], '#e6b04e', 16, turn=(0, 0, s * 90))
            f.lathe((s * 3.645, 1.32, z), [(0.165, 0), (0, 0.006)], '#fff6e0', 16, turn=(0, 0, s * 90))
            f.block((s * 3.63, 1.36, z + 0.02), (0.008, 0.12, 0.018), '#c8322f', 0, turn=(24, 0, 0))
            f.pipe([(s * 3.85, 0.85, z), (s * 3.75, 1.2, z)], 0.035, '#b86434', 6)
            f.hoop((s * 3.62, 0.85, z + 0.75), 0.17, 0.022, '#c8322f', turn=(0, 0, 90))
            f.block((s * 3.62, 0.85, z + 0.75), (0.02, 0.32, 0.03), '#c8322f', 0); f.block((s * 3.62, 0.85, z + 0.75), (0.02, 0.03, 0.32), '#c8322f', 0)
            f.pipe([(s * 3.85, 0.85, z + 0.75), (s * 3.6, 0.85, z + 0.75)], 0.03, '#8f4a26', 6)
    # Firewood, a shovel, a barrow of coal, buckets, lamps in wire.
    for x0 in (-2.4, 2.4):
        for k in range(4):
            for i in range(6 - k):
                x = x0 + (i - (5 - k) / 2) * 0.24
                h.pipe([(x, 0.12 + k * 0.21, 5.6 + rng.uniform(-0.04, 0.04)), (x, 0.12 + k * 0.21, 6.5)], 0.12, ['#a0683c', '#8f5a32', '#b0774a'][(i + k) % 3], 8)
                h.lathe((x, 0.12 + k * 0.21, 5.6), [(0.092, 0), (0, 0.004)], '#e6bf8a', 8, turn=(-90, 0, 0))
    h.pipe([(1.15, 0.05, 5.9), (1.32, 1.25, 6.3)], 0.022, '#c08a55', 6)
    h.block((1.13, 0.12, 5.85), (0.26, 0.3, 0.03), '#6a6f7a', 0.01, turn=(18, 0, 0))
    bucket(h, -1.1, 5.9)
    for x, z in ((-2.3, 3.4), (2.3, 3.4)):
        h.pipe([(x, 3.4, z), (x, 2.75, z)], 0.012, '#3a2620', 5)
        h.lathe((x, 2.62, z), [(0.24, 0), (0.09, 0.14), (0.05, 0.18), (0, 0.18)], '#7a3a26', 12)
        h.lathe((x, 2.5, z), [(0, 0), (0.08, 0.04), (0.1, 0.1), (0.06, 0.16), (0, 0.18)], '#ffcf7a', 10, shine=True, vary=0)


def roof(f, c):
    h = Half(f)
    boards(f, -3.4, 3.4, -6.6, 6.6, 0.3, ['#c9a27a', '#c09a72', '#d1ab84', '#b8916a'], 3.3)
    for s in (-1, 1):
        # Tiles run down on both sides of the platform, a railing stands before them.
        for i in range(6):
            f.block((s * (3.75 + i * 0.36), -0.12 - i * 0.12, 0), (0.42, 0.09, 15), ['#5b6f8c', '#647997'][i % 2], 0.03, turn=(0, 0, -s * 14))
        for z in np.arange(-6.4, 6.5, 0.8):
            f.block((s * 3.4, 0.42, z), (0.07, 0.86, 0.07), '#8f6a48', 0.008)
        for y in (0.45, 0.86):
            f.block((s * 3.4, y, 0), (0.09, 0.06, 13), '#a67c55', 0.01)
        # Washing lines with towels along the sides.
        for z in (-5.6, -1.9, 1.9, 5.6):
            f.block((s * 2.75, 1.05, z), (0.08, 2.1, 0.08), '#7d5a3c', 0.01)
            f.block((s * 2.75, 2.06, z), (0.5, 0.06, 0.06), '#7d5a3c', 0.01)
            f.block((s * 2.75, 0.05, z), (0.34, 0.1, 0.34), '#9a9088', 0.02)
        for x in (2.56, 2.94):
            f.pipe([(s * x, 2.08, -5.6), (s * x, 2.08, 5.6)], 0.009, '#f4efe2', 4)
        k = 0
        for x in (2.56, 2.94):
            for z in (-4.9, -4.1, -3.2, -2.5, -1.1, -0.3, 0.55, 1.2, 2.7, 3.4, 4.3, 5.0):
                k += 1
                if (k * 7) % 5 == 0:
                    continue
                tall = 0.62 + 0.14 * ((k * 3) % 3)
                f.block((s * x, 2.07 - tall / 2, z), (0.024, tall, 0.56), ['#fffdf6', '#fffdf6', '#7fa6d6', '#f0b0a0', '#fffdf6', '#3f6cb0'][k % 6], 0.008, turn=(0, 0, 3 * math.sin(k)))
                if k % 6 == 0:
                    f.block((s * x, 2.07 - tall + 0.1, z), (0.028, 0.05, 0.565), '#4a7fc0', 0, turn=(0, 0, 3 * math.sin(k)))
    # Baskets of washing, plants in pots, a tank on legs.
    h.lathe((-1.7, 0, 5.5), [(0.26, 0), (0.33, 0.3), (0.35, 0.3), (0.35, 0.34), (0.3, 0.34), (0.28, 0.2), (0, 0.2)], '#d9a870', 14)
    for i in range(5):
        h.lathe((-1.7 + 0.13 * math.cos(i * 1.3), 0.22, 5.5 + 0.13 * math.sin(i * 1.3)), [(0.13, 0), (0.12, 0.1), (0, 0.17)], ['#fffdf6', '#7fa6d6', '#f0b0a0'][i % 3], 7)
    for i, x in enumerate((1.3, 1.75, 2.15)):
        h.lathe((x, 0, 5.7), [(0.11, 0), (0.16, 0.22), (0.17, 0.25), (0.13, 0.25), (0, 0.22)], '#c0643c', 11)
        for j in range(9):
            a = j * 0.7 + i
            h.pipe([(x, 0.22, 5.7), (x + 0.1 * math.cos(a), 0.42, 5.7 + 0.1 * math.sin(a)), (x + 0.23 * math.cos(a), 0.46 + 0.05 * (j % 3), 5.7 + 0.23 * math.sin(a))], [0.02, 0.026, 0.004], ['#4f9e52', '#6fbf5c'][j % 2], 5)
        h.lathe((x, 0.52, 5.7), [(0, 0), (0.07, 0.03), (0.08, 0.07), (0, 0.06)], ['#ff9a62', '#ff86a6', '#ffd257'][i], 7, smooth=False)


TABLE = {
    'table': (table, 0, 3.4, dict(reach=0.3)),
    'bat0': (bat('#d8332e', '#2a2430'), 0, 0.4, dict(reach=0.03)), 'bat1': (bat('#2f5fc0', '#2a2430'), 0, 0.4, dict(reach=0.03)),
    'room0': (lounge, 0, 14, dict(reach=0.5)), 'room1': (snowbath, 0, 14, dict(reach=0.5)), 'room2': (boiler, 0, 14, dict(reach=0.5)), 'room3': (roof, 0, 14, dict(reach=0.5)),
}
run(TABLE, os.path.join(here, '..', 'assets'), scale=1.0, view=205, high=5)
