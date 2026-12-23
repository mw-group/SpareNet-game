"""Region 5 of Bramblepost, the heart of the brambles: the Great Sorting Hall, outside and inside, letters, paper trees, the oldest bramble.

    Blender -b --factory-startup -P region5.py -- [name ...] [--look folder]

As in region2.py. Wine red, cream paper, dull brass. Bright gold stays with what can be used, so everything else that is metal is dull.
"""

import math
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.join(here, '..', '..', 'art-tool', 'blender')]
from region2 import run, window  # noqa: E402
from things import GOLD, blade, cos, pi, sin  # noqa: E402

CREAM, CREAM2, CREAM3 = '#f2e4c6', '#e6d3ae', '#d8c196'
WINE, WINE2, WINE3 = '#7c2742', '#933252', '#5f1d35'
PAPER, PAPER2, ROSY = '#fff8e8', '#efe0c4', '#f0b8b4'
OAK, OAK2, BRASS, INKY = '#7a4a34', '#8f5a3e', '#a07a48', '#3a2433'
THORN, THORN2, SPIKE, SEAL = '#4b2b40', '#7d4660', '#d78aa8', '#d9482b'


def ashlar(f, w, h, d, at=(0, 0, 0), step=0.8, bevel=0.03):
    x, y, z = at
    n = max(1, round(h / step))
    for i in range(n):
        k = 0.08 * (i % 2)
        f.block((x, y + h * (i + 0.5) / n, z), (w + k, h / n + 0.01, d + k), (CREAM, CREAM2)[i % 2], bevel, vary=0.05)


def horn(f, x, y, z, r, depth=0.08):
    """The sign of the post: a wine red shield with an envelope."""
    f.lathe((x, y, z), [(r, -depth / 2), (r, depth / 2)], WINE2, 14, (90, 0, 0), smooth=False)
    f.lathe((x, y, z + 0.02), [(r * 0.86, 0), (r * 0.86, depth / 2 + 0.02)], CREAM, 14, (90, 0, 0), smooth=False)
    f.block((x, y, z + depth / 2 + 0.05), (r * 1.05, r * 0.68, 0.05), PAPER, 0)
    f.plate((x, y + r * 0.02, z + depth / 2 + 0.09), [(-r * 0.52, r * 0.31), (r * 0.52, r * 0.31), (0, -r * 0.1)], 0.04, PAPER2, 0)
    f.lathe((x, y - r * 0.08, z + depth / 2 + 0.1), [(r * 0.13, 0), (r * 0.13, 0.05)], SEAL, 7, (90, 0, 0), smooth=False)


def letter(f, x, y, z, turn, k=PAPER, s=1.0, seal=False):
    f.block((x, y, z), (0.42 * s, 0.022, 0.28 * s), k, 0, turn, vary=0.04)
    if seal:
        f.lathe((x, y + 0.012, z), [(0.045 * s, 0), (0.045 * s, 0.02)], SEAL, 6, turn, smooth=False)


def vine(f, points, r, thorns=0, color=THORN, tip=0.35):
    """A bramble as thick as a wall; its thorns point outward."""
    n = len(points)
    f.pipe(points, [r * (1 - (1 - tip) * i / (n - 1)) for i in range(n)], color, 7, color2=THORN2)
    for i in range(thorns):
        t = (i + 0.7) / thorns * (n - 1)
        j = min(int(t), n - 2)
        p = [points[j][k] + (points[j + 1][k] - points[j][k]) * (t - j) for k in range(3)]
        a = i * 2.4
        q = r * (1 - (1 - tip) * t / (n - 1))
        f.lathe(p, [(q * 0.32, q * 0.75), (0, q * 2.1)], SPIKE, 5, (math.degrees(a), 0, math.degrees(a) * 0.6 + 60), smooth=False)


# ── the hall from outside ──
def front(f, c):
    """18 m wide: a gate one could drive a coach through, two wings, a gable with a clock that has stopped, a flat top."""
    for s in (-1, 1):
        ashlar(f, 5.4, 7.4, 4, (6.0 * s, -1, 0), 1.05, 0)
        f.block((6.1 * s, 6.5, 0), (6.2, 0.4, 4.8), WINE, 0)
        f.block((6.1 * s, 6.78, 0), (5.7, 0.2, 4.4), WINE3, 0)
        for x in (4.1, 7.9):
            f.block((x * s, 2.9, 2.08), (0.6, 6.8, 0.3), CREAM3, 0)
        window(f, 6.0 * s, 2.5, 2.06, 1.5, 2.2)
        f.plate((6.0 * s, 3.6, 2.06), [(-0.95, 0), (0.95, 0), (0.8, 0.45), (0, 0.8), (-0.8, 0.45)], 0.24, WINE2, 0)
        # The gate posts carry the gable.
        ashlar(f, 1.5, 8.4, 4.6, (2.75 * s, -1, 0), 1.05, 0)
        f.plate((1.98 * s, 7.4, 0), [(0, 0), (-1.98 * s, 0), (-1.2 * s, -0.6), (-0.35 * s, -1.5), (0, -2.4)], 4.2, CREAM2, 0)
    f.block((0, 7.65, 0), (7.6, 0.6, 5.2), WINE, 0.05)
    ashlar(f, 6.4, 3.4, 4.2, (0, 7.9, 0), 0.85, 0)
    f.block((0, 11.4, 0), (7.4, 0.4, 5.2), WINE, 0.05)
    for s in (-1, 1):
        f.block((2.9 * s, 9.6, 2.2), (0.5, 3.3, 0.25), CREAM3, 0)
    f.plate((0, 11.6, 0), [(-3.6, 0), (3.6, 0), (1.9, 1.5), (-1.9, 1.5)], 4.4, WINE2, 0)
    f.block((0, 13.2, 0), (4.0, 0.24, 4.6), WINE3, 0.04)
    # The clock: no hands here, they are the piece m5-hand.
    f.lathe((0, 9.6, 2.12), [(1.35, 0), (1.35, 0.2)], WINE2, 12, (90, 0, 0), smooth=False)
    f.lathe((0, 9.6, 2.2), [(1.15, 0), (1.15, 0.16)], PAPER, 12, (90, 0, 0), smooth=False)
    for i in range(12):
        a = i * pi / 6
        f.block((0.98 * sin(a), 9.6 + 0.98 * cos(a), 2.38), (0.07, 0.2 if i % 3 else 0.3, 0.05), INKY, 0, (0, 0, -30 * i))
    horn(f, 0, 12.35, 2.24, 0.55)
    # The passage lies as high as the top step; the hall behind goes on at 0.48.
    f.block((0, -0.1, -0.05), (3.96, 1.16, 4.5), OAK2, 0)
    for i in range(3):
        f.block((0, 0.32 - 0.3 * i, 2.6 + 0.5 * i), (4.4 + 0.8 * i, 0.32, 0.8), CREAM3, 0)


def hand(f, c):
    """One hand of the clock, its axle is the origin; it points up."""
    f.plate((0, 0, 0), [(-0.05, -0.18), (0.05, -0.18), (0.04, 0.6), (0.1, 0.66), (0, 0.9), (-0.1, 0.66), (-0.04, 0.6)], 0.05, INKY, 0)


def far_front(f, c):
    for s in (-1, 1):
        f.block((5.6 * s, 2.8, 0), (6.4, 7.6, 4), CREAM2, 0)
        f.block((6.0 * s, 6.6, 0), (6.2, 0.6, 4.8), WINE, 0)
    f.block((0, 6.8, 0), (7, 1.6, 4.2), CREAM2, 0)
    f.block((0, 9.6, 0), (6.4, 3.8, 4.2), CREAM, 0)
    f.lathe((0, 9.6, 2.1), [(1.2, 0), (1.2, 0.1)], PAPER, 8, (90, 0, 0), smooth=False)
    f.plate((0, 11.5, 0), [(-3.7, 0), (3.7, 0), (2, 1.8), (-2, 1.8)], 4.8, WINE, 0)


# ── the hall from inside, on the measures of the first land ──
def wall(w, h, d=1.0, pil=True):
    """Cream stone over a skirting of wine red panels, a cornice to stand on."""
    def make(f, c):
        ashlar(f, w, h + 0.7, d, (0, -1, 0), 0.85)
        for s in (-1, 1):
            f.block((0, 0.55, s * (d / 2 + 0.03)), (w - 0.1, 1.1, 0.12), WINE, 0, color2=WINE3)
            f.block((0, 1.14, s * (d / 2 + 0.05)), (w, 0.1, 0.2), BRASS, 0)
            if pil:
                for x in (-1, 1):
                    f.block((x * (w / 2 - 0.3), h / 2 + 0.3, s * (d / 2 + 0.06)), (0.4, h - 1.3, 0.16), CREAM3, 0.02)
        f.block((0, h - 0.15, 0), (w + 0.1, 0.32, d + 0.4), WINE2, 0.04)
    return make


def high_wall(f, c):
    """The wall of the great room: 6 m wide, 7 m high, a ledge at 3.4 m, a round window above it."""
    wall(6, 3.4)(f, c)
    ashlar(f, 6, 3.5, 0.8, (0, 3.35, 0), 0.88)
    f.block((0, 6.95, 0), (6.1, 0.3, 1.3), WINE2, 0.04)
    for s in (-1, 1):
        f.lathe((0, 5.1, s * 0.36), [(1.15, 0), (1.15, 0.16)], WINE, 14, (90 * s, 0, 0), smooth=False)
        f.lathe((0, 5.1, s * 0.42), [(0.95, 0), (0.95, 0.13)], '#54607a', 14, (90 * s, 0, 0), smooth=False)
        for r in (0, 60, 120):
            f.block((0, 5.1, s * 0.57), (0.09, 1.9, 0.05), CREAM3, 0, (0, 0, r))


def column(f, c):
    f.lathe((0, -1, 0), [(0.75, 0), (0.75, 1.25), (0.58, 1.4), (0.5, 1.5), (0.44, 4.6), (0.56, 4.8), (0.75, 5.0), (0.75, 5.4)], CREAM, 10, color2=CREAM2, smooth=False)
    f.lathe((0, 0.62, 0), [(0.56, -0.08), (0.62, 0), (0.56, 0.08)], BRASS, 10, smooth=False)
    f.lathe((0, 3.42, 0), [(0.5, -0.08), (0.56, 0), (0.5, 0.08)], BRASS, 10, smooth=False)


def archway(f, c):
    """Between two rooms: 3 m wide, 4 m high."""
    for s in (-1, 1):
        ashlar(f, 1.5, 5.2, 1.4, (2.25 * s, -1, 0), 0.85)
        f.block((2.25 * s, 0.55, 0), (1.6, 1.1, 1.52), WINE, 0, color2=WINE3)
        f.plate((1.5 * s, 4.2, 0), [(0, 0), (-1.5 * s, 0), (-0.9 * s, -0.35), (-0.25 * s, -1.0), (0, -1.6)], 1.2, CREAM2, 0)
    f.block((0, 4.5, 0), (6.1, 0.7, 1.5), CREAM, 0.03)
    f.block((0, 4.95, 0), (6.4, 0.3, 1.8), WINE2, 0.04)
    horn(f, 0, 4.5, 0.8, 0.36)


def floor(f, c):
    """6 x 6 m of parquet, its top at 0."""
    for i in range(3):
        for j in range(3):
            f.block((-2 + 2 * i, -0.15, -2 + 2 * j), (1.98, 0.3, 1.98), (OAK, OAK2)[(i + j) % 2], 0, vary=0.06)
    f.block((0, -0.35, 0), (6, 0.2, 6), WINE3, 0)


def gallery(f, c):
    """A walk 6 m long and 2.2 m deep on brackets, its boards at 3.4 m; the back at z = 0."""
    for i in range(6):
        f.block((-2.5 + i, 3.32, 1.1), (0.97, 0.16, 2.2), OAK2 if i % 2 else OAK, 0)
    f.block((0, 3.15, 2.1), (6, 0.3, 0.24), WINE2, 0.03)
    for x in (-2.85, 0, 2.85):
        f.pipe([(x, 1.7, 0.05), (x, 2.5, 0.7), (x, 3.2, 1.9)], 0.1, BRASS, 5)
    for i in range(9):
        f.block((-2.9 + 0.725 * i, 3.85, 2.12), (0.09, 0.9, 0.09), CREAM3, 0)
    f.block((0, 4.33, 2.12), (6, 0.12, 0.2), WINE, 0.02)


def stairs(f, c):
    """3 m wide, 3.4 m up in ten steps of 0.34 m, 4 m deep; one goes up towards -z."""
    for i in range(10):
        f.block((0, 0.17 + 0.34 * i - 0.6, 1.8 - 0.4 * i), (3, 0.34 + 1.2, 0.41), CREAM2 if i % 2 else CREAM, 0)
        f.block((0, 0.345 + 0.34 * i, 1.8 - 0.4 * i), (1.7, 0.03, 0.42), WINE2, 0)
    for s in (-1, 1):
        f.plate((1.62 * s, 0, 0), [(-2.2, -0.6), (2.0, -0.6), (2.0, 3.9), (1.7, 3.9), (-2.2, 0.55)], 0.24, CREAM3, 0, (0, 90, 0))


# ── what stands in it ──
def shelf(w, h, cols, rows, seed):
    """Pigeonholes full of letters; one can climb it and stand on it."""
    def make(f, c):
        d = 0.9
        f.block((0, h / 2, -d / 2 + 0.06), (w, h, 0.12), WINE3, 0)
        f.block((0, 0.12, 0), (w + 0.16, 0.24, d + 0.1), OAK, 0.02)
        f.block((0, h, 0), (w + 0.2, 0.18, d + 0.14), OAK2, 0.03)
        for i in range(cols + 1):
            f.block((-w / 2 + w * i / cols, h / 2, 0), (0.1, h - 0.1, d), OAK if i % 2 else OAK2, 0)
        for j in range(1, rows):
            f.block((0, 0.2 + (h - 0.2) * j / rows, 0.02), (w, 0.07, d - 0.06), OAK, 0)
        gw, gh = w / cols, (h - 0.2) / rows
        for i in range(cols):
            for j in range(rows):
                q = (i * 7 + j * 5 + seed) % 6
                if q == 0:
                    continue
                x, y = -w / 2 + gw * (i + 0.5), 0.24 + gh * j
                t = 0.18 + 0.1 * q
                f.block((x + 0.04 * (q - 3), y + gh * t / 2, 0.08), (gw * 0.74, gh * t, 0.62), (PAPER, PAPER2, PAPER, ROSY, PAPER2, PAPER)[q], 0, (0, 3 * (q - 3), 0), CREAM3)
    return make


def desk(f, c):
    """Where Jorun has sorted for ten years: three trays, a stamp, an ink pot, a lamp with a paper shade."""
    f.block((0, 0.92, 0), (3.0, 0.14, 1.3), OAK2, 0.02)
    f.block((0, 0.8, 0.02), (2.8, 0.16, 1.2), WINE, 0)
    for x in (-1.3, 1.3):
        f.block((x, 0.4, 0), (0.24, 0.86, 1.1), OAK, 0.02)
    for i in range(3):
        x = -0.95 + 0.62 * i
        f.block((x, 1.02, -0.3), (0.54, 0.07, 0.5), BRASS, 0)
        for k in range(1 + i):
            letter(f, x + 0.02 * k, 1.08 + 0.03 * k, -0.3, (0, 14 * k - 10, 0), (PAPER, PAPER2, ROSY)[k])
    letter(f, 0.1, 1.0, 0.3, (0, 8, 0), PAPER, 1.1)
    f.lathe((0.62, 0.99, 0.25), [(0.08, 0), (0.1, 0.08), (0.05, 0.13)], INKY, 7)
    f.lathe((0.9, 0.99, 0.3), [(0.09, 0), (0.09, 0.07), (0.035, 0.1), (0.055, 0.22), (0, 0.27)], WINE2, 7)
    f.lathe((1.15, 0.99, -0.3), [(0.14, 0), (0.12, 0.05), (0.03, 0.07), (0.03, 0.55)], BRASS, 7)
    f.lathe((1.15, 1.45, -0.3), [(0.3, 0), (0.14, 0.32)], PAPER, 8, color2=ROSY, smooth=False)
    f.block((0.1, 0.48, 1.0), (0.6, 0.08, 0.55), WINE2, 0.03)
    for x in (-0.18, 0.38):
        for z in (0.78, 1.22):
            f.block((x, 0.22, z), (0.07, 0.48, 0.07), OAK, 0)


def heap(r, h, n, seed, size=1.0):
    """Letters that have drifted together like snow; one walks over them."""
    def make(f, c):
        f.lathe((0, -0.15, 0), [(r, 0), (r * 0.8, h * 0.45), (r * 0.42, h * 0.95), (0, h + 0.12)], PAPER2, 10, (0, 20 * seed, 0), CREAM3, squash=0.8, smooth=False)
        for i in range(n):
            a, t = i * 2.4 + seed, ((i + 0.5) / n) ** 0.6
            x, z = r * t * sin(a), r * 0.8 * t * cos(a)
            # They lie on the three slopes of the heap.
            q = [(0, h - 0.03), (0.42, h * 0.95 - 0.15), (0.8, h * 0.45 - 0.15), (1.0, -0.15)]
            j = 0 if t < 0.42 else 1 if t < 0.8 else 2
            k = (t - q[j][0]) / (q[j + 1][0] - q[j][0])
            y = q[j][1] + (q[j + 1][1] - q[j][1]) * k
            slope = math.degrees(math.atan2(q[j][1] - q[j + 1][1], r * (q[j + 1][0] - q[j][0])))
            if y > -0.02:
                letter(f, x, y + 0.035, z, (slope * cos(a) + 3 * sin(i), 0, -slope * sin(a)), (PAPER, '#fffdf6', PAPER2, ROSY, PAPER)[(i * 3 + seed) % 5], size * (1.0 + 0.25 * sin(i)), i % 5 == 0)
    return make


def loose(f, c):
    """Seven letters on the ground."""
    for i in range(7):
        a = i * 2.4
        letter(f, 0.33 * i ** 0.6 * sin(a), 0.02 + 0.004 * i, 0.33 * i ** 0.6 * cos(a), (2, a * 50, 2 * sin(a)), (PAPER, PAPER2, PAPER, ROSY)[i % 4], 0.9, i % 3 == 0)


def chute(f, c):
    """Letters once fell through it from the crown to the shelves: a pipe with a wide mouth, on two feet."""
    f.pipe([(0, 5.4, 0), (0, 3.3, 0), (0.1, 2.2, 0.15), (0.2, 1.5, 0.75), (0.2, 1.25, 1.3)], [0.42, 0.42, 0.42, 0.45, 0.5], BRASS, 9, color2='#7f5f3a')
    f.lathe((0, 5.35, 0), [(0.44, 0), (0.95, 0.75), (0.95, 0.9)], WINE2, 9, smooth=False)
    for y in (4.9, 3.5):
        f.lathe((0, y, 0), [(0.48, -0.07), (0.48, 0.07)], WINE, 9, smooth=False)
    for s in (-1, 1):
        f.pipe([(0.55 * s, -0.2, -0.35), (0.42 * s, 2.0, -0.2), (0.3 * s, 3.5, 0)], 0.08, OAK, 5)
    for i in range(4):
        letter(f, 0.2 + 0.12 * sin(i * 2), 0.95 - 0.28 * i, 1.55 + 0.1 * i, (30 + 20 * i, 40 * i, 10), (PAPER, PAPER2, ROSY)[i % 3])


def trolley(f, c):
    """Turned over in the great room or still loaded; 1.5 m long."""
    for z in (-0.55, 0.55):
        for s in (-1, 1):
            f.lathe((0.42 * s, 0.17, z), [(0.17, -0.04), (0.17, 0.04)], INKY, 9, (0, 0, 90), smooth=False)
    f.block((0, 0.36, 0), (0.95, 0.1, 1.5), OAK, 0.01)
    for s in (-1, 1):
        f.block((0.45 * s, 0.68, 0), (0.06, 0.6, 1.5), WINE2, 0)
        f.block((0, 0.68, 0.73 * s), (0.95, 0.6, 0.06), WINE, 0)
    f.pipe([(-0.42, 0.9, -0.74), (-0.42, 1.25, -0.95), (0.42, 1.25, -0.95), (0.42, 0.9, -0.74)], 0.035, BRASS, 5)
    f.block((0, 0.88, 0), (0.84, 0.16, 1.38), PAPER2, 0)
    for i in range(6):
        letter(f, 0.26 * sin(i * 2.4), 0.98 + 0.012 * i, 0.5 * cos(i * 2.4), (9 * sin(i), 63 * i, 9 * cos(i)), (PAPER, ROSY, PAPER2)[i % 3], 1.0, i % 3 == 0)


def lamp(f, c):
    """Hangs from a chain: its hook is the origin. A shade of folded paper, no light of its own."""
    f.pipe([(0, 0, 0), (0, -1.5, 0)], 0.025, INKY, 3)
    f.lathe((0, -2.35, 0), [(0.2, 0), (0.62, 0.25), (0.42, 0.75), (0.1, 0.92)], PAPER, 10, color2=ROSY, smooth=False)
    f.lathe((0, -1.45, 0), [(0.14, 0), (0.04, 0.1)], BRASS, 7)
    f.lathe((0, -2.38, 0), [(0.21, 0), (0.21, 0.06)], BRASS, 10, smooth=False)


def lever_letter(f, c):
    """Odila's own letter, as large as a hand; it stands upright, its middle is the origin."""
    f.block((0, 0, 0), (0.66, 0.44, 0.05), PAPER, 0.01)
    f.plate((0, 0.02, 0.035), [(-0.32, 0.19), (0.32, 0.19), (0, -0.06)], 0.03, PAPER2, 0)
    f.lathe((0, -0.05, 0.04), [(0.075, 0), (0.085, 0.02), (0.05, 0.04)], GOLD, 9, (90, 0, 0), smooth=False)
    for s in (-1, 1):
        f.pipe([(0.28 * s, -0.2, -0.03), (0.4 * s, 0.02, 0.02), (0.3 * s, 0.24, 0.0), (0.12 * s, 0.29, 0.04)], [0.03, 0.028, 0.02, 0.008], THORN2, 5)


# ── the bramble: slick, dark, with thorns ──
def root_arch(f, c):
    """Spans the way: 9 m wide, 6 m high inside."""
    vine(f, [(-4.9, -1, 0), (-4.7, 2.4, 0.3), (-3.6, 5.2, 0.1), (-0.8, 7.0, -0.3), (2.4, 6.3, 0), (4.4, 3.6, 0.4), (5.0, 0.6, 0.2), (5.2, -1, 0)], 0.95, 14, tip=0.75)
    vine(f, [(-5.6, -1, 0.9), (-4.4, 1.8, -0.8), (-4.4, 4.3, 0.9), (-2.2, 6.4, -0.9), (0.9, 7.5, 0.7), (3.4, 5.6, -0.8), (5.2, 3.0, 0.9), (4.6, 0.4, -0.8), (5.6, -1, -0.6)], 0.42, 10, THORN2, 0.7)


def root_coil(f, c):
    """Winds up into the air like a stair that nobody can walk: 8 m high."""
    p = [(2.0 * (1 - i * 0.085) * sin(i * 0.95), -1 + 0.95 * i, 2.0 * (1 - i * 0.085) * cos(i * 0.95)) for i in range(11)]
    vine(f, p, 0.62, 16, tip=0.12)


def root_wall(f, c):
    """6 m wide and 4 m high: closes a way."""
    for i, (h, z) in enumerate(((3.6, 0.2), (4.4, -0.3), (3.9, 0.3), (4.6, -0.2))):
        x = -2.7 + 1.8 * i
        vine(f, [(x - 0.7, -1, z), (x + 0.5, h * 0.35, -z), (x - 0.4, h * 0.7, z), (x + 0.6, h, 0)], 0.42, 5, THORN if i % 2 else THORN2, 0.4)
    vine(f, [(-3.4, 0.6, 0.4), (-1.2, 1.5, -0.4), (1.1, 1.0, 0.45), (3.4, 2.1, -0.2)], 0.36, 6, THORN, 0.8)
    vine(f, [(3.4, 2.6, 0.4), (1.2, 3.2, -0.4), (-1.0, 2.5, 0.4), (-3.3, 3.4, 0)], 0.3, 6, THORN2, 0.8)


def oldest(f, c):
    """Seen from far: three stems wound round each other, 46 m high, paper leaves, and the lit gable of the hall in the crown."""
    for k in range(3):
        a0 = k * 2 * pi / 3
        r = lambda y: 5.2 - 0.075 * y + 0.012 * max(0, y - 22) ** 1.7  # noqa: E731
        p = [(r(y) * sin(a0 + y * 0.12), y, r(y) * cos(a0 + y * 0.12)) for y in (-3, 3, 9, 15, 21, 26, 31)]
        f.pipe(p, [4.6, 3.8, 3.1, 2.8, 2.5, 2.1, 1.4], (THORN, THORN2, '#5d3550')[k], 7, color2=THORN)
        for i in range(3):
            y = 7 + 8 * i + 2 * k
            a = a0 + y * 0.12
            f.lathe(((r(y) + 2) * sin(a), y, (r(y) + 2) * cos(a)), [(0.8, 0), (0, 3.4)], SPIKE, 5, (72 * cos(a), 0, -72 * sin(a)), smooth=False)
    for i, (x, y, z, k) in enumerate(((-10, 31, 0, 1.0), (10.5, 32, -1, 1.05), (-6.5, 38, -4, 1.2), (6.5, 39.5, -4, 1.15), (0, 42.5, -5, 1.4), (-13, 36.5, -5, 0.9), (13, 37.5, -6, 0.85), (-4, 28.5, -9, 1.2), (5, 29, -9, 1.1))):
        f.lathe((x, y, z), [(1.6 * k, -1.8), (4.8 * k, 0), (3.6 * k, 2.2 * k), (0, 3.4 * k)], (PAPER2, ROSY, CREAM)[i % 3], 8, (0, 40 * i, 0), color2='#c98a94', smooth=False)
    f.block((0, 33.5, 5.5), (12, 5.5, 4), CREAM, 0)
    f.block((0, 37.6, 5.5), (5.6, 4.4, 4), CREAM, 0)
    f.block((0, 36.4, 5.5), (12.8, 0.5, 5), WINE, 0)
    f.plate((0, 39.7, 5.5), [(-3.4, 0), (3.4, 0), (1.6, 2.0), (-1.6, 2.0)], 5, WINE, 0)
    f.lathe((0, 38.2, 7.5), [(1.2, 0), (1.2, 0.15)], PAPER, 9, (90, 0, 0), smooth=False)


# ── plants of paper ──
def tree(f, c):
    """Its leaves are pages: every crown is folded, cream above and rosy below."""
    p = [(0, -0.4, 0), (0.15, 1.3, 0.05), (-0.1, 2.6, 0.1), (0.1, 3.7, 0)]
    f.pipe(p, [0.34, 0.24, 0.2, 0.12], THORN, 6, color2=THORN2)
    f.pipe([p[2], (0.9, 3.4, 0.4)], [0.13, 0.07], THORN2, 5)
    f.pipe([p[1], (-0.8, 2.5, -0.4)], [0.13, 0.06], THORN2, 5)
    for x, y, z, r, k in ((0.1, 4.3, 0, 1.35, 0), (1.15, 3.7, 0.45, 0.85, 1), (-1.0, 2.95, -0.45, 0.8, 2)):
        for i, (dy, q) in enumerate(((0, 1.0), (r * 0.42, 0.72))):
            f.lathe((x, y + dy - 0.35 * r, z), [(r * q * 0.4, 0.1), (r * q, 0), (r * q * 0.62, r * 0.5), (0, r * 0.75)], (PAPER, PAPER2, PAPER)[k], 8, (6 * k, 22 * i + 30 * k, 5), color2=ROSY, smooth=False)


def far_tree(f, c):
    f.pipe([(0, -0.4, 0), (0, 3.4, 0)], 0.22, THORN, 3)
    f.lathe((0, 2.7, 0), [(0.8, 0), (1.7, 0.6), (0, 2.6)], PAPER2, 6, color2=ROSY, smooth=False)


def sapling(f, c):
    """Knee high: a stem with five folded leaves."""
    f.pipe([(0, -0.1, 0), (0.05, 0.4, 0), (0, 0.85, 0.05)], [0.035, 0.028, 0.012], THORN2, 4)
    for i in range(5):
        a = i * 2.4
        f.plate((0.13 * sin(a), 0.3 + 0.14 * i, 0.13 * cos(a)), [(0, -0.13), (0.1, 0.0), (0, 0.2), (-0.1, 0.0)], 0.018, (PAPER, PAPER2, ROSY)[i % 3], 0, (58, a * 57.3, 0))


def grass(f, c):
    """Strips of paper with a wine red edge."""
    for i in range(10):
        a = i * 2.4
        blade(f, 0.13 * sin(a), 0.13 * cos(a), 0.36 + 0.09 * (i % 4), 0.045, 15 + 6 * (i % 3), a, (WINE2, CREAM3)[i % 2], (ROSY, PAPER)[i % 2])


def rose(f, c):
    """A bramble rose folded of a letter."""
    f.pipe([(0, -0.05, 0), (0.04, 0.3, 0), (0, 0.52, 0.02)], 0.02, THORN2, 4)
    for ring, (n, r, lean, s) in enumerate(((6, 0.13, 62, 1.0), (5, 0.07, 34, 0.75))):
        for i in range(n):
            a = i * 2 * pi / n + ring * 0.4
            f.plate((r * sin(a), 0.54 + 0.03 * ring, 0.02 + r * cos(a)), [(-0.05 * s, -0.08 * s), (0.05 * s, -0.08 * s), (0.09 * s, 0.05 * s), (0, 0.13 * s), (-0.09 * s, 0.05 * s)], 0.014, '#e8508a' if ring else ROSY, 0, (lean, a * 57.3, 0))
    f.lathe((0, 0.55, 0.02), [(0.045, 0), (0, 0.06)], '#e3c766', 6, smooth=False)


if __name__ == '__main__':
    run({
        'm5-front': (front, 0, 21), 'm5-hand': (hand, 0, 1.8), 'm5-far-front': (far_front, 0, 21), 'm5-oldest': (oldest, 0, 58),
        'm5-wall-long': (wall(6, 3.4), 0, 7.4), 'm5-wall-low': (wall(5, 1.5, 1, False), 0, 6), 'm5-wall-end': (wall(3.2, 4.6), 0, 6.6), 'm5-wall-high': (high_wall, 0, 10), 'm5-pillar': (column, 0, 6.5), 'm5-arch': (archway, 0, 8.5),
        'm5-floor': (floor, 0, 9), 'm5-gallery': (gallery, 0, 7.5), 'm5-stairs': (stairs, 0, 6.5),
        'm5-shelf': (shelf(4, 4.2, 6, 7, 1), 0, 6), 'm5-shelf-low': (shelf(3, 1.8, 5, 3, 4), 0, 4), 'm5-desk': (desk, 0, 4), 'm5-chute': (chute, 0, 8), 'm5-trolley': (trolley, 0, 2.6), 'm5-lamp': (lamp, 0, 3.4), 'm5-letter': (lever_letter, 0, 1.2),
        'm5-heap-a': (heap(1.3, 0.55, 26, 1), 0, 3.4), 'm5-heap-b': (heap(2.6, 1.3, 60, 3, 1.7), 0, 6), 'm5-loose': (loose, 0, 2.2),
        'm5-root-a': (root_arch, 0, 14), 'm5-root-b': (root_coil, 0, 11), 'm5-root-c': (root_wall, 0, 9),
        'm5-tree': (tree, 0, 7), 'm5-far-tree': (far_tree, 0, 7), 'm5-sapling': (sapling, 0, 1.5), 'm5-grass': (grass, 0, 1.1), 'm5-rose': (rose, 0, 1.0),
    }, os.path.join(here, '..', 'assets'), view=332)
