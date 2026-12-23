"""Piers, bridge, boats, the bell, and what the tide leaves on the beach.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P things.py -- [name ...] [--look folder]
"""

import math
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from props import BRONZE, CORAL, CORAL2, CREAM, LAMP, PALE, SEA, STONE, STONE2, STONE3, TAU, WOOD, WOOD2, WOOD3, blades, rnd, run  # noqa: E402


# ── pier, boats ──
def deck(f, x0, x1, z0, z1, y, seed, broken=False):
    """Planks across, on posts that reach the bottom of the sea."""
    r = rnd(seed)
    n = round((z1 - z0) / 0.42)
    for i in range(n):
        if broken and r.uniform() < 0.45 + 0.3 * (i < n / 2):
            continue
        z = z0 + (i + 0.5) * (z1 - z0) / n
        f.block(((x0 + x1) / 2 + r.uniform(-0.04, 0.04), y - 0.06, z), (x1 - x0 + r.uniform(-0.05, 0.08), 0.1, 0.38), [WOOD, PALE, '#b98650', '#cfa06a'][int(r.integers(4))], 0.02, (0, r.uniform(-9, 9) if broken else r.uniform(-1, 1), r.uniform(-6, 6) if broken else 0), vary=0.08)
    k = max(2, round((z1 - z0) / 2.2) + 1)
    for i in range(k):
        z = z0 + 0.2 + (z1 - z0 - 0.4) * i / (k - 1)
        z2 = z0 + 0.2 + (z1 - z0 - 0.4) * (i + 1) / (k - 1)
        for x in (x0 + 0.05, x1 - 0.05):
            up = 0.55 if not broken else r.uniform(-0.3, 0.4)
            f.pipe([(x, y - 2.8, z), (x, y + up, z)], 0.11, WOOD3, 8, color2='#5b4632')
            if not broken:
                f.lathe((x, y + up - 0.02, z), [(0.13, 0), (0.13, 0.05), (0, 0.09)], CREAM, 8)
                if i < k - 1:
                    f.pipe([(x, y + 0.42, z), (x, y + 0.28, (z + z2) / 2), (x, y + 0.42, z2)], 0.028, '#d9c49a', 5)


def pier_old(f, c):  # z runs from the beach (0) out to the sea (+): the front is where the water is
    deck(f, -1.35, 1.35, 0, 11, 0.82, 3, True)


def pier_new(f, c):
    deck(f, -1.35, 1.35, -0.6, 11.1, 0.82, 5)
    for s in (-1, 1):
        f.lathe((s * 0.95, 0.8, 10.6), [(0.14, 0), (0.1, 0.18), (0.17, 0.26), (0, 0.3)], '#4c5a60', 10)


def bridge(f, c):  # along x, 13.2 long
    r = rnd(8)
    for i in range(32):
        f.block((-6.6 + 13.2 * (i + 0.5) / 32, 0.79, 0), (0.37, 0.1, 1.5 + r.uniform(-0.06, 0.06)), [WOOD, PALE, '#b98650'][i % 3], 0.02, vary=0.08)
    for i in range(7):
        x = -6.4 + 12.8 * i / 6
        for z in (-0.72, 0.72):
            f.pipe([(x, -2.2, z), (x, 1.5, z)], 0.075, WOOD3, 7)
            if i < 6:
                f.pipe([(x, 1.42, z), (x + 1.07, 1.24, z), (x + 2.133, 1.42, z)], 0.026, '#d9c49a', 5)


def hull(f, l, w, h, color, low, inside):
    """An open boat along z, the bow at +z."""
    pts = [(0, l / 2), (w * 0.33, l * 0.3), (w / 2, 0), (w * 0.44, -l * 0.42), (0.0, -l * 0.48), (-w * 0.44, -l * 0.42), (-w / 2, 0), (-w * 0.33, l * 0.3)]
    f.plate((0, h * 0.5, 0), pts, h, color, 0.05, (90, 0, 0), low)
    f.plate((0, h * 0.97, 0), [(x * 0.84, z * 0.88) for x, z in pts], 0.08, inside, 0, (90, 0, 0))


def rowboat(f, c):
    hull(f, 2.6, 1.15, 0.45, CREAM, SEA, WOOD2)
    for z in (-0.5, 0.35):
        f.block((0, 0.48, z), (0.95, 0.06, 0.24), WOOD, 0.015)
    for s in (-1, 1):
        f.pipe([(s * 0.3, 0.52, 0.5), (s * 0.95, 0.6, -0.7)], 0.03, PALE, 6)


def bibiboat(f, c):
    hull(f, 3.8, 1.7, 0.6, '#f0b03e', '#c97c2a', WOOD2)
    f.block((0, 0.85, -0.6), (1.1, 0.5, 1.1), CREAM, 0.04)
    f.block((0, 1.55, -0.6), (1.5, 0.07, 1.6), '#7a4fa0', 0.02)
    for x in (-0.65, 0.65):
        for z in (-1.3, 0.1):
            f.pipe([(x, 0.6, z), (x, 1.55, z)], 0.035, WOOD2, 6)
    for i, col in enumerate((CORAL, SEA, '#7fbf4d', '#ffd24a', '#ff9ac0')):
        f.plate((-0.6 + i * 0.3, 1.42, 0.22), [(-0.11, 0.07), (0.11, 0.07), (0, -0.16)], 0.02, col, 0)
    for x, z, col in ((-0.35, 0.7, WOOD), (0.3, 0.85, '#b98650'), (0.0, 1.25, WOOD)):
        f.block((x, 0.72, z), (0.46, 0.34, 0.4), col, 0.03, (0, x * 40, 0))
        f.lathe((x, 0.9, z), [(0.1, 0), (0.13, 0.08), (0, 0.16)], CORAL if x < 0 else '#7fbf4d', 8)


def ferry(f, c):
    hull(f, 11, 4, 1.9, '#f7f2e4', '#2c5f7a', WOOD)
    f.block((0, 2.7, -0.8), (2.9, 1.6, 5.2), CREAM, 0.08)
    for s in (-1, 1):
        for i in range(5):
            f.block((s * 1.46, 2.85, -2.8 + i), (0.05, 0.6, 0.62), LAMP, 0.02, shine=True)
    f.block((0, 3.58, -0.8), (3.3, 0.14, 5.8), '#3f86a0', 0.03)
    f.block((0, 4.3, 0.6), (2.0, 1.3, 1.6), CREAM, 0.08)
    f.block((0, 4.45, 1.42), (1.6, 0.55, 0.05), LAMP, 0.02, shine=True)
    f.block((0, 5.02, 0.6), (2.4, 0.13, 2.0), '#3f86a0', 0.03)
    f.lathe((0, 3.6, -1.7), [(0.52, 0), (0.46, 1.7)], CORAL, 14, color2=CORAL2)
    f.lathe((0, 5.2, -1.7), [(0.5, 0), (0.48, 0.26), (0, 0.26)], '#2f3b44', 14)
    f.pipe([(0, 5.0, 0.4), (0, 6.6, 0.4)], 0.05, WOOD2, 6)
    f.lathe((0.75, 5.1, 0.6), [(0.1, 0), (0.14, 0.3), (0, 0.34)], BRONZE, 8)
    for s in (-1, 1):
        f.pipe([(s * 1.75, 2.4, -3.6), (s * 1.95, 2.4, 0), (s * 1.3, 2.4, 3.2), (0, 2.5, 5.1)], 0.045, WOOD3, 5)
        f.hoop((s * 1.52, 2.6, 2.05), 0.3, 0.08, CORAL, (0, 0, 90), 12, 6)


# ── the bell ──
BELL = [(0.62, 0), (0.6, 0.08), (0.5, 0.2), (0.44, 0.5), (0.4, 0.78), (0.26, 0.98), (0.1, 1.04), (0, 1.05)]


def bell(f, c):  # hangs from y = 0
    f.lathe((0, -1.25, 0), BELL, BRONZE, 20, color2='#8f6a2c')
    for y, r in ((-1.02, 0.505), (-0.5, 0.42)):
        f.hoop((0, y, 0), r, 0.025, '#d9ae5c', around=20, sides=5)
    f.hoop((0, -0.12, 0), 0.12, 0.05, '#8f6a2c', (90, 0, 0), 10, 5)
    f.pipe([(0, -0.8, 0), (0, -1.22, 0)], 0.04, WOOD2, 6)
    f.lathe((0, -1.42, 0), [(0.09, 0), (0.13, 0.1), (0.09, 0.22)], WOOD3, 9)


def mudbell(up):
    def fn(f, c):
        # Most of it lies in the mud; only the overgrown shoulder looks out, like a round stone.
        if up:
            f.lathe((0, 0.1, 0), BELL, '#8d7b4c', 18, (8, 0, 12), color2='#6b6a48')
        else:
            f.lathe((0, -0.55, 0), BELL, '#7e8468', 18, (14, 0, 16), color2='#6b6a55')
        r = rnd(2)
        for i in range(16):
            a, q = TAU * i / 16, 0.62 if up else 0.44
            f.lathe((math.sin(a) * q, 0.05 + r.uniform(0, 0.12), math.cos(a) * q), [(0.07, 0), (0.04, 0.07), (0.02, 0.07)], '#e6e0cf', 6)
        f.pipe([(0.2, 0.3, 0.35), (0.35, 0.1, 0.6), (0.6, 0.02, 0.75)], [0.05, 0.07, 0.02], '#5f7a3c', 5)
    return fn


def frame(f, c):
    for s in (-1, 1):
        for z in (-0.35, 0.35):
            f.pipe([(s * 1.25, 0, z), (s * 1.0, 2.65, 0)], 0.11, WOOD2, 8)
        f.block((s * 1.25, 0.1, 0), (0.4, 0.26, 1.1), STONE, 0.05)
        f.block((0, 3.18, s * 0.32), (3.1, 0.08, 0.95), '#5f8a86' if s > 0 else '#476c6b', 0.02, (s * 38, 0, 0))
    f.block((0, 2.68, 0), (2.5, 0.24, 0.26), WOOD3, 0.03)
    f.block((0, 2.68, 0.01), (0.8, 0.26, 0.28), PALE, 0.03)


def stump(f, c):
    for s in (-1, 1):
        f.block((s * 1.25, 0.1, 0), (0.4, 0.26, 1.1), STONE2, 0.05)
        f.pipe([(s * 1.25, 0, 0), (s * 1.2, [0.7, 1.1][s > 0], 0.03)], 0.12, '#8b6f54', 7)
    f.pipe([(-0.7, 0.1, 0.6), (0.5, 0.12, 0.85)], 0.11, '#8b6f54', 7)


def site(f, c):
    for x in (-1, 1):
        for z in (-0.8, 0.8):
            f.pipe([(x, 0, z), (x, 1.5, z)], 0.05, PALE, 6)
    for z in (-0.8, 0.8):
        f.pipe([(-1.1, 1.3, z), (1.1, 1.3, z)], 0.045, WOOD, 6)
        f.pipe([(-1, 0.1, z), (1, 1.3, z)], 0.04, WOOD, 6)
    for i in range(4):
        f.block((-0.1, 0.09 + i * 0.09, 0.02), (1.3, 0.08, 0.5), [WOOD, PALE][i % 2], 0.015, (0, 4 * i - 6, 0))


def shrine(f, c):  # on the islet: a lantern of stone
    f.block((0, 0.12, 0), (0.9, 0.24, 0.9), STONE2, 0.05)
    f.block((0, 0.55, 0), (0.34, 0.7, 0.34), STONE, 0.04)
    f.block((0, 0.98, 0), (0.7, 0.14, 0.7), STONE3, 0.04)
    f.block((0, 1.22, 0), (0.4, 0.36, 0.4), LAMP, 0.02, shine=True)
    for x in (-1, 1):
        for z in (-1, 1):
            f.block((x * 0.21, 1.22, z * 0.21), (0.09, 0.38, 0.09), STONE, 0.01)
    f.block((0, 1.5, 0), (0.95, 0.2, 0.95), STONE2, 0.05, taper=0.55)


# ── what lies on the beach ──
def drift(name):
    def fn(f, c):
        if name == 'wood':
            for i, (z, t) in enumerate(((-0.16, 8), (0.05, -6), (0.24, 14))):
                f.block((0, 0.1 + (i == 1) * 0.1, z), (1.1 - i * 0.12, 0.1, 0.2), ['#cfae82', '#bb9568', '#dcc096'][i], 0.03, (0, t, 3))
        elif name == 'stone':
            for i, (x, z, s) in enumerate(((-0.2, 0, 0.4), (0.18, 0.1, 0.34), (0.02, -0.2, 0.26))):
                f.block((x, s * 0.35, z), (s, s * 0.75, s * 0.9), [STONE, STONE3, STONE2][i], s * 0.24, (0, x * 200, 8), rough=0.02)
        elif name == 'rope':
            for i in range(3):
                f.hoop((0, 0.07 + i * 0.09, 0), 0.26 - i * 0.03, 0.06, ['#d9bd86', '#c9a86c'][i % 2], around=14, sides=6)
            f.pipe([(0.25, 0.06, 0.05), (0.45, 0.05, 0.2), (0.55, 0.05, 0.05)], 0.05, '#d9bd86', 6)
        elif name == 'glass':
            for x, z, col, t in ((-0.15, 0, '#5fd3b0', 10), (0.14, 0.08, '#6cc4f0', 50), (0.0, -0.17, '#b6ecd6', -20)):
                f.block((x, 0.1, z), (0.24, 0.15, 0.18), col, 0.05, (14, t, 10), shine=True)
        elif name == 'curio':
            f.lathe((0, 0.13, -0.24), [(0.12, 0), (0.13, 0.05), (0.13, 0.3), (0.05, 0.4), (0.05, 0.52), (0, 0.52)], '#4fb58a', 10, (80, 20, 0))
            f.lathe((0.18, 0.2, 0.25), [(0.045, 0), (0.05, 0.1), (0, 0.1)], '#d9a86a', 7, (80, 20, 0))
        elif name == 'clam':
            for x, z, t in ((-0.14, 0, 20), (0.16, 0.08, -30)):
                f.lathe((x, 0.02, z), [(0.02, 0), (0.13, 0.04), (0.17, 0.09)], '#d9b896', 9, (0, t, 0), squash=0.8)
                f.lathe((x, 0.11, z), [(0.17, 0), (0.12, 0.06), (0, 0.09)], '#f3dcc0', 9, (0, t, 0), squash=0.8)
        elif name == 'crab':
            f.lathe((0, 0.08, 0), [(0.12, 0), (0.24, 0.06), (0.2, 0.14), (0, 0.18)], '#ee5a40', 10, squash=0.75)
            for s in (-1, 1):
                for i in range(3):
                    f.pipe([(s * 0.18, 0.12, -0.1 + i * 0.1), (s * 0.34, 0.17, -0.13 + i * 0.13), (s * 0.4, 0.0, -0.15 + i * 0.15)], 0.026, '#d9482f', 5)
                f.pipe([(s * 0.18, 0.13, 0.12), (s * 0.3, 0.16, 0.28)], 0.03, '#d9482f', 5)
                f.lathe((s * 0.28, 0.1, 0.34), [(0.05, 0), (0.09, 0.06), (0, 0.14)], '#ee5a40', 7)
                f.lathe((s * 0.07, 0.2, 0.14), [(0.03, 0), (0.035, 0.06), (0, 0.09)], '#2a2433', 6)
        else:
            blades(f, 0, 0.0, 0, 7, 0.12, '#7a8a3a', 0.09, 0.32)
            blades(f, 0.1, 0.0, 0.05, 5, 0.2, '#5f7433', 0.08, 0.2, 0.5)
    return fn


def buoy(f, c):
    f.lathe((0, -0.1, 0), [(0.04, 0), (0.11, 0.06), (0.12, 0.12)], CREAM, 10)
    f.lathe((0, 0.02, 0), [(0.12, 0), (0.1, 0.08), (0.03, 0.13), (0.02, 0.28), (0, 0.28)], CORAL, 10)


def rod(f, c):  # held in the hand, along +y
    f.pipe([(0, -0.25, 0), (0, 0.9, 0), (0, 1.9, 0.05)], [0.035, 0.024, 0.01], WOOD3, 6)


def can(f, c):
    f.lathe((0, 0, 0), [(0.13, 0), (0.12, 0.22)], '#7cb9d6', 10)
    f.pipe([(0, 0.06, 0.1), (0, 0.24, 0.32)], [0.035, 0.028], '#7cb9d6', 6)
    f.hoop((0, 0.24, -0.02), 0.1, 0.02, '#4c89a6', (0, 0, 90), 10, 4)


ALL = {n: (fn, 0, s) for n, fn, s in (('pier0', pier_old, 14), ('pier1', pier_new, 14), ('bridge', bridge, 15), ('rowboat', rowboat, 3.4), ('bibiboat', bibiboat, 5), ('ferry', ferry, 13), ('bell', bell, 2.4), ('mud0', mudbell(False), 2),
                                      ('mud1', mudbell(True), 2.6), ('frame', frame, 4.6), ('stump', stump, 3.6), ('site', site, 3), ('shrine', shrine, 2.4), ('buoy', buoy, 0.8), ('rod', rod, 2.6), ('can', can, 1))}
for n in ('wood', 'stone', 'rope', 'glass', 'curio', 'clam', 'crab', 'kelp'):
    ALL['d-' + n] = (drift(n), 0, 1.5)

if __name__ == '__main__':
    run(ALL, os.path.join(here, '..', 'assets'), 1.0, view=25, high=5)
