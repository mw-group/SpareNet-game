"""The pieces of the town: ground, trees, water, ice, doors, parcels, crates, buttons, gates, clouds.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P town.py -- [name ...] [--look folder]

Writes assets/<name>.glb. Everything is drawn here with a place of the town 2.5 wide and made smaller at the end, so that
one place is 1 unit. y = 0 is the ground.
"""

import math
import os
import sys

import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
from kit import run  # noqa: E402
from sculpt import turn  # noqa: E402

X = 'x'
WOOD, WOOD2, WOOD3 = '#c98f55', '#a56f3c', '#7d4f2b'
STONE, STONE2, PINK, PINK2, GREEN, GREEN2, WHITE = '#a49bbd', '#6a6488', '#ff5d8f', '#d93c70', '#5fd38a', '#38a866', '#fffaf0'
KINDS = {'a': ('#ee4540', '#b82c30'), 'b': ('#2f7be0', '#1f56a8'), 'c': ('#f4b400', '#c98200')}
SIDES = [('#8fd45f', '#7dc64f'), ('#ffd978', '#f6c65a'), ('#ffb3cb', '#fa9dbb'), ('#f1f6ff', '#dbe7fb'), ('#c3a8f2', '#b190ea'), ('#ffa869', '#f59450')]


def rng(seed):
    return np.random.default_rng(seed)


def flat(f, points, y, color, thick=0.05, shine=True):
    """An outline lying on its back at height y; its top is +z."""
    f.plate((0, y, 0), points, thick, color, 0.0, (90, 0, 0), shine=shine, vary=0)


def mark(f, kind, size, y, color):
    """Disc, square, triangle: the kinds differ without colour too."""
    if kind == 'a':
        f.lathe((0, y - 0.02, 0), [(size, 0), (size, 0.04), (0, 0.045)], color, 22, shine=True, vary=0)
    elif kind == 'b':
        f.block((0, y, 0), (size * 1.75, 0.05, size * 1.75), color, 0.012, shine=True, vary=0)
    else:
        flat(f, [(-size * 1.15, -size * 0.8), (size * 1.15, -size * 0.8), (0, size * 1.2)], y, color)


# ── ground ──
def blade(f, x, z, h, lean, color):
    f.pipe([(x, -0.02, z), (x + lean * 0.4, h * 0.6, z), (x + lean, h, z + lean * 0.3)], [0.035, 0.026, 0.006], color, 3)


def ground(side, dark):
    def fn(f, c):
        r = rng(side * 10 + dark)
        col = SIDES[side][dark]
        spot = lambda: (float(r.uniform(-0.95, 0.95)), float(r.uniform(-0.95, 0.95)))  # noqa: E731
        if side == 5:  # paving bricks, laid in a turn
            f.block((0, -0.2, 0), (2.4, 0.3, 2.4), '#d9793e', 0.05, edge=1.05)
            for i, (x, z, w, d) in enumerate([(-0.4, -0.8, 1.56, 0.74), (0.8, -0.4, 0.74, 1.56), (0.4, 0.8, 1.56, 0.74), (-0.8, 0.4, 0.74, 1.56), (0, 0, 0.74, 0.74)]):
                f.block((x, -0.055, z), (w, 0.11, d), [col, '#ffb681', col, '#f08d49', '#ffc394'][i], 0.03, vary=0.05, edge=1.1)
            return
        f.block((0, -0.15, 0), (2.4, 0.3, 2.4), col, 0.07, edge=1.12, vary=0.02)
        if side == 0:
            for _ in range(3):
                x, z = spot()
                for k in range(3):
                    blade(f, x + (k - 1) * 0.07, z, 0.17 + 0.05 * (k == 1), (k - 1) * 0.08, '#5fae3f' if k % 2 else '#73bf4b')
            x, z = spot()
            for k in range(5):
                a = k / 5 * 2 * math.pi
                f.lathe((x + math.sin(a) * 0.06, 0.03, z + math.cos(a) * 0.06), [(0.045, 0), (0.03, 0.025), (0, 0.03)], WHITE, 6)
            f.lathe((x, 0.035, z), [(0.035, 0), (0, 0.04)], '#ffcf3a', 6)
        elif side == 1:  # ripples of the wind, a pebble
            for i in range(3):
                z = -0.7 + i * 0.62 + dark * 0.2
                pts = [(-0.75 + k * 0.3, -0.005, z + 0.09 * math.sin(k * 1.5 + i)) for k in range(6)]
                f.pipe(pts, [0.008, 0.035, 0.045, 0.045, 0.035, 0.008], '#ffe6a0', 5, vary=0)
            x, z = spot()
            f.lathe((x, -0.01, z), [(0.09, 0), (0.08, 0.05), (0, 0.08)], '#d9a95a', 7, smooth=False)
        elif side == 2:  # fallen petals
            for i in range(8):
                x, z = spot()
                a = float(r.uniform(0, 360))
                f.lathe((x, 0.0, z), [(0.075, 0), (0.05, 0.02), (0, 0.025)], '#ffe3ec' if i % 3 else '#ff86ae', 6, turn=(0, a, 0), squash=0.55)
        elif side == 3:  # drifts and glitter
            for i in range(2):
                x, z = spot()
                f.lathe((x * 0.75, -0.02, z * 0.75), [(0.34, 0), (0.24, 0.05), (0, 0.08)], '#ffffff', 10, squash=0.7, turn=(0, 40 * i, 0))
            for i in range(3):
                x, z = spot()
                f.block((x, 0.02, z), (0.07, 0.02, 0.07), '#a9d4ff', 0, turn=(0, 45, 0), shine=True)
        else:  # moss with glowing dots
            for i in range(3):
                x, z = spot()
                f.lathe((x * 0.85, -0.02, z * 0.85), [(0.2, 0), (0.14, 0.05), (0, 0.075)], '#9c78dd', 8)
            for i in range(3):
                x, z = spot()
                f.lathe((x, 0.0, z), [(0.045, 0), (0, 0.04)], '#fff2a6', 6, shine=True)
    return fn


# ── what stands in the way ──
def apple(f, c):
    c.rod((0, 0, 0), (0.04, 0.95, 0), 0.2, 0.15, '#9a6a42', X, 0.1, '#7d5232')
    for a in (0.3, 2.4, 4.4):
        c.rod((0, 0.12, 0), (math.sin(a) * 0.3, -0.02, math.cos(a) * 0.3), 0.1, 0.05, '#8a5c38', X, 0.08)
    for x, y, z, s, col in ((0, 1.45, 0, 0.72, '#3f9f55'), (0.42, 1.25, 0.1, 0.45, '#46a95c'), (-0.42, 1.3, -0.08, 0.47, '#38924c'), (0.05, 1.3, -0.45, 0.42, '#46a95c'), (0.1, 1.95, 0.05, 0.47, '#5dbb6b')):
        c.egg((x, y, z), (s, s * 0.85, s), col, X, 0.08, None, '#2f7f45')
    for x, y, z in ((-0.42, 1.35, -0.48), (0.3, 1.2, -0.72), (0.66, 1.62, -0.2), (-0.12, 1.85, -0.5), (0.5, 1.2, 0.5), (-0.72, 1.6, 0.2)):
        c.egg((x, y, z), (0.115, 0.115, 0.115), '#ff5a4d', X, 0.006)


def cactus(f, c):
    c.rod((0, -0.02, 0), (0, 1.75, 0), 0.33, 0.29, '#3fa36c', X, 0.06, '#2f8558')
    for s, y, h in ((1, 0.85, 1.4), (-1, 1.1, 1.7)):
        c.rod((0.2 * s, y, 0), (0.62 * s, y + 0.04, 0), 0.17, 0.17, '#49b078', X, 0.05)
        c.rod((0.62 * s, y, 0), (0.62 * s, h, 0), 0.18, 0.15, '#4db47b', X, 0.05)
    for i in range(8):  # ribs
        a = i / 8 * 2 * math.pi + 0.2
        c.rod((math.sin(a) * 0.32, 0.05, math.cos(a) * 0.32), (math.sin(a) * 0.27, 1.8, math.cos(a) * 0.27), 0.055, 0.05, '#7ccf98', X, 0.03)
    for i in range(5):
        a = i / 5 * 2 * math.pi
        c.egg((math.sin(a) * 0.14, 2.08, math.cos(a) * 0.14), (0.11, 0.09, 0.11), '#ff6f91', X, 0.02)
    c.egg((0, 2.13, 0), (0.08, 0.08, 0.08), '#ffd75a', X, 0.005)
    c.egg((0.62, 1.6, 0), (0.1, 0.09, 0.1), '#ff6f91', X, 0.01)


def blossom(f, c):
    c.rod((0, 0, 0), (0.1, 0.55, 0), 0.18, 0.14, '#8a5a55', X, 0.08, '#6e4442')
    c.rod((0.1, 0.55, 0), (-0.05, 1.1, 0), 0.14, 0.1, '#8a5a55', X, 0.08)
    c.rod((0.08, 0.6, 0), (0.5, 1.05, 0.1), 0.1, 0.07, '#8a5a55', X, 0.08)
    for x, y, z, s, col in ((0, 1.5, 0, 0.66, '#ff8fb8'), (0.52, 1.22, 0.12, 0.44, '#ffa5c6'), (-0.5, 1.3, -0.1, 0.46, '#fb7eab'), (0.06, 1.35, -0.45, 0.42, '#ffb4cf'), (0.08, 1.98, 0.08, 0.44, '#ffc6db'), (-0.1, 1.35, 0.48, 0.4, '#ff9cc0')):
        c.egg((x, y, z), (s, s * 0.8, s), col, X, 0.05, None, '#ee6c9c')
    r = rng(4)
    for i in range(10):
        a, b = float(r.uniform(2.0, 4.6)), float(r.uniform(-0.1, 0.9))
        c.egg((math.sin(a) * 0.68 * math.cos(b), 1.5 + 0.62 * math.sin(b), math.cos(a) * 0.68 * math.cos(b)), (0.09, 0.09, 0.09), '#fff0f5', X, 0.01)


def fir(f, c):
    c.rod((0, 0, 0), (0, 0.5, 0), 0.17, 0.15, '#7d5a45', X, 0.05)
    for y, q, h in ((0.45, 0.84, 0.75), (0.95, 0.66, 0.7), (1.45, 0.46, 0.68)):
        c.rod((0, y, 0), (0, y + h, 0), q, 0.08, '#3b8f86', X, 0.05, '#2a6f6c')
        for i in range(7):  # snow lies on the tips
            a = i / 7 * 2 * math.pi + y
            c.egg((math.sin(a) * q * 0.86, y + 0.1, math.cos(a) * q * 0.86), (0.2, 0.12, 0.2), '#ffffff', X, 0.06, None, '#d5e6fb')
    c.egg((0, 2.05, 0), (0.2, 0.26, 0.2), '#ffffff', X, 0.08)
    c.egg((0, 0.0, 0), (0.42, 0.1, 0.42), '#ffffff', X, 0.08)


def mushroom(f, c):
    c.rod((0, 0, 0), (0.05, 1.1, 0), 0.27, 0.19, '#fff4e6', X, 0.06, '#e2cfc4')
    c.egg((0.05, 1.22, 0), (0.85, 0.56, 0.85), '#7d4fd0', X, 0.05, None, '#5f36ae')
    c.hole((0.05, 0.78, 0), (0.7, 0.28, 0.7), '#ecd9ff')
    for a, y, s in ((3.1, 1.45, 0.16), (2.2, 1.35, 0.12), (4.1, 1.38, 0.13), (0.4, 1.42, 0.14), (5.3, 1.35, 0.11), (3.7, 1.68, 0.12)):
        q = 0.85 * math.sqrt(max(0, 1 - ((y - 1.22) / 0.56) ** 2))
        c.egg((0.05 + math.sin(a) * q, y, math.cos(a) * q), (s, s * 0.8, s), '#fff6ff', X, 0.01)
    c.rod((0.55, 0, -0.45), (0.58, 0.36, -0.46), 0.1, 0.08, '#fff4e6', X, 0.03)
    c.egg((0.58, 0.42, -0.46), (0.27, 0.18, 0.27), '#b07ff0', X, 0.02)
    c.rod((-0.5, 0, 0.4), (-0.52, 0.26, 0.4), 0.08, 0.06, '#fff4e6', X, 0.03)
    c.egg((-0.52, 0.32, 0.4), (0.21, 0.14, 0.21), '#9c68e2', X, 0.02)


def house(f, c):
    f.block((0, 0.07, 0), (1.72, 0.14, 1.6), '#a08a86', 0.03)
    f.block((0, 0.6, 0), (1.5, 1.05, 1.36), '#fff1dc', 0.03, color2='#e8d0b2')
    f.plate((0, 1.12, 0), [(-0.75, 0), (0.75, 0), (0, 0.72)], 1.34, '#fff1dc', 0.0)
    for s in (-1, 1):
        for x in (-1, 1):
            f.block((x * 0.74, 0.6, s * 0.67), (0.12, 1.1, 0.12), WOOD3, 0.015)
        for k in range(3):
            f.block((s * (0.8 - k * 0.29), 1.18 + k * 0.265, 0), (0.44, 0.09, 1.66 + 0.04 * (k % 2)), ['#b9463c', '#cb5347', '#a83c35'][k], 0.025, turn=(0, 0, -s * 42), vary=0.08)
    f.block((0, 1.93, 0), (0.18, 0.12, 1.72), '#8e2f2c', 0.03)
    f.block((0.42, 1.85, 0.36), (0.24, 0.62, 0.24), '#a08a86', 0.02)
    f.block((0.42, 2.17, 0.36), (0.32, 0.08, 0.32), '#7f6c6a', 0.015)
    for z in (-1, 1):
        f.block((0.02, 0.42, z * 0.69), (0.42, 0.7, 0.06), '#7a4b2a', 0.02)
        f.lathe((0.14, 0.42, z * 0.73), [(0.035, -0.03), (0.035, 0.03)], '#ffd257', 6)
        for x in (-0.5, 0.52):
            f.block((x, 0.7, z * 0.69), (0.34, 0.38, 0.05), WOOD3, 0.01)
            f.block((x, 0.7, z * 0.705), (0.25, 0.29, 0.05), '#ffe28a', 0.0, shine=True)
    for x in (-1, 1):
        f.block((x * 0.755, 0.72, 0), (0.05, 0.42, 0.44), WOOD3, 0.01)
        f.block((x * 0.77, 0.72, 0), (0.05, 0.32, 0.34), '#ffe28a', 0.0, shine=True)
    for i in range(4):
        f.lathe((-0.66 + (i % 2) * 0.3, 0.1, -0.78), [(0.12, 0), (0.13, 0.08), (0, 0.18)], ['#5fae50', '#ff6f91'][i % 2], 7)


# ── ground that does something ──
def water(f, c):
    for s in (-1, 1):  # a stone rim
        for i in range(3):
            f.block((s * 1.08, -0.03, -0.76 + i * 0.76), (0.25, 0.22, 0.72), ['#c9b79d', '#b9a68c', '#d6c6ad'][i], 0.05, vary=0.08)
            f.block((-0.76 + i * 0.76 if i != 1 else 0, -0.03, s * 1.08), (0.72, 0.22, 0.25), ['#b9a68c', '#d6c6ad', '#c9b79d'][i], 0.05, vary=0.08)
    f.block((0, -0.22, 0), (2.36, 0.2, 2.36), '#8d7c66', 0.02)
    f.block((0, -0.1, 0), (1.95, 0.08, 1.95), '#1f7fd6', 0.0, shine=True, vary=0)
    f.block((0, -0.085, 0), (1.5, 0.08, 1.5), '#2f93e6', 0.0, shine=True, vary=0)
    for x, z, l in ((-0.4, 0.4, 0.7), (0.45, -0.3, 0.6), (0.0, 0.02, 0.36), (-0.5, -0.55, 0.34)):
        f.pipe([(x - l / 2, -0.03, z), (x, -0.03, z + 0.07), (x + l / 2, -0.03, z)], [0.012, 0.035, 0.012], '#b9e6ff', 4, shine=True, vary=0)
    for x, z, a in ((0.55, 0.52, 20), (0.2, 0.72, 200)):  # leaves of a water lily
        f.lathe((x, -0.045, z), [(0.2, 0), (0.18, 0.025), (0, 0.02)], '#58bf6a', 10, turn=(0, a, 0), part=310)
    f.lathe((0.56, -0.01, 0.5), [(0.05, 0), (0.09, 0.07), (0, 0.09)], '#ffb7d5', 7)


def ice(f, c):
    f.block((0, -0.13, 0), (2.42, 0.27, 2.42), '#7fdcf5', 0.06, color2='#4fb7dd', edge=1.15, vary=0)
    f.block((0, -0.015, 0), (2.14, 0.04, 2.14), '#a5ecfb', 0.0, shine=True, vary=0)
    for x, l in ((-0.5, 1.0), (-0.28, 0.5), (0.42, 0.66), (0.6, 1.1)):
        f.block((x, 0.007, x * 0.4), (0.07, 0.012, l), '#f4feff', 0.0, turn=(0, 38, 0), shine=True, vary=0)
    for pts in ([(-0.9, 0.7), (-0.5, 0.62), (-0.3, 0.85)], [(0.35, -0.95), (0.42, -0.6), (0.75, -0.5)]):
        f.pipe([(x, 0.008, z) for x, z in pts], 0.012, '#dff9ff', 3, shine=True, vary=0)


def pad(f, c):
    f.lathe((0, -0.04, 0), [(1.02, 0), (1.0, 0.09), (0.86, 0.12), (0.84, 0.05), (0, 0.05)], STONE2, 24, color2='#4f4a69')
    for i in range(8):
        a = i / 8 * 2 * math.pi
        f.lathe((math.sin(a) * 0.93, 0.06, math.cos(a) * 0.93), [(0.045, 0), (0, 0.035)], '#ffd257', 6)


def posts(f, c):
    for x in (-1, 1):
        for z in (-1, 1):
            f.block((x * 1.02, 0.06, z * 1.02), (0.3, 0.14, 0.3), STONE2, 0.03)
            f.pipe([(x * 1.02, 0.1, z * 1.02), (x * 1.02, 1.5, z * 1.02)], 0.1, STONE2, 8, color2='#4f4a69')
            f.lathe((x * 1.02, 1.48, z * 1.02), [(0.12, 0), (0.16, 0.06), (0.12, 0.17), (0, 0.22)], '#ffd257', 9)


def door(kind):
    def fn(f, c):
        col, low = KINDS[kind]
        f.block((0, 0.01, 0), (2.02, 0.07, 2.02), WHITE, 0.025, vary=0)
        f.block((0, 0.035, 0), (1.78, 0.06, 1.78), col, 0.02, shine=True, vary=0)
        for s in (-1, 1):  # a fringe
            for i in range(9):
                f.block((-0.84 + i * 0.21, 0.0, s * 1.05), (0.1, 0.04, 0.12), WHITE, 0.0, vary=0)
        mark(f, kind, 0.5, 0.078, '#ffffff')
        # A balloon on a string shows the place from over the horizon.
        x = z = 1.05
        f.lathe((x, 0, z), [(0.15, 0), (0.13, 0.16), (0.05, 0.22)], WHITE, 9)
        f.pipe([(x, 0.2, z), (x + 0.04, 1.2, z), (x, 2.62, z)], 0.028, WHITE, 4, shine=True)
        f.lathe((x, 2.6, z), [(0.08, 0), (0.03, 0.07), (0.2, 0.2), (0.42, 0.46), (0.5, 0.75), (0.44, 1.02), (0.26, 1.2), (0, 1.26)], col, 16, color2=low)
        f.lathe((x - 0.24, 3.52, z - 0.32), [(0.09, 0), (0.05, 0.03), (0, 0.035)], WHITE, 8, turn=(-60, 36, 0), shine=True, squash=0.7)
    return fn


# ── what is pushed ──
def parcel(kind, home):
    def fn(f, c):
        col, low = KINDS[kind]
        paper = '#ffe08a' if home else '#dca766'
        f.block((0, 0.68, 0), (1.56, 1.32, 1.56), paper, 0.1, color2='#f3b955' if home else '#b98148', vary=0.02)
        f.block((0, 0.68, 0), (0.36, 1.345, 1.585), col, 0.1, color2=low, vary=0.02)
        f.block((0, 0.68, 0), (1.585, 1.345, 0.36), col, 0.1, color2=low, vary=0.02)
        f.lathe((0, 1.33, 0), [(0.66, 0), (0.66, 0.05), (0.6, 0.075), (0, 0.075)], WHITE, 24, vary=0)
        mark(f, kind, 0.39, 1.42, col)
        if home:
            for s in (-1, 1):
                f.hoop((s * 0.27, 1.62, 0.42), 0.17, 0.075, col, (0, 0, 0), 12, 6)
            f.lathe((0, 1.55, 0.42), [(0.1, 0), (0.12, 0.08), (0, 0.17)], low, 8)
    return fn


def crate(f, c):
    f.block((0, 0.66, 0), (1.5, 1.2, 1.5), WOOD3, 0.02)
    tones = [WOOD, '#d79f66', '#bd8149']
    for i in range(4):
        q = -0.585 + i * 0.39
        f.block((0, 1.31, q), (1.68, 0.1, 0.36), tones[i % 3], 0.025)
        for s in (-1, 1):
            f.block((q, 0.66, s * 0.78), (0.36, 1.1, 0.08), tones[(i + 1) % 3], 0.02)
            f.block((s * 0.78, 0.66, q), (0.08, 1.1, 0.36), tones[(i + 2) % 3], 0.02)
    for s in (-1, 1):
        for y in (0.13, 1.19):
            f.block((0, y, s * 0.83), (1.76, 0.2, 0.1), WOOD2, 0.025)
            f.block((s * 0.83, y, 0), (0.1, 0.2, 1.76), WOOD2, 0.025)
        f.block((0, 0.66, s * 0.845), (0.2, 1.36, 0.07), WOOD2, 0.02, turn=(0, 0, 50))
        f.block((s * 0.845, 0.66, 0), (0.07, 1.36, 0.2), WOOD2, 0.02, turn=(50, 0, 0))
        for t in (-1, 1):
            f.lathe((s * 0.76, 1.35, t * 0.6), [(0.05, 0), (0.03, 0.03), (0, 0.035)], '#e8d9b8', 6)


def bridge(f, c):
    for i in range(5):
        f.block((0, 0.03, -0.92 + i * 0.46), (2.2, 0.17, 0.42), [WOOD, '#d79f66', '#bd8149'][i % 3], 0.04, turn=(0, [1.5, -1, 0, 1, -1.5][i], 0), vary=0.08)
    for s in (-1, 1):
        f.pipe([(s * 0.8, 0.13, -1.12 + k * 0.45) for k in range(6)], 0.06, '#efdcae', 6)


def button(on):
    def fn(f, c):
        a, b = (GREEN, GREEN2) if on else (PINK, PINK2)
        h = 0.1 if on else 0.3
        f.lathe((0, 0.0, 0), [(0.76, 0), (0.75, h * 0.7), (0.66, h), (0.5, h + 0.015), (0, h + 0.02)], a, 24, color2=b)
        # A foot, pressed or not.
        f.lathe((0, h - 0.005, 0.08), [(0.24, 0), (0.23, 0.05), (0, 0.055)], WHITE, 14, shine=True, squash=1.25)
        for i in range(4):
            f.lathe((-0.21 + i * 0.14, h - 0.005, 0.44 - abs(i - 1.4) * 0.05), [(0.062, 0), (0.055, 0.05), (0, 0.055)], WHITE, 8, shine=True)
    return fn


def gate(is_open):
    def fn(f, c):
        for s in (-1, 1):
            for i in range(4):
                q = -0.66 + i * 0.44
                for x, z in ((q, s * 0.66), (s * 0.66, q)):
                    if is_open:
                        f.lathe((x, -0.02, z), [(0.11, 0), (0.1, 0.05), (0, 0.075)], GREEN, 8)
                    else:
                        f.pipe([(x, 0, z), (x, 1.28, z)], 0.075, PINK, 7, color2=PINK2)
            if not is_open:
                for y in (0.32, 1.26):
                    f.block((0, y, s * 0.66), (1.52, 0.12, 0.12), '#ff86ab', 0.025)
                    f.block((s * 0.66, y, 0), (0.12, 0.12, 1.52), '#ff86ab', 0.025)
        if not is_open:
            for i in range(3):
                f.block((0, 1.32, -0.44 + i * 0.44), (1.5, 0.08, 0.1), PINK, 0.02)
            # A lock on the front and on top.
            f.block((0, 0.82, -0.76), (0.42, 0.36, 0.14), '#ffd257', 0.04)
            f.hoop((0, 1.03, -0.76), 0.14, 0.04, '#d9d3ea', (90, 0, 0), 10, 5)
            f.block((0, 1.39, 0), (0.46, 0.1, 0.46), '#ffd257', 0.04)
            f.lathe((0, 1.43, 0.04), [(0.08, 0), (0, 0.02)], '#5a3b20', 8)
            f.block((0, 1.44, -0.08), (0.06, 0.02, 0.16), '#5a3b20', 0)
    return fn


def cloud(f, c):
    for x, y, z, s in ((0, 0.1, 0, 0.72), (0.72, -0.08, 0.05, 0.54), (-0.72, -0.1, 0.1, 0.5), (0.32, 0.34, -0.1, 0.46), (-0.34, 0.26, 0.12, 0.44), (1.18, -0.24, 0, 0.32), (-1.14, -0.24, 0, 0.3), (0.1, -0.12, -0.45, 0.45)):
        c.egg((x, y, z), (s, s * 0.82, s * 0.85), '#ffffff', X, 0.12, None, '#e6f0ff')


ALL = {f'ground{s}{d}': (ground(s, d), 0, 3.6) for s in range(6) for d in range(2)}
for i, (fn, faces) in enumerate(((apple, 760), (cactus, 760), (blossom, 760), (fir, 820), (mushroom, 640), (house, 0))):
    ALL[f'tree{i}'] = (fn, faces, 3)
ALL.update({'water': (water, 0, 3.6), 'ice': (ice, 0, 3.6), 'pad': (pad, 0, 3.2), 'posts': (posts, 0, 4)})
for k in KINDS:
    ALL['door-' + k] = (door(k), 0, 5)
    ALL['parcel-' + k] = (parcel(k, False), 0, 3)
    ALL['home-' + k] = (parcel(k, True), 0, 3)
ALL.update({'crate': (crate, 0, 3), 'bridge': (bridge, 0, 3.6), 'button': (button(False), 0, 2.6), 'buttonOn': (button(True), 0, 2.6), 'gate': (gate(False), 0, 3), 'gateOpen': (gate(True), 0, 3)})
if __name__ == '__main__':
    out = os.path.join(here, '..', 'assets')
    run(ALL, out, 0.4, view=205, high=7)
    run({'cloud': (cloud, 900, 3.6, dict(soft=True, noise=0, shade=0.35))}, out, 1.0)
