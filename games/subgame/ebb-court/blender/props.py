"""The ball, the net and what stands round the three courts on the tidal flat.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P props.py -- [names] [--look folder]

Writes ../assets/<name>.glb. The viewer stands at -z, so the finer side of everything is turned that way.
"""

import math
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
import forge  # noqa: E402
import sculpt  # noqa: E402
from kit import run  # noqa: E402

forge.FRONT = sculpt.FRONT = -1
WOOD, DARK, CREAM, RED, GOLD, TEAL = '#a9774a', '#5b3f33', '#fff1d8', '#e8543a', '#ffc53d', '#2f9aa0'
sin, cos = math.sin, math.cos


def ball(f, c):
    """Six broad stripes of plum and yellow: neither sand nor sea nor sky has these colours. Radius 1."""
    for k in range(6):
        a = 360 * k / 6
        f.lathe((0, 0, 0), [(sin(math.pi * i / 10) * 1.0 + 1e-4, -cos(math.pi * i / 10)) for i in range(11)], ('#8b1f6b', '#ffd93b')[k % 2], 4, turn=(0, a, 0), part=60, vary=0)
    for s in (-1, 1):
        f.lathe((0, s * 0.97, 0), [(0.001, -0.05), (0.26, -0.03), (0.25, 0.02), (0.001, 0.05)][::1], '#fff3dc', 12, vary=0)


def net(f, c):
    """Across the court along z, 8.4 m between the posts, the band on top at 2.2 m."""
    for s in (-1, 1):
        f.lathe((0, 0, s * 4.15), [(0.09, -0.3), (0.075, 2.42), (0.05, 2.46), (0.001, 2.47)], WOOD, 9, color2='#7b5136')
        for y in (0.7, 1.45, 2.2):
            f.hoop((0, y, s * 4.15), 0.085, 0.018, CREAM, around=9, sides=4)
        f.pipe([(0, 2.35, s * 4.15), (0, 0.0, s * 5.3)], 0.014, '#e9dcc0', 4)
        f.block((0, 0.04, s * 5.3), (0.1, 0.2, 0.1), DARK, 0.01)
        f.pipe([(0, 2.42, s * 4.15), (0, 2.92, s * 4.15)], 0.014, CREAM, 4)
    for y, h, col in ((2.16, 0.09, '#fffaf0'), (1.18, 0.06, '#fffaf0')):
        f.block((0, y, 0), (0.03, h, 8.2), col, 0.008, vary=0)
    for s in (-1, 1):
        f.block((0, 1.67, s * 3.62), (0.04, 1.02, 0.07), RED, 0.005, vary=0)


def dune(f, c):
    """The sandbank: flat where the court lies, falling very gently to the shore, so that the sea can climb it."""
    f.lathe((0, 0, 0), [(19.6 * r, y) for r, y in ((2.1, -1.096), (1.5, -0.676), (1.2, -0.466), (1.0, -0.326), (0.86, -0.228), (0.74, -0.144), (0.62, -0.06), (0.001, -0.06))], '#ffffff', 56, squash=10 / 19.6, vary=0, shine=True)


def mesh(f, c):
    """The strings between the bands; drawn by themselves so that they can be seen through."""
    for i in range(55):
        f.block((0, 1.67, -4.05 + 0.15 * i), (0.012, 0.94, 0.012), '#3d5560', 0, vary=0)
    for i in range(1, 6):
        f.block((0, 1.2 + 0.158 * i, 0), (0.012, 0.012, 8.15), '#3d5560', 0, vary=0)


def palm(lean, high, seed):
    def make(f, c):
        pts = [(lean * (t / 7) ** 1.8, high * t / 7 - 0.3, 0.3 * sin(seed + t * 0.4)) for t in range(8)]
        f.pipe(pts, [0.24 - 0.016 * t for t in range(8)], '#b08a5e', 7, color2='#8a6643')
        x, y, z = pts[-1]
        for k in range(9):
            a, d = 2 * math.pi * k / 9 + seed, 0.75 + 0.25 * sin(k * 2.3 + seed)
            row = [(x + cos(a) * r * d, y + 0.75 * sin(min(1, r / 1.5)) - 0.115 * r * r, z + sin(a) * r * d) for r in (0, 0.7, 1.5, 2.3, 3.0)]
            f.pipe(row, [0.06, 0.05, 0.04, 0.03, 0.01], '#5d8c3b', 4)
            for i in range(1, 5):
                p, q = row[i - 1], row[i]
                for s in (-1, 1):
                    w = 0.75 - 0.13 * i
                    mid = [(p[j] + q[j]) / 2 for j in range(3)]
                    f.block((mid[0] - sin(a) * s * w * 0.5, mid[1] - 0.16, mid[2] + cos(a) * s * w * 0.5), (0.72, 0.03, w), '#4f9a45' if (k + i) % 2 else '#63ad4d', 0, turn=(26 * s, -math.degrees(a), -14 * i + 14))
        for k in range(3):
            f.lathe((x + 0.24 * cos(k * 2.1), y - 0.18, z + 0.24 * sin(k * 2.1)), [(0.001, -0.17), (0.15, -0.06), (0.15, 0.07), (0.001, 0.17)], '#7a4f2c', 7)
    return make


def hut(f, c):
    """A stilt house for the boats: open in front, thatched."""
    for x in (-2.3, 0, 2.3):
        for z in (-1.4, 1.4):
            f.pipe([(x, -0.6, z), (x, 3.5, z)], 0.1, WOOD, 6, color2='#6d4a35')
    f.block((0, 1.05, 0), (5.4, 0.16, 3.6), '#c79a63', 0.03)
    for i in range(9):
        f.block((-2.4 + 0.6 * i, 1.14, -1.75), (0.52, 0.05, 0.3), '#d9ae78', 0.01)
    f.block((0, 2.2, 1.45), (4.8, 2.2, 0.1), '#e8cf9f', 0.02, color2='#c9a870')
    for i in range(6):
        f.block((-2.0 + 0.8 * i, 2.2, 1.36), (0.07, 2.2, 0.06), '#9c7246', 0)
    f.plate((0, 4.35, 0), [(-3.2, -1.0), (3.2, -1.0), (2.3, 0.95), (-2.3, 0.95)], 0.2, '#d8a552', 0.05, turn=(0, 0, 0), color2='#b07a35')
    for s in (-1, 1):
        f.plate((0, 4.2, s * 1.1), [(-3.3, -1.25), (3.3, -1.25), (2.35, 1.1), (-2.35, 1.1)], 0.26, '#dcab58', 0.06, turn=(-44 * s, 0, 0), color2='#a87434')
    for i in range(4):
        f.block((3.0 + 0.28 * i, 0.88 - 0.3 * i, -0.4), (0.3, 0.08, 1.1), '#c79a63', 0.01)
    for x, col in ((-1.5, RED), (-0.6, GOLD), (0.4, TEAL)):
        f.plate((x, 2.25, 1.2), [(-0.24, -1.0), (0.24, -1.0), (0.27, 0.4), (0, 1.05), (-0.27, 0.4)], 0.07, col, 0.02)
        f.block((x, 2.25, 1.15), (0.06, 1.8, 0.03), CREAM, 0)
    f.lathe((1.6, 1.5, -0.6), [(0.36, -0.4), (0.42, 0), (0.36, 0.4), (0.001, 0.4)], '#8d6a48', 9)


def canoe(col):
    def make(f, c):
        ts = [-1 + 0.2 * i for i in range(11)]
        row = [(2.4 * t, 0.36 + 0.42 * abs(t) ** 3.2, 0) for t in ts]
        f.pipe(row, [0.06 + 0.42 * (1 - abs(t) ** 2.6) for t in ts], col, 10, color2='#7a3a2e')
        # The rim and the hollow inside.
        for s in (-1, 1):
            f.pipe([(2.3 * t, 0.62 + 0.36 * abs(t) ** 3, s * 0.44 * (1 - abs(t) ** 2.4)) for t in ts], 0.05, CREAM, 5)
        f.plate((0, 0.66, 0), [(1.9 * cos(a), 0.4 * sin(a)) for a in (2 * math.pi * k / 16 for k in range(16))], 0.12, '#6a4434', 0, turn=(90, 0, 0))
        for x in (-0.9, 0.0, 0.9):
            f.block((x, 0.74, 0), (0.24, 0.06, 0.86), '#e2b77e', 0.01)
        f.pipe([(-1.0, 0.82, 0.3), (1.6, 0.86, -0.25)], 0.03, '#e8d1a0', 5)
        f.block((1.75, 0.86, -0.28), (0.5, 0.04, 0.2), '#e8d1a0', 0.01, turn=(0, 11, 3))
    return make


def rock(top, low, w, h, d, moss=None):
    def make(f, c):
        for i, (x, y, z, k) in enumerate(((0, 0, 0, 1), (0.42, -0.1, 0.12, 0.66), (-0.44, -0.12, -0.1, 0.58), (0.1, -0.2, -0.42, 0.45))):
            f.lathe((x * w, h * (0.38 * k + y * 0.3), z * d), [(w * 0.5 * k, -h * 0.55 * k), (w * 0.52 * k, -h * 0.1 * k), (w * 0.4 * k, h * 0.3 * k), (w * 0.2 * k, h * 0.5 * k), (0.001, h * 0.53 * k)], top, 7, turn=(4 * i, 37 * i, 6 - 5 * i), color2=low, smooth=False, vary=0.12, squash=d / w)
        if moss:
            f.lathe((0.02 * w, h * 0.86, 0), [(w * 0.2, -h * 0.07), (w * 0.12, h * 0.03), (0.001, h * 0.05)], moss, 7, smooth=False)
    return make


def arch(f, c):
    """A gate of rock, far out in the water."""
    for i in range(11):
        a = math.pi * i / 10
        x, y = -cos(a) * 6.4, sin(a) * 6.6
        r = 2.0 + 0.5 * sin(i * 2.2) + (1.0 if i in (0, 1, 9, 10) else 0)
        f.lathe((x, y, 0.4 * sin(i)), [(0.001, -r), (r * 0.8, -r * 0.6), (r, 0.1), (r * 0.7, r * 0.65), (0.001, r * 0.9)], '#cf8258', 7, color2='#8c4a40', turn=(0, 40 * i, 12 * sin(i * 3)), smooth=False, vary=0.1)
    for x, z in ((-4.8, 0.2), (0.4, 0), (3.6, 0.4)):
        f.lathe((x, 6.9 + 1.4 * cos(x / 5), z), [(1.5, -0.4), (1.0, 0.3), (0.001, 0.5)], '#8a9a4a', 7, smooth=False)


def wreck(f, c):
    """The old schooner on her side: ribs, half her planks, a broken mast."""
    ribs = 11
    for i in range(ribs):
        x = -7.5 + 1.5 * i
        t = x / 8.0
        w, b = 2.6 * (1 - abs(t) ** 2.6) + 0.25, 1.3 * abs(t) ** 2.2
        pts = [(x, b + 3.1 * (1 - cos(a)) * (1 + 0.15 * t), w * sin(a) * 1.05) for a in (math.radians(v) for v in (-96, -70, -42, -14, 14, 42, 70, 96))]
        # A short level piece at the end keeps the bar from twisting.
        pts = pts if i % 4 != 2 else pts[2:]
        f.pipe([(x, pts[0][1], pts[0][2] - 0.06)] + pts, 0.15, '#7a5a4a', 5, color2='#4d3530')
    for k, a in enumerate((78, 62, 46, 30, 14)):
        r = math.radians(a)
        for i in range(ribs - 1):
            if (i * 7 + k * 3) % 9 in (1, 5):
                continue
            x0, x1 = -7.5 + 1.5 * i, -6.0 + 1.5 * i
            ends = []
            for x in (x0, x1):
                t = x / 8.0
                w, b = 2.6 * (1 - abs(t) ** 2.6) + 0.25, 1.3 * abs(t) ** 2.2
                ends.append((x, b + 3.1 * (1 - cos(r)) * (1 + 0.15 * t), -w * sin(r) * 1.12))
            f.pipe(ends, 0.24, ('#96705a', '#84604e', '#a27c62')[(i + k) % 3], 4, color2='#5e4338')
    f.pipe([(-8.6, 0.6, 0), (-4, 0.1, 0), (4, 0.1, 0), (8.4, 1.3, 0)], 0.26, '#5a4038', 6)
    f.pipe([(8.0, 2.6, 0), (12.2, 4.4, 0.2)], [0.22, 0.09], '#7a5a4a', 6)
    f.pipe([(-0.6, 0.4, 0.3), (-1.9, 8.6, 0.8)], [0.27, 0.17], '#8a6751', 7)
    f.pipe([(-3.9, 6.5, 0.2), (0.8, 7.3, 1.1)], 0.1, '#7a5a4a', 5)
    f.plate((-1.7, 5.3, 0.55), [(-1.9, 1.2), (1.9, 1.75), (1.4, -0.5), (0.6, -0.1), (0.1, -1.3), (-0.7, -0.4), (-1.5, -1.1)], 0.05, '#f1dcb8', 0, color2='#cfae88')


def post(f, c):
    """A pole with a paper lamp."""
    f.pipe([(0, -0.4, 0), (0.03, 2.6, 0), (0, 4.1, 0)], [0.1, 0.08, 0.06], '#8a6248', 6)
    f.pipe([(-0.1, 3.85, 0), (0.75, 4.05, 0)], 0.045, '#8a6248', 5)
    f.pipe([(0.68, 4.03, 0), (0.68, 3.75, 0)], 0.012, DARK, 4)
    f.lathe((0.68, 3.32, 0), [(0.14, -0.42), (0.33, -0.2), (0.37, 0), (0.33, 0.2), (0.14, 0.42)], '#ffd27a', 10, shine=True, vary=0)
    for y in (2.88, 3.76):
        f.lathe((0.68, y, 0), [(0.15, -0.04), (0.15, 0.04), (0.001, 0.04)], DARK, 8)


def pier(f, c):
    """Planks on piles, running along x."""
    for i in range(20):
        f.block((-9.5 + i, 1.0, 0), (0.92, 0.12, 2.6), ('#94694c', '#a3765a', '#8a6148')[i % 3], 0.02)
    for i in range(6):
        for s in (-1, 1):
            f.pipe([(-9.2 + 3.7 * i, -1.2, s * 1.15), (-9.2 + 3.7 * i, 1.9 if s > 0 else 1.15, s * 1.15)], 0.12, '#6b4a3a', 6)
    f.pipe([(-9.2 + 3.7 * i, 1.75 - 0.18 * (i % 2 == 9), 1.15) for i in range(6)], 0.035, '#d9b98a', 4)


def parasol(a, b):
    def make(f, c):
        f.pipe([(0, -0.2, 0), (0.22, 2.7, 0)], 0.035, CREAM, 6)
        for k in range(8):
            f.lathe((0.22, 2.35, 0), [(1.75, -0.2), (1.3, 0.12), (0.7, 0.36), (0.001, 0.46)], a if k % 2 else b, 2, turn=(0, 45 * k, -5), part=45, vary=0)
        f.block((-0.3, 0.03, -0.9), (2.3, 0.04, 1.0), b, 0.01, vary=0)
        f.block((-0.3, 0.05, -0.9), (2.3, 0.01, 0.3), a, 0, vary=0)
        f.lathe((1.35, 0.25, -0.8), [(0.24, -0.25), (0.26, 0.2), (0.001, 0.22)], TEAL, 8)
    return make


def bench(f, c):
    """Driftwood to sit on beside the court."""
    f.pipe([(-1.5, 0.36, 0.05), (-0.4, 0.42, -0.04), (0.7, 0.4, 0.05), (1.6, 0.46, 0)], [0.17, 0.2, 0.19, 0.13], '#cdb795', 7, color2='#9d8768')
    for x in (-0.95, 0.95):
        f.lathe((x, 0.08, 0), [(0.24, -0.15), (0.2, 0.15), (0.001, 0.16)], '#a5957d', 7, smooth=False)
    f.plate((-0.6, 0.62, 0.02), [(-0.3, -0.03), (0.3, -0.03), (0.3, 0.03), (-0.3, 0.03)], 0.5, RED, 0.01)


def star(f, c):
    p = []
    for i in range(10):
        a, r = math.pi * i / 5, 0.24 if i % 2 == 0 else 0.1
        p.append((cos(a) * r, sin(a) * r))
    f.plate((0, 0.04, 0), p, 0.07, '#f0864e', 0.02, turn=(90, 0, 0), color2='#d9623c')


def crab(f, c):
    c.egg((0, 0.13, 0), (0.19, 0.1, 0.14), '#e2553c', 'a', 0.01)
    for s in (-1, 1):
        c.rod((0.06 * s, 0.2, -0.09), (0.07 * s, 0.29, -0.1), 0.012, 0.012, '#e2553c', 'a', 0.003)
        c.egg((0.07 * s, 0.31, -0.1), (0.028, 0.028, 0.028), '#2a2226', 'a', 0.001)
        c.rod((0.17 * s, 0.13, -0.05), (0.27 * s, 0.17, -0.13), 0.022, 0.026, '#e2553c', 'a', 0.006)
        c.egg((0.27 * s, 0.2, -0.17), (0.06, 0.05, 0.06), '#f07a55', 'a', 0.01)
        for z in (-0.04, 0.03, 0.1):
            c.rod((0.15 * s, 0.1, z), (0.28 * s, 0.01, z * 1.7), 0.018, 0.01, '#c9432f', 'a', 0.004)


TABLE = {
    'ball': (ball, 0, 3, dict(shine=True)), 'net': (net, 0, 11), 'mesh': (mesh, 0, 11), 'dune': (dune, 0, 84), 'palm': (palm(1.6, 7.2, 0.4), 0, 12), 'palm2': (palm(-1.0, 5.6, 1.7), 0, 10), 'hut': (hut, 0, 9), 'canoe': (canoe('#e8543a'), 0, 6), 'canoe2': (canoe('#2f9aa0'), 0, 6),
    'rock': (rock('#c9b79c', '#7f7468', 2.6, 1.7, 2.2, '#8aa35a'), 0, 4), 'rock2': (rock('#cf8258', '#84453c', 5.2, 6.5, 4.0), 0, 10), 'rock3': (rock('#5e6a86', '#343c58', 3.4, 2.4, 2.6), 0, 6), 'isle': (rock('#7ea86a', '#86806c', 16, 7, 9), 0, 24), 'isle2': (rock('#c97a5c', '#7c4346', 20, 11, 10), 0, 30), 'isle3': (rock('#33426a', '#232c4c', 20, 8, 10), 0, 30),
    'arch': (arch, 0, 20), 'wreck': (wreck, 0, 24), 'post': (post, 0, 6), 'pier': (pier, 0, 22), 'parasol': (parasol(CREAM, RED), 0, 5), 'parasol2': (parasol(CREAM, TEAL), 0, 5), 'bench': (bench, 0, 5), 'star': (star, 0, 1), 'crab': (crab, 420, 1),
}
run(TABLE, os.path.join(here, '..', 'assets'))
