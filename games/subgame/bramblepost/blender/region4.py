"""Region 4 of Bramblepost, the high pass: chalets, the cable railway, its ruin, frozen falls, rocks and trees under snow.

    Blender -b --factory-startup -P region4.py -- [name ...] [--look folder]

As in region2.py. Snow is white and dull, rock is a warm grey. Only what is slick is clear, blue and shining: the frozen falls.
"""

import math
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.join(here, '..', '..', 'art-tool', 'blender')]
from region2 import run, things  # noqa: E402
from region3 import boards  # noqa: E402
from things import CREAM, GOLD, RED, blade, cos, door, pi, sin  # noqa: E402

SNOW, SNOW2 = '#f4f8fd', '#cfdff0'
STONE, STONE2, STONE3 = '#9a949c', '#aaa4a8', '#8b8590'
WOOD, WOOD2, BEAM, IRON = '#a5714a', '#94623f', '#6e4630', '#4c5563'
TEAL, ORANGE, ICE, ICE2 = '#3f8fa3', '#e8904e', '#6cc9ee', '#c8f1ff'


def window(f, *a, **k):
    """A quiet pane with red shutters."""
    things.window(f, *a, lit=False, shutters=RED, **k)


def masonry(f, w, h, d, at=(0, 0, 0), step=0.75, bevel=0.04):
    x, y, z = at
    n = max(1, round(h / step))
    for i in range(n):
        k = 0.1 * (i % 2)
        f.block((x, y + h * (i + 0.5) / n, z), (w + k, h / n + 0.01, d + k), (STONE, STONE2, STONE3)[(i * 2 + i // 3) % 3], bevel, vary=0.08)


def slopes(f, a, b, y0, ridge, inner=0.0, thick=0.3):
    """A roof with its ridge along z: planks, and thick snow on them. `inner` is where the slope ends beside the middle."""
    long, lean = math.hypot(a - inner, ridge - y0), math.degrees(math.atan2(ridge - y0, a - inner))
    nx, ny = sin(lean * pi / 180), cos(lean * pi / 180)
    for s in (-1, 1):
        x, y = s * (a + inner) / 2, (y0 + ridge) / 2
        f.block((x, y, 0), (long + 0.1, 0.16, 2 * b), WOOD2, 0, (0, 0, -s * lean))
        up = 0.08 + thick / 2
        f.block((x + s * nx * up - s * 0.12 * ny, y + ny * up + 0.12 * nx, 0), (long - 0.2, thick, 2 * b - 0.25), SNOW, 0.07, (0, 0, -s * lean), SNOW2, vary=0.02)


def icicles(f, x, y, z, way, n, gap, seed=0):
    for i in range(n):
        h = 0.22 + 0.16 * ((i * 5 + seed) % 4)
        d = (i - (n - 1) / 2) * gap
        f.lathe((x + d * way[0], y, z + d * way[1]), [(0, -h), (0.055, 0)], SNOW2, 4, smooth=False)


# ── houses ──
def chalet(a, b, h1, h2, ridge, bakery):
    """Stone below, wood above, a balcony over the door, red shutters, half a metre of snow."""
    H = h1 + h2

    def make(f, c):
        masonry(f, 2 * a, h1 + 1, 2 * b, (0, -1, 0), 0.85, 0)
        boards(f, a + 0.1, b + 0.1, h1, h2, WOOD, WOOD2, 4)
        for s in (-1, 1):
            f.plate((0, 0, s * (b + 0.05)), [(-a - 0.1, H - 0.02), (a + 0.1, H - 0.02), (0, ridge - 0.25)], 0.14, WOOD, 0, color2=WOOD2)
        slopes(f, a + 0.8, b + 0.75, H - 0.4, ridge)
        f.block((0, ridge + 0.2, 0), (0.75, 0.3, 2 * b + 1.2), SNOW, 0.09, vary=0.02)
        # Balcony.
        f.block((0, h1 + 0.02, b + 0.65), (2 * a, 0.16, 1.2), WOOD2, 0)
        for i in range(7):
            f.block((-a + 0.1 + (2 * a - 0.2) * i / 6, h1 + 0.5, b + 1.17), (0.34, 0.75, 0.06), WOOD if i % 2 else '#b27f55', 0)
        f.block((0, h1 + 0.95, b + 1.17), (2 * a + 0.1, 0.1, 0.16), BEAM, 0)
        f.block((0, h1 + 1.03, b + 1.17), (2 * a - 0.1, 0.09, 0.2), SNOW, 0.03)
        for s in (-1, 1):
            f.pipe([(s * (a - 0.2), h1 - 1.0, b), (s * (a - 0.2), h1, b + 1.05)], 0.08, BEAM, 4)
        door(f, -a * 0.4, b + 0.05, TEAL)
        window(f, a * 0.42, 1.35, b + 0.07, 0.75, 0.75)
        for x in (-a * 0.48, a * 0.48):
            window(f, x, h1 + 1.15, b + 0.16, 0.7, 0.8)
        window(f, 0, h1 + 1.15, -b - 0.16, 0.7, 0.8, 180)
        # Chimney with a hood of snow.
        x = -a * 0.45
        f.block((x, ridge - 0.1, -b * 0.4), (0.75, 2.1, 0.8), STONE2, 0.04)
        f.block((x, ridge + 1.03, -b * 0.4), (0.95, 0.2, 1.0), SNOW, 0.06)
        for s in (-1, 1):
            icicles(f, s * (a + 0.78), H - 0.45, 0, (0, 1), 5, 0.55, s)
        if bakery:
            # The oven stands at the side, so that its warmth melts the snow; loaves on the sill.
            f.lathe((a + 0.9, 0, -0.2), [(1.25, -0.6), (1.25, 0.9), (1.05, 1.5), (0.55, 1.95), (0, 2.1)], STONE2, 9, smooth=False)
            f.plate((a + 0.9, 0.55, 1.0), [(-0.42, 0), (0.42, 0), (0.42, 0.4), (0.2, 0.68), (-0.2, 0.68), (-0.42, 0.4)], 0.14, '#4a3230', 0)
            f.lathe((a + 0.9, 1.8, -0.3), [(0.24, 0), (0.2, 1.3), (0.28, 1.35), (0.28, 1.55)], STONE3, 7, smooth=False)
            f.block((0.42 * a, 0.86, b + 0.25), (1.5, 0.1, 0.42), WOOD, 0)
            for i in range(3):
                f.lathe((0.42 * a - 0.45 + 0.45 * i, 0.98, b + 0.27), [(0, -0.09), (0.15, -0.02), (0.1, 0.09), (0, 0.11)], '#c98744', 6)
        else:
            for i in range(9):
                k = i % 3
                f.lathe((a + 0.32 + 0.0 * k, 0.16 + 0.27 * (i // 3), -0.9 + 0.32 * k + 0.14 * (i // 3)), [(0.15, -0.3), (0.15, 0.3)], WOOD2 if i % 2 else WOOD, 6, (0, 0, 90), smooth=False)
    return make


def far_chalet(a, b, H, ridge):
    def make(f, c):
        f.block((0, 0.7, 0), (2 * a, 3.4, 2 * b), STONE, 0)
        f.block((0, (2.4 + H) / 2, 0), (2 * a + 0.2, H - 2.4, 2 * b + 0.2), WOOD, 0)
        f.plate((0, 0, 0), [(-a - 0.8, H - 0.3), (a + 0.8, H - 0.3), (0, ridge + 0.4)], 2 * b + 1.3, SNOW, 0)
    return make


# ── the cable railway ──
def station(f, c):
    """The landmark on the saddle: a stone house, on it an open hall where the cable runs through, a flat lookout on the roof."""
    masonry(f, 9, 6, 8, (0, -1, 0), 0.85)
    f.block((0, 5.0, 0), (10.6, 0.2, 9.6), BEAM, 0)
    f.block((0, 5.2, 0), (10.4, 0.26, 9.4), SNOW, 0.07, vary=0.02)
    f.block((0, 5.28, 0), (6.0, 0.2, 9.0), WOOD2, 0)
    for s in (-1, 1):
        for i in range(5):
            f.block((3.25 * s, 5.2 + 0.86 * (i + 0.5), 0), (0.5 + 0.06 * (i % 2), 0.87, 6.2), WOOD if i % 2 else WOOD2, 0, vary=0.07)
        for z in (-1, 1):
            f.block((2.6 * s, 7.35, 2.9 * z), (0.8, 4.3, 0.4), WOOD, 0, color2=WOOD2)
            f.pipe([(2.2 * s, 7.3, 2.9 * z), (1.2 * s, 8.5, 2.9 * z)], 0.13, BEAM, 4)
        f.block((0, 9.0, 2.9 * s), (7.1, 1.1, 0.44), BEAM, 0)
        f.plate((0, 0, 2.95 * s), [(-3.5, 9.5), (3.5, 9.5), (2.35, 11.9), (-2.35, 11.9)], 0.3, CREAM, 0)
        f.lathe((0, 10.7, 3.12 * s), [(0.78, -0.05), (0.78, 0.05)], TEAL, 12, (90, 0, 0), smooth=False)
        f.plate((0, 10.7, 3.2 * s), [(-0.42, 0.22), (0.42, 0.22), (0.42, -0.28), (-0.42, -0.28)], 0.06, CREAM, 0)
        f.plate((0, 10.72, 3.25 * s), [(-0.4, 0.18), (0.4, 0.18), (0, -0.12)], 0.05, SNOW2, 0)
    slopes(f, 4.4, 3.7, 9.0, 12.0, 2.3, 0.32)
    f.block((0, 12.1, 0), (4.9, 0.24, 7.6), WOOD2, 0.03)
    for x in (-2.3, 2.3):
        for z in (-3.6, 0, 3.6):
            f.block((x, 12.65, z), (0.14, 0.95, 0.14), BEAM, 0)
        f.block((x, 13.05, 0), (0.1, 0.1, 7.3), BEAM, 0)
    f.pipe([(1.9, 12.2, -3.3), (1.9, 15.6, -3.3)], 0.08, IRON, 5)
    f.lathe((0, 5.3, 0), [(0.3, 0), (0.22, 0.4), (0.2, 4.2)], IRON, 7)
    door(f, -1.6, 4.05, TEAL, 1.5, 2.4)
    window(f, 1.7, 2.2, 4.07, 1.0, 1.1)
    for s in (-1, 1):
        for z in (-1.8, 1.8):
            window(f, 4.57 * s, 2.2, z, 1.0, 1.1, 90 * s)
        icicles(f, 4.4 * s, 8.95, 0, (0, 1), 8, 0.85, s)
        f.pipe([(3.2 * s, 3.6, 4.0), (3.2 * s, 4.95, 4.75)], 0.14, BEAM, 4)


def bullwheel(f, c):
    """Lies flat, the cable runs round it; its hub is the origin."""
    f.hoop((0, 0, 0), 1.5, 0.12, IRON, (0, 0, 0), 16, 5)
    f.hoop((0, 0.02, 0), 1.38, 0.07, WOOD, (0, 0, 0), 16, 4)
    for i in range(3):
        f.block((0, 0, 0), (2.8, 0.12, 0.2), WOOD2, 0, (0, 60 * i, 0))
    f.lathe((0, 0, 0), [(0.36, -0.2), (0.36, 0.2), (0.2, 0.32), (0, 0.32)], IRON, 8, smooth=False)


def far_station(f, c):
    f.block((0, 2, 0), (9, 6.2, 8), STONE, 0)
    f.block((0, 5.2, 0), (10.4, 0.4, 9.4), SNOW, 0)
    for s in (-1, 1):
        f.block((3.05 * s, 7.4, 0), (1.0, 4.4, 6.2), WOOD, 0)
    f.plate((0, 0, 0), [(-4.6, 8.8), (4.6, 8.8), (2.4, 12.3), (-2.4, 12.3)], 7.5, SNOW, 0)
    f.block((0, 12.3, 0), (4.8, 0.3, 7.6), WOOD2, 0)


def cabin(f, c):
    """Hangs from the cable: the grip is above one side, 0.75 beside the origin, so that nothing stands in the way of a courier on the flat roof. Open at both ends."""
    f.lathe((0.75, 0, 0.35), [(0.17, -0.05), (0.17, 0.05)], IRON, 8, (0, 0, 90), smooth=False)
    f.lathe((0.75, 0, -0.35), [(0.17, -0.05), (0.17, 0.05)], IRON, 8, (0, 0, 90), smooth=False)
    f.pipe([(0.75, -0.1, 0.35), (0.9, -0.4, 0.2), (0.9, -1.32, 0)], 0.05, IRON, 5)
    f.pipe([(0.75, -0.1, -0.35), (0.9, -0.4, -0.2), (0.9, -1.32, 0)], 0.05, IRON, 5)
    f.block((0, -1.38, 0), (1.9, 0.16, 2.5), TEAL, 0.04)
    f.block((0, -1.28, 0), (1.7, 0.06, 2.3), WOOD, 0.02)
    f.block((0, -3.55, 0), (1.8, 0.16, 2.4), WOOD2, 0.03)
    for s in (-1, 1):
        for z in (-1, 1):
            f.block((0.82 * s, -2.45, 1.1 * z), (0.12, 2.1, 0.12), CREAM, 0)
        f.block((0.85 * s, -3.05, 0), (0.1, 0.95, 2.3), TEAL, 0.02, color2='#33788b')
        f.block((0.87 * s, -2.55, 0), (0.14, 0.1, 2.36), CREAM, 0)
        f.block((0.905 * s, -3.0, 0), (0.05, 0.42, 0.62), CREAM, 0)
        f.plate((0.94 * s, -2.96, 0), [(-0.28, 0.15), (0.28, 0.15), (0, -0.08)], 0.04, SNOW2, 0, (0, 90, 0))
        f.block((0, -3.4, 1.17 * s), (1.7, 0.2, 0.08), CREAM, 0)


def mast(f, c):
    """Carries the cable at both sides at 9.6 m; a platform at 6 m to rest on."""
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.pipe([(1.25 * sx, -0.8, 1.25 * sz), (0.5 * sx, 9.3, 0.5 * sz)], 0.13, BEAM, 4)
            f.block((1.22 * sx, -0.1, 1.22 * sz), (0.7, 0.9, 0.7), STONE2, 0.06)
    r = lambda y: 1.2 - 0.075 * y  # noqa: E731
    for y0, y1 in ((0.6, 3.1), (3.1, 5.8), (6.2, 8.8)):
        for s in (-1, 1):
            for d in (-1, 1):
                f.pipe([(-d * r(y0), y0, s * r(y0)), (d * r(y1), y1, s * r(y1))], 0.06, WOOD2, 3)
                f.pipe([(s * r(y0), y0, -d * r(y0)), (s * r(y1), y1, d * r(y1))], 0.06, WOOD2, 3)
    f.block((0, 6.0, 0), (3.0, 0.18, 3.0), WOOD, 0.02)
    f.block((0, 6.14, 0), (2.8, 0.12, 2.8), SNOW, 0.05, vary=0.02)
    f.block((0, 9.3, 0), (6.0, 0.36, 0.6), BEAM, 0.03)
    f.block((0, 9.54, 0), (3.6, 0.16, 0.62), SNOW, 0.05)
    for s in (-1, 1):
        f.pipe([(0.5 * s, 7.9, 0), (2.3 * s, 9.2, 0)], 0.1, BEAM, 4)
        for z in (-0.4, 0.4):
            f.lathe((2.7 * s, 9.42, z), [(0.2, -0.09), (0.13, 0), (0.2, 0.09)], IRON, 8, (0, 0, 90), smooth=False)


def far_mast(f, c):
    for s in (-1, 1):
        f.pipe([(1.2 * s, 0, 0), (0.4 * s, 9.3, 0)], 0.22, BEAM, 3)
    f.block((0, 6.0, 0), (3.0, 0.3, 3.0), SNOW, 0)
    f.block((0, 9.4, 0), (6.0, 0.4, 0.6), BEAM, 0)


def lever_base(f, c):
    """The box beside the cable that sends a cabin on its way; the lever turns in its slot."""
    f.block((0, 0.4, 0), (0.95, 0.9, 1.1), STONE2, 0.05)
    f.block((0, 0.92, 0), (0.8, 0.14, 0.95), IRON, 0.03)
    f.block((0, 1.0, 0), (0.16, 0.05, 0.7), '#2b313b', 0)
    f.pipe([(0.35, 0.95, -0.3), (0.35, 1.7, -0.3)], 0.05, IRON, 5)
    f.lathe((0.35, 1.7, -0.3), [(0.05, 0), (0.17, 0.06), (0.12, 0.24), (0, 0.3)], CREAM, 7)


def lever(f, c):
    """Its foot is the origin; it swings along z."""
    f.pipe([(0, 0, 0), (0, 0.95, 0)], [0.06, 0.045], IRON, 6)
    f.lathe((0, 1.02, 0), [(0, -0.13), (0.12, -0.04), (0.12, 0.05), (0, 0.13)], GOLD, 8)


# ── the old station, a ruin on the measures of the first land ──
def ruin(w, h, d=1.0, teeth=2):
    """Stone with what is left of a timber frame; snow lies on the broken top."""
    def make(f, c):
        masonry(f, w, h + 0.6, d, (0, -1, 0), 0.8)
        for i in range(teeth):
            x, up, t = -w / 2 + w * (i + 0.5) / teeth, 0.2 * (i % 2), w / teeth
            f.block((x, h - 0.3 - up, 0), (t - 0.1, 0.6, d), (STONE2, STONE3)[i % 2], 0.05, rough=0.04)
            f.block((x, h + 0.05 - up, 0), (t - 0.04, 0.2, d + 0.06), SNOW, 0.07, vary=0.02)
        if h > 2:
            for s in (-1, 1):
                f.block((s * (w / 2 - 0.35), h / 2 - 0.3, d / 2 + 0.05), (0.26, h - 0.4, 0.16), BEAM, 0)
            if w > 4:
                f.block((0, h - 0.95, d / 2 + 0.05), (w - 0.5, 0.26, 0.16), BEAM, 0)
    return make


def pillar(f, c):
    masonry(f, 1.1, 5.1, 1.1, (0, -1, 0), 0.7)
    f.block((0, 4.15, 0), (1.5, 0.3, 1.5), STONE3, 0.05)
    f.block((0, 4.37, 0), (1.4, 0.18, 1.4), SNOW, 0.07)


def gate(f, c):
    """A cabin goes through: 3.4 m wide and 5 m high, two rollers for the cable hang in the lintel."""
    for s in (-1, 1):
        masonry(f, 1.6, 6.2, 1.6, (2.5 * s, -1, 0), 0.8)
        f.pipe([(1.7 * s, 3.9, 0), (0.7 * s, 5.0, 0)], 0.15, BEAM, 4)
        f.lathe((0.0, 4.72, 0.45 * s), [(0.2, -0.09), (0.13, 0), (0.2, 0.09)], IRON, 8, (0, 0, 90), smooth=False)
    f.block((0, 5.4, 0), (7.2, 0.6, 1.7), BEAM, 0.04)
    f.block((0, 5.78, 0), (7.0, 0.24, 1.6), SNOW, 0.08)
    f.block((0, 5.4, 0.9), (2.2, 0.8, 0.1), CREAM, 0.02)
    f.lathe((0, 5.4, 0.96), [(0.24, -0.03), (0.24, 0.03)], TEAL, 8, (90, 0, 0), smooth=False)


# ── ice, rock, snow ──
def fall(f, c):
    """A frozen waterfall, 5.4 m wide and 9 m high: columns of clear blue ice. Slick from top to bottom."""
    for i in range(8):
        x, r = -2.3 + 0.66 * i, 0.5 + 0.12 * sin(i * 2.3)
        z = 0.25 * sin(i * 1.9)
        p = [(r * 1.5, -0.6), (r * 1.15, 1.0 + 0.4 * sin(i)), (r * 0.85, 3.2), (r * 1.1, 5.0 + 0.6 * cos(i * 2)), (r * 0.9, 7.4), (r * 1.15, 9.0)]
        f.lathe((x, 0, z), p, ICE2, 6, (0, 20 * i, 0), ICE, shine=True, smooth=False, vary=0.05)
    for i in range(7):
        x = -2.4 + 0.8 * i
        f.lathe((x, 6.1 + 0.6 * sin(i * 2), 0.75), [(0, -1.5 - 0.5 * (i % 3)), (0.2, 0)], ICE2, 5, (0, 0, 0), ICE, shine=True, smooth=False)
    for i in range(5):
        f.block((-2.2 + 1.1 * i, 9.1 + 0.08 * (i % 2), 0), (1.3, 0.4, 1.7), SNOW, 0.12, (0, 9 * sin(i), 0), SNOW2, vary=0.02)


def far_fall(f, c):
    f.block((0, 4.3, 0), (5.4, 9.4, 1.3), ICE2, 0, color2=ICE)
    f.block((0, 9.1, 0), (5.6, 0.4, 1.7), SNOW, 0)


def icerow(f, c):
    """Icicles of clear ice for the edge of a cliff, 4 m wide; they hang from the origin."""
    for i in range(9):
        h = 0.7 + 0.45 * ((i * 5) % 4)
        f.lathe((-1.8 + 0.45 * i, 0.05, 0.08 * sin(i * 3)), [(0, -h), (0.11 + 0.03 * (i % 3), 0)], ICE2, 5, color2=ICE, shine=True, smooth=False)


def crag(w, h, n, seed):
    """Layers of warm grey rock, a hood of snow, the top flat."""
    def make(f, c):
        for i in range(n):
            t = i / n
            r = w * (1.0 - 0.3 * t + 0.1 * sin(seed + i * 2.2))
            x, z = 0.12 * w * sin(seed + i * 1.7), 0.12 * w * cos(seed * 2 + i * 1.3)
            y, d = -1 + (h + 0.75) * t, (h + 0.75) / n
            f.lathe((x, y, z), [(r, 0), (r * 0.98, d * 0.6), (r * 0.86, d)], (STONE, STONE3, STONE2)[i % 3], 7, (0, 25 * i + 40 * seed, 0), smooth=False, squash=0.85)
            if i % 2 == 0 and i < n - 1:
                f.lathe((x, y + d - 0.02, z), [(r * 0.98, 0), (r * 0.85, 0.12)], SNOW, 7, (0, 25 * i + 40 * seed, 0), smooth=False, squash=0.85, vary=0.02)
        f.lathe((x, h - 0.27, z), [(r * 0.98, 0), (r * 1.0, 0.12), (r * 0.8, 0.27), (0, 0.27)], SNOW, 7, (0, 25 * (n - 1) + 40 * seed, 0), color2=SNOW2, smooth=False, squash=0.85, vary=0.02)
    return make


def drift(f, c):
    for x, z, r, h, k in ((0, 0, 1.5, 0.55, 0.6), (1.2, 0.2, 1.0, 0.36, 0.7), (-1.1, -0.25, 0.9, 0.3, 0.75)):
        f.lathe((x, -0.1, z), [(r, 0), (r * 0.72, h * 0.75), (r * 0.3, h + 0.08), (0, h + 0.1)], SNOW, 9, color2=SNOW2, squash=k, vary=0.02)


# ── small things ──
def cairn(f, c):
    """Marks the way under the snow: stones, a pole, strips of cloth that show the wind."""
    y = -0.1
    for i, r in enumerate((0.55, 0.47, 0.4, 0.3, 0.2)):
        f.lathe((0.05 * sin(i * 2), y, 0.05 * cos(i * 3)), [(r * 0.8, 0), (r, 0.12), (r * 0.7, 0.26)], (STONE, STONE2, STONE3)[i % 3], 7, (0, 33 * i, 0), smooth=False)
        y += 0.24
    f.pipe([(0, 0.9, 0), (0.06, 2.5, 0)], 0.045, WOOD2, 5)
    for i, k in enumerate((TEAL, CREAM, ORANGE)):
        f.plate((0.06, 2.4 - 0.2 * i, 0), [(0, 0), (0.75 - 0.1 * i, 0.1), (0.7 - 0.1 * i, -0.03), (0, -0.14)], 0.02, k, 0, (0, 14 * (i - 1), 0))


def flags(f, c):
    """Six metres of rope between two poles, with little cloths."""
    for s in (-1, 1):
        f.pipe([(3 * s, -0.4, 0), (3 * s, 2.7, 0)], [0.09, 0.06], WOOD2, 5)
        f.lathe((3 * s, 2.7, 0), [(0.13, 0), (0, 0.12)], SNOW, 6)
    y = lambda x: 2.55 - 0.5 * (1 - (x / 3) ** 2)  # noqa: E731
    f.pipe([(x, y(x), 0) for x in (-3, -1.5, 0, 1.5, 3)], 0.02, '#c9a96a', 3)
    for i in range(9):
        x = -2.6 + 0.65 * i
        f.plate((x, y(x), 0), [(-0.2, 0), (0.2, 0), (0.16, -0.36), (-0.16, -0.36)], 0.02, (TEAL, CREAM, ORANGE, '#7fb4d6')[i % 4], 0, (16 * sin(i * 1.3), 0, 0))


def whirl(f, c):
    """Stands where the wind rises: a post with a wheel of cloth, which is the piece m4-whirl-sails."""
    f.lathe((0, -0.2, 0), [(0.5, 0), (0.42, 0.4), (0.2, 0.55)], STONE2, 7, smooth=False)
    f.pipe([(0, 0, 0), (0, 2.9, 0)], [0.1, 0.07], WOOD, 6)
    f.lathe((0, 2.9, 0), [(0.14, 0), (0.14, 0.14), (0, 0.24)], IRON, 7, smooth=False)


def whirl_sails(f, c):
    """Lies flat on the post and turns round it."""
    for i in range(6):
        a = i * pi / 3
        f.pipe([(0, 0, 0), (1.15 * sin(a), 0.0, 1.15 * cos(a))], 0.03, WOOD2, 4)
        f.plate((0.72 * sin(a), 0.0, 0.72 * cos(a)), [(0, -0.4), (0.34, -0.26), (0.4, 0.3), (0, 0.42)], 0.02, CREAM if i % 2 else TEAL, 0, (68, a * 57.3, 0))


def sock(f, c):
    """A wind sock on a ring; the ring is the origin and it blows towards +x."""
    f.hoop((0, 0, 0), 0.3, 0.03, IRON, (0, 0, 90), 9, 4)
    for i in range(4):
        r0, r1 = 0.29 - 0.045 * i, 0.29 - 0.045 * (i + 1)
        f.lathe((0.42 * i, -0.04 * i * i, 0), [(r1, -0.44), (r0, 0)], ORANGE if i % 2 == 0 else CREAM, 7, (0, 0, 90 - 6 * i), smooth=False)


def sled(f, c):
    """The sled of the snow post: a sack and two parcels under a strap."""
    for s in (-1, 1):
        f.pipe([(0.42 * s, 0.05, -1.0), (0.42 * s, 0.05, 0.7), (0.42 * s, 0.3, 1.1), (0.42 * s, 0.62, 1.0)], 0.045, BEAM, 4)
        for z in (-0.7, 0.4):
            f.block((0.42 * s, 0.2, z), (0.08, 0.3, 0.1), BEAM, 0)
    for i in range(4):
        f.block((-0.36 + 0.24 * i, 0.38, -0.15), (0.2, 0.07, 1.9), WOOD if i % 2 else WOOD2, 0)
    f.lathe((0.0, 0.4, -0.55), [(0.36, 0), (0.44, 0.3), (0.3, 0.66), (0.12, 0.76), (0.2, 0.9)], '#c9a96a', 8)
    f.block((-0.12, 0.6, 0.25), (0.6, 0.38, 0.5), CREAM, 0.02, (0, 12, 0))
    f.block((-0.12, 0.6, 0.25), (0.09, 0.4, 0.52), TEAL, 0, (0, 12, 0))
    f.block((0.14, 0.9, 0.2), (0.34, 0.24, 0.34), '#d9b88a', 0.02, (0, -20, 0))
    f.pipe([(-0.42, 0.5, 1.05), (0, 0.3, 1.7), (0.42, 0.5, 1.05)], 0.02, '#c9a96a', 3)


def snowman(f, c):
    """Tove built a postman: cap, bag, and a letter in his hand of twigs."""
    for y, r in ((0.4, 0.55), (1.08, 0.4), (1.62, 0.28)):
        f.lathe((0, y, 0), [(r * 0.75, -r * 0.75), (r, 0), (r * 0.75, r * 0.7), (0, r)], SNOW, 9, color2=SNOW2, vary=0.02)
    f.lathe((0, 1.8, 0), [(0.27, 0), (0.29, 0.06), (0.27, 0.16), (0.32, 0.22), (0, 0.32)], '#3f5f8a', 9, smooth=False)
    f.plate((0, 1.82, 0.3), [(-0.17, -0.06), (0.17, -0.06), (0.12, 0.14), (-0.12, 0.14)], 0.03, '#2f4668', 0, (70, 0, 0))
    f.lathe((0, 1.62, 0.26), [(0.055, 0), (0, 0.34)], ORANGE, 5, (82, 0, 0), smooth=False)
    for s in (-1, 1):
        f.lathe((0.1 * s, 1.7, 0.245), [(0.035, 0), (0, 0.03)], '#2b2430', 5, (80, 0, 0), smooth=False)
    f.pipe([(0.35, 1.15, 0.05), (0.7, 1.35, 0.15), (0.95, 1.62, 0.25)], [0.035, 0.028, 0.018], BEAM, 4)
    f.pipe([(-0.35, 1.15, 0.05), (-0.65, 0.95, 0.25)], [0.035, 0.02], BEAM, 4)
    f.plate((0.98, 1.72, 0.26), [(-0.17, -0.11), (0.17, -0.11), (0.17, 0.11), (-0.17, 0.11)], 0.02, CREAM, 0, (0, 20, 14))
    f.pipe([(0.26, 1.42, 0.1), (0.05, 1.12, 0.41), (-0.32, 0.85, 0.4)], 0.03, '#8a5432', 4)
    f.block((-0.42, 0.75, 0.38), (0.34, 0.28, 0.14), '#8a5432', 0.03, (0, -40, 0))


def fence(f, c):
    """4 m, half under snow."""
    for x in (-1.9, 0, 1.9):
        f.block((x, 0.45, 0), (0.16, 1.3, 0.16), BEAM, 0, (0, 0, 3 * sin(x)))
        f.block((x, 1.13, 0), (0.26, 0.12, 0.26), SNOW, 0.05)
    for y in (0.42, 0.85):
        f.block((0, y, 0.09), (4.0, 0.14, 0.07), WOOD, 0, (0, 0, 1))
    f.block((0, 0.96, 0.09), (3.6, 0.07, 0.14), SNOW, 0.03, (0, 0, 1))


# ── plants ──
def fir(f, c):
    """A fir with snow on every storey."""
    f.lathe((0, -0.4, 0), [(0.26, 0), (0.18, 1.7)], '#6b4a35', 6, smooth=False)
    for i in range(4):
        y, r, k = 0.95 + 1.2 * i, 1.6 - 0.34 * i, 24 * i
        f.lathe((0, y, 0), [(r * 0.35, 0.12), (r, 0), (r * 0.18, 1.55)], '#3d8468', 6, (0, k, 0), '#2c6350', smooth=False)
        f.lathe((0, y, 0), [(r * 0.74 + 0.05, 0.5), (r * 0.18 + 0.05, 1.6), (0, 1.75 if i == 3 else 1.6)], SNOW, 6, (0, k, 0), SNOW2, smooth=False, vary=0.02)


def far_fir(f, c):
    f.lathe((0, 0, 0), [(1.6, 0.8), (0.9, 2.8), (0, 6.0)], SNOW2, 5, smooth=False, color2='#2c6350')


def peaks(f, c):
    """The mountains behind the land, one ring, open to the north; the one at -x carries the far station (at 262, 71, 30 in the game)."""
    ring = [(48, 330, 118, 95), (68, 352, 140, 105), (112, 340, 150, 100), (132, 330, 112, 96), (152, 345, 156, 112), (172, 335, 124, 100), (193, 350, 165, 110), (214, 335, 130, 100), (236, 350, 150, 112), (256, 330, 116, 90), (292, 345, 146, 108), (314, 332, 108, 92)]
    for i, (a, d, h, r) in enumerate(ring):
        x, z = -d * sin(a * pi / 180), d * cos(a * pi / 180)
        f.lathe((x, 0, z), [(r, -10), (r * 0.62, h * 0.34), (r * 0.34, h * 0.68)], STONE if i % 2 else STONE3, 7, (0, 33 * i, 0), smooth=False, squash=0.8, vary=0.1)
        f.lathe((x, 0, z), [(r * 0.68, h * 0.26), (r * 0.36, h * 0.67), (r * 0.12, h * 0.94), (0, h)], SNOW, 7, (0, 33 * i + 20, 0), color2=SNOW2, smooth=False, squash=0.8, vary=0.03)
        for k, (da, size) in enumerate(((13, 0.62), (-12, 0.48))):
            x2, z2, R, H = -(d + 12) * sin((a + da + 3 * sin(i * 2.1)) * pi / 180), (d + 12) * cos((a + da + 3 * sin(i * 2.1)) * pi / 180), r * 0.85, h * (size + 0.1 * sin(i * 1.7 + k))
            f.lathe((x2, 0, z2), [(R, -10), (R * 0.55, H * 0.42), (R * 0.2, H * 0.84), (0, H * 0.95)], STONE2 if k else STONE3, 6, (0, 47 * i + 20 * k, 0), smooth=False, squash=0.9, vary=0.1)
            f.lathe((x2, 0, z2), [(R * 0.5, H * 0.52), (R * 0.2, H * 0.85), (0, H)], SNOW, 6, (0, 47 * i + 20 * k + 24, 0), color2=SNOW2, smooth=False, squash=0.9, vary=0.03)
    f.lathe((-266, 0, 30), [(74, -10), (40, 34), (15, 66), (13, 71), (0, 71)], STONE2, 7, (0, 12, 0), smooth=False, vary=0.1)
    f.lathe((-266, 0, 30), [(44, 28), (17, 65), (14, 71.3), (0, 71.3)], SNOW, 7, (0, 30, 0), color2=SNOW2, smooth=False, vary=0.03)


def tuft(f, c):
    """Dry grass that looks out of the snow."""
    f.lathe((0, -0.05, 0), [(0.34, 0), (0.2, 0.1), (0, 0.13)], SNOW, 7, color2=SNOW2)
    for i in range(9):
        a = i * 2.4
        blade(f, 0.12 * sin(a), 0.12 * cos(a), 0.42 + 0.1 * (i % 3), 0.035, 16 + 5 * (i % 3), a, '#b79a62', '#e0cb94')


def star(f, c):
    """Edelweiss: grey green leaves, white stars."""
    for i in range(4):
        a, h = i * 1.9, 0.2 + 0.06 * (i % 3)
        x, z = 0.15 * sin(a), 0.15 * cos(a)
        f.pipe([(x * 0.4, -0.03, z * 0.4), (x, h, z)], 0.014, '#8fa58a', 3)
        for k in range(5):
            b = k * 2 * pi / 5 + i
            f.plate((x + 0.06 * sin(b), h, z + 0.06 * cos(b)), [(-0.025, -0.05), (0.025, -0.05), (0, 0.075)], 0.012, '#fbf8ee', 0, (84, b * 57.3, 0))
        f.lathe((x, h, z), [(0.035, 0), (0, 0.035)], '#e3c766', 5, smooth=False)


if __name__ == '__main__':
    run({
        'm4-house-a': (chalet(2.7, 2.3, 2.4, 2.2, 6.7, False), 0, 11), 'm4-house-b': (chalet(3.4, 2.6, 2.4, 2.2, 7.2, True), 0, 12.5),
        'm4-station': (station, 0, 20), 'm4-bullwheel': (bullwheel, 0, 4), 'm4-cabin': (cabin, 0, 5), 'm4-mast': (mast, 0, 13), 'm4-lever-base': (lever_base, 0, 2.6), 'm4-lever': (lever, 0, 1.8),
        'm4-wall-long': (ruin(6, 3.4, 1, 5), 0, 7), 'm4-wall-low': (ruin(5, 1.5, 1, 4), 0, 6), 'm4-wall-end': (ruin(3.2, 4.6, 1, 2), 0, 6.5), 'm4-pillar': (pillar, 0, 6), 'm4-gate': (gate, 0, 9.5),
        'm4-fall': (fall, 0, 12), 'm4-icicles': (icerow, 0, 5), 'm4-rock-a': (crag(1.6, 2.6, 3, 1), 0, 5), 'm4-rock-b': (crag(2.9, 6.2, 6, 3), 0, 10), 'm4-rock-c': (crag(1.1, 1.1, 2, 5), 0, 3.4), 'm4-drift': (drift, 0, 4.2),
        'm4-cairn': (cairn, 0, 3.4), 'm4-flags': (flags, 0, 7), 'm4-whirl': (whirl, 0, 4), 'm4-whirl-sails': (whirl_sails, 0, 3), 'm4-sock': (sock, 0, 2.6), 'm4-sled': (sled, 0, 3), 'm4-snowman': (snowman, 0, 2.8), 'm4-fence': (fence, 0, 4.6),
        'm4-fir': (fir, 0, 8), 'm4-tuft': (tuft, 0, 1.1), 'm4-peaks': (peaks, 0, 760), 'm4-star': (star, 0, 0.8),
        'm4-far-house-a': (far_chalet(2.7, 2.3, 4.6, 6.7), 0, 11), 'm4-far-house-b': (far_chalet(3.4, 2.6, 4.6, 7.2), 0, 12.5), 'm4-far-station': (far_station, 0, 20), 'm4-far-mast': (far_mast, 0, 13), 'm4-far-fall': (far_fall, 0, 12), 'm4-far-fir': (far_fir, 0, 8),
    }, os.path.join(here, '..', 'assets'), view=332)
