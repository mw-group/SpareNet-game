"""Plants, houses and the garden of the island. Boats, piers, the bell and what lies on the beach: things.py.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P props.py -- [name ...] [--look folder]

Writes assets/<name>.glb in metres; the front is +z, y = 0 is the ground.
"""

import math
import os
import sys

import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
from kit import run  # noqa: E402

X = 'x'
WOOD, WOOD2, WOOD3, PALE = '#c4915c', '#a3713f', '#7a5230', '#dcbd8c'
STONE, STONE2, STONE3 = '#b3aca2', '#8f8880', '#cfc8ba'
CREAM, CORAL, CORAL2, SEA, SEA2, BRONZE, LAMP = '#fbf0d8', '#e4614a', '#b94534', '#2f8aa8', '#1f5f78', '#b98a3c', '#ffe39a'
TAU = 2 * math.pi


def rnd(seed):
    return np.random.default_rng(seed)


def ring(n, r, start=0.0):
    return [(math.sin(start + TAU * i / n) * r, math.cos(start + TAU * i / n) * r) for i in range(n)]


# ── plants ──
LEAF = [('#ffc2d6', '#ff9fc0', '#ffdbe6'), ('#4fa552', '#3b8d47', '#74bf57'), ('#e88a35', '#cf6a2c', '#f2b04a'), None]
BUSH = [('#6dbb58', '#ffd9ec'), ('#4c9e4b', '#ffe27a'), ('#c9803a', '#d8503c'), ('#dfe9f2', '#c8403a')]


def leaf(k):
    def fn(f, c):
        c.rod((0, -0.1, 0), (0.05, 1.1, 0), 0.17, 0.11, '#8a6243', X, 0.08, '#6b4a33')
        c.rod((0.03, 0.8, 0), (0.42, 1.5, 0.1), 0.08, 0.05, '#8a6243', X, 0.06)
        c.rod((0.03, 0.9, 0), (-0.4, 1.55, 0.0), 0.08, 0.05, '#8a6243', X, 0.06)
        if k == 3:
            for a, b in (((0.42, 1.5, 0.1), (0.7, 2.0, 0.1)), ((0.42, 1.5, 0.1), (0.3, 2.1, 0.15)), ((-0.4, 1.55, 0), (-0.75, 2.0, 0)), ((-0.4, 1.55, 0), (-0.25, 2.2, 0)), ((0.05, 1.1, 0), (0.05, 2.0, -0.1))):
                c.rod(a, b, 0.06, 0.03, '#8a6243', X, 0.04)
            for x, y, z in ((0.7, 2.0, 0.1), (0.3, 2.12, 0.15), (-0.75, 2.02, 0), (-0.25, 2.22, 0), (0.05, 2.02, -0.1), (0.42, 1.56, 0.1), (-0.4, 1.6, 0)):
                c.egg((x, y, z), (0.2, 0.09, 0.17), '#ffffff', X, 0.05, None, '#dbe7f3')
            return
        a, b, h = LEAF[k]
        for x, y, z, s, col in ((0, 1.95, 0, 0.72, a), (0.55, 1.7, 0.12, 0.5, b), (-0.55, 1.75, 0.0, 0.52, a), (0.08, 1.72, 0.5, 0.46, h), (0.0, 1.7, -0.5, 0.44, b), (0.12, 2.45, 0.05, 0.48, h)):
            c.egg((x, y, z), (s, s * 0.84, s), col, X, 0.07, None, b)
    return fn


def pine(k):
    def fn(f, c):
        c.rod((0, -0.1, 0), (0.12, 1.2, 0), 0.17, 0.12, '#8c5f42', X, 0.05, '#6d4632')
        c.rod((0.12, 1.2, 0), (0.0, 2.6, 0), 0.12, 0.07, '#8c5f42', X, 0.05)
        a, b = ('#2f7d5b', '#245f4a') if k != 3 else ('#3b7a68', '#2a5b50')
        for x, y, z, s in ((0.5, 1.5, 0.1, 0.55), (-0.5, 1.9, 0, 0.62), (0.32, 2.35, -0.05, 0.6), (-0.05, 2.85, 0.02, 0.55), (0.0, 1.95, 0.42, 0.4)):
            c.egg((x, y, z), (s, s * 0.36, s * 0.85), a, X, 0.06, None, b)
            if k == 3:
                c.egg((x, y + s * 0.24, z), (s * 0.82, s * 0.2, s * 0.68), '#ffffff', X, 0.04, None, '#d9e6f2')
    return fn


def bush(k):
    def fn(f, c):
        a, d = BUSH[k]
        for x, y, z, s in ((0, 0.32, 0, 0.44), (0.36, 0.22, 0.08, 0.3), (-0.36, 0.24, 0.02, 0.32), (0.05, 0.24, 0.32, 0.3)):
            c.egg((x, y, z), (s, s * 0.85, s), a, X, 0.06, None, ['#3a7a40', '#3a7a40', '#a5642c', '#b9cbdc'][k])
        for x, y, z in ((0.1, 0.62, 0.28), (-0.3, 0.48, 0.24), (0.42, 0.42, 0.26), (0.0, 0.4, 0.58), (-0.12, 0.7, 0.0), (0.3, 0.62, 0.0)):
            c.egg((x, y, z), (0.07, 0.07, 0.07), d, X, 0.005)
    return fn


def rock(f, c):
    for x, y, z, sx, sy, sz, t in ((0, 0.2, 0, 1.1, 0.9, 0.95, 12), (0.55, 0.05, 0.2, 0.7, 0.55, 0.6, 50), (-0.5, 0.0, 0.25, 0.6, 0.45, 0.6, -30)):
        f.block((x, y, z), (sx, sy, sz), '#a59d92', 0.16, (0, t, 6), '#7f776e', 0.72, rough=0.06)


def reed(f, c):
    r = rnd(4)
    for i in range(11):
        x, z = r.uniform(-0.5, 0.5), r.uniform(-0.3, 0.3)
        h, lean = r.uniform(0.6, 1.2), r.uniform(-0.15, 0.2)
        f.pipe([(x, -0.1, z), (x + lean * 0.4, h * 0.6, z), (x + lean, h, z)], [0.03, 0.024, 0.006], '#a7b45a' if i % 3 else '#c7b56a', 4)
        if i % 4 == 0:
            f.pipe([(x + lean, h - 0.05, z), (x + lean, h + 0.18, z)], 0.04, '#8a5a36', 6)


def tuft(k):
    def fn(f, c):
        col = ['#64ab42', '#45943c', '#b98d38', '#c9d4c9'][k]
        for x, z in ((0, 0), (0.12, 0.05), (-0.11, 0.04), (0.04, -0.08), (-0.05, 0.1)):
            f.pipe([(x, -0.05, z), (x * 1.7, 0.2, z * 1.5), (x * 2.6, 0.32, z * 2)], [0.035, 0.028, 0.005], col, 3)
        if k in (0, 1):
            for x, z in ((0.22, 0.2), (-0.2, 0.22)):
                f.pipe([(x, 0, z), (x, 0.24, z)], 0.012, '#5c9b45', 3)
                for a, b in ring(5, 0.05):
                    f.lathe((x + a, 0.24, z + b), [(0.04, 0), (0, 0.03)], ['#ffffff', '#ff9d5c'][k], 5)
                f.lathe((x, 0.25, z), [(0.03, 0), (0, 0.04)], '#ffd24a', 5)
    return fn


# ── houses ──
def edge(k):
    """Short grass that hangs over the edge of a path (towards +z)."""
    def fn(f, c):
        r, col = rnd(6 + k), ['#76b848', '#4f9f42', '#c39d45', '#dbe5ec'][k]
        for i in range(7):
            x, h, lean = -0.42 + i * 0.14, r.uniform(0.12, 0.24), r.uniform(0.06, 0.2)
            f.pipe([(x, -0.03, r.uniform(-0.08, 0.02)), (x + r.uniform(-0.06, 0.06), h, lean)], [0.045, 0.006], col, 3)
    return fn


def posy(k):
    """A patch that belongs to the season: flowers, fallen leaves with a mushroom, red berries in the snow."""
    def fn(f, c):
        r = rnd(20 + k)
        if k == 2:
            for i in range(11):
                x, z = r.uniform(-0.6, 0.6), r.uniform(-0.45, 0.45)
                f.lathe((x, 0.015, z), [(0.085, 0), (0, 0.018)], ['#d8622c', '#e8a02e', '#b8432a'][i % 3], 5)
            for x, z, s in ((0.1, 0.05, 1), (-0.12, 0.14, 0.7)):
                f.pipe([(x, 0, z), (x, 0.14 * s, z)], 0.035 * s, '#f3e6cf', 5)
                f.lathe((x, 0.12 * s, z), [(0.12 * s, 0), (0.08 * s, 0.07 * s), (0, 0.1 * s)], '#c8553a', 8)
            return
        if k == 3:
            for i in range(4):
                x, z = r.uniform(-0.3, 0.3), r.uniform(-0.2, 0.2)
                top = (x * 1.8, r.uniform(0.28, 0.42), z * 1.8)
                f.pipe([(x, -0.03, z), top], [0.018, 0.01], '#7b6656', 3)
                f.lathe(top, [(0, -0.05), (0.05, 0), (0, 0.05)], '#d8443c', 5)
            return
        tones = [['#ff8fb0', '#ffd34d'], ['#6f8df0', '#ffffff']][k]
        for i in range(6):
            x, z, h = r.uniform(-0.5, 0.5), r.uniform(-0.36, 0.36), r.uniform(0.13, 0.26)
            f.pipe([(x, -0.02, z), (x, h, z)], 0.012, '#4f9a3f', 3)
            f.lathe((x, h, z), [(0.02, -0.02), (0.075, 0.035), (0, 0.02)], tones[i % 3 == 0], 6)
            f.pipe([(x, 0.0, z), (x + 0.08, 0.08, z + 0.03)], [0.03, 0.006], '#5fae45', 3)
    return fn


def pebble(f, c):
    for x, z, s, t in ((0, 0, 0.2, 10), (0.24, 0.08, 0.13, 50), (-0.12, 0.2, 0.1, -20)):
        f.block((x, s * 0.2, z), (s, s * 0.6, s * 0.85), '#b5ada2', 0.03, (0, t, 5), '#8f867c', 0.75)


def roof(f, w, d, y, h, color, color2, over=0.32, rows=5):
    """Two slopes of shingles that fall to the left and the right."""
    l, a = math.hypot(w / 2 + over, h), math.degrees(math.atan2(h, w / 2 + over))
    for s in (-1, 1):
        for i in range(rows):
            t = (i + 0.5) / rows
            f.block((s * (w / 2 + over) * (1 - t), y + h * t + 0.05, 0), (l / rows * 1.2, 0.09, d + over * 2 + 0.05 * (i % 2)), color if i % 2 else color2, 0.025, (0, 0, -s * a), vary=0.05)
    f.block((0, y + h + 0.08, 0), (0.26, 0.13, d + over * 2 + 0.14), color2, 0.04)


def window(f, x, y, z, w=0.55, h=0.6, turn=0):
    q = math.radians(turn)
    n = (math.sin(q), math.cos(q))

    def put(dx, dy, dz, size, col, bevel=0.012, **k):
        f.block((x + dx * n[1] + dz * n[0], y + dy, z - dx * n[0] + dz * n[1]), size, col, bevel, (0, turn, 0), **k)
    put(0, 0, 0, (w + 0.16, h + 0.16, 0.08), PALE)
    put(0, 0, 0.03, (w, h, 0.05), LAMP, 0, shine=True, vary=0)
    put(0, 0, 0.06, (0.05, h, 0.03), PALE)
    put(0, 0, 0.06, (w, 0.05, 0.03), PALE)
    put(0, -h / 2 - 0.11, 0.08, (w + 0.24, 0.07, 0.16), WOOD2)


def door(f, x, y, z, w, h, color):
    f.block((x, y + h / 2, z), (w + 0.18, h + 0.12, 0.08), PALE, 0.02)
    for i in range(4):
        f.block((x - w / 2 + w * (i + 0.5) / 4, y + h / 2 - 0.02, z + 0.04), (w / 4 - 0.015, h - 0.04, 0.06), color, 0.012, vary=0.08)
    f.lathe((x + w * 0.32, y + h * 0.48, z + 0.1), [(0.045, -0.04), (0.045, 0.04)], BRONZE, 8, (90, 0, 0))


def walls(f, w, d, h, color, low):
    f.block((0, 0.1, 0), (w + 0.22, 0.34, d + 0.22), STONE2, 0.05)
    f.block((0, h / 2 + 0.2, 0), (w, h, d), color, 0.03, color2=low)
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.block((sx * w / 2, h / 2 + 0.2, sz * d / 2), (0.16, h, 0.16), WOOD2, 0.02)
    for i in range(1, 4):
        f.block((0, 0.2 + h * i / 4, d / 2 + 0.005), (w - 0.1, 0.025, 0.02), low, 0)


def gable(f, w, d, y, h, color):
    f.plate((0, y, 0), [(-w / 2, 0), (w / 2, 0), (0, h)], d - 0.04, color, 0)


def hut(f, c):
    walls(f, 3.2, 2.6, 1.75, CREAM, '#e8d3ab')
    gable(f, 3.2, 2.6, 1.95, 1.15, '#f3e3c0')
    roof(f, 3.2, 2.6, 1.9, 1.2, CORAL, CORAL2)
    door(f, -0.6, 0.2, 1.32, 0.8, 1.35, SEA)
    window(f, 0.75, 1.15, 1.32)
    window(f, 1.62, 1.15, 0, turn=90)
    window(f, -1.62, 1.15, 0, turn=-90)
    f.lathe((0, 2.45, 1.29), [(0.2, 0), (0.2, 0.05), (0, 0.05)], LAMP, 14, (90, 0, 0), shine=True)
    f.hoop((0, 2.45, 1.33), 0.21, 0.045, PALE, (90, 0, 0), 16, 6)
    f.block((0.9, 2.75, -0.5), (0.42, 1.0, 0.42), STONE, 0.04)
    f.block((0.9, 3.28, -0.5), (0.54, 0.12, 0.54), STONE2, 0.03)
    f.block((-0.6, 0.1, 1.72), (1.2, 0.18, 0.6), STONE3, 0.05)
    for i, col in enumerate(('#ff9d5c', '#ffffff', '#ffd24a', '#ff7f9a')):
        f.lathe((0.45 + i * 0.2, 0.83, 1.52), [(0.075, 0), (0.09, 0.07), (0, 0.15)], col, 7)
    f.block((0.75, 0.78, 1.5), (0.85, 0.14, 0.2), WOOD, 0.02)


def oto(f, c):
    walls(f, 2.7, 2.2, 1.55, '#e4d3b4', '#c9b188')
    gable(f, 2.7, 2.2, 1.75, 1.2, '#dcc8a2')
    roof(f, 2.7, 2.2, 1.7, 1.25, '#5f8a86', '#476c6b', 0.4)
    door(f, 0.5, 0.2, 1.12, 0.75, 1.25, '#9c5a3c')
    window(f, -0.6, 1.05, 1.12, 0.6, 0.5)
    window(f, 1.37, 1.0, 0, 0.5, 0.5, 90)
    for i in range(5):  # radishes and kelp hung up to dry
        f.pipe([(-1.15 + i * 0.26, 1.72, 1.42), (-1.13 + i * 0.26, 1.34, 1.44)], [0.05, 0.02], ['#f4eee0', '#6b7a3c'][i % 2], 6)
    f.pipe([(-1.3, 1.74, 1.42), (0.0, 1.74, 1.42)], 0.02, WOOD3, 5)
    f.block((-0.65, 0.36, 1.5), (1.1, 0.08, 0.4), WOOD, 0.02)
    for x in (-1.1, -0.2):
        f.block((x, 0.18, 1.5), (0.08, 0.34, 0.32), WOOD2, 0.01)


def shed(f, c):
    f.block((0, 0.95, -0.1), (2.1, 1.7, 1.7), '#b98d5e', 0.02, color2='#96693f')
    for i in range(7):
        f.block((-0.9 + i * 0.3, 0.95, 0.77), (0.27, 1.7, 0.05), [WOOD, '#b7844f', '#cf9c66'][i % 3], 0.012, vary=0.1)
    f.block((0, 1.95, 0), (2.6, 0.12, 2.3), '#6f7d84', 0.02, (12, 0, 0))
    for i in range(6):
        f.block((-1.1 + i * 0.44, 2.03, 0), (0.05, 0.05, 2.3), '#8a979d', 0.01, (12, 0, 0))
    f.block((0.1, 0.8, 0.8), (0.9, 1.4, 0.05), '#4b3524', 0.01)
    f.block((0.78, 0.8, 1.05), (0.06, 1.35, 0.85), WOOD2, 0.02, (0, 20, 0))
    f.block((-0.8, 0.45, 1.15), (0.9, 0.09, 0.45), WOOD, 0.02)
    for x in (-1.15, -0.45):
        f.block((x, 0.22, 1.15), (0.08, 0.42, 0.36), WOOD2, 0.01)
    f.pipe([(-1.0, 0.55, 1.15), (-0.62, 0.55, 1.2)], 0.025, WOOD3, 6)
    f.block((-0.6, 0.56, 1.2), (0.12, 0.12, 0.22), STONE2, 0.02)


def guest(f, c):
    walls(f, 5.2, 3, 2.0, '#f7ead0', '#e0c79c')
    gable(f, 5.2, 3, 2.2, 1.35, '#efdcb6')
    roof(f, 5.2, 3, 2.15, 1.4, '#3f86a0', '#2f6b84', 0.4, 6)
    door(f, 0, 0.2, 1.52, 1.0, 1.5, CORAL)
    for x in (-1.7, 1.7):
        window(f, x, 1.25, 1.52, 0.8, 0.75)
    window(f, 0, 2.75, 1.52, 0.5, 0.45)
    window(f, 2.62, 1.25, 0, 0.7, 0.7, 90)
    window(f, -2.62, 1.25, 0, 0.7, 0.7, -90)
    f.block((0, 0.16, 2.1), (3.4, 0.16, 1.15), WOOD, 0.03)
    for x in (-1.55, 1.55):
        f.block((x, 0.95, 2.5), (0.12, 1.5, 0.12), WOOD2, 0.02)
    f.block((0, 1.78, 2.15), (3.6, 0.1, 1.3), '#f2dcb0', 0.02, (10, 0, 0))
    for i in range(6):
        f.block((-1.5 + i * 0.6, 1.84, 2.15), (0.3, 0.03, 1.32), CORAL, 0.01, (10, 0, 0))
    f.lathe((0.95, 1.35, 2.55), [(0.06, -0.14), (0.12, -0.08), (0.12, 0.08), (0.06, 0.14)], LAMP, 9, shine=True)


def stall(f, c):
    f.block((0, 0.45, 0.5), (3.0, 0.85, 0.6), WOOD, 0.03, color2=WOOD2)
    for i in range(6):
        f.block((-1.25 + i * 0.5, 0.45, 0.81), (0.44, 0.8, 0.04), [SEA, CREAM][i % 2], 0.015)
    f.block((0, 0.92, 0.5), (3.2, 0.1, 0.8), PALE, 0.03)
    for x in (-1.45, 1.45):
        for z in (-0.8, 0.75):
            f.block((x, 1.1, z), (0.12, 2.2, 0.12), WOOD2, 0.02)
    for i in range(8):
        f.block((-1.55 + i * 0.443, 2.25, 0.05), (0.443, 0.07, 2.1), [CORAL, CREAM][i % 2], 0.01, (14, 0, 0), vary=0)
        f.block((-1.55 + i * 0.443, 1.93, 1.1), (0.443, 0.24, 0.04), [CORAL, CREAM][i % 2], 0.015, vary=0)
    f.block((0, 0.7, -0.75), (2.7, 1.3, 0.12), WOOD3, 0.02)
    f.lathe((-0.9, 0.97, 0.5), [(0.2, 0), (0.28, 0.12), (0.28, 0.28), (0.22, 0.32)], '#4a5560', 14)
    f.lathe((-0.9, 1.29, 0.5), [(0.23, 0), (0.08, 0.08), (0, 0.13)], '#5e6b77', 14)
    for i, col in enumerate(('#ff6b4a', '#7fbf4d', '#f6b73c')):
        f.block((0.05 + i * 0.5, 1.02, 0.5), (0.42, 0.12, 0.42), WOOD2, 0.02)
        for x, z in ((-0.1, -0.08), (0.1, -0.08), (0, 0.1)):
            f.lathe((0.05 + i * 0.5 + x, 1.06, 0.5 + z), [(0.06, 0), (0.09, 0.07), (0, 0.15)], col, 8)


def glass(f, c):
    w, d, white = 5.0, 2.4, '#f3f6f0'
    for s in (-1, 1):
        f.block((0, 0.18, s * d / 2), (w, 0.36, 0.16), '#c7a98c', 0.03)
        f.block((s * w / 2, 0.18, 0), (0.16, 0.36, d), '#c7a98c', 0.03)
    for i in range(6):
        x = -w / 2 + w * i / 5
        for s in (-1, 1):
            f.block((x, 0.9, s * d / 2), (0.07, 1.2, 0.07), white, 0.01)
            f.pipe([(x, 1.48, s * d / 2), (x, 2.2, 0)], 0.04, white, 5)
    for y, z in ((1.48, d / 2), (1.48, -d / 2), (2.2, 0)):
        f.block((0, y, z), (w + 0.1, 0.08, 0.08), white, 0.01)


def pump(f, c):
    for x, z in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        f.pipe([(x * 0.62, 0, z * 0.62), (x * 0.16, 3.2, z * 0.16)], 0.06, PALE, 6)
    for y, q in ((0.9, 0.49), (1.9, 0.35)):
        for s in (-1, 1):
            f.block((0, y, s * q), (q * 2, 0.06, 0.05), WOOD2, 0.01)
            f.block((s * q, y, 0), (0.05, 0.06, q * 2), WOOD2, 0.01)
    f.block((0, 3.3, -0.05), (0.34, 0.3, 0.7), SEA, 0.05)
    f.block((0, 3.35, -0.85), (0.04, 0.44, 0.7), CORAL, 0.01)
    f.lathe((0.0, 0, 0), [(0.3, 0), (0.3, 0.4), (0.24, 0.46)], STONE, 12)


def vane(f, c):  # turns round z
    f.lathe((0, 0, -0.06), [(0.12, 0), (0.12, 0.1), (0, 0.16)], BRONZE, 10, (90, 0, 0))
    for i in range(6):
        r = math.radians(i * 60)
        f.block((math.sin(r) * 0.62, math.cos(r) * 0.62, 0), (0.26, 0.86, 0.03), [CREAM, CORAL][i % 2], 0.012, (0, 0, -i * 60), taper=1.5)


def bath(f, c):
    for x, z, w, d in ((0, -0.85, 3.4, 0.36), (0, 0.85, 3.4, 0.36), (-1.55, 0, 0.36, 1.6), (1.55, 0, 0.36, 1.6)):
        n = max(1, round(max(w, d) / 0.55))
        for i in range(n):
            t = (i + 0.5) / n - 0.5
            f.block((x + (w * t if w > d else 0), 0.2, z + (d * t if d > w else 0)), (w / n if w > d else w, 0.44, d / n if d > w else d), [STONE, STONE3, STONE2][i % 3], 0.07, (0, 4 * (i % 3 - 1), 0), rough=0.02)
    f.block((0, 0.26, 0), (2.8, 0.05, 1.5), '#8fdfe0', 0, shine=True, vary=0)
    f.block((0, 0.3, 0.2), (1.6, 0.02, 0.5), '#b5eeea', 0, shine=True, vary=0)
    for x in (-1.6, 1.6):
        f.block((x, 1.15, -1.0), (0.12, 2.3, 0.12), WOOD2, 0.02)
    f.block((0, 2.25, -0.8), (3.9, 0.09, 1.1), WOOD, 0.02, (-10, 0, 0))
    for i in range(5):
        f.block((-1.2 + i * 0.6, 1.72, -1.0), (0.54, 0.8, 0.03), [SEA, '#3f9ab8'][i % 2], 0.01)


def well(built):
    def fn(f, c):
        for k in range(2 if built else 1):
            for i, (x, z) in enumerate(ring(9, 0.62, k * 0.3)):
                f.block((x, 0.16 + k * 0.3, z), (0.45, 0.32, 0.3), [STONE, STONE3, STONE2][(i + k) % 3], 0.06, (0, math.degrees(math.atan2(x, z)), 0), rough=0.015)
        if not built:
            f.lathe((0, 0.02, 0), [(0.5, 0), (0, 0.02)], '#5b4a3a', 14)
            f.block((0.75, 0.1, 0.5), (0.5, 0.25, 0.35), STONE2, 0.07, (10, 30, 0))
            return
        f.lathe((0, 0.36, 0), [(0.52, 0), (0, 0.01)], '#4aa9c9', 16, shine=True)
        for s in (-1, 1):
            f.block((s * 0.66, 1.05, 0), (0.11, 1.5, 0.11), WOOD2, 0.02)
            f.block((0, 1.98, s * 0.28), (1.75, 0.07, 0.72), CORAL if s > 0 else CORAL2, 0.02, (s * 34, 0, 0))
        f.pipe([(-0.7, 1.45, 0), (0.7, 1.45, 0)], 0.06, WOOD, 8)
        f.pipe([(0, 1.45, 0), (0, 0.98, 0)], 0.018, PALE, 4)
        f.lathe((0, 0.72, 0), [(0.12, 0), (0.17, 0.26)], WOOD, 10)
    return fn


def board(f, c):
    for x in (-0.6, 0.6):
        f.block((x, 0.75, 0), (0.12, 1.6, 0.12), WOOD2, 0.02)
    f.block((0, 1.05, 0.02), (1.5, 0.9, 0.09), WOOD, 0.02)
    f.block((0, 1.05, 0.06), (1.34, 0.76, 0.04), '#caa06b', 0)
    for x, y, t, col in ((-0.38, 1.14, 4, CREAM), (0.05, 1.05, -5, '#ffe9b0'), (0.42, 1.16, 3, '#dff0ee')):
        f.block((x, y, 0.1), (0.32, 0.4, 0.015), col, 0, (0, 0, t), vary=0)
        f.lathe((x, y + 0.15, 0.11), [(0.03, 0), (0, 0.03)], CORAL, 6, (90, 0, 0))
    f.block((0, 1.62, 0), (1.8, 0.09, 0.5), CORAL, 0.02, (12, 0, 0))


def bench(f, c):
    for i in range(3):
        f.block((0, 0.42, -0.16 + i * 0.16), (1.5, 0.06, 0.14), [WOOD, PALE, WOOD][i], 0.015)
    for y in (0.66, 0.84):
        f.block((0, y, -0.27), (1.5, 0.12, 0.05), PALE, 0.015, (-8, 0, 0))
    for x in (-0.6, 0.6):
        f.block((x, 0.2, 0), (0.1, 0.4, 0.42), WOOD2, 0.02)
        f.block((x, 0.6, -0.25), (0.08, 0.7, 0.07), WOOD2, 0.015, (-8, 0, 0))


def lamp(f, c):
    iron = '#4c5a60'
    f.lathe((0, 0, 0), [(0.16, 0), (0.12, 0.14), (0.05, 0.2)], iron, 10)
    f.pipe([(0, 0.15, 0), (0, 1.7, 0)], 0.045, iron, 8)
    f.lathe((0, 1.7, 0), [(0.1, 0), (0.19, 0.06), (0.19, 0.34), (0.1, 0.4)], LAMP, 10, shine=True)
    f.lathe((0, 2.08, 0), [(0.25, 0), (0.1, 0.12), (0.03, 0.2), (0, 0.24)], iron, 10)
    f.lathe((0, 1.66, 0), [(0.2, 0), (0.2, 0.05)], iron, 10)


# ── garden ──
def bed(wet):
    def fn(f, c):
        a, b = ('#6e4a34', '#573a29') if wet else ('#9c7350', '#7f5b3e')
        f.block((0, 0.05, 0), (1.34, 0.16, 1.34), a, 0.05, color2=b)
        for i in range(3):
            f.pipe([(-0.56, 0.14, -0.4 + i * 0.4), (0, 0.16, -0.4 + i * 0.4), (0.56, 0.14, -0.4 + i * 0.4)], 0.1, a, 6)
    return fn


SPOTS = [(-0.32, -0.32), (0.32, -0.32), (-0.32, 0.32), (0.32, 0.32)]


def blades(f, x, y, z, n, h, col, w=0.05, out=0.16, twist=0.0):
    for i in range(n):
        a = TAU * i / n + twist
        f.pipe([(x, y, z), (x + math.sin(a) * out * 0.6, y + h * 0.7, z + math.cos(a) * out * 0.6), (x + math.sin(a) * out * 1.3, y + h, z + math.cos(a) * out * 1.3)], [w * 0.5, w, 0.008], col, 4)


def sprout(f, c):
    for x, z in SPOTS:
        blades(f, x, 0.16, z, 2, 0.14, '#8fd055', 0.045, 0.09, x)


def young(f, c):
    for x, z in SPOTS:
        blades(f, x, 0.16, z, 5, 0.3, '#64b045', 0.055, 0.15, x + z)


def ripe(name):
    G, G2 = '#4f9f42', '#78c04f'

    def vine(f, x, z, k):
        f.pipe([(x, 0, z), (x, 0.95, z)], 0.022, PALE, 4)
        for i in range(5):
            a = i * 2.4 + k
            f.lathe((x + math.sin(a) * 0.1, 0.28 + i * 0.15, z + math.cos(a) * 0.1), [(0.13, 0), (0.1, 0.05), (0, 0.08)], G if i % 2 else G2, 6, (20, 0, 0))
        for i in range(3):
            a = i * 2.1 + k + 0.6
            p = (x + math.sin(a) * 0.15, 0.4 + i * 0.17, z + math.cos(a) * 0.15)
            if name == 'tomato':
                f.lathe(p, [(0.03, -0.08), (0.09, -0.03), (0.09, 0.03), (0, 0.08)], '#ee4b36', 9)
            else:
                f.pipe([(p[0], p[1] + 0.1, p[2]), (p[0] * 1.02, p[1] - 0.12, p[2])], [0.03, 0.045 if name == 'cucumber' else 0.035], '#3f8a3c' if name == 'cucumber' else '#a6dc62', 6)

    def fn(f, c):
        y = 0.16
        if name in ('melon', 'pumpkin', 'snowcabbage'):
            q = {'melon': ('#69b04a', '#3f7d35'), 'pumpkin': ('#f08a2e', '#c9641f'), 'snowcabbage': ('#cfe6a4', '#8fc071')}[name]
            f.lathe((0, 0.1, 0.05), [(0.12, 0), (0.36, 0.1), (0.42, 0.28), (0.34, 0.46), (0.12, 0.54), (0, 0.53)], q[0], 14, color2=q[1])
            if name == 'snowcabbage':
                blades(f, 0, 0.12, 0.05, 9, 0.36, '#6fae5c', 0.16, 0.42)
                return
            for i in range(7):
                a = TAU * i / 7
                f.pipe([(math.sin(a) * 0.35, 0.2, 0.05 + math.cos(a) * 0.35), (math.sin(a) * 0.425, 0.38, 0.05 + math.cos(a) * 0.425), (math.sin(a) * 0.2, 0.63, 0.05 + math.cos(a) * 0.2)], 0.035, q[1], 5)
            f.pipe([(0, 0.6, 0.05), (0.05, 0.76, 0.05)], 0.035, '#5f8a3c', 5)
            blades(f, -0.3, 0.12, -0.3, 4, 0.14, G, 0.1, 0.2)
            return
        for k, (x, z) in enumerate(SPOTS):
            if name == 'radish':
                f.lathe((x, y - 0.08, z), [(0.03, 0), (0.12, 0.09), (0.12, 0.17), (0.03, 0.22)], '#e8435a', 9)
                blades(f, x, y + 0.12, z, 5, 0.26, G2, 0.06, 0.13, k)
            elif name in ('pea', 'cucumber', 'tomato'):
                vine(f, x, z, k)
            elif name == 'strawberry':
                blades(f, x, y - 0.03, z, 6, 0.17, G, 0.08, 0.18, k)
                for a in (0.4, 2.5, 4.4):
                    f.lathe((x + math.sin(a) * 0.19, y + 0.13, z + math.cos(a) * 0.19), [(0, -0.13), (0.06, -0.07), (0.08, 0), (0.03, 0.05)], '#ee3f4a', 8)
            elif name == 'mushroom':
                for dx, dz, s in ((0, 0, 1), (0.16, 0.1, 0.65)):
                    f.lathe((x + dx, y - 0.02, z + dz), [(0.05 * s, 0), (0.045 * s, 0.16 * s)], '#f4e6cf', 7)
                    f.lathe((x + dx, y + 0.13 * s, z + dz), [(0.17 * s, 0), (0.15 * s, 0.07 * s), (0, 0.14 * s)], '#a8643a', 10)
            elif name == 'sweetpotato':
                blades(f, x, y - 0.03, z, 7, 0.15, '#5a9a4a', 0.09, 0.2, k)
                f.pipe([(x - 0.13, y + 0.02, z + 0.1), (x + 0.02, y + 0.06, z + 0.13), (x + 0.15, y + 0.02, z + 0.1)], [0.02, 0.08, 0.02], '#a63f6b', 7)
            elif name == 'leek':
                f.pipe([(x, y - 0.05, z), (x, y + 0.22, z)], 0.045, '#f3f5e4', 7)
                blades(f, x, y + 0.2, z, 4, 0.4, '#3f8f5a', 0.045, 0.1, k)
            else:
                blades(f, x, y - 0.03, z, 8, 0.22, '#2f7d3c', 0.1, 0.15, k)
    return fn


def fruit(f, c):
    c.rod((0, -0.1, 0), (0, 0.8, 0), 0.12, 0.08, '#8a6243', X, 0.06)
    for x, y, z, s in ((0, 1.2, 0, 0.6), (0.35, 1.05, 0.1, 0.36), (-0.35, 1.08, 0, 0.38)):
        c.egg((x, y, z), (s, s * 0.85, s), '#3f9148', X, 0.06, None, '#2f7338')


def oranges(f, c):
    for x, y, z in ((0.1, 1.2, 0.6), (-0.4, 1.35, 0.42), (0.5, 1.02, 0.4), (-0.2, 0.9, 0.5), (0.35, 1.5, 0.35)):
        f.lathe((x, y - 0.1, z), [(0.03, 0), (0.1, 0.05), (0.11, 0.11), (0.05, 0.19), (0, 0.2)], '#ff9a2e', 9)


def cloud(f, c):
    for x, y, z, s in ((0, 0.1, 0, 0.9), (0.9, -0.1, 0.05, 0.62), (-0.9, -0.12, 0.1, 0.6), (0.38, 0.4, -0.1, 0.56), (-0.4, 0.3, 0.12, 0.5)):
        c.egg((x, y, z), (s, s * 0.7, s * 0.85), '#ffffff', X, 0.12, None, '#e4eef8')


ALL = {}
for k in range(4):
    ALL.update({f'leaf{k}': (leaf(k), 520, 4), f'bush{k}': (bush(k), 260, 2), f'tuft{k}': (tuft(k), 0, 1.2), f'edge{k}': (edge(k), 0, 1.4), f'posy{k}': (posy(k), 0, 1.6)})
ALL.update({'pine0': (pine(0), 460, 4.6), 'pine3': (pine(3), 560, 4.6), 'rock': (rock, 0, 2.4), 'pebble': (pebble, 0, 1), 'reed': (reed, 0, 2)})
for n, fn, s in (('hut', hut, 5.4), ('oto', oto, 4.6), ('shed', shed, 4), ('guest', guest, 7), ('stall', stall, 4.6), ('glass', glass, 6), ('pump', pump, 5.4), ('vane', vane, 2.4), ('bath', bath, 5), ('board', board, 2.6),
                 ('bench', bench, 2), ('lamp', lamp, 3), ('well0', well(False), 2.6), ('well1', well(True), 3.4), ('bed0', bed(False), 2), ('bed1', bed(True), 2), ('oranges', oranges, 2), ('sprout', sprout, 1.6), ('young', young, 1.6)):
    ALL[n] = (fn, 0, s)
ALL.update({'fruit': (fruit, 420, 2.4), 'cloud': (cloud, 420, 5, dict(soft=True, noise=0, shade=0.3))})
for n in ('radish', 'pea', 'strawberry', 'cucumber', 'tomato', 'melon', 'mushroom', 'sweetpotato', 'pumpkin', 'leek', 'spinach', 'snowcabbage'):
    ALL['c-' + n] = (ripe(n), 0, 1.8)

if __name__ == '__main__':
    run(ALL, os.path.join(here, '..', 'assets'), 1.0, view=25, high=5)
