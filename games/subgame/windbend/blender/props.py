"""Everything that stands beside the roads: trees, houses, containers, signs, the start gate.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P props.py -- [names] [--look folder]

Writes ../assets/<name>.glb. Hundreds of them stand in a picture, so each one is small: 30 to 400 faces. Fronts of houses
look along +z, things beside the road are seen from -z. land.py says where they stand.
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
WOOD, DARK, CREAM, STONE, RED, GOLD = '#8f6540', '#4a3a30', '#f6ecd6', '#a59c8c', '#d94f3a', '#f0b63c'


def gate(f, c):
    """Over the start: two towers of tyres, a beam with flags. Made for a road twelve metres wide."""
    for s in (-1, 1):
        for k in range(4):
            f.lathe((s * 7.6, 0.28 + k * 0.5, 0), [(0.45, -0.25), (0.62, -0.12), (0.62, 0.12), (0.45, 0.25)], '#33363f' if k % 2 else '#f2ede0', 10)
        f.block((s * 7.6, 3.9, 0), (0.34, 4.4, 0.34), '#e9e2d0', 0.04, color2='#b9b1a0')
    f.block((0, 6.1, 0), (16, 1.35, 0.4), '#273450', 0.08)
    for i in range(20):
        f.block((-7.4 + i * 0.78, 5.72 + 0.76 * (i % 2), -0.22), (0.78, 0.38, 0.04), '#f6f4ec', 0, vary=0)
        f.block((-7.4 + i * 0.78, 6.48 - 0.76 * (i % 2), -0.22), (0.78, 0.38, 0.04), '#20232c', 0, vary=0)
    f.block((0, 6.1, -0.25), (5.2, 1.0, 0.06), RED, 0.03)
    for i in range(-2, 3):
        f.plate((i * 0.95 - 0.15, 6.1, -0.3), [(-0.25, -0.32), (0.05, -0.32), (0.4, 0), (0.05, 0.32), (-0.25, 0.32), (0.1, 0)], 0.04, '#fff3cf', 0)
    for s in (-1, 1):
        for k in range(3):
            f.pipe([(s * (7.6 - k * 1.1), 6.7, 0), (s * (7.6 - k * 1.1), 8.2, 0)], 0.045, '#d8d2c2', 5)
            f.plate((s * (7.6 - k * 1.1) + 0.55, 7.8, 0), [(-0.5, -0.32), (0.5, -0.1), (-0.5, 0.36)], 0.03, (RED, GOLD, '#3f9bd0')[k], 0)


def arrow(way):
    def make(f, c):
        for s in (-0.8, 0.8):
            f.block((s, 0.45, 0.06), (0.1, 1.3, 0.1), '#6d7078', 0)
        f.block((0, 1.25, 0), (2.5, 0.95, 0.08), '#1f2430', 0.03, vary=0)
        for i in (-0.72, 0.02, 0.76):
            p = [(-0.3, -0.36), (0.0, -0.36), (0.3, 0), (0.0, 0.36), (-0.3, 0.36), (0.0, 0)]
            f.plate((i, 1.25, -0.05), [(x * way, y) for x, y in p], 0.03, '#ffd23c', 0, shine=True, vary=0)
    return make


def tree_round(leaf, leaf2, trunk, high, wide, balls):
    def make(f, c):
        f.lathe((0, 0, 0), [(0.2, -0.3), (0.13, high * 0.5)], trunk, 5)
        for x, y, z, r in balls:
            f.lathe((x * wide, high * y, z * wide), [(0, -r * 0.8), (r * 0.8, -r * 0.45), (r, 0.1 * r), (r * 0.7, r * 0.65), (0, r * 0.95)], leaf, 7, color2=leaf2, squash=0.95, vary=0.1)
    return make


def conifer(leaf, leaf2, trunk, high, wide, layers, snow=None, bare=0.2):
    def make(f, c):
        f.lathe((0, 0, 0), [(0.05 * wide + 0.16, -0.4), (0.08, high * 0.8)], trunk, 5)
        for i in range(layers):
            t = i / layers
            y0 = high * (bare + (1 - bare) * t)
            y1 = high * min(1.0, bare + (1 - bare) * (t + 1.65 / layers))
            r = wide * (1 - t) ** 0.85
            f.lathe((0, 0, 0), [(r * 0.35, y0 + 0.12 * high / layers), (r, y0), (0, y1)], snow or leaf, 8, turn=(0, i * 23, 0), color2=leaf2, smooth=False, vary=0.08)
    return make


def bush(col, col2, r, flowers=None):
    def make(f, c):
        for x, z, k in ((0, 0, 1), (0.7, 0.25, 0.7), (-0.6, -0.3, 0.75)):
            f.lathe((x * r, 0, z * r), [(r * k * 0.8, -0.1), (r * k, r * k * 0.35), (r * k * 0.6, r * k * 0.85), (0, r * k)], col, 6, color2=col2, vary=0.1)
        if flowers:
            for i in range(7):
                a = i * 0.9
                f.lathe((math.sin(a) * r * 0.75, r * (0.65 + 0.2 * (i % 3) / 2), math.cos(a) * r * 0.75), [(0, -0.09), (0.13, 0), (0, 0.09)], flowers, 5)
    return make


def rock(col, col2, w, h, d, moss=None):
    def make(f, c):
        for x, y, z, k in ((0, 0, 0, 1), (w * 0.55, -h * 0.18, d * 0.2, 0.6), (-w * 0.4, -h * 0.24, -d * 0.35, 0.5)):
            f.lathe((x, y, z), [(w * k * 0.62, -0.4), (w * k * 0.7, h * k * 0.25), (w * k * 0.5, h * k * 0.72), (w * k * 0.18, h * k)], col, 6, turn=(0, 40 * k + x * 30, 0), color2=col2, squash=d / w, smooth=False, vary=0.12)
        if moss:
            f.lathe((0, h * 0.72, 0), [(w * 0.46, 0), (w * 0.3, h * 0.2), (0, h * 0.32)], moss, 6, squash=d / w)
    return make


def roof(f, at, w, h, d, color, over=0.5):
    x, y, z = at
    f.plate((x, y, z), [(-w / 2 - over, 0), (w / 2 + over, 0), (0, h)], d + over * 2, color, 0.05, color2=color)


def windows(f, x, y, z, n, gap, w, h, color='#3c5470', frame='#fbf6ea', shine=False):
    for i in range(n):
        a = x + (i - (n - 1) / 2) * gap
        f.block((a, y, z), (w + 0.2, h + 0.2, 0.08), frame, 0, vary=0)
        f.block((a, y, z + 0.04 * (1 if z > 0 else -1)), (w, h, 0.08), color, 0, shine=shine, vary=0)


def house(f, c):
    f.block((0, 1.7, 0), (8.5, 3.9, 6), '#fbf6ec', 0.05, color2='#e5dcc8')
    f.block((3.0, 4.6, 0.4), (3.0, 2.4, 4.2), '#fbf6ec', 0.05)
    f.block((-1.3, 3.75, 0), (6.4, 0.25, 6.6), '#3f8fc4', 0.04)
    f.block((3.0, 5.95, 0.4), (3.5, 0.3, 4.7), '#3f8fc4', 0.04)
    windows(f, -1.6, 2.0, -3.02, 3, 1.7, 0.8, 1.2)
    windows(f, 3.0, 4.8, -1.74, 1, 1, 0.9, 1.0)
    f.block((2.9, 1.1, -3.05), (1.1, 2.3, 0.1), '#3f8fc4', 0)
    f.block((-1.6, 3.0, -3.7), (6, 0.12, 1.5), '#f0b63c', 0, turn=(-16, 0, 0))
    for x in (-3.2, 0.2):
        f.lathe((x, 0, -3.7), [(0.35, -0.2), (0.45, 0.45), (0.3, 0.45)], '#c96f45', 7)
        f.lathe((x, 0.4, -3.7), [(0.3, 0), (0.55, 0.4), (0, 0.95)], '#5f9a48', 6)


def lighthouse(f, c):
    f.lathe((0, 0, 0), [(6, -1.5), (5.2, 0.8), (3.4, 1.0)], STONE, 10, smooth=False)
    for i in range(5):
        a, b = 2.7 - i * 0.2, 2.7 - (i + 1) * 0.2
        f.lathe((0, 1 + i * 3, 0), [(a, 0), (b, 3)], '#fbf6ec' if i % 2 == 0 else RED, 12)
    f.lathe((0, 16, 0), [(2.4, 0), (2.4, 0.35), (1.3, 0.4)], '#3a4250', 12)
    f.lathe((0, 16.4, 0), [(1.1, 0), (1.1, 1.7)], '#ffeaa0', 10, shine=True)
    f.lathe((0, 18.1, 0), [(1.5, 0), (0.2, 1.4), (0, 1.9)], RED, 12)
    f.block((6, 1.7, 1), (5, 3.4, 4), '#fbf6ec', 0.05)
    roof(f, (6, 3.4, 1), 5, 1.8, 4, RED)


def boat(f, c):
    f.plate((0, 0.3, 0), [(-3.4, 0.7), (-2.8, -0.6), (2.4, -0.6), (3.9, 0.9)], 2.0, '#fbf6ec', 0.2, color2='#3f6f9c')
    f.pipe([(0.2, 0.6, 0), (0.2, 8.2, 0)], 0.09, WOOD, 5)
    f.plate((-1.3, 4.2, 0), [(-1.9, -2.6), (1.3, -2.6), (1.3, 3.6)], 0.06, '#fff8e8', 0)
    f.plate((1.7, 3.8, 0), [(-1.2, -2.2), (1.7, -2.4), (-1.2, 3.2)], 0.06, '#f2836a', 0)


def lantern(f, c):
    f.lathe((0, 0, 0), [(0.6, -0.3), (0.55, 0.2), (0.24, 0.3), (0.2, 1.2), (0.5, 1.35), (0.5, 1.5)], STONE, 6, smooth=False, color2='#7c7a68')
    f.block((0, 1.78, 0), (0.55, 0.5, 0.55), '#ffd98a', 0, shine=True)
    f.lathe((0, 2.0, 0), [(0.75, 0), (0.6, 0.15), (0.12, 0.5), (0.1, 0.7), (0, 0.85)], '#8f8c78', 6, smooth=False)


def shrine(f, c):
    f.block((0, 0.35, 0), (4.4, 0.9, 3.8), STONE, 0.05)
    f.block((0, 2.0, -0.2), (3.0, 2.5, 2.6), '#a8714a', 0.03)
    for x in (-1.6, 1.6):
        f.block((x, 1.9, 1.5), (0.24, 2.4, 0.24), RED, 0)
    f.block((0, 1.8, 1.13), (1.3, 1.9, 0.06), '#5a3a28', 0)
    roof(f, (0, 3.2, 0), 4.2, 1.6, 3.8, '#4d5a56', 0.7)
    f.pipe([(-1.6, 2.7, 1.62), (-0.8, 2.45, 1.7), (0, 2.6, 1.7), (0.8, 2.45, 1.7), (1.6, 2.7, 1.62)], 0.09, '#efe2b8', 5)


def logs(f, c):
    for x, y in ((-0.7, 0.35), (0, 0.35), (0.7, 0.35), (-0.35, 0.95), (0.35, 0.95), (0, 1.55)):
        f.lathe((x, y, 0), [(0.33, -1.6), (0.33, 1.6)], '#8a6038', 7, turn=(90, 0, 0), vary=0.12)


def fern(f, c):
    for i in range(6):
        a = i * 60 + 10
        f.plate((math.sin(math.radians(a)) * 0.45, 0.35, math.cos(math.radians(a)) * 0.45), [(-0.16, -0.4), (0.16, -0.4), (0.22, 0.2), (0, 0.75), (-0.22, 0.2)], 0.02, '#6f9a45', 0, turn=(48, a, 0), color2='#46682f')


def pillar(col, col2, h, w):
    def make(f, c):
        for x, z, k, t in ((0, 0, 1, 0), (w * 0.7, w * 0.25, 0.62, 30)):
            p, y = [], -3.0
            for i in range(7):
                r = w * k * (1.0 - 0.07 * i + (0.1 if i % 2 else 0))
                p += [(r, y)]
                y += (h * k + 3) / 6
            f.lathe((x, 0, z), p, col, 8, turn=(0, t, 0), color2=col2, smooth=False, vary=0.03)
            f.lathe((x, 0, z), [(w * k * 0.72, h * k), (0, h * k + 0.6)], '#e6a066', 8, turn=(0, t, 0), smooth=False)
    return make


def cactus(f, c):
    g, h = '#5f8f55', '#3f6b45'
    f.lathe((0, 0, 0), [(0.3, -0.3), (0.34, 1.0), (0.32, 2.7), (0.18, 3.1), (0, 3.2)], g, 7, color2=h)
    f.pipe([(0.2, 1.3, 0), (0.85, 1.35, 0), (0.95, 1.6, 0), (0.95, 2.4, 0)], [0.18, 0.2, 0.2, 0.14], g, 6)
    f.pipe([(-0.2, 1.7, 0), (-0.75, 1.75, 0), (-0.85, 2.0, 0), (-0.85, 2.6, 0)], [0.16, 0.18, 0.18, 0.12], g, 6)
    f.lathe((0.95, 2.45, 0), [(0, -0.05), (0.16, 0.05), (0, 0.16)], '#f08fa0', 5)


def dry(f, c):
    f.pipe([(0, -0.2, 0), (0.1, 1.2, 0), (-0.1, 2.3, 0.1)], [0.15, 0.11, 0.05], '#a07a58', 5)
    for a, y in ((0, 1.1), (130, 1.5), (250, 1.9)):
        x, z = math.sin(math.radians(a)), math.cos(math.radians(a))
        f.pipe([(0.05, y, 0), (x * 0.7, y + 0.4, z * 0.7), (x * 0.9, y + 1.0, z * 0.9)], [0.07, 0.05, 0.02], '#a07a58', 4)


def pump(f, c):
    for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        f.pipe([(x * 1.3, -0.3, z * 1.3), (x * 0.3, 7.6, z * 0.3)], 0.08, '#8a6a50', 4)
    for y in (2.2, 4.6):
        k = 1.3 - y / 7.6
        f.block((0, y, 0), (k * 2.1, 0.1, k * 2.1), '#7b5c45', 0)
    for i in range(10):
        a = i * 36
        f.plate((math.sin(math.radians(a)) * 0.95, 8 + math.cos(math.radians(a)) * 0.95, 0.5), [(-0.12, -0.75), (0.12, -0.75), (0.27, 0.65), (-0.27, 0.65)], 0.03, '#e9dcc0' if i % 2 else RED, 0, turn=(0, 0, -a))
    f.block((0, 8, -0.7), (0.1, 0.12, 2.2), '#6b5040', 0)
    f.plate((0, 8, -1.9), [(-0.5, -0.4), (0.5, -0.7), (0.5, 0.7), (-0.5, 0.4)], 0.04, RED, 0, turn=(0, 90, 0))


def cabin(f, c):
    f.block((0, 1.6, 0), (7, 3.6, 5), '#b98457', 0.03, color2='#8f6040')
    f.block((0, 3.6, 2.75), (7.4, 1.9, 0.2), '#c99a68', 0.03)
    f.block((0, 3.75, 2.88), (4.6, 0.9, 0.06), '#7c3f2a', 0)
    f.block((0, 2.75, 3.6), (7.6, 0.14, 2.0), '#8a5b3c', 0, turn=(8, 0, 0))
    for x in (-3.4, 0, 3.4):
        f.block((x, 1.2, 4.4), (0.2, 3.0, 0.2), '#7b5138', 0)
    f.block((0, 1.2, 2.53), (1.3, 2.4, 0.08), '#5b3a28', 0)
    windows(f, 0, 1.6, 2.54, 2, 4.4, 1.0, 1.0, '#ffdf9a', shine=True)
    f.lathe((4.4, 0, 3.4), [(0.5, -0.2), (0.62, 0.6), (0.5, 1.3)], '#8f6040', 8)


def lamp(f, c):
    """Its arm reaches over the road, along -z."""
    f.lathe((0, 0, 0), [(0.2, -0.3), (0.1, 0.6), (0.07, 6.6)], '#5b6476', 6)
    f.pipe([(0, 6.5, 0), (0, 7.0, -0.5), (0, 7.1, -2.2)], 0.06, '#5b6476', 5)
    f.block((0, 7.08, -2.5), (0.36, 0.14, 1.0), '#464d5c', 0.03)
    f.block((0, 6.98, -2.5), (0.3, 0.08, 0.9), '#ffe6a6', 0, shine=True)


def container(color, color2, floors):
    def make(f, c):
        for k in range(floors):
            col = (color, color2)[k % 2]
            y = 1.3 + k * 2.6
            f.block((0, y, 0), (2.5, 2.55, 11.5), col, 0.05, turn=(0, 3 * k, 0), vary=0)
            for s in (-1, 1):
                for i in range(9):
                    f.block((s * 1.27, y, -5 + i * 1.25), (0.06, 2.1, 0.55), col, 0, turn=(0, 3 * k, 0), edge=1, vary=0.05)
            for s in (-1, 1):
                f.block((0, y, s * 5.78), (0.08, 2.2, 0.06), '#d8dce4', 0, vary=0)
    return make


def crane(f, c):
    for x in (-5, 5):
        for z in (-4, 4):
            f.block((x, 9, z), (0.9, 19, 0.9), '#e0833a', 0.04, color2='#b8602a')
        f.block((x, 13, 0), (0.7, 0.8, 8), '#e0833a', 0)
        f.block((x, 1.2, 0), (1.2, 0.8, 9.4), '#3a4152', 0)
    f.block((0, 18.8, 0), (11, 1.3, 9), '#e0833a', 0.05)
    f.block((0, 20.4, 6), (1.7, 1.3, 36), '#ef9a4a', 0.05)
    f.block((0, 22, -6), (3.4, 2.8, 5), '#e9e4d6', 0.05)
    f.pipe([(0, 21, 1), (0, 27, 1)], 0.35, '#b8602a', 5)
    for z in (22, -10):
        f.pipe([(0, 27, 1), (0, 21, z)], 0.09, '#3a4152', 4)
    f.pipe([(0, 20, 17), (0, 11, 17)], 0.06, '#c9ced8', 4)
    f.block((0, 10, 17), (2.5, 2.5, 6.2), '#3f86c0', 0.05)
    f.lathe((0, 27, 1), [(0, 0), (0.35, 0.3), (0, 0.6)], '#ff5a48', 6, shine=True)


def shed(f, c):
    f.block((0, 3.2, 0), (22, 7, 11), '#5f6b80', 0.05, color2='#465064')
    for i in range(3):
        f.plate((-7.3 + i * 7.3, 6.7, 0), [(-3.7, 0), (3.7, 0), (3.7, 2.3)], 11, '#4a5468', 0.05)
        f.block((-7.3 + i * 7.3, 2.2, 5.53), (4.6, 4.4, 0.08), '#e0b43c' if i == 1 else '#7f8aa0', 0, vary=0)
        windows(f, -7.3 + i * 7.3, 5.4, 5.55, 3, 1.5, 1.1, 0.7, '#ffe2a0', '#38404f', True)


def ship(f, c):
    f.plate((0, 2, 0), [(-34, 4.5), (-31, -4), (30, -4), (37, 5.5)], 13, '#2e4a6c', 0.6, color2='#a8402f')
    f.block((-24, 12, 0), (8, 12, 11), '#eef0ee', 0.1)
    windows(f, 0, 0, 0, 0, 1, 1, 1)
    for k in range(4):
        f.block((-19.9, 9 + k * 2, 0), (0.2, 0.8, 9), '#ffe2a0', 0, shine=True)
    f.lathe((-26, 18, 0), [(1.5, 0), (1.3, 4)], RED, 10)
    for i in range(7):
        for k in range(1 + (i * 5) % 3):
            f.block((-14 + i * 6.4, 8 + k * 2.7, 0), (6, 2.6, 11.5), ('#c9503c', '#3f86c0', '#d9a53c', '#4f9a6c')[(i + k) % 4], 0.05)


def drums(f, c):
    for x, z, col in ((0, 0, '#3f86c0'), (0.75, 0.2, RED), (0.3, 0.75, '#3f86c0')):
        f.lathe((x, 0, z), [(0.33, -0.1), (0.36, 0.3), (0.33, 0.34), (0.36, 0.66), (0.33, 0.95)], col, 8)


def bollard(f, c):
    f.lathe((0, 0, 0), [(0.4, -0.2), (0.28, 0.2), (0.28, 0.6), (0.45, 0.75), (0.4, 0.95), (0, 1.0)], GOLD, 8)


def hut(f, c):
    f.block((0, 1.5, 0), (7.5, 3.6, 6), '#a06a45', 0.04, color2='#7a4c32')
    f.block((0, 0.1, 0), (8, 1.2, 6.5), '#8b91a0', 0.05)
    windows(f, 0, 2.0, 3.05, 2, 4.2, 1.2, 1.1, '#ffd98a', '#f4efe2', True)
    f.block((0, 1.6, 3.05), (1.2, 2.2, 0.1), RED, 0)
    roof(f, (0, 3.2, 0), 7.6, 3.3, 6.2, '#f6f9fd', 0.9)
    roof(f, (0, 3.02, 0), 7.6, 3.2, 6.0, '#6f4a34', 0.8)
    f.block((2.2, 5.6, -1), (0.8, 2.0, 0.8), '#8b91a0', 0.03)
    f.block((2.2, 6.7, -1), (1.0, 0.3, 1.0), '#f6f9fd', 0.05)


def pylon(f, c):
    f.lathe((0, 0, 0), [(0.35, -0.5), (0.2, 9)], '#c0463a', 6)
    f.block((0, 9, 0), (3.6, 0.3, 0.3), '#c0463a', 0.03)
    for s in (-1, 1):
        f.block((s * 1.6, 8.7, 0), (0.12, 0.5, 0.9), '#5a6374', 0)
        f.pipe([(s * 1.6, 8.6, 1), (s * 1.6, 7.0, 1)], 0.05, '#5a6374', 4)
        f.block((s * 1.6, 6.3, 1), (1.5, 1.5, 1.9), GOLD if s > 0 else '#3f86c0', 0.18)


def farm(f, c):
    f.block((0, 1.5, 0), (8.5, 3.2, 5.6), '#f3e6cb', 0.03, color2='#d9c49c')
    for x in (-4.1, -1.4, 1.4, 4.1):
        f.block((x, 1.5, 2.84), (0.22, 3.2, 0.12), '#7a5236', 0, vary=0)
    windows(f, 0, 1.7, 2.84, 2, 5.4, 1.5, 1.2, '#fff0c4', '#7a5236', True)
    f.block((0, 1.2, 2.84), (1.8, 2.3, 0.1), '#a87a50', 0)
    f.plate((0, 3.0, 0), [(-5.4, 0), (5.4, 0), (3.2, 2.9), (-3.2, 2.9)], 6.8, '#8f7348', 0.15, color2='#a98c5c')
    f.lathe((0, 5.95, 0), [(0.3, -3.4), (0.3, 3.4)], '#6f5836', 6, turn=(0, 0, 90))


def tea(f, c):
    f.lathe((0, 0, 0), [(0.62, -2.1), (0.8, -1.7), (0.8, 1.7), (0.62, 2.1)], '#6fae3c', 8, turn=(0, 0, 90), color2='#3f6d2c', vary=0.08)


def bamboo(f, c):
    for x, z, h, b in ((0, 0, 9, 0.9), (0.7, 0.3, 7.6, 1.2), (-0.6, 0.4, 8.2, -1.1), (0.1, -0.7, 7, 0.4), (-0.4, -0.5, 6.2, -0.5)):
        f.pipe([(x, -0.2, z), (x + b * 0.15, h * 0.5, z), (x + b, h, z)], [0.1, 0.09, 0.03], '#8fb04c', 4)
        for k in range(3):
            y = h * (0.55 + 0.17 * k)
            f.lathe((x + b * (0.25 + 0.25 * k), y, z), [(0, -0.5), (0.95, 0), (0.5, 0.45), (0, 0.6)], '#9cc455', 5, color2='#5d8a38', squash=0.8, turn=(0, 40 * k, 8), vary=0.12)


def paperlamp(f, c):
    f.pipe([(0, -0.3, 0), (0, 3.3, 0)], 0.06, WOOD, 5)
    f.block((0, 3.2, 0), (0.9, 0.08, 0.08), WOOD, 0)
    f.lathe((0.38, 2.6, 0), [(0.12, -0.42), (0.27, -0.2), (0.27, 0.2), (0.12, 0.42)], '#ffcf6e', 7, shine=True)


TABLE = {
    'gate': (gate, 0, 18), 'arrow-l': (arrow(-1), 0, 3), 'arrow-r': (arrow(1), 0, 3),
    'pine': (tree_round('#5f9a48', '#2f6440', '#8a5d3e', 6.4, 1.5, [(0, 0.62, 0, 1.7), (0.7, 0.74, 0.3, 1.15), (-0.7, 0.78, -0.2, 1.2), (0.05, 0.93, 0, 1.2)]), 0, 8),
    'bush': (bush('#7cab4c', '#4a7a3c', 0.9), 0, 3), 'bush2': (bush('#6f9f4a', '#47753c', 0.8, '#f2a0b8'), 0, 3),
    'rock': (rock('#cfc3ac', '#8f8574', 1.8, 1.7, 1.5), 0, 4), 'house': (house, 0, 12), 'lighthouse': (lighthouse, 0, 22), 'boat': (boat, 0, 10),
    'cedar': (conifer('#4f7d45', '#284a30', '#7c5238', 15, 2.7, 5, bare=0.3), 0, 16), 'cedar2': (conifer('#5a8a4a', '#2d5236', '#7c5238', 11.5, 2.4, 4, bare=0.22), 0, 13),
    'fern': (fern, 0, 2), 'logs': (logs, 0, 4), 'moss': (rock('#8c8f7c', '#5d6353', 1.6, 1.3, 1.4, '#7ea050'), 0, 4), 'lantern': (lantern, 0, 3), 'shrine': (shrine, 0, 7),
    'pillar': (pillar('#d9824c', '#9c4028', 26, 7), 0, 34), 'pillar2': (pillar('#cf7443', '#97402a', 17, 9), 0, 30), 'cactus': (cactus, 0, 4),
    'boulder': (rock('#d58a55', '#97502f', 2.4, 2.2, 2.0), 0, 5), 'boulder2': (rock('#c97a48', '#8f4a2e', 1.4, 1.0, 1.5), 0, 4), 'dry': (dry, 0, 3), 'pump': (pump, 0, 11), 'cabin': (cabin, 0, 10),
    'lamp': (lamp, 0, 8), 'crane': (crane, 0, 44), 'shed': (shed, 0, 24), 'ship': (ship, 0, 76), 'drums': (drums, 0, 2), 'bollard': (bollard, 0, 2),
    **{f'box-{n}{k}': (container(a, b, m), 0, 13) for n, a, b in (('red', '#c4503d', '#d9a53c'), ('blue', '#3a78ad', '#8b95a8'), ('green', '#3f8a68', '#c4503d'), ('sand', '#c9a468', '#3a78ad')) for k, m in (('', 1), ('2', 2))},
    'fir': (conifer('#e8eff7', '#3f6b5c', '#6b4a38', 9.5, 2.5, 4, snow='#f4f8fc', bare=0.12), 0, 11), 'fir2': (conifer('#e8eff7', '#4a7566', '#6b4a38', 6.5, 2.0, 3, snow='#f4f8fc', bare=0.12), 0, 8),
    'crag': (rock('#a7b1c2', '#6a7488', 3.4, 3.6, 3.0, '#f6f9fd'), 0, 9), 'hut': (hut, 0, 12), 'pylon': (pylon, 0, 11),
    'farm': (farm, 0, 12), 'tea': (tea, 0, 5), 'bamboo': (bamboo, 0, 11), 'paperlamp': (paperlamp, 0, 4),
    'maple': (tree_round('#e0843c', '#b3502c', '#6f4a34', 5.6, 1.5, [(0, 0.66, 0, 1.6), (0.75, 0.78, 0.2, 1.1), (-0.7, 0.82, -0.1, 1.15)]), 0, 8),
}
run(TABLE, os.path.join(here, '..', 'assets'))
