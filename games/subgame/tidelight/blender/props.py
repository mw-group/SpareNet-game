"""Everything along the causeway: the road itself, what lies on it, what can be taken and what stands in the sea.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P props.py -- [name ...] [--look folder]

Writes assets/<name>.glb. One unit is one metre, the runner looks along z and mostly sees the side towards -z.
"""

import math
import os
import sys

import bpy
import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
import forge as F  # noqa: E402
import sculpt as S  # noqa: E402
from forge import Forge, count  # noqa: E402
from sculpt import Clay, bake, dress, motion, picture, save, skeleton, turn  # noqa: E402

F.FRONT = S.FRONT = -1  # the runner is behind everything, so the near sides face -z
LANE, TILE, HOLE = 2.2, 8, 2.3
STONE, SLAB, SLAB2, KERB, MOSS, MOSS2 = '#b8a382', '#ecdcb9', '#d6c19a', '#c4ab88', '#86ad68', '#5f8a52'
WOOD, WOOD2, BARK, BARK2, ROPE, NET = '#c08250', '#7d4e33', '#9a6a45', '#6b4630', '#e9d6a8', '#5cbcae'
ROCK, ROCK2, WHITE, RED, RED2, TEAL, TEAL2 = '#8f91aa', '#53566f', '#fbf4e6', '#e8594e', '#b53b3b', '#2f9c95', '#1f6f74'
YELLOW, LAMP, CORAL, CORAL2, LEAF, LEAF2, BRASS = '#ffc94d', '#fff3b8', '#ff7f6e', '#e0574e', '#4fa772', '#2d7a58', '#dba645'
X = 'x'
SIDEWAYS = (0, 0, 90)


def rng(seed):
    return np.random.default_rng(seed)


# ── the road ──
def slabs(f, z0, z1, seed):
    r = rng(seed)
    w, long = LANE * 3 + 0.7, z1 - z0
    f.block((0, -0.8, (z0 + z1) / 2), (w - 0.1, 1.5, long), STONE, 0, color2='#7f6d5c', vary=0)
    # The sides show courses of hewn stone.
    for s in (-1, 1):
        for row in range(2):
            n = max(1, round(long / 2))
            for i in range(n):
                z = z0 + (i + 0.5) * long / n
                f.block((s * (w / 2 - 0.02), -0.34 - row * 0.52, z), (0.18, 0.46, long / n - 0.06), [STONE, '#a8937a', '#c2ac8a'][int(r.integers(3))], 0, vary=0.05)
        n = max(1, round(long / 1.33))
        for i in range(n):
            f.block((s * (w / 2 - 0.1), 0.1, z0 + (i + 0.5) * long / n), (0.44, 0.36, long / n - 0.05), KERB, 0.06, turn=(0, float(r.uniform(-1.5, 1.5)), 0), vary=0.09)
    for lane in (-1, 0, 1):
        n = max(1, round(long / 2))
        for i in range(n):
            z, q = z0 + (i + 0.5) * long / n, long / n
            kind = int(r.integers(4))
            a = LANE - 0.14
            pieces = [(0, 0, a, q - 0.1)] if kind < 2 else [(-a * 0.24, 0, a * 0.52 - 0.05, q - 0.1), (a * 0.265, 0, a * 0.47 - 0.05, q - 0.1)] if kind == 2 else [(0, -q * 0.24, a, q * 0.5 - 0.1), (0, q * 0.25, a, q * 0.5 - 0.1)]
            for dx, dz, sx, sz in pieces:
                f.block((lane * LANE + dx, -0.03 + float(r.uniform(-0.008, 0.008)), z + dz), (sx, 0.13, sz), SLAB2 if r.random() < 0.34 else SLAB, 0.035, vary=0.05, edge=1.08)


def moss(c, z0, z1, seed):
    r = rng(seed + 50)
    for i in range(int((z1 - z0) * 0.8)):
        lane = int(r.integers(-1, 3)) - 0.5
        x, z = (lane * LANE + float(r.uniform(-0.1, 0.1))), float(r.uniform(z0 + 0.4, z1 - 0.4))
        c.egg((x, 0.02, z), (float(r.uniform(0.1, 0.18)), 0.05, float(r.uniform(0.2, 0.45))), MOSS if i % 2 else MOSS2, X, 0.05)
    for s in (-1, 1):  # tufts and shells at the kerb
        for i in range(3):
            z = float(r.uniform(z0 + 0.4, z1 - 0.4))
            c.egg((s * (LANE * 1.5 + 0.02), 0.06, z), (0.14, 0.09, 0.3), MOSS2 if i % 2 else MOSS, X, 0.05)


def road(seed):
    def fn(f, c):
        slabs(f, -TILE / 2, TILE / 2, seed)
        moss(c, -TILE / 2, TILE / 2, seed)
    return fn


def road_hole(f, c):
    slabs(f, -TILE / 2, -HOLE, 5)
    slabs(f, HOLE, TILE / 2, 9)
    r = rng(8)
    for d in (-1, 1):
        for i, x in enumerate((-3.1, -2.1, -0.9, 0.2, 1.3, 2.4, 3.2)):
            s = float(r.uniform(0.32, 0.55))
            f.block((x, -0.55 - float(r.uniform(0, 0.35)), d * (HOLE - 0.12 - float(r.uniform(0, 0.25)))), (s * 1.5, s, s * 1.2), [STONE, KERB, SLAB2][i % 3], 0.05, turn=tuple(float(v) for v in r.uniform(-28, 28, 3)), rough=0.04)


def post(f, c):
    f.lathe((0, 0, 0), [(0.27, 0), (0.25, 0.16), (0.16, 0.24)], ROCK, 8, color2=ROCK2, smooth=False)
    f.pipe([(0, 0.1, 0), (0.02, 0.9, 0), (0, 1.72, 0)], [0.12, 0.1, 0.095], WOOD, 7, color2=WOOD2)
    f.lathe((0, 1.7, 0), [(0.13, 0), (0.13, 0.05), (0, 0.13)], BRASS, 8)
    for s in (-1, 1):  # a lantern on either side
        f.pipe([(0, 1.5, 0), (0.18 * s, 1.68, 0), (0.33 * s, 1.62, 0)], 0.03, WOOD2, 5)
        f.lathe((0.33 * s, 1.5, 0), [(0.13, 0), (0.07, 0.07), (0.02, 0.12)], TEAL2, 7)
        f.lathe((0.33 * s, 1.24, 0), [(0.06, 0), (0.11, 0.06), (0.115, 0.17), (0.09, 0.26)], '#fff0ae', 7, color2='#ffc45a', shine=True)
        f.lathe((0.33 * s, 1.19, 0), [(0.04, 0), (0.09, 0.03), (0.08, 0.06)], TEAL2, 7)
    f.hoop((0, 1.0, 0), 0.115, 0.03, ROPE, around=9, sides=5)
    f.hoop((0, 0.93, 0), 0.117, 0.03, ROPE, around=9, sides=5)


# ── in the way ──
def log(width):
    def fn(f, c):
        r = rng(int(width * 10))
        h = width / 2
        n = max(4, round(width / 0.45))
        prof = [(0.35 + float(r.uniform(-0.025, 0.02)), i * (width - 0.1) / n) for i in range(n + 1)]
        f.lathe((-h + 0.05, 0.4, 0), prof, BARK, 13, turn=(0, 0, -90), color2=None, smooth=False, vary=0.09)
        for i in range(round(width * 3.2)):  # ridges of the bark
            a = float(r.uniform(-30, 130))
            y, z = 0.4 + math.sin(math.radians(a)) * 0.345, -math.cos(math.radians(a)) * 0.345
            x, l = float(r.uniform(-h + 0.4, h - 0.4)), float(r.uniform(0.3, 0.7))
            f.block((x, y, z), (l, 0.05, 0.07), BARK2 if i % 3 else '#b07d54', 0.012, turn=(a - 90, 0, 0), vary=0.08)
        for s in (-1, 1):
            f.lathe((s * (h - 0.07), 0.4, 0), [(0.335, 0), (0.33, 0.12)], BARK2, 12, turn=(0, 0, -90 * s))
            f.lathe((s * (h + 0.045), 0.4, 0), [(0.3, 0), (0.29, 0.018)], '#f0d9a6', 12, turn=(0, 0, -90 * s))
            f.lathe((s * (h + 0.06), 0.4, 0), [(0.19, 0), (0.18, 0.014)], '#d9b57c', 10, turn=(0, 0, -90 * s))
            f.lathe((s * (h + 0.07), 0.4, 0), [(0.09, 0), (0.08, 0.014)], '#f0d9a6', 8, turn=(0, 0, -90 * s))
        c.rod((width * 0.2, 0.62, 0), (width * 0.2 + 0.16, 1.02, -0.05), 0.11, 0.07, BARK, X, 0.06)
        c.egg((width * 0.2 + 0.2, 1.08, -0.06), (0.17, 0.09, 0.13), LEAF, X, 0.02)
        for i in range(round(width * 1.3)):
            x = -h + 0.45 + i * (width - 0.9) / max(1, round(width * 1.3) - 1)
            c.egg((x, 0.72, -0.12), (float(r.uniform(0.18, 0.3)), 0.08, 0.2), MOSS if i % 2 else LEAF, X, 0.04)
            if i % 2 == 0:  # toadstools
                c.rod((x + 0.12, 0.74, -0.22), (x + 0.12, 0.84, -0.26), 0.03, 0.03, WHITE, X, 0.01)
                c.egg((x + 0.12, 0.87, -0.27), (0.085, 0.05, 0.085), CORAL, X, 0.008)
    return fn


def net(width):
    def fn(f, c):
        h = width / 2
        for s in (-1, 1):
            f.lathe((s * h, 0, 0), [(0.32, 0), (0.29, 0.14), (0.17, 0.26)], ROCK, 8, color2=ROCK2, smooth=False)
            f.pipe([(s * h, 0.1, 0), (s * (h - 0.03), 1.6, 0), (s * h, 3.05, 0)], [0.13, 0.11, 0.1], WOOD, 8, color2=WOOD2)
            f.lathe((s * h, 3.03, 0), [(0.1, 0), (0.2, 0.08), (0.21, 0.2), (0.12, 0.32), (0, 0.36)], RED, 10, color2=RED2)
            for y in (2.72, 2.79, 2.86):
                f.hoop((s * h, y, 0), 0.115, 0.032, ROPE, around=9, sides=5)
        n = max(4, round(width / 0.36))
        sag = lambda x, k=1.0: 0.12 * k * (1 - (x / h) ** 2)  # noqa: E731
        xs = [-h + i * width / (2 * n) for i in range(2 * n + 1)]
        f.pipe([(x, 2.82 - sag(x), 0) for x in xs[::2]], 0.045, ROPE, 5)
        # Diamond meshes.
        rows = 5
        y0, y1 = 1.28, 2.8
        at = lambda i, j: (-h + i * width / n, y1 - (y1 - y0) * j / rows - sag(-h + i * width / n) * (1 - j / rows), 0.03 * math.sin(i * 1.7 + j))  # noqa: E731
        for j in range(rows):
            for i in range(n + 1):
                for d in (-0.5, 0.5):
                    a, b = i + (0.5 if j % 2 else 0), i + (0.5 if j % 2 else 0) + d
                    if 0 <= a <= n and 0 <= b <= n:
                        f.pipe([at(a, j), at(b, j + 1)], 0.02, NET, 3, vary=0.1)
        f.pipe([(x, 1.24, 0) for x in xs[::2]], 0.04, ROPE, 5)
        m = round(width / 0.5)
        for i in range(m + 1):  # the floats mark the edge that has to be ducked under
            f.lathe((-h + 0.12 + i * (width - 0.24) / m, 1.06, 0), [(0, 0), (0.13, 0.05), (0.16, 0.14), (0.13, 0.24), (0, 0.29)], CORAL if i % 2 else YELLOW, 9, color2=CORAL2 if i % 2 else '#e09a2b')
    return fn


def rock(f, c):
    r = rng(3)
    c.egg((0, 0.8, 0), (0.86, 1.2, 0.74), ROCK, X, 0.12, turn(4, 20, 6), ROCK2)
    c.egg((0.2, 1.55, 0.05), (0.52, 0.72, 0.5), '#a3a5bd', X, 0.12, turn(0, 10, -10))
    c.egg((0.55, 0.32, -0.35), (0.5, 0.44, 0.46), ROCK, X, 0.08, None, ROCK2)
    c.egg((-0.6, 0.24, -0.35), (0.46, 0.34, 0.4), '#7d7f98', X, 0.08, None, ROCK2)
    c.egg((0.1, 2.16, 0.03), (0.44, 0.17, 0.4), MOSS, X, 0.05)
    c.egg((-0.35, 1.62, -0.36), (0.3, 0.13, 0.2), MOSS2, X, 0.05)
    c.rod((-0.2, 2.1, -0.2), (-0.36, 1.78, -0.42), 0.08, 0.05, MOSS, X, 0.05)
    for i in range(5):  # a starfish holds on at the front
        a = 2 * math.pi * i / 5 + 0.3
        c.rod((0.22, 1.12, -0.7), (0.22 + math.sin(a) * 0.27, 1.12 + math.cos(a) * 0.27, -0.7 + math.cos(a) * 0.02), 0.1, 0.045, CORAL, X, 0.05, '#ffb09c')
    for i in range(9):  # barnacles
        a = float(r.uniform(-1.3, 1.3))
        c.egg((math.sin(a) * 0.8, float(r.uniform(0.3, 0.8)), -math.cos(a) * 0.7), (0.06, 0.06, 0.05), WHITE, X, 0.015)


def boat(hull, hull2, trim):
    def fn(f, c):
        # Flat deck at 1.1: the runner lands on it and runs along.
        n = 8
        prof = [(-2.95, 0.42, 0.25), (-2.5, 0.72, 0.12), (-1.5, 0.86, 0.05), (0, 0.9, 0.03), (1.5, 0.84, 0.06), (2.4, 0.62, 0.16), (2.95, 0.22, 0.34)]
        for (za, wa, ya), (zb, wb, yb) in zip(prof, prof[1:]):
            c_, L = (za + zb) / 2, zb - za
            for k, (y, h, m, col) in enumerate(((0.24, 0.3, 0.78, hull2), (0.52, 0.28, 0.94, hull), (0.8, 0.28, 1.0, hull))):
                pts = [(za, wa * m), (zb, wb * m)]
                for s in (-1, 1):
                    f.plate((0, 0, 0), [(0, 0), (1, 0), (1, 1), (0, 1)], 0.001, col, 0) if False else None
                    ang = math.degrees(math.atan2((wb - wa) * m * s, L))
                    f.block((s * (wa + wb) / 2 * m, y, c_), (0.11, h, math.hypot(L, (wb - wa) * m) + 0.05), col, 0.03, turn=(0, ang, 0), vary=0.07)
                del pts
        f.block((0, 0.45, 0), (1.3, 0.75, 4.6), hull2, 0.05)
        f.block((0, 0.5, -2.86), (0.95, 0.82, 0.14), hull, 0.05)
        for i in range(6):  # planks of the deck
            f.block((-0.625 + i * 0.25, 1.06, -0.1), (0.235, 0.07, 4.7 if 0 < i < 5 else 4.0), [WOOD, '#cf9160', '#b67847'][i % 3], 0.012, vary=0.06)
        for z in (-1.45, 0, 1.45):
            f.block((0, 1.085, z), (1.5, 0.045, 0.14), WOOD2, 0.012)
        for (za, wa, _), (zb, wb, _) in zip(prof, prof[1:]):
            for s in (-1, 1):
                f.pipe([(s * wa, 1.0, za), (s * wb, 1.0, zb)], 0.085, trim, 7, vary=0)
        f.pipe([(-0.42, 1.0, -2.95), (0.42, 1.0, -2.95)], 0.085, trim, 7, vary=0)
        for s in (-1, 1):  # life rings hang on the sides
            f.hoop((s * 0.95, 0.66, 0.6), 0.22, 0.065, WHITE, SIDEWAYS, 12, 6)
        # A gilded star at the stern, which is what the runner sees.
        pts = [(math.sin(i * math.pi / 5) * (0.3 if i % 2 == 0 else 0.14), math.cos(i * math.pi / 5) * (0.3 if i % 2 == 0 else 0.14)) for i in range(10)]
        f.plate((0, 0.52, -2.96), pts, 0.07, BRASS, 0.015)
        f.lathe((0, 0.95, 2.85), [(0.1, 0), (0.12, 0.12), (0.06, 0.2), (0, 0.23)], BRASS, 8)
    return fn


def crab(f, c):
    c.egg((0, 0.46, 0), (0.62, 0.32, 0.44), CORAL, 'body', 0.05, None, CORAL2)
    c.egg((0, 0.3, 0.0), (0.5, 0.2, 0.36), '#ffd0a8', 'body', 0.03)
    for x, z in ((-0.25, 0.1), (0.2, 0.18), (0.0, -0.1), (0.33, -0.05), (-0.38, -0.08)):
        c.egg((x, 0.7 - abs(x) * 0.18, z), (0.07, 0.04, 0.07), '#ffb3a0', 'body', 0.02)
    for n, s in (('L', -1), ('R', 1)):
        c.rod((0.17 * s, 0.68, -0.2), (0.2 * s, 0.94, -0.25), 0.045, 0.04, CORAL2, 'eyes', 0.03)
        c.egg((0.2 * s, 1.0, -0.26), (0.125, 0.135, 0.12), WHITE, 'eyes', 0.01)
        c.egg((0.19 * s, 1.0, -0.365), (0.062, 0.075, 0.03), '#2a2036', 'eyes', 0.004)
        c.rod((0.5 * s, 0.46, -0.12), (0.82 * s, 0.5, -0.3), 0.1, 0.09, CORAL2, 'claw' + n, 0.04)
        c.egg((0.98 * s, 0.66, -0.36), (0.2, 0.26, 0.15), CORAL, 'claw' + n, 0.04, turn(0, 0, -16 * s), CORAL2)
        c.rod((1.02 * s, 0.82, -0.38), (0.96 * s, 1.06, -0.4), 0.09, 0.03, CORAL, 'claw' + n, 0.03)
        c.rod((0.86 * s, 0.76, -0.38), (0.8 * s, 0.96, -0.4), 0.065, 0.025, CORAL2, 'claw' + n, 0.02)
        for i, z in enumerate((-0.16, 0.08, 0.3)):
            leg = 'legs' + n + str(i % 2)
            c.rod((0.5 * s, 0.38, z), (0.82 * s, 0.42, z * 1.4), 0.06, 0.05, CORAL2, leg, 0.03)
            c.rod((0.82 * s, 0.42, z * 1.4), (0.98 * s, 0.05, z * 1.7), 0.05, 0.022, CORAL, leg, 0.02)
    c.rod((-0.1, 0.42, -0.42), (0.1, 0.42, -0.42), 0.025, 0.025, '#8e2f33', 'body', 0.01)


CRAB = {'body': (None, (0, 0.2, 0), (0, 0.6, 0)), 'eyes': ('body', (0, 0.68, -0.2), (0, 1.0, -0.25))}
for n, s in (('L', -1), ('R', 1)):
    CRAB['claw' + n] = ('body', (0.5 * s, 0.46, -0.12), (0.98 * s, 0.7, -0.36))
    for i in range(2):
        CRAB['legs' + n + str(i)] = ('body', (0.5 * s, 0.38, 0.1 * i), (0.9 * s, 0.3, 0.1 * i))


def scuttle(arm):
    """Legs in two sets that take turns, claws that open and close the arms, eyes that look about."""
    frames = []
    for i in range(9):
        k = 2 * math.pi * i / 8
        a, b = math.sin(k), math.cos(k)
        pose = {'body': dict(move=(0, 0.02 * math.cos(2 * k), 0), turn=(0, 0, 2.5 * a)), 'eyes': dict(turn=(0, 9 * a, 0)), 'clawL': dict(turn=(0, 7 * b, -9 * a)), 'clawR': dict(turn=(0, 7 * b, -9 * a))}
        for n, s in (('L', -1), ('R', 1)):
            for j in range(2):
                w = a if (j == 0) == (n == 'L') else -a
                pose['legs' + n + str(j)] = dict(turn=(0, 14 * w, 13 * s * max(0, w)))
        frames.append((0.5 * i / 8, pose))
    motion(arm, 'walk', frames, True)
    # Somebody comes near: claws up and snapping, eyes high. The legs go on walking.
    up = []
    for t, p in frames:
        k = 2 * math.pi * t / 0.5
        q = dict(p)
        q.update(body=dict(move=(0, 0.06, 0), turn=(-10, 0, 2.5 * math.sin(k))), eyes=dict(turn=(-8, 0, 0)), clawL=dict(turn=(-24 - 16 * math.cos(k), 0, -34 - 10 * math.sin(k))), clawR=dict(turn=(-24 + 16 * math.cos(k), 0, 34 - 10 * math.sin(k))))
        up.append((t, q))
    motion(arm, 'snap', up, True)


# ── to take ──
def light(f, c):
    f.lathe((0, 0, 0), [(0, -0.34), (0.27, -0.02), (0.29, 0.03), (0, 0.4)], '#ffcf33', 6, color2='#ff8a1c', shine=True, smooth=False)
    f.hoop((0, 0.0, 0), 0.31, 0.035, '#fff3bd', around=12, sides=5, shine=True)


def shell(f, c):
    for i in range(9):  # ribs of a scallop
        a = math.radians(-72 + i * 18)
        k = 0.62 - 0.06 * abs(i - 4) / 4
        c.rod((0, -0.42, 0), (math.sin(a) * k, -0.42 + math.cos(a) * k * 1.62, 0), 0.05, 0.105, '#ffb7da' if i % 2 else '#ff8fc4', X, 0.02, '#fff0f8', 0.9)
    c.rod((-0.2, -0.44, 0), (0.2, -0.44, 0), 0.08, 0.08, '#ff8fc4', X, 0.03)
    c.egg((0, -0.05, -0.12), (0.12, 0.12, 0.12), '#fffaf0', X, 0.004)


def kite(big):
    def fn(f, c):
        k = 2.0 if big else 1.0
        g, g2 = '#8fe07a', '#4fb56a'
        top, side, low = (0, 0.75 * k), (0.62 * k, 0.12 * k), (0, -0.78 * k)
        for s in (-1, 1):  # four fields of cloth, a little folded along the spine
            f.plate((0, 0, 0), [top, (side[0] * s, side[1]), (0, side[1])], 0.05 * k, g if s > 0 else '#fff3c4', 0.012, (0, 9 * s, 0))
            f.plate((0, 0, 0), [low, (side[0] * s, side[1]), (0, side[1])], 0.05 * k, '#fff3c4' if s > 0 else g2, 0.012, (0, 9 * s, 0))
        f.pipe([(0, top[1] + 0.05, -0.05 * k), (0, low[1] - 0.05, -0.05 * k)], 0.028 * k, WOOD2, 6)
        f.pipe([(-side[0] - 0.04, side[1], -0.12 * k), (0, side[1], -0.05 * k), (side[0] + 0.04, side[1], -0.12 * k)], 0.026 * k, WOOD2, 6)
        f.lathe((0, side[1], -0.09 * k), [(0.09 * k, 0), (0.07 * k, 0.03 * k), (0, 0.04 * k)], CORAL, 10, turn=(-90, 0, 0))
        n = 3 if big else 4
        pts = [(0.09 * k * math.sin(i * 1.1), low[1] - i * 0.17 * k, 0) for i in range(n + 1)]
        f.pipe(pts, 0.012 * k, WHITE, 4)
        for i, p in enumerate(pts[1:]):
            for s in (-1, 1):
                f.plate(p, [(0, 0), (0.12 * k * s, 0.06 * k), (0.12 * k * s, -0.06 * k)], 0.03 * k, [CORAL, YELLOW][i % 2], 0.004)
    return fn


# ── at sea ──
def lighthouse(f, c):
    r = rng(12)
    for i in range(11):
        a = i / 11 * 2 * math.pi
        q = float(r.uniform(2.7, 3.5))
        s = float(r.uniform(0.9, 1.35))
        c.egg((math.sin(a) * q, float(r.uniform(-0.6, 0.2)), math.cos(a) * q), (s * 1.3, s, s * 1.2), [ROCK, '#7d7f98', '#a3a5bd'][i % 3], X, 0.4, turn(float(r.uniform(-20, 20)), float(r.uniform(0, 90)), 0), ROCK2)
    c.egg((0, 0.1, 0), (3.7, 1.25, 3.7), '#9a9cb4', X, 0.4, None, ROCK2)
    for i in range(7):
        a = i / 7 * 2 * math.pi + 0.5
        c.egg((math.sin(a) * 2.7, 1.1, math.cos(a) * 2.7), (0.9, 0.28, 0.75), MOSS if i % 2 else MOSS2, X, 0.2)
    prof = lambda y: 2.02 - 0.092 * (y - 1.0) + 0.0022 * (y - 1.0) ** 2  # noqa: E731
    edges = [0.9, 3.1, 5.3, 7.5, 9.7, 11.7]
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        f.lathe((0, 0, 0), [(prof(a) + (0.16 if i == 0 else 0), a), (prof((a + b) / 2), (a + b) / 2), (prof(b), b)], RED if i % 2 else WHITE, 18, color2=RED2 if i % 2 else '#dcd0bd')
        f.hoop((0, b, 0), prof(b) + 0.02, 0.06, WHITE if i % 2 == 0 else RED, around=18, sides=5)
    # Gallery with its railing.
    f.lathe((0, 11.65, 0), [(1.15, 0), (1.75, 0.3), (1.78, 0.45), (1.2, 0.46)], TEAL2, 18, color2='#174f57')
    for i in range(14):
        a = i / 14 * 2 * math.pi
        f.pipe([(math.sin(a) * 1.68, 12.05, math.cos(a) * 1.68), (math.sin(a) * 1.68, 12.75, math.cos(a) * 1.68)], 0.035, TEAL, 5)
    for y in (12.42, 12.75):
        f.hoop((0, y, 0), 1.68, 0.04, TEAL, around=20, sides=5)
    # Lantern room: a glowing drum behind bars, copper roof.
    f.lathe((0, 12.1, 0), [(1.02, 0), (1.02, 0.4)], WHITE, 12)
    f.lathe((0, 12.45, 0), [(0.88, 0), (0.92, 0.75), (0.88, 1.5)], '#fff6c8', 12, shine=True)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        f.pipe([(math.sin(a) * 0.98, 12.45, math.cos(a) * 0.98), (math.sin(a) * 0.98, 13.98, math.cos(a) * 0.98)], 0.045, TEAL2, 5)
    f.hoop((0, 13.2, 0), 0.99, 0.035, TEAL2, around=16, sides=5)
    f.lathe((0, 13.9, 0), [(1.4, 0), (1.36, 0.12), (0.95, 0.6), (0.4, 1.0), (0.12, 1.2), (0.1, 1.35)], RED, 16, color2=RED2)
    f.lathe((0, 15.2, 0), [(0.1, 0), (0.24, 0.16), (0.2, 0.34), (0.04, 0.46), (0.03, 0.95), (0, 1.0)], BRASS, 10)
    # Door and lit windows on the side of the road.
    for yaw in (180, 235, 110):
        t = math.radians(yaw)
        for y in (4.2, 6.4, 8.6):
            q = prof(y) - 0.02
            f.block((math.sin(t) * q, y, math.cos(t) * q), (0.62, 0.92, 0.16), '#f4e8d2', 0.04, turn=(0, yaw, 0))
            f.block((math.sin(t) * (q + 0.06), y, math.cos(t) * (q + 0.06)), (0.4, 0.68, 0.12), '#ffd76a', 0.02, turn=(0, yaw, 0), color2='#ffab45', shine=True)
    t, q = math.radians(215), prof(1.9) + 0.02
    f.block((math.sin(t) * q, 1.95, math.cos(t) * q), (1.12, 1.8, 0.24), '#f4e8d2', 0.06, turn=(0, 215, 0))
    f.block((math.sin(t) * (q + 0.08), 1.88, math.cos(t) * (q + 0.08)), (0.82, 1.55, 0.2), TEAL, 0.05, turn=(0, 215, 0), color2=TEAL2)


def stack(f, c):
    r = rng(21)
    for i, (x, y, z, s, h) in enumerate([(0, 1.6, 0, 1.9, 3.0), (0.3, 3.4, 0.1, 1.45, 1.7), (1.9, 0.6, -0.8, 1.2, 1.8), (-1.5, 0.3, 0.7, 1.1, 1.4), (0.9, 0.1, 1.4, 1.2, 1.0)]):
        c.egg((x, y, z), (s, h, s * 0.92), [ROCK, '#a3a5bd', '#7d7f98'][i % 3], X, 0.35, turn(float(r.uniform(-8, 8)), float(r.uniform(0, 90)), float(r.uniform(-8, 8))), ROCK2)
    for y, q in ((1.2, 1.95), (2.4, 1.9), (3.5, 1.55)):  # bands in the stone
        c.egg((0.05, y, 0), (q, 0.12, q * 0.94), '#c0a99a', X, 0.1)
    c.egg((0.3, 4.95, 0.1), (1.25, 0.3, 1.1), MOSS, X, 0.12)
    c.egg((1.9, 2.2, -0.8), (0.8, 0.22, 0.75), MOSS2, X, 0.12)
    for x, z in ((-0.7, -0.6), (0.9, -0.7), (0.3, 1.0)):
        c.rod((x * 0.9 + 0.3, 4.85, z), (x * 1.15 + 0.3, 4.2, z * 1.25), 0.17, 0.07, MOSS2, X, 0.1)


def isle(f, c):
    c.egg((0, -0.5, 0), (4.3, 1.0, 3.8), '#ecd7a8', X, 0.3, None, '#c9a878')
    c.egg((-0.2, 0.15, 0), (3.1, 0.75, 2.6), MOSS, X, 0.25, None, MOSS2)
    for x, z, s in ((2.9, 1.2, 0.8), (-3.0, -1.2, 0.9), (2.5, -1.9, 0.6)):
        c.egg((x, 0.15, z), (s, s * 0.7, s * 0.8), ROCK, X, 0.1, None, ROCK2)
    for x, z, h, lean in ((-0.5, 0, 4.6, 0.6), (1.4, -0.7, 3.1, -0.5)):  # wind-bent pines with round crowns
        c.rod((x, 0.5, z), (x + lean * 0.4, h * 0.55, z), 0.2, 0.15, BARK, X, 0.08, BARK2)
        c.rod((x + lean * 0.4, h * 0.55, z), (x + lean, h, z), 0.15, 0.09, BARK, X, 0.05)
        for i, (dx, dy, dz, s) in enumerate([(0, 0.35, 0, 1.0), (-0.75, -0.25, 0.2, 0.78), (0.8, -0.35, -0.1, 0.8), (0.1, -0.7, -0.7, 0.66), (0.1, -0.6, 0.75, 0.66)]):
            k = h / 4.6
            c.egg((x + lean + dx * k, h + dy * k, z + dz * k), (s * 1.1 * k, s * 0.55 * k, s * k), LEAF if i % 2 == 0 else LEAF2, X, 0.12, None, LEAF2)


def hut(f, c):
    for x in (-1, 1):
        for z in (-1, 1):
            f.pipe([(x * 1.18, -1.3, z * 1.18), (x, 1.6, z)], 0.12, WOOD, 7, color2=WOOD2)
        f.pipe([(x * 1.1, -0.2, -1.1), (x * 1.02, 1.2, 1.02)], 0.06, WOOD2, 5)
    for i in range(7):
        f.block((-1.35 + i * 0.45, 1.62, 0), (0.42, 0.14, 3.2), [WOOD, '#cf9160', '#b67847'][i % 3], 0.02)
    f.block((0, 2.55, 0.1), (2.2, 1.8, 2.2), WHITE, 0.04, color2='#d9c8ab')
    for s in (-1, 1):
        for z in (-1, 1):
            f.block((s * 1.1, 2.55, 0.1 + z * 1.1), (0.16, 1.85, 0.16), WOOD2, 0.02)
        for k in range(4):  # rows of shingles
            f.block((s * (1.42 - k * 0.38), 3.42 + k * 0.29, 0.1), (0.62, 0.12, 2.9 + 0.05 * (k % 2)), [RED, '#d44b45', '#ee6a5b', RED][k], 0.03, turn=(0, 0, -s * 37), vary=0.06)
    f.plate((0, 3.4, 0.1), [(-1.1, 0), (1.1, 0), (0, 0.95)], 2.2, WHITE, 0.02)
    f.block((0, 4.52, 0.1), (0.26, 0.16, 3.0), RED2, 0.04)
    f.lathe((0.6, 3.9, 0.5), [(0.2, 0), (0.18, 0.75), (0.24, 0.78), (0.24, 0.9)], ROCK, 8, color2=ROCK2)
    for at, yaw in (((-0.45, 2.65, -1.02), 0), ((-1.12, 2.65, 0.2), 90), ((1.12, 2.65, 0.2), 90)):
        f.block(at, (0.74, 0.84, 0.1), WOOD2, 0.02, turn=(0, yaw, 0))
        out = (at[0] * (1.03 if yaw else 1), at[1], at[2] - (0 if yaw else 0.05))
        f.block(out, (0.56, 0.66, 0.1), '#ffd76a', 0.01, turn=(0, yaw, 0), color2='#ffab45', shine=True)
    f.block((0.5, 2.35, -1.02), (0.62, 1.3, 0.1), TEAL, 0.03, color2=TEAL2)
    f.pipe([(-1.5, 2.35, -1.5), (1.5, 2.35, -1.5)], 0.045, WOOD2, 5)
    for x in (-1.5, -0.5, 0.5, 1.5):
        f.pipe([(x, 1.65, -1.5), (x, 2.38, -1.5)], 0.045, WOOD2, 5)
    f.hoop((-1.0, 2.05, -1.56), 0.24, 0.07, CORAL, (90, 0, 0), 12, 6)


def sail(f, c):
    c.egg((0, 0.32, 0), (0.78, 0.52, 2.1), WOOD, X, 0.05, None, WOOD2)
    c.hole((0, 0.92, 0), (0.62, 0.42, 1.8), '#8a5836')
    f.pipe([(0, 0.4, 0.3), (0.02, 3.0, 0.28), (0, 5.4, 0.22)], [0.085, 0.07, 0.045], WOOD, 7, color2=WOOD2)
    f.pipe([(0, 1.12, 0.25), (0.1, 1.05, -1.95)], 0.05, WOOD2, 6)
    # Sails with a belly: strips from mast to edge, striped.
    for i in range(8):
        a, b = i / 8, (i + 1) / 8
        y0, y1 = 1.2 + a * 3.9, 1.2 + b * 3.9
        l0, l1 = 2.05 * (1 - a), 2.05 * (1 - b)
        belly = 0.12 * math.sin(math.pi * (a + b) / 2)
        f.plate((belly, 0, 0.2), [(0, y0), (l0, y0), (max(l1, 0.02), y1), (0, y1)], 0.05, WHITE if i % 3 else CORAL, 0.0, turn=(0, 90, 0), vary=0.02)
    for i in range(6):
        a, b = i / 6, (i + 1) / 6
        l0, l1 = 1.35 * (1 - a), 1.35 * (1 - b)
        f.plate((0.08 * math.sin(math.pi * (a + b) / 2), 0, 0.38), [(0, 1.2 + a * 3.2), (0, 1.2 + b * 3.2), (-max(l1, 0.02), 1.2 + b * 3.2), (-l0, 1.2 + a * 3.2)], 0.05, YELLOW if i % 2 else '#ffdf8a', 0.0, turn=(0, 90, 0), vary=0.02)
    f.plate((0, 5.35, 0.22), [(0, 0), (0.5, 0.13), (0, 0.27)], 0.03, RED, 0.0, turn=(0, 90, 0))


def buoy(f, c):
    f.lathe((0, -0.4, 0), [(0.5, 0), (0.78, 0.2), (0.82, 0.55), (0.66, 0.8), (0.4, 0.88)], RED, 14, color2=RED2)
    f.hoop((0, 0.06, 0), 0.82, 0.07, WHITE, around=14, sides=6)
    for i in range(4):
        a = i / 4 * 2 * math.pi + 0.78
        f.pipe([(math.sin(a) * 0.42, 0.45, math.cos(a) * 0.42), (math.sin(a) * 0.14, 1.75, math.cos(a) * 0.14)], 0.05, WHITE, 5)
    f.hoop((0, 1.1, 0), 0.29, 0.04, WHITE, around=10, sides=5)
    f.lathe((0, 1.72, 0), [(0.24, 0), (0.26, 0.06), (0.1, 0.08)], TEAL2, 10)
    f.lathe((0, 1.78, 0), [(0.15, 0), (0.18, 0.14), (0.14, 0.28), (0, 0.33)], '#ffdf7a', 10, shine=True)


def coral(f, c):
    c.egg((0, -0.4, 0), (1.25, 0.5, 0.95), ROCK, X, 0.1, None, ROCK2)
    for x, z, h, col, tip, lean in ((0, 0, 1.6, CORAL, '#ffc0ae', 0.25), (0.7, 0.2, 1.15, '#ff9fc0', '#ffe0ea', 0.35), (-0.65, -0.15, 1.0, '#ffb060', '#ffe6b8', -0.35)):
        c.rod((x, -0.3, z), (x + lean * 0.4, h * 0.5, z), 0.17, 0.13, col, X, 0.06)
        for d, k in ((-0.42, 0.95), (0.05, 1.15), (0.46, 0.85)):
            c.rod((x + lean * 0.4, h * 0.48, z), (x + lean * 0.5 + d, h * k, z + d * 0.3), 0.11, 0.075, col, X, 0.06, tip)
            c.egg((x + lean * 0.5 + d, h * k, z + d * 0.3), (0.1, 0.1, 0.1), tip, X, 0.03)
    c.egg((0.2, -0.02, -0.75), (0.34, 0.2, 0.26), '#8fd0b8', X, 0.05)


def tide(f, c):
    """The wave at the runner's heels, mostly seen from behind: a smooth back and a crest in clumps."""
    r = rng(5)
    for i in range(13):
        x = -13 + i * 2.1
        c.rod((x, 0.05 + 0.14 * math.sin(i * 1.3), -0.7), (x + 2.1, 0.05 + 0.14 * math.sin((i + 1) * 1.3), -0.7), 1.5, 1.5, '#37b3c4', X, 0.3)
        c.rod((x, -0.8, -2.0), (x + 2.1, -0.8, -2.0), 1.05, 1.05, '#2795b0', X, 0.5)
    for i in range(34):  # clumps of the crest, big and small by turns
        x = -13 + i * 0.79 + float(r.uniform(-0.15, 0.15))
        s = [0.62, 0.4, 0.52, 0.34][i % 4] * float(r.uniform(0.9, 1.15))
        c.egg((x, 1.35 + float(r.uniform(-0.08, 0.2)), 0.1 + float(r.uniform(-0.2, 0.25))), (s * 1.1, s * 0.85, s), '#ffffff', X, 0.12, None, '#c8f1f4')
        if i % 2:
            c.egg((x + 0.3, 1.0 + float(r.uniform(-0.1, 0.15)), 0.75), (s * 0.7, s * 0.6, s * 0.6), '#eafcfb', X, 0.1)


# name: (maker, faces of the soft part, size of the picture, crisp)
ALL = {
    'road0': (road(17), 260, 9), 'road1': (road(48), 260, 9), 'road2': (road(79), 260, 9), 'roadHole': (road_hole, 0, 9), 'post': (post, 0, 2.4),
    'log': (log(1.9), 360, 2.6), 'logWide': (log(LANE * 3), 760, 7.4), 'net': (net(2), 0, 4), 'netWide': (net(LANE * 3 + 0.4), 0, 8), 'rock': (rock, 900, 3),
    'boat0': (boat(TEAL, TEAL2, WHITE), 0, 6.4), 'boat1': (boat(RED, RED2, YELLOW), 0, 6.4), 'crab': (crab, 900, 2.6),
    'light': (light, 0, 1), 'shell': (shell, 420, 1.6), 'kite': (kite(False), 0, 2.4), 'kiteBig': (kite(True), 0, 4.4),
    'tide': (tide, 2600, 12),
    'lighthouse': (lighthouse, 900, 19), 'stack': (stack, 700, 8), 'isle': (isle, 900, 9.5), 'hut': (hut, 0, 7.5), 'sail': (sail, 320, 7), 'buoy': (buoy, 0, 3.2), 'coral': (coral, 520, 3.2),
}


def make(name, look):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S.MATERIALS.clear()
    fn, faces, size = ALL[name]
    f, c = Forge(len(name) * 7 + ord(name[0])), Clay()
    fn(f, c)
    soft = []
    if c.shapes:
        big = max(s['high'].max() for s in c.shapes) - min(s['low'].min() for s in c.shapes)
        soft = [bake(c, 'soft', max(0.014, big / (300 if name == 'tide' else 90)), faces, noise=0.03, shade=0.7, crisp=True)]
        if name != 'crab':
            soft[0].vertex_groups.clear()
    if f.pieces:
        f.bake('hard', reach=0.05 if 'kite' in name else min(0.6, size * 0.12), others=soft)
    if name in ('shell', 'kite', 'kiteBig'):  # presents keep their colours at night
        for m in bpy.data.materials:
            m.name = 'present_shine'
    arm = None
    if name == 'crab':
        arm = skeleton('crab', CRAB)
        dress(arm, soft)
        scuttle(arm)
    path = os.path.join(here, '..', 'assets', name + '.glb')
    save(path)
    print('MADE', name, os.path.getsize(path) // 1024, 'KB', count([o for o in bpy.data.objects if o.type == 'MESH']))
    if look:
        ends = [(o.matrix_world @ v.co).z for o in bpy.data.objects if o.type == 'MESH' for v in o.data.vertices]
        picture(os.path.join(look, name + '.png'), None, (), (205,), size, (max(ends) + min(ends)) / 2, 360, 0, 3.4, 1)


args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
look = args[args.index('--look') + 1] if '--look' in args else None
for n in [a for a in args if a in ALL] or list(ALL):
    make(n, look)
