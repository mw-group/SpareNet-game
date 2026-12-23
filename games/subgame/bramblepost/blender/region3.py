"""Region 3 of Bramblepost, the drowned coast: houses on stilts, boats, the leaning sea-mark, the toll house, shore plants.

    Blender -b --factory-startup -P region3.py -- [name ...] [--look folder]

As in region2.py. Whatever the tide reaches is darker and green below 1.6 m, so that high water can be read on it.
"""

import os
import sys

import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.join(here, '..', '..', 'art-tool', 'blender')]
from region2 import run, things, window  # noqa: E402
import sculpt as S  # noqa: E402
from things import CREAM, GOLD, RED, blade, cos, crown, door, pi, roof, sin  # noqa: E402

BLEACH, BLEACH2, GREY, WET = '#d9ccb0', '#c4b596', '#a89a80', '#6f7a63'
SAND, SAND2, SHELL = '#d8bf8c', '#ead9ae', '#f6d9c4'
SEA, SEA2, ROPE = '#3aa6a0', '#2f8791', '#c9a96a'
TIDE = 1.6


def stilts(f, a, b, deck, thick=0.17):
    """Six posts from the sea bed to the deck, wet below the tide line, with two braces."""
    for x in (-a, 0, a):
        for z in (-b, b):
            f.lathe((x, -2, z), [(thick, 0), (thick, 2 + TIDE)], WET, 6, smooth=False)
            f.lathe((x, TIDE, z), [(thick, 0), (thick, deck - TIDE)], GREY, 6, smooth=False)
    for s in (-1, 1):
        f.pipe([(-a, 0.4, s * b), (0, deck - 0.2, s * b)], 0.09, GREY, 4)
        f.pipe([(a, 0.4, s * b), (0, deck - 0.2, s * b)], 0.09, GREY, 4)


def deck(f, a, b, y, n):
    for i in range(n):
        f.block((0, y - 0.08, -b + 2 * b * (i + 0.5) / n), (2 * a, 0.16, 2 * b / n - 0.05), BLEACH2 if i % 2 else BLEACH, 0, vary=0.08)


def ladder(f, x, z, y):
    for s in (-1, 1):
        f.block((x + 0.36 * s, y / 2 - 0.6, z), (0.1, y + 1.5, 0.12), GREY, 0)
    for i in range(int((y + 0.8) / 0.45)):
        f.block((x, -0.7 + 0.45 * i, z), (0.7, 0.08, 0.09), BLEACH2, 0)


def boards(f, a, b, y, h, color, color2, n=5):
    """Walls of lying boards."""
    for i in range(n):
        k = 0.07 * (i % 2)
        f.block((0, y + h * (i + 0.5) / n, 0), (2 * a + k, h / n + 0.01, 2 * b + k), color if i % 2 else color2, 0, vary=0.07)


def stilt_house(a, b, h, ridge, paint, paint2, thatch, thatch2):
    """The deck lies at 3 m; the house stands on its back half, in front there is room for a landing glider."""
    D = 3.0

    def make(f, c):
        stilts(f, a + 0.6, b + 1.0, D)
        deck(f, a + 0.9, b + 1.4, D, 8)
        boards(f, a, b, D, h, paint, paint2)
        roof(f, a + 0.35, b + 0.4, D + h - 0.1, D + ridge, thatch, thatch2, BLEACH, 4)
        parts = len(f.pieces)
        door(f, -a * 0.4, b + 0.02, CREAM)
        for k in f.pieces[parts:]:  # things.door stands on the ground
            k['v'][:, 1] += D
        window(f, a * 0.45, D + 1.4, b + 0.03, 0.8, 0.8)
        window(f, 0, D + 1.4, -b - 0.03, 0.8, 0.8, 180)
        # Rail at the back and the sides, a rope with floats, a ladder down.
        for s in (-1, 1):
            f.block(((a + 0.8) * s, D + 0.5, -b * 0.4), (0.1, 1.0, 0.1), GREY, 0)
            f.block(((a + 0.8) * s, D + 0.5, -b - 1.3), (0.1, 1.0, 0.1), GREY, 0)
            f.block(((a + 0.8) * s, D + 0.95, -b * 0.7 - 0.65), (0.08, 0.08, b * 0.6 + 1.3), BLEACH2, 0)
        f.block((0, D + 0.95, -b - 1.3), (2 * a + 1.6, 0.08, 0.08), BLEACH2, 0)
        ladder(f, a + 0.3, b + 1.45, D)
        for i in range(3):
            f.lathe((a + 0.12, D + 1.9 - 0.42 * i, 0.3 * i - 0.3), [(0.05, -0.16), (0.16, 0), (0.05, 0.16)], ('#e8804e', CREAM, SEA)[i], 7)
    return make


def far_stilt(a, b, h, ridge, paint, thatch):
    def make(f, c):
        for x in (-a, a):
            for z in (-b, b):
                f.block((x, 0.6, z), (0.4, 5.0, 0.4), GREY, 0)
        f.block((0, 2.9, 0), (2 * a + 1.8, 0.25, 2 * b + 2.6), BLEACH2, 0)
        f.block((0, 3 + h / 2, 0), (2 * a, h, 2 * b), paint, 0)
        f.plate((0, 0, 0), [(-b - 0.4, 2.9 + h), (b + 0.4, 2.9 + h), (0, 3 + ridge)], 2 * a + 0.7, thatch, 0, (0, 90, 0))
    return make


def hull(f, w, h, l, out, inside, rim, n=6):
    """A boat's body along z, its keel at y 0: rings of planks from the stern to the bow."""
    def ring(t, side, pts):
        k = (1 - max(0, (t - 0.45) / 0.55) ** 2.2 * 0.97) * (0.72 + 0.28 * min(1, t / 0.4))
        up = h * (1 + 0.45 * max(0, (t - 0.5) / 0.5) ** 2)
        return [(x * side * w / 2 * k, y(t, up), -l / 2 + l * t) for x, y in pts]
    outer = [(0.0, lambda t, u: 0.3 * h * t * t), (0.62, lambda t, u: 0.22 * h + 0.2 * h * t ** 3), (1.0, lambda t, u: u)]
    edge = [(1.0, lambda t, u: u), (0.84, lambda t, u: u)]
    inner = [(0.84, lambda t, u: u), (0.5, lambda t, u: 0.36 * h + 0.2 * h * t ** 3), (0.0, lambda t, u: 0.32 * h + 0.1 * h * t)]
    for pts, col, low in ((outer, out, out), (edge, rim, rim), (inner, inside, inside)):
        for side in (-1, 1):
            m = len(pts)
            v = [p for i in range(n + 1) for p in ring(i / n, side, pts)]
            faces = [[i * m + j, i * m + j + 1, i * m + m + 1 + j, i * m + m + j] for i in range(n) for j in range(m - 1)]
            if pts is outer:
                v.append((0, h, -l / 2))
                faces.append([0, len(v) - 1, 2, 1])
            f.pieces.append(dict(v=np.array(v, float), f=[(q if side > 0 else q[::-1], False) for q in faces], a=S.rgb(col), b=None, shine=False, smooth=False, edge=1))


def rowboat(f, c):
    hull(f, 1.7, 0.75, 4.2, SEA2, BLEACH2, CREAM)
    for z in (-1.0, 0.35):
        f.block((0, 0.5, z), (1.36, 0.07, 0.32), BLEACH, 0)
    for s in (-1, 1):
        f.block((0.84 * s, 0.78, 0.1), (0.1, 0.12, 0.2), BLEACH, 0)


def oar(f, c):
    """One oar, handle behind, blade in front; its origin lies in the rowlock."""
    f.pipe([(0, 0, -0.42), (0, 0, 1.2)], 0.035, BLEACH, 5)
    f.pipe([(0, 0, -0.5), (0, 0, -0.3)], 0.048, WET, 5)
    f.block((0, 0, 1.45), (0.035, 0.2, 0.62), CREAM, 0)


def wreck(f, c):
    """An old mail ship, lying on its side half in the sand: ribs, a piece of hull, the mast."""
    for i in range(7):
        z, k = -4.2 + 1.4 * i, 1 - 0.09 * abs(i - 2.5)
        f.pipe([(-0.3, -0.5, z), (1.9 * k, 0.2, z), (3.0 * k, 1.8 * k, z), (2.8 * k, 3.4 * k, z)], [0.2, 0.18, 0.15, 0.1], WET if i % 2 else GREY, 5)
    for j in range(3):
        f.pipe([((2.15 + 0.5 * j) * (1 - 0.09 * abs(i - 2.5)), (0.4 + 0.85 * j) * (1 - 0.09 * abs(i - 2.5)), -4.4 + 1.4 * i) for i in range(5 - j)], [0.24] * (5 - j), (BLEACH2, GREY, BLEACH)[j], 4)
    f.pipe([(-0.3, -0.5, -4.6), (-0.4, -0.4, 0), (-0.2, 0.3, 4.4), (0.6, 1.9, 5.4)], [0.3, 0.3, 0.26, 0.16], GREY, 6)
    f.pipe([(0, 0, 0.6), (-5.2, 2.5, 1.0)], [0.2, 0.12], BLEACH2, 6)
    f.plate((-3.6, 1.5, 0.85), [(-0.9, -1.0), (0.8, -0.8), (0.7, 0.4), (-1.0, 0.5)], 0.04, CREAM, 0, (0, 8, 24))
    f.lathe((-3.6, 1.4, 0.89), [(0.26, -0.02), (0.26, 0.03)], RED, 8, (90, 0, 24), smooth=False)


def netrack(f, c):
    """Nets hung up to dry between two posts, with floats of glass."""
    for x in (-1.8, 1.8):
        f.block((x, 0.9, 0), (0.15, 2.8, 0.15), GREY, 0)
    f.pipe([(-2.1, 2.2, 0), (2.1, 2.2, 0)], 0.07, BLEACH2, 5)
    at = lambda i, j: (-1.7 + 3.4 * i / 8, 2.2 - 1.75 * j / 5 * (0.82 + 0.18 * cos(i * 1.1)), 0.12 * j / 5 * sin(i * 0.9 + 1))  # noqa: E731
    for i in range(9):
        f.pipe([at(i, 0), at(i, 2.5), at(i, 5)], 0.022, SEA2, 3)
    for j in (1, 2, 3, 4, 5):
        f.pipe([at(i, j) for i in range(0, 9, 2)], 0.022, SEA2, 3)
    for i, k in ((0, SEA), (3, '#e8804e'), (5, CREAM), (8, SEA)):
        x, y, z = at(i, 5)
        f.lathe((x, y - 0.1, z), [(0.06, -0.12), (0.13, 0), (0.06, 0.12)], k, 7)


def seamark(f, c):
    """The landmark: a tower that leans, wet to the first ledge, with an open bell room; its top is flat."""
    lean = 6
    q = lambda x, y, z: (x * cos(lean * pi / 180) + y * sin(lean * pi / 180), y * cos(lean * pi / 180) - x * sin(lean * pi / 180), z)  # noqa: E731

    def ring(y, h, a, color, step=1.0, color2=None):
        n = max(1, round(h / step))
        for i in range(n):
            k = 0.12 * (i % 2)
            f.block(q(0, y + h * (i + 0.5) / n, 0), (2 * a + k, h / n + 0.01, 2 * a + k), color if i % 2 else (color2 or color), 0.03, (0, 0, -lean), vary=0.07)
    ring(-3, 4.6, 3.6, WET, 1.1, '#5f6d5c')
    ring(1.6, 3.6, 3.4, SAND, 0.9, SAND2)
    f.block(q(0, 5.3, 0), (8.0, 0.3, 8.0), BLEACH, 0.04, (0, 0, -lean))
    ring(5.4, 6.0, 2.5, CREAM, 1.0, SAND2)
    f.block(q(0, 8.4, 0), (5.2, 1.3, 5.2), SEA2, 0, (0, 0, -lean))
    f.block(q(0, 11.5, 0), (6.0, 0.3, 6.0), BLEACH, 0.04, (0, 0, -lean))
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.block(q(1.6 * sx, 13.2, 1.6 * sz), (0.6, 3.3, 0.6), SAND, 0.03, (0, 0, -lean))
    f.block(q(0, 15.0, 0), (4.4, 0.4, 4.4), BLEACH, 0.04, (0, 0, -lean))
    f.pipe([q(0, 14.7, -1.4), q(0, 14.7, 1.4)], 0.12, GREY, 5)
    # Arches, narrow slits, a mark for ships, mussels at the tide line.
    f.plate(q(0, 1.7, 3.5), [(-0.9, -0.2), (0.9, -0.2), (0.9, 1.9), (0.5, 2.5), (0, 2.75), (-0.5, 2.5), (-0.9, 1.9)], 0.12, '#4f4a48', 0, (0, 0, -lean))
    for a in range(4):
        s, k = sin(a * pi / 2), cos(a * pi / 2)
        f.plate(q(s * 2.56, 9.7, k * 2.56), [(-0.25, 0), (0.25, 0), (0.25, 1.0), (0, 1.3), (-0.25, 1.0)], 0.1, '#4f4a48', 0, (0, a * 90, -lean * k))
    for i in range(18):
        a, y = i * 0.35 * 4, 0.9 + 0.55 * sin(i * 2.3)
        s = (1 if i % 2 else -1)
        x, z = (3.68 * s, 3.3 * sin(i * 1.7)) if i % 4 < 2 else (3.3 * sin(i * 1.7), 3.68 * s)
        f.lathe(q(x, y, z), [(0.16, 0), (0, 0.16)], '#3b4660' if i % 3 else SHELL, 4, (90 if i % 4 >= 2 else 0, 0, 90 if i % 4 < 2 else 0), smooth=False)


def bell(f, c):
    """Hangs at the axle, which is the origin and lies along z."""
    f.lathe((0, 0, 0), [(0, -1.75), (0.85, -1.8), (0.95, -1.76), (0.72, -1.25), (0.6, -0.6), (0.3, -0.2), (0, -0.12)], GOLD, 12, color2='#b07c2c')
    f.lathe((0, -2.0, 0), [(0, 0), (0.19, 0.16), (0.08, 0.4)], '#4a3428', 6)


def far_seamark(f, c):
    f.block((0.2, 1.6, 0), (6.9, 7.6, 6.9), SAND, 0, (0, 0, -6), WET)
    f.block((0.9, 8.4, 0), (5.1, 6.2, 5.1), CREAM, 0, (0, 0, -6))
    f.block((0.88, 8.4, 0), (5.3, 1.4, 5.3), SEA2, 0, (0, 0, -6))
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.block((1.38 + 1.6 * sx, 13.1 - 0.16 * sx, 1.6 * sz), (0.7, 3.4, 0.7), SAND, 0, (0, 0, -6))
    f.block((1.57, 14.95, 0), (4.4, 0.5, 4.4), BLEACH, 0, (0, 0, -6))


# ── the drowned toll house, a ruin on the measures of the first land ──
def toll(w, h, d=1.0, teeth=2):
    """Sandstone, wet and green up to the tide line."""
    def make(f, c):
        n = max(2, round((h + 0.6) / 0.8))
        for i in range(n):
            y0, y1 = -1 + (h + 0.6) * i / n, -1 + (h + 0.6) * (i + 1) / n
            k = 0.08 * (i % 2)
            f.block((0, (y0 + y1) / 2, 0), (w + k, y1 - y0 + 0.01, d + k), (WET, '#7f8a6c')[i % 2] if y1 < TIDE + 0.3 else (SAND, SAND2)[i % 2], 0.04, vary=0.07)
        for i in range(teeth):
            f.block((-w / 2 + w * (i + 0.5) / teeth, h - 0.28 - 0.2 * (i % 2), 0), (w / teeth - 0.1, 0.6, d), (SAND2, SAND)[i % 2], 0.05, rough=0.05)
    return make


def toll_gate(f, c):
    """Front of the toll house: an arch 2.6 m wide to walk through, over it a window for the toll keeper."""
    for s in (-1, 1):
        for i in range(6):
            f.block((2.3 * s, -0.6 + 0.8 * i, 0), (2.0 + 0.1 * (i % 2), 0.81, 1.4), (WET, '#7f8a6c')[i % 2] if i < 3 else (SAND, SAND2)[i % 2], 0.04, vary=0.07)
    f.block((0, 4.35, 0), (6.8, 1.1, 1.4), SAND2, 0.04)
    f.block((0, 5.35, 0), (3.4, 1.0, 1.3), SAND, 0.04)
    for s in (-1, 1):
        f.plate((1.3 * s, 3.8, 0), [(0, 0), (-0.75 * s, 0), (-0.3 * s, -0.35), (0, -0.9)], 1.3, SAND, 0)
    f.block((0, 5.3, 0.66), (1.2, 0.7, 0.1), '#54607a', 0)
    f.block((0, 4.2, 0.74), (2.4, 0.6, 0.1), CREAM, 0.02)
    f.lathe((0, 4.2, 0.8), [(0.2, -0.03), (0.2, 0.03)], SEA2, 8, (90, 0, 0), smooth=False)


def tidegate(f, c):
    """A round shutter of planks that closes one room of the toll house; it rolls aside."""
    f.lathe((0, 0, -0.14), [(1.35, 0), (1.35, 0.28)], WET, 14, (90, 0, 0), smooth=False)
    for i in range(3):
        f.block((0, 0, 0.17), (0.2, 2.5, 0.08), GREY, 0, (0, 0, 60 * i))
    f.hoop((0, 0, 0.18), 0.4, 0.07, GOLD, (90, 0, 0), 10, 5)



def room(f, c):
    """A room of the toll house, 5 x 5 m inside: thick walls, a flat roof to stand on, a door for the round shutter at the front."""
    for x, z, w, d in ((0, -2.75, 6, 0.5), (2.75, 0, 0.5, 6), (-2.75, 0, 0.5, 6)):
        for i in range(4):
            f.block((x, -0.8 + 1.1 * i, z), (w + 0.06 * (i % 2), 1.11, d + 0.06 * (i % 2)), (WET, '#7f8a6c')[i % 2] if i < 1 else (SAND, SAND2)[i % 2], 0, vary=0.06)
    for s in (-1, 1):
        for i in range(4):
            f.block((2.18 * s, -0.8 + 1.1 * i, 2.75), (1.64 + 0.08 * (i % 2), 1.11, 0.56), (WET, '#7f8a6c')[i % 2] if i < 1 else (SAND, SAND2)[i % 2], 0, vary=0.06)
        f.plate((1.36 * s, 2.86, 2.75), [(0, 0), (-1.0 * s, 0), (-0.45 * s, -0.3), (0, -0.9)], 0.56, SAND, 0)
    f.block((0, 3.02, 2.75), (2.74, 0.42, 0.56), SAND2, 0)
    f.block((0, 3.3, 0), (6.4, 0.9, 6.4), SAND2, 0.05, color2=SAND)
    f.block((0, 3.72, 0), (5.7, 0.1, 5.7), '#c3a878', 0)
    f.block((0, -0.1, 0), (5.2, 0.32, 5.9), '#b59a6c', 0)
    f.block((0, 3.32, 3.24), (1.7, 0.5, 0.1), CREAM, 0.02)
    f.lathe((0, 3.32, 3.3), [(0.17, -0.03), (0.17, 0.03)], SEA2, 8, (90, 0, 0), smooth=False)


def tidewheel(f, c):
    """An iron post with a chain drum and a gold wheel at the front, 1.1 m up."""
    f.block((0, 0.1, 0), (0.9, 0.24, 0.7), GREY, 0.02)
    f.block((0, 0.7, 0), (0.42, 1.2, 0.34), '#4d6068', 0.03)
    f.lathe((0, 1.28, 0), [(0.3, 0), (0.24, 0.16), (0, 0.24)], '#3c4c54', 8, smooth=False)
    f.hoop((0, 1.0, 0.3), 0.46, 0.06, GOLD, (90, 0, 0), 12, 5)
    for i in range(3):
        f.block((0, 1.0, 0.3), (0.07, 0.88, 0.06), GOLD, 0, (0, 0, i * 60))


def netroll(f, c):
    """A net rolled up and tied twice: somebody slept with the head on it."""
    f.pipe([(-0.62, 0.22, 0), (-0.55, 0.22, 0), (0, 0.24, 0.02), (0.55, 0.22, 0), (0.64, 0.22, 0)], [0.1, 0.21, 0.23, 0.21, 0.1], '#3f8f92', 8)
    for x in (-0.34, 0.36):
        f.hoop((x, 0.23, 0.01), 0.23, 0.03, '#e8dcc0', (0, 0, 90), 8, 4)
    f.lathe((0.7, 0.02, 0.24), [(0, 0), (0.12, 0.1), (0, 0.22)], '#e0573a', 6, smooth=False)


def stake(f, c):
    """Shows the way when the sea hides it: a crooked stake with a rag."""
    f.pipe([(0, -0.5, 0), (0.03, 1.6, 0), (-0.02, 3.0, 0.03)], [0.1, 0.085, 0.06], WET, 5)
    f.pipe([(0.03, 1.7, 0), (-0.02, 3.02, 0.03)], [0.09, 0.066], BLEACH2, 5)
    f.plate((0, 2.72, 0.03), [(0.03, -0.2), (0.62, -0.12), (0.5, 0.02), (0.66, 0.16), (0.03, 0.2)], 0.03, '#e8804e', 0)


def tidepost(f, c):
    """Painted in bands: shows how high the water will come."""
    f.block((0, -0.2, 0), (0.7, 0.8, 0.7), SAND, 0.05)
    for i in range(6):
        f.lathe((0, 0.2 + 0.5 * i, 0), [(0.17, 0), (0.17, 0.5)], CREAM if i % 2 else SEA2, 7, smooth=False)
    f.lathe((0, 3.2, 0), [(0.17, 0), (0.3, 0.1), (0, 0.44)], GOLD, 7, smooth=False)
    f.hoop((0, 0.2 + TIDE - 0.2, 0), 0.22, 0.05, '#e8804e', (0, 0, 0), 9, 4)


def buoy(f, c):
    f.lathe((0, 0, 0), [(0.25, -0.7), (0.62, -0.2), (0.62, 0.15), (0.16, 0.75), (0.1, 1.5)], SEA2, 9, smooth=False)
    f.lathe((0, -0.02, 0), [(0.65, 0), (0.65, 0.12)], CREAM, 9, smooth=False)
    f.hoop((0, 1.62, 0), 0.14, 0.03, GREY, (90, 0, 0), 8, 4)


def trap(f, c):
    """A basket for lobsters, half a barrel of laths."""
    f.block((0, 0.06, 0), (0.9, 0.1, 1.3), GREY, 0)
    for z in (-0.6, -0.2, 0.2, 0.6):
        f.pipe([(0.42 * cos(pi * i / 5), 0.1 + 0.52 * sin(pi * i / 5), z) for i in range(6)], 0.035, GREY, 3)
    for i in range(1, 5):
        a = pi * i / 5
        f.block((0.44 * cos(a), 0.1 + 0.54 * sin(a), 0), (0.08, 0.05, 1.34), BLEACH2, 0, (0, 0, a * 57.3 - 90))
    f.pipe([(0.2, 0.62, 0.2), (0.5, 0.3, 0.8), (0.9, 0.03, 0.9)], 0.03, ROPE, 4)


def jetty(f, c):
    """Eight metres along z, its boards at 2.2 m, so that high water leaves it dry."""
    for i in range(8):
        f.block((0.04 * sin(i * 3), 2.12, -3.5 + i), (2.2, 0.15, 0.92), BLEACH2 if i % 2 else BLEACH, 0, (0, 2 * sin(i * 2), 0), vary=0.08)
    for s in (-1, 1):
        for z in (-3, 0, 3):
            f.lathe((1.0 * s, -2, z), [(0.15, 0), (0.15, 2 + TIDE)], WET, 6, smooth=False)
            f.lathe((1.0 * s, TIDE, z), [(0.15, 0), (0.15, 1.2 if z else 0.9)], GREY, 6, smooth=False)


# ── rocks, shells, plants ──
def stack(w, h, n, seed):
    """A stack of sandstone in the surf: flat layers, green below, a flat top."""
    def make(f, c):
        for i in range(n):
            t = i / n
            r = w * (1.0 - 0.32 * t + 0.13 * sin(seed + i * 2.2))
            y = -1.2 + (h + 1.2) * t
            f.lathe((0.14 * w * sin(seed + i * 1.7), y, 0.14 * w * cos(seed * 2 + i * 1.3)), [(r * 0.94, 0), (r, (h + 1.2) / n * 0.55), (r * 0.9, (h + 1.2) / n)], WET if y < 0.7 else (SAND, SAND2, '#c9a774')[i % 3], 8, (0, 24 * i + 40 * seed, 0), smooth=False, squash=0.85)
    return make


def spiral(f, c):
    """A sea snail's house as tall as a child, lying askew in the sand."""
    lean = (-14, 0, 52)
    p, y, r = [(0.0, -0.45), (0.34, -0.3)], -0.3, 0.62
    for i in range(5):
        p += [(r, y + 0.3 * r), (r * 0.6, y + 0.66 * r)]
        y, r = y + 0.62 * r, r * 0.7
    f.lathe((0, 0.55, 0), p + [(0, y + 0.12)], SHELL, 9, lean, color2='#e39a80', smooth=False)
    f.lathe((0.14, 0.42, 0.5), [(0.27, 0), (0.2, 0.05)], '#c9705e', 9, (80, 0, 0), squash=0.7, smooth=False)


def fan(f, c):
    """Two scallops and a starfish in the sand."""
    for x, z, r, s, k in ((0, 0, 0, 1.0, SHELL), (0.62, 0.3, 70, 0.7, '#f0b89a')):
        for i in range(5):
            a = (i - 2) * 0.42
            f.plate((x + 0.13 * s * sin(a + r / 57), 0.16 * s, z + 0.03 * i), [(-0.02, -0.14 * s), (0.02, -0.14 * s), (0.09 * s, 0.24 * s), (-0.09 * s, 0.24 * s)], 0.05, k, 0, (-24, r, -a * 57), CREAM)
    for i in range(5):
        a = i * 2 * pi / 5
        f.plate((-0.5 + 0.13 * sin(a), 0.05, 0.42 + 0.13 * cos(a)), [(-0.08, -0.13), (0.08, -0.13), (0, 0.2)], 0.06, '#e8804e', 0, (90, a * 57.3, 0))


def driftwood(f, c):
    f.pipe([(-1.7, 0.1, 0.1), (-0.6, 0.28, -0.1), (0.7, 0.2, 0.1), (1.8, 0.42, -0.2)], [0.1, 0.2, 0.19, 0.07], BLEACH2, 6)
    f.pipe([(0.4, 0.25, 0), (0.8, 0.8, 0.35), (0.75, 1.15, 0.6)], [0.11, 0.07, 0.03], BLEACH, 5)
    f.pipe([(-0.7, 0.3, -0.1), (-1.1, 0.7, -0.5)], [0.09, 0.03], BLEACH, 5)


def dune(f, c):
    """Marram grass: long pale blades that all lean with the wind."""
    for i in range(13):
        a, d = i * 2.4, 0.05 + 0.035 * i
        blade(f, d * sin(a), d * cos(a), 0.7 + 0.13 * ((i * 5) % 4), 0.045, 12 + (i * 7) % 11, 1.2 + 0.5 * sin(a), ('#dccf86', '#c3c274', '#e9dfa4')[i % 3], '#8f9a58')


def weed(f, c):
    """Bladder wrack: stands up at high water, seen dark at low."""
    for i in range(7):
        a, d = i * 2.4, 0.06 * i
        x, z, h = d * sin(a), d * cos(a), 0.55 + 0.12 * (i % 3)
        f.plate((x, -0.05, z), [(-0.07, 0), (0.07, 0), (0.13, h * 0.5), (0.05, h), (-0.09, h * 0.7)], 0.03, '#6b7a34', 0, (10 * cos(a), a * 57, 10 * sin(a)), '#3f4d2c')
        if i % 2:
            f.lathe((x, h * 0.6, z), [(0, -0.06), (0.06, 0), (0, 0.06)], '#a9a548', 5)


def seapine(f, c):
    """A pine with a flat crown on a crooked trunk."""
    p = [(0, -0.4, 0), (0.3, 1.6, 0.1), (0.2, 3.2, 0), (0.9, 4.7, 0.1)]
    for i in range(3):
        c.rod(p[i], p[i + 1], 0.3 - 0.05 * i, 0.25 - 0.05 * i, '#96694a', 'a', 0.08)
    c.rod((0.25, 3.0, 0), (-1.0, 4.4, 0.3), 0.14, 0.08, '#96694a', 'a', 0.06)
    for x, y, z, r in ((1.0, 5.2, 0.1, 1.35), (2.0, 5.0, -0.2, 0.95), (0.1, 5.35, -0.5, 1.0), (-1.1, 4.75, 0.3, 0.9), (-1.7, 4.65, 0.1, 0.6)):
        c.egg((x, y, z), (r, r * 0.42, r), '#3f7a5a', 'a', 0.16, color2='#7fb06a')


def far_seapine(f, c):
    f.pipe([(0, -0.4, 0), (0.3, 2.6, 0), (0.7, 4.7, 0)], [0.3, 0.22, 0.16], '#96694a', 3)
    f.lathe((0.5, 0, 0), [(1.2, 4.5), (2.3, 4.95), (0, 5.9)], '#7fb06a', 6, smooth=False, color2='#3f7a5a')


SOFT = dict(soft=True)
if __name__ == "__main__":
    run({
        'm3-house-a': (stilt_house(2.7, 2.0, 2.5, 4.6, '#7fc0b4', '#8fcabd', '#d9b65e', '#c29f4c'), 0, 11), 'm3-house-b': (stilt_house(3.6, 2.1, 2.4, 4.5, '#efe3c8', '#e2d2ae', '#4f9aa0', '#418890'), 0, 12.5),
        'm3-rowboat': (rowboat, 0, 5), 'm3-oar': (oar, 0, 2), 'm3-wreck': (wreck, 0, 13), 'm3-net': (netrack, 0, 5), 'm3-seamark': (seamark, 0, 21), 'm3-bell': (bell, 0, 3), 'm3-jetty': (jetty, 0, 9.5),
        'm3-wall-long': (toll(6, 3.4, 1, 5), 0, 7), 'm3-wall-low': (toll(5, 1.5, 1, 4), 0, 6), 'm3-wall-end': (toll(3.2, 4.6, 1, 2), 0, 6.5), 'm3-gate': (toll_gate, 0, 9), 'm3-shutter': (tidegate, 0, 3.6),
        'm3-room': (room, 0, 8.5), 'm3-wheel': (tidewheel, 0, 2.4), 'm3-stake': (stake, 0, 4), 'm3-roll': (netroll, 0, 2), 'm3-tidepost': (tidepost, 0, 4.4), 'm3-buoy': (buoy, 0, 3), 'm3-trap': (trap, 0, 2),
        'm3-stack-a': (stack(1.7, 3.2, 4, 1), 0, 6), 'm3-stack-b': (stack(3.0, 6.4, 6, 3), 0, 11), 'm3-stack-c': (stack(1.2, 1.3, 2, 5), 0, 3.6), 'm3-snail': (spiral, 0, 2.2), 'm3-shells': (fan, 0, 1.8), 'm3-drift': (driftwood, 0, 4.4),
        'm3-dune': (dune, 0, 1.8), 'm3-weed': (weed, 0, 1.4), 'm3-pine': (seapine, 260, 8, SOFT),
        'm3-far-house-a': (far_stilt(2.7, 2.0, 2.5, 4.6, '#7fc0b4', '#d9b65e'), 0, 11), 'm3-far-house-b': (far_stilt(3.6, 2.1, 2.4, 4.5, '#efe3c8', '#4f9aa0'), 0, 12.5), 'm3-far-pine': (far_seapine, 0, 8), 'm3-far-seamark': (far_seamark, 0, 21),
    }, os.path.join(here, '..', 'assets'), view=332)
