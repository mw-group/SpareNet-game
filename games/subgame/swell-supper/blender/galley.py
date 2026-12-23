"""What stands in the galley: boards, pots, pans, sinks, racks, crates and food.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P galley.py -- [name ...] [--look folder]

Writes assets/*.glb (then run ../../art-tool/blender/pack.py on them). One unit is one cell; what stands on a counter has its
foot at y = 0. Everything is seen from the front and high above, about as large as a thumb nail: few parts, clear outlines.
"""

import math
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
import forge  # noqa: E402
import sculpt  # noqa: E402
from kit import run  # noqa: E402

forge.FRONT = sculpt.FRONT = 1
sin, cos, pi = math.sin, math.cos, math.pi
WHITE, NAVY, BRASS, RED, STEEL = '#fffaf0', '#1d6680', '#d8a243', '#dd5330', '#d5dfe2'
# The clay asks for a bone; nothing here moves.
B = 'x'


def ringed(n, r, turn=0.0):
    return [(sin(2 * pi * i / n + turn) * r, cos(2 * pi * i / n + turn) * r) for i in range(n)]


# ── stations ──
def board(f, c):
    f.block((0, 0.03, 0.02), (0.76, 0.06, 0.58), '#e9c68c', 0.02, vary=0)
    for x in (-0.24, -0.08, 0.09, 0.25):
        f.block((x, 0.0605, 0.02), (0.006, 0.002, 0.5), '#cfa566', 0, vary=0)
    f.lathe((-0.3, 0.058, -0.18), [(0.04, 0), (0.04, 0.004)], '#8a5f34', 12)
    # The knife lies at the far edge.
    f.plate((0.12, 0.07, -0.2), [(-0.2, -0.045), (0.13, -0.045), (0.13, 0.035), (-0.12, 0.03)], 0.014, '#e4ecee', 0.003, (-90, 6, 0), vary=0)
    f.block((0.32, 0.075, -0.225), (0.17, 0.035, 0.045), '#7a3f26', 0.01, (0, 6, 0), vary=0)


def pot(f, c):
    f.lathe((0, 0.0, 0), [(0.35, 0), (0.35, 0.02), (0.3, 0.025)], '#39434a', 24)
    f.lathe((0, 0.02, 0), [(0.27, 0), (0.31, 0.04), (0.32, 0.24), (0.345, 0.255), (0.345, 0.275), (0.305, 0.275), (0.295, 0.22), (0.0, 0.215)], NAVY, 24, color2='#2b8aa5', vary=0)
    f.lathe((0, 0.246, 0), [(0.293, 0), (0.0, 0.002)], '#bfe4e4', 24, vary=0)
    f.lathe((0, 0.14, 0), [(0.322, 0), (0.326, 0.012), (0.324, 0.03)], WHITE, 24, vary=0)
    for d in (-1, 1):
        f.pipe([(0.31 * d, 0.2, -0.08), (0.41 * d, 0.215, -0.07), (0.41 * d, 0.215, 0.07), (0.31 * d, 0.2, 0.08)], 0.02, BRASS, 6)


def pan(f, c):
    f.lathe((0, 0.0, 0), [(0.35, 0), (0.35, 0.02), (0.3, 0.025)], '#39434a', 24)
    f.lathe((0, 0.02, 0), [(0.27, 0), (0.36, 0.075), (0.375, 0.085), (0.35, 0.088), (0.275, 0.025), (0, 0.022)], '#343c43', 24, vary=0)
    f.pipe([(0.2, 0.09, 0.3), (0.28, 0.12, 0.42), (0.38, 0.13, 0.58)], [0.022, 0.024, 0.03], '#8a5533', 8)


def sink(f, c):
    f.block((0, 0.012, 0), (0.9, 0.024, 0.84), STEEL, 0.01, vary=0)
    f.block((0, 0.027, 0.03), (0.7, 0.006, 0.6), '#7cc4dc', 0, vary=0)
    for x, z, r in ((-0.2, 0.18, 0.08), (-0.1, 0.24, 0.06), (0.22, -0.12, 0.07), (0.13, -0.17, 0.05), (-0.25, 0.06, 0.05)):
        c.egg((x, 0.03, z), (r, r * 0.45, r), '#ffffff', B, 0.03)
    f.pipe([(0, 0, -0.36), (0, 0.3, -0.36), (0, 0.36, -0.29), (0, 0.33, -0.17), (0, 0.28, -0.16)], 0.03, BRASS, 8)
    for d in (-1, 1):
        f.lathe((0.13 * d, 0.02, -0.36), [(0.035, 0), (0.03, 0.05), (0.055, 0.06), (0.055, 0.085), (0.0, 0.1)], [NAVY, RED][d > 0], 8, vary=0)


def rack(f, c):
    f.block((0, 0.02, 0), (0.82, 0.04, 0.82), '#2a7893', 0.015, vary=0)
    for x in (-0.38, 0.38):
        for z in (-0.38, 0.38):
            f.pipe([(x, 0.02, z), (x, 0.3, z)], 0.018, BRASS, 6)
            f.lathe((x, 0.3, z), [(0.03, 0), (0.03, 0.03), (0, 0.05)], BRASS, 8)
    for z in (-0.38, 0.38):
        f.pipe([(-0.38, 0.2, z), (0.38, 0.2, z)], 0.012, BRASS, 5)


def back(f, c):
    f.block((0, 0.02, 0), (0.82, 0.04, 0.82), '#94714c', 0.015, vary=0)
    for x in (-0.4, 0.4):
        f.block((x, 0.09, 0), (0.05, 0.16, 0.84), '#7d5b3a', 0.012, vary=0)
    f.block((0, 0.09, -0.4), (0.84, 0.16, 0.05), '#7d5b3a', 0.012, vary=0)


def bin_(f, c):
    f.lathe((0, 0, 0), [(0.36, 0), (0.38, 0.03), (0.38, 0.06), (0.3, 0.065), (0.29, 0.02), (0, 0.015)], '#7b8e97', 20, vary=0)
    f.lathe((0, 0.024, 0), [(0.288, 0), (0, 0.001)], '#1b262d', 20, vary=0)
    f.lathe((0.06, 0.09, -0.3), [(0.33, 0), (0.33, 0.03), (0.1, 0.07), (0, 0.075)], '#93a6af', 20, (-62, 0, 0), vary=0)


def crate(f, c):
    for d in (-1, 1):
        f.block((0, 0.07, 0.44 * d), (0.98, 0.14, 0.07), '#c98f57', 0.012)
        f.block((0.455 * d, 0.07, 0), (0.07, 0.14, 0.84), '#bd8249', 0.012)
        for e in (-1, 1):
            f.block((0.445 * d, 0.08, 0.43 * e), (0.09, 0.17, 0.09), '#a56c38', 0.012)
    f.block((0, 0.01, 0), (0.86, 0.02, 0.82), '#7d5330', 0, vary=0)


def buoy(f, c):
    f.hoop((0, 0, 0), 0.27, 0.085, WHITE, (90, 0, 0), 24, 10)
    for t in (45, 135, 225, 315):
        a = math.radians(t)
        r = [math.radians(t + k) for k in (-13, 0, 13)]
        f.pipe([(sin(q) * 0.27, cos(q) * 0.27, 0) for q in r], 0.091, RED, 10)
        assert a


def barrel(f, c):
    rows = [(0.29, 0), (0.335, 0.14), (0.36, 0.34), (0.36, 0.44), (0.335, 0.64), (0.29, 0.78)]
    f.lathe((0, 0.02, 0), rows + [(0.27, 0.78), (0.265, 0.745), (0, 0.745)], '#b57a43', 18, color2='#c98f57', smooth=False)
    for y, r in ((0.14, 0.34), (0.62, 0.343)):
        f.lathe((0, y, 0), [(r, 0), (r + 0.012, 0.01), (r + 0.012, 0.06), (r, 0.07)], '#55656e', 18)


def bollard(f, c):
    f.lathe((0, 0, 0), [(0.2, 0), (0.2, 0.05), (0.12, 0.08), (0.12, 0.26), (0.18, 0.3), (0.18, 0.36), (0.0, 0.4)], '#2c3a44', 14)
    f.hoop((0, 0.14, 0), 0.145, 0.03, '#e9d3a4', (0, 0, 0), 16, 6)
    f.hoop((0.02, 0.2, 0), 0.145, 0.03, '#dcc28e', (4, 0, 3), 16, 6)


# ── plates ──
def dish(f, y=0.0, face=WHITE, rim=NAVY):
    # The lathe closes its ends: rings are discs, each a little higher and smaller than the one below.
    f.lathe((0, y, 0), [(0.19, 0), (0.31, 0.035), (0.345, 0.042), (0.345, 0.05)], rim, 24, vary=0)
    f.lathe((0, y + 0.05, 0), [(0.312, 0), (0.312, 0.003)], face, 24, vary=0)
    f.lathe((0, y + 0.053, 0), [(0.22, 0), (0.22, 0.002)], '#dcd2be', 24, vary=0)
    f.lathe((0, y + 0.055, 0), [(0.205, 0), (0.205, 0.002)], face, 24, vary=0)


def dirty(f, c):
    dish(f, 0, '#f0e6cf', '#7d8d92')
    for x, z, r, col in ((0.07, 0.04, 0.09, '#b5743a'), (-0.09, -0.05, 0.07, '#7d9a45'), (0.0, -0.13, 0.04, '#c2563c'), (0.15, -0.08, 0.03, '#b5743a')):
        c.egg((x, 0.057, z), (r, 0.014, r * 0.8), col, B, 0.02)


# ── food ──
def fish(f, c):
    c.egg((-0.02, 0.09, 0), (0.24, 0.085, 0.115), '#7fa8c6', B, 0.03)
    c.egg((-0.03, 0.065, 0.03), (0.21, 0.07, 0.1), '#eef4f5', B, 0.02)
    c.rod((0.2, 0.09, 0), (0.31, 0.09, 0.09), 0.03, 0.02, '#5d88a8', B, 0.03, None)
    c.rod((0.2, 0.09, 0), (0.31, 0.09, -0.09), 0.03, 0.02, '#5d88a8', B, 0.03, None)
    c.egg((-0.02, 0.15, -0.05), (0.08, 0.03, 0.035), '#5d88a8', B, 0.02)
    c.egg((-0.18, 0.12, 0.05), (0.03, 0.026, 0.028), '#ffffff', B, 0.004)
    c.egg((-0.187, 0.13, 0.062), (0.016, 0.016, 0.016), '#17222c', B, 0.002)


def tomato(f, c):
    for x, z in ringed(5, 0.055):
        c.egg((x, 0.135, z), (0.14, 0.13, 0.14), '#e2402c', B, 0.05)
    for x, z in ringed(5, 0.09, 0.3):
        c.rod((0, 0.27, 0), (x, 0.262, z), 0.02, 0.012, '#4f9d3a', B, 0.01)
    c.rod((0, 0.26, 0), (0.01, 0.31, 0), 0.016, 0.014, '#3f7f2e', B, 0.01)


def potato(f, c):
    c.egg((0.03, 0.12, 0), (0.2, 0.115, 0.14), '#cf9f58', B, 0.05)
    c.egg((-0.09, 0.12, 0.02), (0.13, 0.115, 0.13), '#c9964e', B, 0.08)
    for x, y, z in ((0.1, 0.21, 0.05), (-0.07, 0.22, 0.04), (0.02, 0.19, 0.12), (-0.16, 0.17, 0.08)):
        c.egg((x, y, z), (0.018, 0.012, 0.014), '#8a5f2f', B, 0.004)


def leek(f, c):
    for z, y, t in ((-0.05, 0.06, 0.02), (0.06, 0.06, -0.02), (0.0, 0.13, 0.01)):
        c.rod((-0.3, y, z), (-0.02, y, z + t), 0.05, 0.05, '#fbfbec', B, 0.004)
        c.rod((-0.02, y, z + t), (0.2, y, z + t * 2), 0.05, 0.055, '#a9d36c', B, 0.004)
        c.rod((0.2, y, z + t * 2), (0.34, y + 0.01, z + t * 4 - 0.03), 0.05, 0.03, '#4f9440', B, 0.004)
    c.box((-0.12, 0.095, 0.0), (0.028, 0.1, 0.115), RED, B, 0.004, 0.03)


def rice(f, c):
    # A blue sack with a white band, so that it is not taken for the eggs.
    c.egg((0, 0.11, 0), (0.18, 0.13, 0.16), '#3f7fb0', B, 0.03)
    c.egg((0, 0.05, 0), (0.19, 0.06, 0.17), '#356f9c', B, 0.05)
    c.box((0, 0.1, 0.0), (0.185, 0.03, 0.165), '#f3ead6', B, 0.006, 0.03)
    c.egg((0, 0.22, 0), (0.125, 0.05, 0.115), '#ffffff', B, 0.004)


def egg(f, c):
    c.egg((-0.07, 0.11, 0.03), (0.105, 0.115, 0.1), '#ffe9cc', B, 0.004)
    c.egg((0.1, 0.105, -0.04), (0.1, 0.11, 0.1), '#f3cfa4', B, 0.004)


def prawn_(color, belly):
    def make(f, c):
        p = [(-0.14, 0.05), (-0.1, 0.14), (0.0, 0.17), (0.1, 0.12), (0.13, 0.02), (0.08, -0.07)]
        for i, (a, b) in enumerate(zip(p, p[1:])):
            c.rod((a[0], 0.075, a[1] - 0.05), (b[0], 0.075, b[1] - 0.05), 0.07 - i * 0.007, 0.064 - i * 0.007, [color, belly][i % 2], B, 0.012)
        for d in (-1, 1):
            c.rod((0.08, 0.07, -0.12), (0.02 + 0.03 * d, 0.07, -0.2 + 0.03 * d), 0.026, 0.03, '#e0503a', B, 0.01)
        c.egg((-0.155, 0.12, 0.0), (0.02, 0.02, 0.02), '#17222c', B, 0.003)
        for d in (-1, 1):
            c.rod((-0.15, 0.09, -0.02), (-0.24, 0.1, 0.05 * d - 0.05), 0.01, 0.006, '#e0503a', B, 0.004)
    return make


def noodle(f, c):
    for x, z in ((-0.08, 0.05), (0.08, 0.05), (0.0, -0.07)):
        c.rod((x - 0.14, 0.08, z), (x + 0.14, 0.08, z), 0.07, 0.07, '#f4d06a', B, 0.004)
    c.box((0, 0.085, 0.0), (0.045, 0.075, 0.14), NAVY, B, 0.004, 0.03)


def slices(color, edge, n=4, r=0.11, flat=False):
    def make(f, c):
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.105
            if flat:
                c.box((x, 0.05 + i * 0.012, 0), (0.055, 0.022, 0.13), edge, B, 0.003, 0.018, sculpt.turn(0, 14, -16))
                c.box((x, 0.062 + i * 0.012, 0), (0.05, 0.02, 0.1), color, B, 0.003, 0.018, sculpt.turn(0, 14, -16))
            else:
                f.lathe((x, 0.03 + i * 0.016, 0.02 * (-1) ** i), [(r, 0), (r, 0.028), (0, 0.028)], edge, 16, (0, 0, -14), vary=0)
                f.lathe((x, 0.0595 + i * 0.016, 0.02 * (-1) ** i), [(r * 0.8, 0), (0, 0.002)], color, 16, (0, 0, -14), vary=0)
    return make


def leek_cut(f, c):
    for i, (x, z) in enumerate(((-0.13, -0.05), (-0.02, 0.08), (0.1, -0.04), (0.0, -0.1), (0.14, 0.09), (-0.12, 0.09), (0.02, 0.0))):
        y = 0.025 + (0.05 if i > 5 else 0)
        f.lathe((x, y, z), [(0.062, 0), (0.062, 0.035), (0, 0.035)], '#8cc653' if i % 2 else '#b5de85', 12, (6 * i - 15, 0, 8 - 4 * i), vary=0)
        f.lathe((x, y + 0.036, z), [(0.038, 0), (0, 0.002)], '#f8fbe6', 10, (6 * i - 15, 0, 8 - 4 * i), vary=0)


def lumps(color, dark, n=4):
    def make(f, c):
        for i, (x, z) in enumerate(((-0.1, 0.05), (0.09, 0.07), (0.02, -0.09), (0.0, 0.03))[:n]):
            c.box((x, 0.065 + (0.075 if i == 3 else 0), z), (0.08, 0.06, 0.075), color if i % 2 else dark, B, 0.006, 0.035, sculpt.turn(0, 25 * i, 4 * i))
    return make


def chips(f, c):
    for i in range(9):
        f.block((0.05 * (i % 4) - 0.08, 0.03 + 0.042 * (i // 4), 0.02 * (i % 3) - 0.02), (0.045, 0.042, 0.3), ['#f4bd48', '#eab03c', '#f9cb62'][i % 3], 0.006, (0, 25 * (i * 7 % 5) - 50, 0))


def fried_egg(f, c):
    for x, z, r in ((0, 0, 0.15), (0.09, 0.06, 0.1), (-0.09, 0.05, 0.1), (0.02, -0.1, 0.1)):
        c.egg((x, 0.02, z), (r, 0.026, r), '#fffdf6', B, 0.03)
    c.egg((0.01, 0.045, 0.01), (0.075, 0.045, 0.075), '#ffb52e', B, 0.004)


def rice_done(f, c):
    c.egg((0, 0.05, 0), (0.19, 0.11, 0.18), '#ffffff', B, 0.03)
    for x, y, z in ((0.08, 0.12, 0.05), (-0.07, 0.12, 0.07), (0.0, 0.15, -0.03), (-0.1, 0.09, -0.08), (0.11, 0.08, -0.07)):
        c.egg((x, y, z), (0.045, 0.03, 0.03), '#fbf6ec', B, 0.012)
    c.egg((0.0, 0.165, 0.01), (0.03, 0.02, 0.03), '#d0432a', B, 0.004)


def noodle_done(f, c):
    for r, y, col in ((0.15, 0.045, '#f3cf66'), (0.1, 0.085, '#f9dc82'), (0.05, 0.12, '#f3cf66')):
        n = 14
        p = [(sin(2 * pi * i / n) * r + 0.01 * (i % 3), y + 0.012 * (i % 2), cos(2 * pi * i / n) * r) for i in range(n)]
        for a, b in zip(p, p[1:] + p[:1]):
            c.rod(a, b, 0.036, 0.036, col, B, 0.01)


def burnt(f, c):
    for x, z, r in ((0, 0, 0.13), (0.1, 0.04, 0.09), (-0.1, 0.03, 0.09), (0.0, -0.09, 0.09)):
        c.egg((x, 0.06, z), (r, 0.07, r), '#2b2422', B, 0.03)
    for x, z in ((0.05, 0.04), (-0.08, 0.0), (0.02, -0.08)):
        c.egg((x, 0.115, z), (0.03, 0.02, 0.03), '#5a3a2c', B, 0.006)


TABLE = {
    'board': (board, 200, 1.2), 'pot': (pot, 200, 1.2), 'pan': (pan, 200, 1.4), 'sink': (sink, 300, 1.3), 'rack': (rack, 200, 1.2), 'back': (back, 200, 1.2), 'bin': (bin_, 200, 1.2),
    'crate': (crate, 200, 1.4), 'buoy': (buoy, 200, 1.0), 'barrel': (barrel, 200, 1.2), 'bollard': (bollard, 200, 0.8),
    'plate': (lambda f, c: dish(f), 200, 1.0), 'dirty': (dirty, 300, 1.0),
    'fish-raw': (fish, 420, 0.8), 'tomato-raw': (tomato, 420, 0.7), 'potato-raw': (potato, 300, 0.7), 'leek-raw': (leek, 420, 0.9), 'rice-raw': (rice, 300, 0.7), 'egg-raw': (egg, 260, 0.7),
    'prawn-raw': (prawn_('#f0a184', '#f8c3aa'), 420, 0.7), 'noodle-raw': (noodle, 300, 0.7),
    'fish-cut': (slices('#f58f7c', '#ffe3da', 4, 0.1, True), 420, 0.7), 'tomato-cut': (slices('#f77a62', '#d8361f'), 200, 0.7), 'potato-cut': (slices('#fbe9ac', '#d9b061', 4, 0.1), 200, 0.7), 'leek-cut': (leek_cut, 200, 0.7),
    'rice-boiled': (rice_done, 420, 0.7), 'noodle-boiled': (noodle_done, 700, 0.7), 'potato-boiled': (lumps('#fbe9ac', '#f3da8c'), 300, 0.7), 'fish-boiled': (lumps('#ffffff', '#f3e3d2', 3), 300, 0.7), 'prawn-boiled': (prawn_('#ff8462', '#ffb79c'), 420, 0.7),
    'egg-fried': (fried_egg, 340, 0.7), 'potato-fried': (chips, 200, 0.7), 'fish-fried': (lumps('#dd8f38', '#c87a28', 4), 300, 0.7), 'prawn-fried': (prawn_('#e59a3a', '#f2b75e'), 420, 0.7), 'burnt': (burnt, 300, 0.7),
}
if __name__ == '__main__':
    run(TABLE, os.path.join(here, '..', 'assets'), view=20, high=9)
