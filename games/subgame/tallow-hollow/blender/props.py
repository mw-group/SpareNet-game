"""Doors, lamps, furniture and the things that lie about. Every piece stands on a cell of two metres.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P props.py -- [name ...] [--look folder]

Writes assets/p-<name>.glb. No bones and no motions: the game turns doors on their hinge and lets things float.
"""

import math
import os
import sys

import bpy

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import sculpt as S  # noqa: E402
from forge import Forge, count  # noqa: E402
from sculpt import Clay, bake, picture, save  # noqa: E402

OAK, OAK2, PINE, PINE2 = '#8c5a34', '#56341f', '#a9763f', '#6f4825'
BRASS, BRASS2, STEEL, STEEL2, IRON = '#d3a048', '#8f6428', '#8490a0', '#565f6d', '#3b3d49'
STONE, STONE2, SLATE, SLATE2 = '#8b849a', '#5b5570', '#6f7888', '#474e5e'
WAX, WAX2, CREAM, FIRE = '#e2cb96', '#b38c52', '#f3e3bc', '#ffc45a'
RED, GREEN, BLUE = '#a83f38', '#4b7355', '#45617f'
F = (90, 0, 0)


def drips(c, y, r, n, color=CREAM, long=0.3, thick=0.03, seed=0, at=(0, 0)):
    """Wax that ran down over an edge."""
    for i in range(n):
        a = i / n * 2 * math.pi + seed
        l = long * (0.45 + 0.55 * abs(math.sin(i * 2.7 + seed)))
        x, z = at[0] + math.sin(a) * r, at[1] + math.cos(a) * r
        c.rod((x, y, z), (x * 1.0 + math.sin(a) * thick * 0.3, y - l, z + math.cos(a) * thick * 0.3), thick * 0.8, thick, color, 'x', thick, WAX2)


def candle(c, f, x, y, z, h, r=0.05, lit=True):
    """A candle with a melted rim, its flame and a small puddle."""
    c.rod((x, y + r, z), (x, y + h - r, z), r * 1.05, r, CREAM, 'x', 0.02, WAX)
    c.egg((x, y + 0.006, z), (r * 2.1, 0.016, r * 1.9), WAX, 'x', 0.03)
    for i, a in enumerate((0.4, 2.3, 4.4)):
        l = h * (0.35 + 0.2 * i)
        c.rod((x + math.sin(a) * r * 0.9, y + h - r * 0.6, z + math.cos(a) * r * 0.9), (x + math.sin(a) * r * 1.15, y + h - l, z + math.cos(a) * r * 1.15), r * 0.3, r * 0.34, CREAM, 'x', 0.012, WAX)
    if lit:
        flame(f, x, y + h + 0.012, z)


def flame(f, x, y, z, k=1.0):
    f.lathe((x, y, z), [(0, 0), (0.017 * k, 0.018 * k), (0.019 * k, 0.034 * k), (0.01 * k, 0.07 * k), (0, 0.105 * k)], '#fff0b0', 8, color2='#ff9a3a', shine=True)


def rivets(f, points, r=0.012, color=STEEL, turn=F):
    for p in points:
        f.lathe(p, [(r, 0), (r * 0.75, r * 0.6), (0, r * 0.85)], color, 6, turn, vary=0)


# ── doors: the hinge is at x -1, the leaf stands from y 0 to 3.1 ──
def door_wood(f, c):
    for i in range(7):
        f.block((-0.84 + i * 0.28, 1.55, 0), (0.27, 3.06, 0.075), ['#7d4526', '#8c5230', '#74401f', '#85492a'][i % 4], 0.012, color2='#4a2715', vary=0.1)
    for s in (-1, 1):
        for y in (0.55, 2.5):
            f.plate((0, y, 0.044 * s), [(-0.97, -0.055), (0.6, -0.05), (0.72, -0.1), (0.86, 0), (0.72, 0.1), (0.6, 0.05), (-0.97, 0.055)], 0.02, IRON, 0.005)
            rivets(f, [(x, y, 0.053 * s) for x in (-0.84, -0.5, -0.15, 0.2, 0.52)], 0.018, STEEL2, (90 * s, 0, 0))
        f.block((0.76, 1.42, 0.044 * s), (0.11, 0.34, 0.018), BRASS, 0.02, color2=BRASS2)
        f.pipe([(0.76, 1.5, 0.05 * s), (0.76, 1.5, 0.11 * s), (0.7, 1.505, 0.125 * s), (0.56, 1.49, 0.12 * s)], [0.02, 0.018, 0.018, 0.013], BRASS, 7)
        f.lathe((0.76, 1.34, 0.053 * s), [(0.022, 0), (0.02, 0.004), (0, 0.004)], '#1a1015', 8, (90 * s, 0, 0))


def door_iron(f, c):
    f.block((0, 1.55, 0), (1.94, 3.06, 0.06), '#5f7288', 0.01, color2='#36404f')
    for s in (-1, 1):
        for y in (0.12, 0.82, 1.55, 2.28, 2.98):
            f.block((0, y, 0.04 * s), (1.94, 0.13, 0.03), STEEL2, 0.01)
        for x in (-0.9, 0.9):
            f.block((x, 1.55, 0.043 * s), (0.13, 3.06, 0.03), STEEL2, 0.01)
        rivets(f, [(x, y, 0.057 * s) for y in (0.12, 0.82, 2.28, 2.98) for x in (-0.9, -0.45, 0, 0.45, 0.9)], 0.022, STEEL, (90 * s, 0, 0))
        f.lathe((0.62, 1.55, 0.05 * s), [(0.13, 0), (0.13, 0.02), (0.1, 0.035), (0.05, 0.05), (0, 0.055)], IRON, 14, (90 * s, 0, 0))
        f.hoop((0.62, 1.42, 0.11 * s), 0.12, 0.02, BRASS2, F, 14, 6)


def door_gate(f, c):
    for x in (-0.95, 0.95):
        f.pipe([(x, 0.02, 0), (x, 2.75, 0)], 0.055, '#55566a', 8)
        f.lathe((x, 2.75, 0), [(0.05, 0), (0.07, 0.03), (0.04, 0.07), (0.055, 0.13), (0.03, 0.22), (0, 0.32)], IRON, 8)
    for y in (0.16, 2.3):
        f.block((0, y, 0), (1.9, 0.08, 0.06), '#55566a', 0.01)
    f.pipe([(-0.95 + 1.9 * i / 12, 2.55 + 0.42 * math.sin(math.pi * i / 12), 0) for i in range(13)], 0.036, '#55566a', 6)
    for i in range(7):
        x = -0.72 + i * 0.24
        top = 2.55 + 0.42 * math.sin(math.pi * (x + 0.95) / 1.9)
        f.pipe([(x, 0.05, 0), (x, top + 0.02, 0)], 0.028, '#5f6076', 6)
        f.lathe((x, top + 0.02, 0), [(0.02, 0), (0.04, 0.05), (0, 0.17)], BRASS2, 6)
    for s in (-1, 1):
        for y, r in ((1.3, 0.17), (0.75, 0.13), (1.85, 0.13)):
            f.pipe([(0.32 * s + math.sin(a) * (r * (1 - k / 22)) * s, y + math.cos(a) * r * (1 - k / 22), 0.03) for k, a in ((k, k * 0.5) for k in range(15))], 0.018, '#6a6b82', 5)
    f.hoop((0, 1.3, 0.03), 0.2, 0.02, BRASS, F, 18, 6)
    f.lathe((0, 1.18, 0.03), [(0.1, 0), (0.1, 0.02), (0.045, 0.03), (0.045, 0.2), (0.04, 0.21)], BRASS, 10)
    flame(f, 0, 1.4, 0.03, 0.9)
    f.block((0.86, 1.3, 0), (0.17, 0.3, 0.09), BRASS2, 0.015)


def door_wax(f, c):
    """Not a leaf: the doorway is choked with wax that melts away."""
    c.box((0, 1.5, 0), (0.93, 1.5, 0.1), WAX, 'x', 0.08, 0.1, None, WAX2)
    for i in range(19):
        x = -0.9 + (i * 0.37) % 1.8
        y, l, r = 3.0 - (i * 0.53) % 1.5, 0.5 + (i * 0.31) % 0.9, 0.06 + (i * 0.017) % 0.05
        for s in (-1, 1):
            c.rod((x * (1 if s > 0 else -0.93), y, 0.1 * s), (x * (1 if s > 0 else -0.93), y - l, 0.13 * s), r * 0.75, r, CREAM, 'x', 0.05, WAX)
    for i in range(9):
        c.egg((-0.88 + i * 0.22, 0.06, 0), (0.22, 0.1 + 0.05 * (i % 3), 0.34 + 0.08 * (i % 2)), WAX, 'x', 0.1)


# ── lamps ──
def lantern(f, c):
    f.pipe([(0, 3.4, 0), (0, 3.02, 0)], 0.012, IRON, 5)
    f.hoop((0, 2.99, 0), 0.035, 0.009, BRASS, F, 10, 5)
    f.lathe((0, 2.8, 0), [(0.2, 0), (0.19, 0.02), (0.09, 0.09), (0.05, 0.14), (0.03, 0.155), (0, 0.16)], IRON, 6, smooth=False)
    f.lathe((0, 2.44, 0), [(0.0, -0.02), (0.1, 0), (0.17, 0.02), (0.17, 0.045), (0.14, 0.055)], IRON, 6, smooth=False)
    for i in range(6):
        a = i / 6 * 2 * math.pi
        f.pipe([(math.sin(a) * 0.145, 2.49, math.cos(a) * 0.145), (math.sin(a) * 0.17, 2.81, math.cos(a) * 0.17)], 0.0095, IRON, 5)
    f.lathe((0, 2.495, 0), [(0.125, 0), (0.15, 0.305)], '#ffe2a0', 6, color2='#ffb04a', shine=True, smooth=False)


def lamppost(f, c):
    x = z = 0.8
    f.lathe((x, 0, z), [(0.2, 0), (0.2, 0.1), (0.15, 0.14), (0.13, 0.4), (0.09, 0.5), (0.07, 0.56), (0.06, 1.5), (0.085, 1.54), (0.085, 1.6), (0.05, 1.64), (0.04, 2.7), (0.09, 2.78), (0.1, 2.82)], IRON, 10)
    f.pipe([(x - 0.24, 2.5, z), (x + 0.24, 2.5, z)], 0.018, IRON, 6)
    for s in (-1, 1):
        f.lathe((x + 0.26 * s, 2.5, z), [(0, -0.035), (0.032, 0), (0, 0.035)], BRASS2, 8)
    f.lathe((x, 2.82, z), [(0.13, 0), (0.2, 0.44)], '#fff0c4', 6, color2='#ffb650', shine=True, smooth=False)
    for i in range(6):
        a = i / 6 * 2 * math.pi
        f.pipe([(x + math.sin(a) * 0.138, 2.82, z + math.cos(a) * 0.138), (x + math.sin(a) * 0.21, 3.27, z + math.cos(a) * 0.21)], 0.012, IRON, 5)
    f.lathe((x, 3.26, z), [(0.25, 0), (0.25, 0.03), (0.13, 0.13), (0.09, 0.2), (0.05, 0.22), (0.03, 0.3), (0, 0.38)], IRON, 6, smooth=False)


def candles(f, c):
    for x, z, h, r in ((0.7, 0.7, 0.4, 0.06), (0.5, 0.78, 0.22, 0.055), (0.83, 0.5, 0.3, 0.055), (0.6, 0.53, 0.14, 0.05), (0.84, 0.84, 0.18, 0.045)):
        candle(c, f, x, 0, z, h, r)
    c.egg((0.68, 0.005, 0.66), (0.32, 0.03, 0.28), WAX, 'x', 0.05)


# ── furniture ──
def crate(f, c):
    for y in (0.14, 0.4, 0.67, 0.94):
        for t in (0, 90):
            f.block((0, y, 0), (1.26, 0.245, 1.3) if t == 0 else (1.3, 0.24, 1.26), PINE, 0.015, color2=PINE2, vary=0.12, rough=0.006)
    for i in range(5):
        f.block((-0.52 + i * 0.26, 1.075, 0), (0.245, 0.05, 1.32), PINE, 0.01, vary=0.14, rough=0.006)
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.block((0.64 * sx, 0.55, 0.64 * sz), (0.15, 1.1, 0.15), OAK, 0.02, color2=OAK2)
    for s in (-1, 1):
        f.block((0, 0.55, 0.665 * s), (0.13, 1.38, 0.04), OAK, 0.012, (0, 0, 49 * s))
        f.block((0.665 * s, 0.55, 0), (0.04, 1.38, 0.13), OAK, 0.012, (49 * s, 0, 0))
        for y in (0.08, 1.03):
            f.block((0, y, 0.66 * s), (1.2, 0.13, 0.05), OAK, 0.012, color2=OAK2)
            f.block((0.66 * s, y, 0), (0.05, 0.13, 1.2), OAK, 0.012, color2=OAK2)


def barrel(f, c):
    n = 14
    for i in range(n):
        a = 360 * i / n
        r = lambda y: 0.44 + 0.115 * math.sin(math.pi * (y / 1.06 * 0.86 + 0.07))  # noqa: E731
        bm = [(r(y), y) for y in (0, 0.27, 0.53, 0.8, 1.06)]
        f.lathe((0, 0, 0), bm, [OAK, '#7c4e2c', '#96633b'][i % 3], 1, (0, a, 0), OAK2, smooth=False, vary=0.1, part=360 / n - 1.5)
    f.lathe((0, 0.02, 0), [(0.43, 0), (0.45, 0.02), (0.53, 0.5), (0.45, 0.96), (0.4, 0.965)], '#2c1a10', 14)
    for y, r in ((0.12, 0.487), (0.36, 0.545), (0.7, 0.545), (0.94, 0.487)):
        f.lathe((0, y - 0.03, 0), [(r, 0), (r + 0.017, 0.004), (r + 0.017, 0.056), (r, 0.06)], STEEL2, 18)
    for i in range(4):
        f.block((-0.3 + i * 0.2, 0.99, 0), (0.19, 0.03, [0.52, 0.82, 0.82, 0.52][i]), PINE2, 0.006, vary=0.14)


def counter(f, c):
    f.block((0, 0.5, 0), (2.0, 0.96, 0.98), OAK2, 0.0)
    for s in (-1, 1):
        for x in (-0.66, 0, 0.66):
            f.block((x, 0.53, 0.5 * s), (0.56, 0.72, 0.05), OAK, 0.03, color2=OAK2, vary=0.08)
            f.block((x, 0.53, 0.525 * s), (0.36, 0.5, 0.03), '#9c6a3e', 0.03, vary=0.08)
        f.block((0, 0.06, 0.53 * s), (2.0, 0.12, 0.06), OAK2, 0.015)
        f.block((0, 0.95, 0.53 * s), (2.0, 0.07, 0.06), PINE2, 0.02)
    f.block((0, 1.05, 0), (2.0, 0.09, 1.3), PINE, 0.03, color2=PINE2)


def bench(f, c):
    for z in (-0.42, -0.2, 0.02):
        f.block((0, 0.47, z), (1.84, 0.055, 0.2), PINE, 0.014, vary=0.14)
    for y in (0.68, 0.88):
        f.block((0, y, -0.55 - (y - 0.68) * 0.25), (1.84, 0.16, 0.05), PINE, 0.014, (-12, 0, 0), vary=0.14)
    for s in (-1, 1):
        x = 0.78 * s
        f.pipe([(x, 0.02, 0.12), (x, 0.3, 0.06), (x, 0.44, 0.1), (x, 0.44, -0.46), (x, 0.66, -0.57), (x, 1.0, -0.66)], 0.03, IRON, 6)
        f.pipe([(x, 0.02, -0.62), (x, 0.24, -0.46), (x, 0.44, -0.46)], 0.03, IRON, 6)
        f.pipe([(x, 0.44, 0.08), (x, 0.66, 0.1), (x, 0.7, 0.0), (x, 0.7, -0.55)], 0.024, IRON, 6)


def table(f, c):
    for i in range(5):
        f.block((0, 0.86, -0.44 + i * 0.22), (1.62, 0.065, 0.212), PINE, 0.012, vary=0.14, rough=0.004)
    f.block((0, 0.775, 0), (1.42, 0.1, 0.92), OAK2, 0.01)
    for x in (-0.66, 0.66):
        for z in (-0.41, 0.41):
            f.lathe((x, 0, z), [(0.04, 0), (0.055, 0.04), (0.035, 0.1), (0.06, 0.32), (0.066, 0.45), (0.04, 0.56), (0.062, 0.6), (0.062, 0.8)], OAK, 8, color2=OAK2)
        f.block((x, 0.17, 0), (0.05, 0.06, 0.8), OAK2, 0.01)
    f.block((0, 0.17, 0), (1.3, 0.06, 0.06), OAK2, 0.01)
    # Books, a sheet and a candle.
    f.block((0.36, 0.92, 0.1), (0.32, 0.055, 0.23), RED, 0.012, (0, 14, 0))
    f.block((0.37, 0.972, 0.1), (0.28, 0.048, 0.2), BLUE, 0.012, (0, -9, 0))
    f.block((-0.05, 0.897, 0.2), (0.24, 0.006, 0.32), '#d9caa2', 0, (0, 24, 0))
    f.lathe((-0.42, 0.892, -0.05), [(0.1, 0), (0.105, 0.015), (0.05, 0.02), (0.04, 0.035)], BRASS, 10)
    candle(c, f, -0.42, 0.91, -0.05, 0.17, 0.034)


def shelf(f, c):
    for x in (-0.93, 0.93):
        f.block((x, 1.2, 0), (0.07, 2.4, 0.72), OAK, 0.015, color2=OAK2)
    f.block((0, 1.2, 0), (1.8, 2.36, 0.04), '#3c2415', 0)
    f.block((0, 2.42, 0), (2.0, 0.08, 0.8), OAK, 0.025)
    f.block((0, 0.06, 0), (1.94, 0.12, 0.74), OAK2, 0.015)
    r = f.rng
    for y in (0.14, 0.72, 1.3, 1.88):
        f.block((0, y, 0), (1.82, 0.045, 0.68), PINE, 0.01, vary=0.1)
        for s in (-1, 1):
            x = -0.84
            while x < 0.76:
                pick = r.integers(0, 5)
                if pick == 0:
                    h = r.uniform(0.16, 0.26)
                    f.lathe((x + 0.07, y + 0.022, 0.18 * s), [(0.05, 0), (0.062, 0.02), (0.062, h * 0.62), (0.03, h * 0.8), (0.03, h), (0.036, h + 0.01), (0, h + 0.012)], ['#5b8a7c', '#8a6a3a', '#6b4a78'][r.integers(0, 3)], 6)
                    x += 0.17
                elif pick == 1:
                    h = r.uniform(0.18, 0.34)
                    f.lathe((x + 0.05, y + 0.022, 0.2 * s), [(0.036, 0), (0.034, h), (0, h + 0.012)], CREAM, 6, color2=WAX2)
                    x += 0.1
                elif pick == 2:
                    f.block((x + 0.13, y + 0.11, 0.18 * s), (0.24, 0.17, 0.2), ['#8a5f32', '#6b5a4a'][r.integers(0, 2)], 0)
                    x += 0.28
                else:
                    for _ in range(r.integers(2, 5)):
                        h, w = r.uniform(0.24, 0.36), r.uniform(0.04, 0.065)
                        f.block((x + w / 2, y + 0.022 + h / 2, 0.19 * s), (w * 0.94, h, 0.22), [RED, GREEN, BLUE, '#8a6a3a', '#5a3d5e'][r.integers(0, 5)], 0)
                        x += w
                    x += 0.03
                x += r.uniform(0, 0.1)


def pillar(f, c):
    H = 3.4
    f.block((0, 0.14, 0), (1.3, 0.28, 1.3), STONE2, 0.05)
    f.block((0, 0.38, 0), (1.12, 0.22, 1.12), STONE, 0.07)
    f.lathe((0, 0.48, 0), [(0.54, 0), (0.56, 0.05), (0.5, 0.1), (0.45, 0.14), (0.43, 1.2), (0.41, H - 1.12), (0.45, H - 1.08), (0.48, H - 1.02), (0.45, H - 0.97), (0.5, H - 0.88)], STONE, 12, color2='#7a7389')
    f.lathe((0, H - 0.4, 0), [(0.48, 0), (0.62, 0.17)], STONE, 8, smooth=False)
    f.block((0, H - 0.12, 0), (1.26, 0.24, 1.26), STONE2, 0.05)
    # Candle ledge with old wax.
    drips(c, H - 0.22, 0.6, 9, WAX, 0.5, 0.04, 0.4)


def vat(f, c):
    """Hot wax in an iron basin; four of them stand together, so the sides are straight."""
    f.block((0, 0.7, 0), (1.94, 1.4, 1.94), '#5d5560', 0.02, color2='#2f2a33')
    for y in (0.2, 0.75, 1.3):
        f.block((0, y, 0), (2.0, 0.1, 2.0), STEEL2, 0.02)
    for s in (-1, 1):
        for x in (-0.6, 0, 0.6):
            f.block((x, 0.7, 0.985 * s), (0.09, 1.3, 0.05), STEEL2, 0.012)
            f.block((0.985 * s, 0.7, x), (0.05, 1.3, 0.09), STEEL2, 0.012)
    f.lathe((0, 1.4, 0), [(1.26, 0), (0.7, 0.02), (0, 0.025)], '#ffd980', 4, (0, 45, 0), color2='#ffab3c', shine=True, smooth=False)
    for i, (x, z) in enumerate(((-0.4, 0.3), (0.35, -0.2), (0.1, 0.55))):
        f.lathe((x, 1.418, z), [(0.13, 0), (0.1, 0.03), (0, 0.045)], '#fff0b4', 8, shine=True)
    for x, s, l in ((-0.5, 1, 0.7), (0.3, 1, 0.45), (0.62, -1, 0.8), (-0.2, -1, 0.5)):
        c.rod((x, 1.42, 0.98 * s), (x, 1.42 - l, 1.03 * s), 0.05, 0.06, CREAM, 'x', 0.05, WAX)
        c.rod((1.0 * s, 1.42, x * 0.9), (1.03 * s, 1.42 - l * 0.8, x * 0.9), 0.05, 0.055, CREAM, 'x', 0.05, WAX)


def boiler(f, c):
    f.lathe((0, 0.0, 0), [(0.94, 0), (0.94, 0.16), (0.86, 0.2)], IRON, 18)
    f.lathe((0, 0.2, 0), [(0.86, 0), (0.86, 1.95), (0.8, 2.13), (0.62, 2.3), (0.34, 2.41), (0.16, 2.43)], '#5f6b7c', 18, color2='#3f4754')
    for y in (0.62, 1.3, 1.98):
        f.lathe((0, y, 0), [(0.86, 0), (0.895, 0.01), (0.895, 0.09), (0.86, 0.1)], BRASS, 18, color2=BRASS2)
    for i in range(12):
        a = (i + 0.5) / 12 * 360
        for y in (0.67, 1.35, 2.03):
            r = math.radians(a)
            f.lathe((math.sin(r) * 0.893, y, math.cos(r) * 0.893), [(0.022, 0), (0.016, 0.014), (0, 0.018)], BRASS2, 5, (90, a, 0), vary=0)
    f.lathe((0, 2.58, 0), [(0.18, 0), (0.18, 0.5), (0.22, 0.52), (0.22, 0.6), (0.18, 0.62), (0.18, 0.82)], '#4a5260', 12)
    for a in (0, 90, 180):
        r = math.radians(a)
        o = lambda x, y, z: (x * math.cos(r) + z * math.sin(r), y, -x * math.sin(r) + z * math.cos(r))  # noqa: E731
        f.block(o(0, 0.95, 0.86), (0.6, 0.46, 0.14), IRON, 0.03, (0, a, 0))
        f.block(o(0, 0.95, 0.937), (0.42, 0.28, 0.02), '#ffd070', 0.03, (0, a, 0), '#ff7a2a', shine=True)
        for k in range(4):
            f.block(o(-0.15 + k * 0.1, 0.95, 0.952), (0.022, 0.3, 0.02), '#241c22', 0.004, (0, a, 0))
        f.lathe(o(0, 1.68, 0.85), [(0.13, 0), (0.13, 0.05), (0.115, 0.06)], BRASS, 14, (90, a, 0))
        f.lathe(o(0, 1.68, 0.912), [(0.112, 0), (0, 0.001)], '#f1ead2', 14, (90, a, 0), shine=True)
        f.block(o(0.02, 1.7, 0.917), (0.012, 0.09, 0.004), '#b8322c', 0, (0, a, 0), shine=True)
    f.pipe([(-0.78, 0.35, -0.42), (-0.97, 0.4, -0.5), (-0.97, 1.6, -0.5), (-0.72, 1.75, -0.38)], 0.06, '#b0733a', 8)
    f.pipe([(0.55, 0.3, -0.72), (0.7, 0.35, -0.86), (0.7, 2.2, -0.86), (0.4, 2.45, -0.5), (0.2, 2.5, -0.2)], 0.05, '#b0733a', 8)


def well(f, c):
    """A quarter of the market well: four cells make it whole."""
    for y in range(3):
        for i in range(4):
            for s in (-1, 1):
                x = -0.75 + i * 0.5 + (0.12 if y % 2 else 0) * (1 if i < 3 else -1)
                f.block((x, 0.17 + y * 0.32, 0.87 * s), (0.48, 0.3, 0.26), SLATE, 0.035, color2=SLATE2, vary=0.16, rough=0.012)
                f.block((0.87 * s, 0.17 + y * 0.32, x * 0.98), (0.26, 0.3, 0.48), SLATE, 0.035, color2=SLATE2, vary=0.16, rough=0.012)
    for s in (-1, 1):
        f.block((0, 1.02, 0.86 * s), (2.0, 0.12, 0.34), STONE, 0.03)
        f.block((0.86 * s, 1.02, 0), (0.34, 0.12, 1.42), STONE, 0.03)
    f.block((0, 0.45, 0), (1.5, 0.7, 1.5), '#16202e', 0)
    f.block((0, 0.82, 0), (1.44, 0.02, 1.44), '#27476b', 0, color2='#1a3352')


def tomb(f, c):
    f.block((0, 0.07, 0), (1.5, 0.14, 1.98), STONE2, 0.04)
    f.block((0, 0.45, 0), (1.12, 0.66, 1.66), STONE, 0.02, color2=STONE2)
    for s in (-1, 1):
        for z in (-0.52, 0, 0.52):
            f.block((0.57 * s, 0.45, z), (0.05, 0.48, 0.38), '#9d96ab', 0.03)
        f.block((0, 0.45, 0.845 * s), (0.66, 0.48, 0.05), '#9d96ab', 0.03)
        for z in (-0.78, 0.78):
            f.lathe((0.56 * s, 0.14, z), [(0.09, 0), (0.09, 0.05), (0.06, 0.08), (0.06, 0.56), (0.09, 0.6), (0.09, 0.66)], STONE, 8)
    f.block((0, 0.85, 0), (1.36, 0.13, 1.92), '#a19ab0', 0.045, (0, 3.5, 0))
    f.block((0, 0.94, 0), (0.98, 0.09, 1.52), STONE, 0.045, (0, 3.5, 0))
    f.block((0, 1.0, 0.05), (0.13, 0.05, 1.05), BRASS2, 0.015, (0, 3.5, 0))
    f.block((0, 1.0, 0.27), (0.5, 0.05, 0.13), BRASS2, 0.015, (0, 3.5, 0))
    candle(c, f, 0.42, 0.91, -0.66, 0.2, 0.045)
    candle(c, f, 0.27, 0.91, -0.75, 0.11, 0.045)


def stone(f, c):
    pts = [(-0.44, 0), (-0.45, 0.78)] + [(-0.45 * math.cos(a), 0.78 + 0.45 * math.sin(a)) for a in (math.pi * i / 10 for i in range(1, 10))] + [(0.45, 0.78), (0.44, 0)]
    f.plate((0, 0.06, 0), pts, 0.22, SLATE, 0.035, (-4, 0, 2.5), SLATE2)
    f.plate((0, 0.13, 0.005), [(x * 0.78, y * 0.86 + 0.04) for x, y in pts], 0.235, '#7f889a', 0.012, (-4, 0, 2.5), '#565f70')
    f.block((0, 0.88, 0.06), (0.07, 0.36, 0.17), '#a5aebd', 0.012, (-4, 0, 2.5))
    f.block((0, 0.95, 0.055), (0.25, 0.07, 0.17), '#a5aebd', 0.012, (-4, 0, 2.5))
    f.block((0, 0.07, 0), (1.18, 0.15, 0.58), SLATE2, 0.045, rough=0.012)
    for x, z, r in ((-0.55, 0.32, 0.16), (0.5, 0.35, 0.12), (0.62, -0.2, 0.14)):
        c.egg((x, 0.03, z), (r * 1.3, r * 0.55, r), '#4c5a3c', 'x', 0.03)


def pew(f, c):
    f.block((0, 0.46, 0.02), (1.84, 0.06, 0.5), OAK, 0.018, color2=OAK2)
    for i in range(5):
        f.block((-0.73 + i * 0.365, 0.72, -0.27), (0.345, 0.46, 0.045), ['#7a4a2a', '#84522f'][i % 2], 0.012, (-7, 0, 0), OAK2)
    f.block((0, 0.98, -0.31), (1.88, 0.08, 0.1), OAK, 0.025)
    f.block((0, 0.3, 0.1), (1.8, 0.24, 0.04), OAK2, 0.01)
    for s in (-1, 1):
        f.plate((0.92 * s, 0, 0), [(-x, y) for x, y in [(-0.34, 0), (0.3, 0), (0.3, 0.07), (0.24, 0.16), (0.27, 0.5), (0.3, 0.6), (0.2, 0.68), (-0.1, 0.72), (-0.24, 1.0), (-0.3, 1.1), (-0.4, 1.08), (-0.38, 0.95)]], 0.075, OAK, 0.014, (0, 90, 0), OAK2)
        f.lathe((0.92 * s, 0.68, 0.2), [(0.05, 0), (0.06, 0.03), (0, 0.075)], BRASS2, 8)


def altar(f, c):
    f.block((0, 0.06, 0), (2.0, 0.12, 1.36), STONE2, 0.025)
    f.block((0, 0.55, 0), (1.92, 0.9, 1.1), STONE, 0.02, color2=STONE2)
    for s in (-1, 1):
        for x in (-0.72, 0.72):
            f.plate((x, 0.18, 0.56 * s), [(-0.17, 0), (-0.17, 0.42)] + [(-0.17 * math.cos(a), 0.42 + 0.22 * math.sin(a)) for a in (math.pi * i / 6 for i in range(1, 6))] + [(0.17, 0.42), (0.17, 0)], 0.05, '#a69fb5', 0.016)
        f.block((0, 0.64, 0.665 * s), (0.86, 0.72, 0.02), '#8d2f3b', 0, color2='#5c1d2a')
        f.block((0, 0.33, 0.677 * s), (0.86, 0.06, 0.012), BRASS, 0)
        f.block((0, 0.68, 0.68 * s), (0.05, 0.34, 0.012), BRASS, 0)
        f.block((0, 0.74, 0.68 * s), (0.2, 0.05, 0.012), BRASS, 0)
    f.block((0, 1.05, 0), (2.0, 0.11, 1.3), '#c3bccd', 0.03, color2=STONE)
    f.block((0, 1.112, 0), (0.86, 0.014, 1.33), '#8d2f3b', 0)
    for x, h in ((-0.7, 0.3), (0.72, 0.24)):
        f.lathe((x, 1.105, 0), [(0.1, 0), (0.1, 0.02), (0.03, 0.05), (0.03, 0.16), (0.08, 0.19), (0.085, 0.21)], BRASS, 10)
        candle(c, f, x, 1.31, 0, h, 0.04)
    f.block((0.05, 1.15, 0.12), (0.5, 0.05, 0.36), '#e6d8b4', 0.01, (0, 6, 0))
    f.block((0.05, 1.136, 0.12), (0.54, 0.035, 0.4), '#5a3d2a', 0.01, (0, 6, 0))


def wheel(f, x, y, z, r):
    f.hoop((x, y, z), r, 0.042, OAK2, (0, 0, 90), 18, 6)
    f.hoop((x, y, z), r + 0.036, 0.018, STEEL2, (0, 0, 90), 18, 5)
    for i in range(4):
        a = i / 4 * math.pi
        f.pipe([(x, y - math.cos(a) * r, z - math.sin(a) * r), (x, y + math.cos(a) * r, z + math.sin(a) * r)], 0.024, OAK, 6)
    f.lathe((x - 0.07, y, z), [(0.06, 0), (0.08, 0.03), (0.08, 0.11), (0.05, 0.14)], STEEL2, 10, (0, 0, -90))


def cart(f, c):
    for i in range(5):
        f.block((-0.48 + i * 0.24, 0.66, 0), (0.232, 0.05, 1.8), PINE2, 0.01, vary=0.14)
    for s in (-1, 1):
        for y in (0.78, 0.98):
            f.block((0.62 * s, y, 0), (0.05, 0.18, 1.84), OAK, 0.012, vary=0.12)
            f.block((0, y, 0.9 * s), (1.2, 0.18, 0.05), OAK, 0.012, vary=0.12)
        for z in (-0.86, 0, 0.86):
            f.block((0.655 * s, 0.86, z), (0.05, 0.5, 0.09), OAK2, 0.01)
        wheel(f, 0.8 * s, 0.5, -0.1, 0.44)
        f.block((0.4 * s, 0.58, 1.12), (0.07, 0.07, 0.6), OAK2, 0.012, (14, 0, 0))
    f.pipe([(-0.78, 0.5, -0.1), (0.78, 0.5, -0.1)], 0.045, OAK2, 8)
    for x, y, z, a, b, d, col in ((-0.24, 0.92, 0.3, 0.34, 0.26, 0.44, '#b9a26e'), (0.27, 0.9, -0.38, 0.32, 0.25, 0.4, '#a28c5c'), (-0.2, 0.88, -0.5, 0.3, 0.22, 0.32, '#c6b07c')):
        c.egg((x, y, z), (a, b, d), col, 'x', 0.02, None, '#7a673f')
        c.rod((x, y + b * 0.9, z + d * 0.5), (x, y + b * 1.15, z + d * 0.85), 0.05, 0.075, col, 'x', 0.05)
    # Bundles of candles tied with string.
    for i in range(6):
        f.lathe((0.18 + (i % 3) * 0.085, 0.72 + (i // 3) * 0.085, 0.05), [(0.04, 0), (0.04, 0.62), (0.008, 0.625), (0.004, 0.66)], CREAM, 7, F, WAX2)


def press(f, c):
    f.block((0, 0.12, 0), (1.76, 0.24, 1.5), IRON, 0.03)
    f.block((0, 0.62, 0), (1.5, 0.82, 1.22), '#56677a', 0.05, color2='#333d4b')
    for s in (-1, 1):
        f.lathe((0.62 * s, 1.0, 0), [(0.13, 0), (0.13, 0.06), (0.085, 0.08), (0.085, 1.02), (0.13, 1.04), (0.13, 1.1)], STEEL, 10)
        f.block((0.42 * s, 0.63, 0.63), (0.36, 0.4, 0.04), '#46566a', 0.02)
        f.block((0.42 * s, 0.63, -0.63), (0.36, 0.4, 0.04), '#46566a', 0.02)
    f.block((0, 2.12, 0), (1.66, 0.3, 0.72), '#6a7c91', 0.06, color2='#46556a')
    f.lathe((0, 2.27, 0), [(0.16, 0), (0.16, 0.12), (0.1, 0.16)], BRASS, 12)
    f.lathe((0, 1.42, 0), [(0.1, 0), (0.1, 0.56)], '#c4ccd6', 12)
    f.block((0, 1.34, 0), (0.86, 0.17, 0.72), IRON, 0.03)
    f.block((0, 1.08, 0), (0.98, 0.1, 0.86), STEEL2, 0.02)
    for i in range(4):
        f.lathe((-0.3 + i * 0.2, 1.13, 0.12), [(0.05, 0), (0.05, 0.1)], CREAM, 8, color2=WAX2)
    f.hoop((0.98, 0.85, 0), 0.24, 0.022, RED, (0, 0, 90), 14, 6)
    f.pipe([(0.74, 0.85, 0), (1.0, 0.85, 0)], 0.03, STEEL2, 7)
    for s in (-1, 1):
        f.lathe((0, 0.74, 0.62 * s), [(0.1, 0), (0.1, 0.03), (0.08, 0.04), (0, 0.045)], '#8dffba', 12, (90 * s, 0, 0), shine=True)
        f.lathe((0, 0.74, 0.615 * s), [(0.13, 0), (0.13, 0.025), (0.105, 0.03)], BRASS, 12, (90 * s, 0, 0))


def tree(f, c):
    c.rod((0, 0, 0), (0.06, 1.5, 0.02), 0.27, 0.19, '#5a4a52', 'x', 0.1, '#6a5862')
    c.rod((0.06, 1.5, 0.02), (-0.08, 3.0, -0.05), 0.19, 0.12, '#5a4a52', 'x', 0.1)
    for a, b in (((0.32, 0.02, 0.2), (0, 0.4, 0)), ((-0.36, 0.02, 0.08), (0, 0.42, 0)), ((0.08, 0.02, -0.38), (0, 0.4, 0))):
        c.rod(a, b, 0.07, 0.17, '#4b3e47', 'x', 0.12)
    c.hole((0.05, 1.35, 0.2), (0.1, 0.16, 0.12), '#1a1218', 0.04)
    for path in (((0.05, 1.9, 0), (0.55, 2.5, 0.2), (0.75, 3.3, 0.1), (1.1, 3.8, 0.3)), ((0.55, 2.5, 0.2), (1.0, 2.75, 0.45), (1.3, 3.2, 0.5)), ((-0.02, 2.3, 0), (-0.6, 2.9, -0.2), (-0.7, 3.7, -0.1), (-1.1, 4.2, -0.3)),
                 ((-0.6, 2.9, -0.2), (-1.1, 3.1, 0.1), (-1.35, 3.5, 0.2)), ((-0.08, 3.0, -0.05), (0.1, 3.7, -0.35), (-0.05, 4.4, -0.45)), ((0.0, 2.7, 0), (0.1, 3.3, 0.55), (0.3, 4.1, 0.75))):
        n = len(path) - 1
        for i in range(n):
            c.rod(path[i], path[i + 1], 0.095 * (1 - i / n) + 0.02, 0.095 * (1 - (i + 1) / n) + 0.014, '#5a4a52', 'x', 0.05)


def cabin(f, c):
    """The end of the last train: two cells side by side, seen from the platform."""
    f.block((0, 0.32, 0), (1.98, 0.3, 1.72), IRON, 0.02)
    f.block((0, 1.02, 0), (2.0, 1.06, 1.86), '#8b3a37', 0.0, color2='#5a2528')
    f.block((0, 2.42, 0), (2.0, 0.42, 1.86), '#8b3a37', 0.0)
    for s in (-1, 1):
        for x in (-0.94, 0, 0.94):
            f.block((x, 1.87, 0.9 * s), (0.13, 0.72, 0.07), '#8b3a37', 0.01)
        for x in (-0.47, 0.47):
            f.block((x, 1.87, 0.86 * s), (0.82, 0.68, 0.02), '#ffe0a0', 0, color2='#f2a94e', shine=True)
            f.block((x, 1.87, 0.885 * s), (0.03, 0.68, 0.03), BRASS2, 0)
        f.block((0, 1.5, 0.94 * s), (2.0, 0.06, 0.05), BRASS, 0.01)
        f.block((0, 2.24, 0.94 * s), (2.0, 0.05, 0.05), BRASS, 0.01)
        f.block((0, 0.85, 0.94 * s), (2.0, 0.04, 0.03), BRASS, 0.005)
        for x in (-0.5, 0.5):
            f.lathe((x, 0.28, 0.76 * s), [(0.28, 0), (0.28, 0.07), (0.22, 0.09), (0.07, 0.09), (0.05, 0.13), (0, 0.13)], STEEL2, 16, (90 * s, 0, 0))
    f.plate((0, 2.62, 0), [(math.cos(a) * 1.02, math.sin(a) * 0.34) for a in (math.pi * i / 10 for i in range(11))], 2.02, '#56535f', 0, (0, 90, 0))
    f.lathe((0, 2.9, 0), [(0.13, 0), (0.13, 0.12), (0.2, 0.14), (0.1, 0.22), (0, 0.23)], IRON, 10)


def bed(f, c):
    for z, h in ((0.93, 1.15), (-0.93, 0.75)):
        for x in (-0.62, 0.62):
            f.lathe((x, 0, z), [(0.035, 0), (0.035, h - 0.06), (0.055, h - 0.03), (0.055, h), (0, h + 0.04)], BRASS2, 8)
        for y in (h - 0.12, h - 0.42):
            f.pipe([(-0.62, y, z), (0.62, y, z)], 0.022, BRASS2, 6)
        for i in range(5):
            f.pipe([(-0.42 + i * 0.21, h - 0.42, z), (-0.42 + i * 0.21, h - 0.12, z)], 0.014, BRASS, 5)
    f.block((0, 0.34, 0), (1.22, 0.12, 1.8), OAK2, 0.015)
    c.box((0, 0.5, 0), (0.6, 0.11, 0.88), '#c9bfa6', 'x', 0.02, 0.07, None, '#8f8671')
    c.box((0, 0.67, 0.62), (0.42, 0.075, 0.2), '#e9dfc6', 'x', 0.02, 0.07)
    c.box((0.02, 0.6, -0.28), (0.63, 0.075, 0.62), BLUE, 'x', 0.02, 0.06, None, '#2d4258')
    c.rod((-0.56, 0.68, 0.33), (0.58, 0.67, 0.28), 0.055, 0.06, '#6f8aa8', 'x', 0.03)
    c.rod((-0.62, 0.55, -0.1), (-0.66, 0.25, -0.2), 0.1, 0.12, BLUE, 'x', 0.08)
    c.rod((0.62, 0.52, -0.5), (0.66, 0.18, -0.45), 0.09, 0.12, BLUE, 'x', 0.08)


def stove(f, c):
    f.block((0, 0.64, 0), (1.56, 1.0, 1.36), '#4d4852', 0.05, color2='#28242c')
    f.block((0, 1.2, 0), (1.72, 0.1, 1.5), IRON, 0.03)
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.lathe((0.66 * sx, 0, 0.56 * sz), [(0.05, 0), (0.09, 0.05), (0.06, 0.16)], IRON, 7)
    for s in (-1, 1):
        f.block((-0.3, 0.62, 0.69 * s), (0.66, 0.62, 0.06), IRON, 0.04)
        f.block((-0.3, 0.6, 0.724 * s), (0.46, 0.3, 0.02), '#ffd070', 0.03, color2='#ff6a22', shine=True)
        for i in range(4):
            f.block((-0.465 + i * 0.11, 0.6, 0.737 * s), (0.024, 0.32, 0.02), '#241c22', 0.004)
        f.block((0.46, 0.8, 0.69 * s), (0.5, 0.36, 0.05), IRON, 0.03)
        f.lathe((0.46, 0.8, 0.71 * s), [(0.03, 0), (0.045, 0.04), (0, 0.05)], BRASS, 8, (90 * s, 0, 0))
        f.pipe([(-0.76, 1.08, 0.78 * s), (0.76, 1.08, 0.78 * s)], 0.018, BRASS, 6)
    f.lathe((-0.36, 1.25, 0.1), [(0.23, 0), (0.24, 0.02), (0.24, 0.26), (0.26, 0.28), (0.21, 0.29)], '#9a5b34', 14)
    f.hoop((-0.36, 1.52, 0.1), 0.24, 0.012, BRASS, (0, 0, 74), 12, 5)
    f.lathe((0.44, 1.25, 0.28), [(0.19, 0), (0.17, 0.05), (0.15, 0.1), (0.15, 1.0), (0.18, 1.02), (0.18, 1.08), (0.15, 1.1), (0.15, 2.15)], '#3a3640', 10)


# ── the bell of the tower hangs under the roof beams ──
def bell(f, c):
    f.block((0, 3.28, 0), (3.2, 0.24, 0.3), OAK2, 0.03)
    f.block((0, 3.02, 0), (0.7, 0.3, 0.24), OAK, 0.03, color2=OAK2)
    for s in (-1, 1):
        f.block((0.24 * s, 3.0, 0), (0.06, 0.46, 0.3), IRON, 0.012)
    f.lathe((0, 1.78, 0), [(0.56, 0.02), (0.68, 0), (0.685, 0.06), (0.62, 0.13), (0.54, 0.3), (0.49, 0.55), (0.47, 0.78), (0.42, 0.93), (0.3, 1.02), (0.12, 1.06), (0.1, 1.14)], '#c08a3e', 24, color2='#7d5526')
    for y, r in ((0.17, 0.612), (0.22, 0.59), (0.8, 0.478), (0.84, 0.468)):
        f.hoop((0, 1.78 + y, 0), r, 0.012, BRASS, (0, 0, 0), 24, 5)
    f.lathe((0, 1.8, 0), [(0.54, 0), (0.46, 0.3), (0.4, 0.8), (0, 0.95)], '#2a1a14', 18)
    f.pipe([(0, 2.6, 0), (0, 1.85, 0)], 0.025, IRON, 6)
    f.lathe((0, 1.62, 0), [(0, 0), (0.09, 0.05), (0.1, 0.12), (0.06, 0.2), (0.03, 0.25)], STEEL2, 10)
    drips(c, 1.84, 0.66, 11, CREAM, 0.34, 0.035, 1.3)


# ── things to take and to use ──
def ammo_pistol(f, c):
    f.block((0, 0.1, 0), (0.34, 0.2, 0.22), '#b5443a', 0.012, color2='#74282a')
    f.block((0, 0.1, 0.112), (0.24, 0.12, 0.006), '#f0dfb4', 0)
    f.block((0, 0.1, 0.116), (0.04, 0.08, 0.006), '#b5443a', 0)
    f.block((0, 0.205, -0.15), (0.34, 0.012, 0.18), '#b5443a', 0.004, (-52, 0, 0))
    for i in range(3):
        for j in range(2):
            f.lathe((-0.1 + i * 0.1, 0.17, -0.045 + j * 0.09), [(0.032, 0), (0.032, 0.1), (0.026, 0.105), (0.024, 0.13), (0, 0.17)], BRASS, 8, color2=BRASS2)


def ammo_coach(f, c):
    f.block((0, 0.09, 0), (0.42, 0.17, 0.25), '#44705a', 0.012, color2='#274638')
    f.block((0, 0.09, 0.127), (0.3, 0.1, 0.006), '#f0dfb4', 0)
    for i in range(4):
        for j in range(2):
            x, z = -0.145 + i * 0.097, -0.055 + j * 0.11
            f.lathe((x, 0.13, z), [(0.04, 0), (0.04, 0.045), (0.036, 0.05)], BRASS, 9)
            f.lathe((x, 0.18, z), [(0.036, 0), (0.036, 0.12), (0.03, 0.13), (0, 0.13)], '#cf4b3c', 9)


def ammo_arc(f, c):
    f.lathe((0, 0, 0), [(0.13, 0), (0.14, 0.02), (0.13, 0.07), (0.1, 0.09)], BRASS, 14, color2=BRASS2)
    f.lathe((0, 0.09, 0), [(0.09, 0), (0.095, 0.02), (0.095, 0.2), (0.09, 0.22)], '#c9f8ff', 12, color2='#4fc4ee', shine=True)
    f.lathe((0, 0.31, 0), [(0.1, 0), (0.13, 0.02), (0.13, 0.05), (0.06, 0.09), (0.04, 0.12), (0, 0.12)], BRASS, 14)
    for i in range(4):
        a = (i + 0.5) / 4 * 2 * math.pi
        f.pipe([(math.sin(a) * 0.115, 0.06, math.cos(a) * 0.115), (math.sin(a) * 0.115, 0.33, math.cos(a) * 0.115)], 0.009, BRASS2, 5)
    f.hoop((0, 0.47, 0), 0.05, 0.01, BRASS, F, 12, 5)


def heal(f, c):
    """Warm honey in a jar: light for the hands."""
    f.lathe((0, 0, 0), [(0.11, 0), (0.135, 0.02), (0.14, 0.05), (0.14, 0.2), (0.115, 0.25), (0.105, 0.27)], '#ffc545', 14, color2='#e8861f', shine=True)
    f.lathe((0, 0.265, 0), [(0.12, 0), (0.12, 0.035), (0.105, 0.045)], '#d8c8a4', 14)
    c.egg((0, 0.31, 0), (0.13, 0.05, 0.13), '#c9483f', 'x', 0.02)
    drips(c, 0.31, 0.118, 9, '#c9483f', 0.07, 0.024, 0.3)
    f.hoop((0, 0.262, 0), 0.122, 0.009, BRASS, (0, 0, 0), 14, 5)
    f.block((0, 0.13, 0.139), (0.13, 0.11, 0.01), '#fff3d6', 0.01)
    f.plate((0, 0.128, 0.147), [(0, -0.035), (0.036, 0.004), (0.03, 0.026), (0.012, 0.028), (0, 0.014), (-0.012, 0.028), (-0.03, 0.026), (-0.036, 0.004)], 0.006, '#c9483f', 0)


def key(f, c):
    k = dict(shine=False)
    f.hoop((0, 0.54, 0), 0.085, 0.017, '#f0bd55', F, 14, 7)
    for s in (-1, 1):
        f.hoop((0.085 * s, 0.46, 0), 0.036, 0.012, '#f0bd55', F, 10, 6)
    f.lathe((0, 0.1, 0), [(0.021, 0), (0.021, 0.24), (0.034, 0.255), (0.034, 0.28), (0.021, 0.295), (0.021, 0.36)], '#f0bd55', 9, color2='#b5812c', **k)
    for y, w in ((0.13, 0.11), (0.2, 0.08), (0.165, 0.05)):
        f.block((w / 2, y, 0), (w, 0.026, 0.022), '#f0bd55', 0.004)
    f.lathe((0, 0.51, 0), [(0, 0), (0.026, 0.028), (0, 0.056)], '#ff7a5a', 6, shine=True)


def note(f, c):
    f.lathe((0, 0, 0.05), [(0.17, 0), (0.17, 0.02), (0.03, 0.05), (0.024, 0.09), (0.024, 0.42)], OAK2, 10)
    f.block((0, 0.6, 0.03), (0.4, 0.52, 0.02), OAK, 0.01, (-16, 0, 0), OAK2)
    f.block((0, 0.61, 0.012), (0.33, 0.44, 0.008), '#fff2d0', 0, (-16, 0, 3), '#e8cf98', shine=True)
    for i, w in enumerate((0.16, 0.24, 0.24, 0.2, 0.12)):
        y = 0.75 - i * 0.065
        f.block((-(0.24 - w) / 2, y, 0.006 - (y - 0.61) * 0.29), (w, 0.014, 0.004), '#6d5238', 0, (-16, 0, 3), shine=True)
    c.egg((0.1, 0.47, 0.035), (0.034, 0.034, 0.016), '#c23b34', 'x', 0.01)


def station(f, c):
    """Where a candle is lit and the way is remembered. The flame comes from the game."""
    f.lathe((0, 0, 0), [(0.46, 0), (0.46, 0.09), (0.36, 0.12), (0.34, 0.2), (0.2, 0.25), (0.12, 0.3), (0.095, 0.55), (0.13, 0.68), (0.27, 0.76), (0.31, 0.79), (0.31, 0.84), (0.26, 0.85)], STONE, 10, color2=STONE2)
    for x, z, h, r in ((0, 0, 0.3, 0.075), (0.17, 0.05, 0.17, 0.055), (-0.16, -0.05, 0.21, 0.055), (0.0, 0.18, 0.1, 0.05)):
        candle(c, f, x, 0.84, z, h, r, False)
    drips(c, 0.83, 0.3, 11, CREAM, 0.34, 0.032, 0.2)


def valve(f, c):
    f.lathe((0, 0, 0), [(0.3, 0), (0.3, 0.07), (0.16, 0.1), (0.13, 0.14), (0.13, 0.72), (0.19, 0.75), (0.19, 0.83), (0.13, 0.86), (0.13, 0.96), (0.08, 1.0), (0.05, 1.02), (0.05, 1.2), (0.08, 1.22), (0.05, 1.25), (0, 1.25)], '#6f7d8e', 12, color2='#3f4856')
    for i in range(6):
        a = i / 6 * 2 * math.pi
        f.lathe((math.sin(a) * 0.235, 0.07, math.cos(a) * 0.235), [(0.026, 0), (0.026, 0.025), (0, 0.027)], BRASS2, 6)
    f.hoop((0, 1.2, 0), 0.3, 0.032, '#cf4038', (0, 0, 0), 20, 7)
    for i in range(3):
        a = i / 3 * math.pi
        f.pipe([(math.sin(a) * 0.29, 1.2, math.cos(a) * 0.29), (-math.sin(a) * 0.29, 1.2, -math.cos(a) * 0.29)], 0.02, '#cf4038', 6)
    f.pipe([(0, 0.4, 0.1), (0, 0.4, 0.3), (0, 0.2, 0.42), (0, 0.0, 0.44)], 0.07, '#6f7d8e', 9)


def seal(f, c):
    f.lathe((0, 0, 0), [(0.56, 0), (0.56, 0.12), (0.46, 0.15), (0.44, 0.22), (0.24, 0.27), (0.18, 0.34), (0.19, 0.66), (0.29, 0.75), (0.32, 0.8)], STONE, 6, color2=STONE2, smooth=False)
    for i in range(6):
        a = (i + 0.5) / 6 * 2 * math.pi
        f.lathe((math.sin(a) * 0.4, 0.2, math.cos(a) * 0.4), [(0.035, 0), (0.035, 0.05), (0, 0.08)], BRASS, 7)
    c.rod((0, 0.86, 0), (0, 1.18, 0), 0.17, 0.145, CREAM, 'x', 0.03, WAX)
    c.hole((0, 1.36, 0), (0.12, 0.05, 0.12), WAX2)
    drips(c, 1.24, 0.14, 8, CREAM, 0.42, 0.035, 0.5)
    drips(c, 0.82, 0.28, 9, CREAM, 0.3, 0.035, 1.5)


def great(f, c):
    """The town's great candle, dark since the bell fell silent."""
    f.lathe((0, 0, 0), [(1.3, 0), (1.3, 0.2), (1.14, 0.24), (1.14, 0.42), (0.96, 0.46), (0.92, 0.6)], STONE, 12, color2=STONE2, smooth=False)
    f.lathe((0, 0.56, 0), [(0.78, 0), (0.86, 0.04), (0.8, 0.12), (0.74, 0.15), (0.8, 0.2), (0.72, 0.26)], BRASS, 20, color2=BRASS2)
    c.rod((0, 1.0, 0), (0, 2.0, 0), 0.62, 0.52, CREAM, 'x', 0.06, WAX)
    c.hole((0, 2.62, 0), (0.42, 0.18, 0.42), WAX2, 0.05)
    drips(c, 2.38, 0.5, 13, CREAM, 1.25, 0.085, 0.6)
    drips(c, 0.86, 0.72, 11, WAX, 0.4, 0.08, 1.9)
    f.pipe([(0, 2.35, 0), (0.02, 2.52, 0.01)], 0.03, '#2a1a18', 6)


PROPS = dict(crate=crate, barrel=barrel, counter=counter, bench=bench, table=table, shelf=shelf, pillar=pillar, vat=vat, boiler=boiler, well=well, tomb=tomb, stone=stone, pew=pew, altar=altar, cart=cart, press=press,
             tree=tree, cabin=cabin, bed=bed, stove=stove, lamppost=lamppost, lantern=lantern, candles=candles, bell=bell)
ITEMS = {'ammo-pistol': ammo_pistol, 'ammo-coach': ammo_coach, 'ammo-arc': ammo_arc, 'heal': heal, 'key': key, 'note': note, 'candle': station, 'valve': valve, 'seal': seal, 'great': great}
DOORS = {'door-wood': door_wood, 'door-iron': door_iron, 'door-gate': door_gate, 'door-wax': door_wax}
ALL = {**PROPS, **ITEMS, **DOORS}
SIZE = {'pillar': 3.8, 'boiler': 4, 'tree': 5, 'cabin': 3.8, 'stove': 3.8, 'lamppost': 4, 'shelf': 3, 'press': 3, 'bell': 3.8, 'great': 3.4, 'cart': 2.7}


def make(name, look):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S.MATERIALS.clear()
    f, c = Forge(len(name) * 7 + ord(name[0])), Clay()
    ALL[name](f, c)
    small = name in ITEMS and name not in ('candle', 'valve', 'seal', 'great')
    soft = []
    if c.shapes:
        big = max(s['high'].max() - s['low'].min() for s in c.shapes)
        soft = [bake(c, 'soft', max(0.008, min(0.035, big / 70)), 260 if small else 420 if name != 'door-wax' else 900, noise=0.03, shade=0.75)]
        soft[0].vertex_groups.clear()
    f.bake('hard', reach=0.12 if small else 0.5, floor=not small and name not in DOORS and name not in ('lantern', 'bell'), others=soft)
    path = os.path.join(here, '..', 'assets', 'p-' + name + '.glb')
    save(path)
    print('MADE', name, os.path.getsize(path) // 1024, 'KB', count(bpy.data.objects))
    if look:
        s = 0.8 if small else SIZE.get(name, 3.5 if name in DOORS else 2.5)
        tall = max((o.matrix_world @ v.co).z for o in bpy.data.objects if o.type == 'MESH' for v in o.data.vertices)
        low = min((o.matrix_world @ v.co).z for o in bpy.data.objects if o.type == 'MESH' for v in o.data.vertices)
        picture(os.path.join(look, name + '.png'), None, (), (30,), s, (tall + low) / 2, 330, 0, 3.2, 1)


args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
look = args[args.index('--look') + 1] if '--look' in args else None
for n in [a for a in args if a in ALL] or list(ALL):
    make(n, look)
