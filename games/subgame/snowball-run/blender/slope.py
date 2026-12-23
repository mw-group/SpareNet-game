"""The snowy slope: land, snowball, fences and ice walls, bells, pines, the village, the snowman's head.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P slope.py -- [name ...] [--look folder]

Writes assets/<name>.glb. One unit is one metre; the player looks down the slope along z and sees the sides towards -z.
Whatever has 'Go' in its name is the same thing when the ball is big enough to break through it.
"""

import math
import os
import sys

import bmesh
import bpy
import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
import forge  # noqa: E402
import sculpt  # noqa: E402
from kit import blend, run, sheet  # noqa: E402
from sculpt import turn  # noqa: E402

forge.FRONT = sculpt.FRONT = -1
X = 'x'
TILE, FENCE = 24, 7.3
SNOW, SHADE, LIGHT, WHITE = '#8ab6f2', '#6f9ce2', '#b3d2fb', '#ffffff'
WOOD, WOOD2, WOOD3, STONE, STONE2 = '#c58546', '#a3672f', '#7a4a28', '#9398ae', '#666b84'
RED, RED2, GO, GO2, NO, NO2, COAL, CARROT, GOLD, GOLD2 = '#e4593f', '#b23a2a', '#5fe08a', '#2fae63', '#ff5d5d', '#c93a44', '#2c3048', '#ff8a3c', '#ffc93c', '#d8932a'


def rng(seed):
    return np.random.default_rng(seed)


# ── land ──
def waves(seed, n, low, high):
    r = rng(seed)
    return [(float(r.uniform(low, high)), float(r.uniform(low, high)), float(r.uniform(0, 6.28))) for _ in range(n)]


def ground(seed):
    big, small = waves(seed, 4, 0.25, 0.9), waves(seed + 1, 4, 0.8, 2.4)

    def height(x, z):
        side = np.abs(x)
        # Level where the ball rolls, a long drift on either side, softly rolling land beyond.
        drift = 0.95 * np.exp(-((side - 8.0) / 1.15) ** 2) + 0.42 / (1 + np.exp(-(side - 8.6) * 2.2))
        far = 1 / (1 + np.exp(-(side - 7.6) * 2.5))
        rows = np.clip(1 - np.abs(z) / (TILE / 2), 0, 1) ** 0.5  # the ends of all tiles fit together
        bump = sum(np.sin(a * x + b * z + c) for a, b, c in big) * 0.1
        return drift * (1 + 0.32 * np.sin(z * 2 * math.pi / TILE * 2 + np.sign(x)) * far) + far * rows * bump

    def color(x, y, z, up):
        rows = np.clip(1 - np.abs(z) / (TILE / 2), 0, 1) ** 0.5
        wind = sum(np.sin(a * x * 0.6 + b * z * 2.2 + c) for a, b, c in small) / 4 * rows
        near = np.abs(x) < 6
        c = blend(SHADE, SNOW, 0.62 + 0.3 * wind + 0.4 * near)
        c = c + (blend(SNOW, LIGHT, np.ones_like(x)) - c) * (np.clip((y - 0.35) / 0.9, 0, 0.85) + np.clip(wind - 0.35, 0, 0.4) * near)[:, None]
        return c * (1 - np.clip(1 - up, 0, 0.5) * 0.55)[:, None]

    def fn(f, c):
        xs = [-31, -25, -20, -16.5, -14, -12, -10.6, -9.6, -8.8, -8.2, -7.6, -7, -6.4, -5.6, -4.2, -2.8, -1.4, 0]
        xs = xs + [-v for v in xs[-2::-1]]
        sheet('land', xs, np.linspace(-TILE / 2, TILE / 2, 25), height, color)
        r = rng(seed + 9)
        for _ in range(5):  # stones and dry grass at the foot of the drifts
            s = 1 if r.random() < 0.5 else -1
            x, z = s * float(r.uniform(10, 13)), float(r.uniform(-11, 11))
            q = float(r.uniform(0.35, 0.7))
            f.lathe((x, 0.2, z), [(q, 0), (q * 0.9, q * 0.5), (q * 0.4, q * 0.9), (0, q)], STONE, 7, smooth=False, color2=STONE2, turn=(0, float(r.uniform(0, 90)), 8))
            f.lathe((x + 0.03, 0.22 + q * 0.62, z), [(q * 0.72, 0), (q * 0.5, q * 0.34), (0, q * 0.48)], WHITE, 8)
    return fn


def powder(f, c):
    """A field of deep fresh snow: heaps in rows, blue in the hollows, sparkles that say "take me"."""
    r = rng(5)
    heaps = [(((i % 5) - 2) * 1.02 + float(r.uniform(-0.25, 0.25)), i // 5 * 1.75 - 11.6 + float(r.uniform(-0.35, 0.35)), float(r.uniform(0.5, 0.78)), float(r.uniform(0.24, 0.42))) for i in range(70)]

    def height(x, z):
        edge = 2.62 + 0.14 * np.sin(z * 1.9) + 0.08 * np.sin(z * 4.3 + 1)
        inside = np.clip((edge - np.abs(x)) / 0.42, 0, 1) * np.clip((12.5 - np.abs(z)) / 0.6, 0, 1)
        top = np.zeros_like(x)
        for a, b, q, h in heaps:
            d = ((x - a) ** 2 + (z - b) ** 2) / q ** 2
            top = np.maximum(top, h * np.exp(-d * 1.1))
        return -0.06 + (0.17 + top) * np.sqrt(inside)
    sheet('powder', np.linspace(-2.85, 2.85, 23), np.linspace(-12.5, 12.5, 84), height, lambda x, y, z, up: blend('#b9d3fb', '#ffffff', (y - 0.02) / 0.3) * (1 - (1 - up) * 0.18)[:, None])
    star = [(math.cos(i * math.pi / 4) * (0.05 if i % 2 else 0.2), math.sin(i * math.pi / 4) * (0.05 if i % 2 else 0.2)) for i in range(8)]
    for i in range(22):
        f.plate((float(r.uniform(-2.2, 2.2)), 0.66, float(r.uniform(-11.6, 11.6))), star, 0.02, '#ffd84d' if i % 2 else '#6fb6ff', 0, (0, 0, float(r.uniform(-15, 15))), shine=True, vary=0)


def warm(f, c):
    """Hot stones: embers glow in the gaps, the snow at the rim has melted."""
    r = rng(9)
    sheet('embers', np.linspace(-2.75, 2.75, 9), np.linspace(-12.5, 12.5, 36), lambda x, z: 0.05 - 0.07 * (np.abs(x) > 2.6 + 0.14 * np.sin(z * 2.1)), lambda x, y, z, up: blend('#ffb04a', '#e2602f', 0.5 + 0.5 * np.sin(x * 2.3 + z * 1.7) * np.sin(z * 2.9)), 'embers_shine')
    z, row = -11.9, 0
    while z < 11.9:
        n = 4 if row % 2 else 3
        for k in range(n):
            q = 5.1 / n
            x = (k - (n - 1) / 2) * q + float(r.uniform(-0.06, 0.06))
            h = float(r.uniform(0.12, 0.2))
            a = q * 0.5 * float(r.uniform(0.9, 0.98))
            f.lathe((x, 0.02, z + float(r.uniform(-0.05, 0.05))), [(a * 1.02, 0), (a, h * 0.6), (a * 0.84, h), (0, h * 1.12)], ['#6b4f59', '#80605f', '#745560', '#8d6a63'][int(r.integers(4))], 9, turn=(0, float(r.uniform(0, 60)), 0), color2='#b0563c', squash=1.0 if n == 3 else 1.1, vary=0.08)
        z += 1.42
        row += 1


def ball(f, c):
    """The snowball: packed snow with dents, a few twigs and needles so that its rolling can be seen. Radius 1."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
    p = np.array([v.co[:] for v in bm.verts])
    p /= np.linalg.norm(p, axis=1)[:, None]
    r, deep = rng(23), np.zeros(len(p))
    for i in range(46):
        y = 1 - (i + 0.5) / 46 * 2
        a, q = i * 2.39996, math.sqrt(1 - y * y)
        at = np.array([math.cos(a) * q, y, math.sin(a) * q])
        size = float(r.uniform(0.13, 0.3))
        deep = np.maximum(deep, np.clip(1 - np.linalg.norm(p - at, axis=1) / size, 0, 1) ** 0.8 * (0.6 + size))
    lump = sum(np.sin(p @ (r.normal(size=3) * 5) + float(r.uniform(0, 6))) for _ in range(4)) / 4
    q = p * (1.005 + 0.025 * lump - 0.075 * deep)[:, None]
    for v, at in zip(bm.verts, q):
        v.co = at
    mesh = bpy.data.meshes.new('ball')
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new('ball', mesh)
    bpy.context.collection.objects.link(ob)
    sculpt.finish(ob, blend('#ffffff', '#9fbff2', deep * 1.25 - lump * 0.1), {}, 'snow')
    for i in range(7):
        a, b = float(r.uniform(0, 6.28)), float(r.uniform(-1, 1))
        o = np.array([math.cos(a) * math.sqrt(1 - b * b), b, math.sin(a) * math.sqrt(1 - b * b)])
        s = np.cross(o, r.normal(size=3))
        s /= np.linalg.norm(s)
        l = float(r.uniform(0.1, 0.2))
        f.pipe([tuple(o * 0.985 - s * l), tuple(o * 1.015), tuple(o * 0.985 + s * l)], [0.012, 0.022, 0.012], WOOD3 if i % 2 else '#3a8f72', 4)


# ── in the way ──
def flags(f, go, y):
    """Green and flying when the ball is big enough, red and hanging when not."""
    for x in (-2.4, 0, 2.4):
        f.pipe([(x, y - 0.5, 0), (x, y + 0.72, 0)], 0.045, COAL, 6)
        f.lathe((x, y + 0.7, 0), [(0.07, 0), (0.08, 0.05), (0, 0.12)], GOLD, 7)
        if go:
            for i in range(4):
                a, b = i * 0.24, (i + 1) * 0.24
                f.plate((x + 0.04, y + 0.3 + 0.04 * math.sin(i * 1.8), 0.0), [(a, -0.3 + a * 0.28), (b, -0.3 + b * 0.28), (b, 0.34 - b * 0.28), (a, 0.34 - a * 0.28)], 0.06, GO if i % 2 == 0 else '#7bf0a2', 0, shine=True, vary=0)
        else:
            f.plate((x + 0.04, y + 0.3, 0), [(0, 0.34), (0.44, 0.24), (0.42, -0.5), (0.3, -0.34), (0.2, -0.56), (0.1, -0.36), (0, -0.5)], 0.06, NO, 0, shine=True, vary=0)
            f.plate((x + 0.04, y + 0.3, -0.03), [(0.08, 0.28), (0.2, 0.25), (0.16, -0.36), (0.08, -0.36)], 0.03, NO2, 0, shine=True, vary=0)


def snowcap(c, x, y, z, w, d, h=0.12):
    c.box((x, y, z), (w / 2, h / 2 + 0.03, d / 2), WHITE, X, 0.03, 0.09, None, '#cfe0fb')


def fence(go):
    def fn(f, c):
        r = rng(3)
        for i in range(6):
            x = (i / 5 - 0.5) * (FENCE - 0.34)
            f.block((x, 0.72, 0.04), (0.34, 1.95, 0.32), WOOD3, 0.05, color2='#5b3620', rough=0.012)
            snowcap(c, x, 1.76, 0.04, 0.5, 0.46, 0.18)
        for y, col in ((0.42, WOOD), (0.86, '#d0934f'), (1.3, WOOD)):
            for k in range(2):
                f.block(((k - 0.5) * FENCE / 2, y, -0.16), (FENCE / 2 - 0.03, 0.32, 0.12), col, 0.03, turn=(0, 0, float(r.uniform(-1.6, 1.6))), vary=0.1, rough=0.01)
            for i in range(6):
                for d in (-0.07, 0.07):
                    f.lathe(((i / 5 - 0.5) * (FENCE - 0.34), y + d, -0.22), [(0.028, 0), (0, 0.02)], '#e9d3ac', 6, turn=(-90, 0, 0))
        for k in range(5):
            snowcap(c, (k - 2) * 1.39, 1.48, -0.16, 0.95, 0.24, 0.1)
        flags(f, go, 2.35)
    return fn


def ice(go):
    def fn(f, c):
        r = rng(8)
        w = FENCE / 6
        for i in range(6):
            x, h = (i - 2.5) * w, 2.0 + [0.2, 0.55, 0.05, 0.4, 0.15, 0.5][i]
            f.block((x, h / 2 - 0.2, 0), (w - 0.05, h, 0.86), '#b3e3ff' if i % 2 else '#93d3fb', 0.14, color2='#559fe2', edge=1.35, vary=0.02, turn=(0, 0, float(r.uniform(-2, 2))))
            for k in range(2):  # glints and cracks
                f.block((x - 0.26 + k * 0.2, h * (0.62 - k * 0.12), -0.44), (0.09 - k * 0.03, h * (0.42 - k * 0.14), 0.02), '#f2fbff', 0, turn=(0, 0, -13), shine=True, vary=0)
            y = float(r.uniform(0.3, 0.9))
            f.pipe([(x + 0.1, y, -0.44), (x + 0.26, y + 0.22, -0.44), (x + 0.2, y + 0.45, -0.44), (x + 0.38, y + 0.62, -0.44)], 0.012, '#3f86cc', 3)
            snowcap(c, x, h - 0.2, 0, w * 0.86, 0.8, 0.18)
        for i in range(9):  # shards at the foot
            x, q = float(r.uniform(-3.5, 3.5)), float(r.uniform(0.14, 0.3))
            f.lathe((x, -0.02, -0.55 - float(r.uniform(0, 0.2))), [(q * 0.6, 0), (q * 0.5, q), (0, q * 2.2)], '#c4eaff', 5, smooth=False, turn=(float(r.uniform(-20, 20)), 0, float(r.uniform(-25, 25))), color2='#6fb4ec')
        flags(f, go, 2.9)
    return fn


def crate(go):
    def fn(f, c):
        f.block((0, 0.52, 0), (1.16, 1.12, 1.16), WOOD3, 0.02)
        for i in range(4):
            q = -0.45 + i * 0.3
            for s in (-1, 1):
                f.block((q, 0.52, s * 0.6), (0.28, 1.04, 0.07), [WOOD, '#d49a58', '#b87a3f'][i % 3], 0.015)
                f.block((s * 0.6, 0.52, q), (0.07, 1.04, 0.28), [WOOD, '#d49a58', '#b87a3f'][(i + 1) % 3], 0.015)
        for s in (-1, 1):
            for y in (0.06, 0.98):
                f.block((0, y, s * 0.65), (1.36, 0.17, 0.08), WOOD2, 0.02)
                f.block((s * 0.65, y, 0), (0.08, 0.17, 1.36), WOOD2, 0.02)
        snowcap(c, 0, 1.13, 0, 1.32, 1.32, 0.24)
        c.egg((0.15, 1.24, -0.1), (0.42, 0.13, 0.36), WHITE, X, 0.08)
        f.lathe((0, 0.52, -0.63), [(0.3, 0), (0.29, 0.06), (0, 0.065)], WHITE, 18, turn=(-90, 0, 0))
        if go:
            f.lathe((0, 0.52, -0.69), [(0.2, 0), (0.18, 0.04), (0, 0.05)], GO, 16, turn=(-90, 0, 0), shine=True, vary=0)
        else:
            f.block((0, 0.52, -0.71), (0.4, 0.13, 0.05), NO, 0.01, shine=True, vary=0)
    return fn


def wall(f, c):
    r = rng(14)
    f.block((0, 0.7, 0), (0.94, 1.9, 6.8), STONE2, 0.05, color2='#4f5470')
    for row in range(4):
        y = 0.02 + row * 0.44
        n = 5 if row % 2 else 6
        for i in range(n):
            z = (i - (n - 1) / 2) * 7 / n
            for s in (-1, 1):
                f.block((s * 0.47, y, z), (0.18, 0.4, 7 / n - 0.06), [STONE, '#a1a6bb', '#848aa2'][int(r.integers(3))], 0.05, vary=0.07, rough=0.012)
        for x in ((-0.27, 0.27) if row % 2 else (0,)):
            for s in (-1, 1):
                f.block((x, y, s * 3.42), (0.5 if row % 2 else 1.02, 0.4, 0.18), [STONE, '#a1a6bb'][row % 2], 0.05, vary=0.07)
    c.box((0, 1.78, 0), (0.62, 0.13, 3.58), WHITE, X, 0.04, 0.12, None, '#cfe0fb')
    for i in range(5):
        c.egg((0.1 * (-1) ** i, 1.87, -2.8 + i * 1.4), (0.46, 0.14, 0.8), WHITE, X, 0.1)
    f.pipe([(0, 1.6, -3.1), (0, 2.75, -3.1)], 0.085, COAL, 8)
    f.hoop((0, 2.0, -3.1), 0.1, 0.03, GOLD, around=9, sides=5)


def lamp(go):
    def fn(f, c):
        if go:
            f.lathe((0, 0, 0), [(0.16, -0.36), (0.33, -0.2), (0.38, 0), (0.33, 0.2), (0.16, 0.34)], GO, 14, color2=GO2, shine=True, vary=0)
        else:
            f.block((0, 0, 0), (0.6, 0.6, 0.6), NO, 0.05, color2=NO2, shine=True, vary=0)
        for a in range(4):
            t = math.radians(a * 90 + 45)
            q = 0.4 if go else 0.44
            f.pipe([(math.sin(t) * 0.14, -0.36, math.cos(t) * 0.14), (math.sin(t) * q, -0.16, math.cos(t) * q), (math.sin(t) * q, 0.16, math.cos(t) * q), (math.sin(t) * 0.14, 0.38, math.cos(t) * 0.14)], 0.025, COAL, 4)
        f.lathe((0, -0.42, 0), [(0.1, 0), (0.24, 0.05), (0.22, 0.1)], COAL, 10)
        f.lathe((0, 0.32, 0), [(0.46, 0), (0.4, 0.08), (0.18, 0.24), (0, 0.3)], WHITE, 12, color2='#cfe0fb')
    return fn


def rock(f, c):
    c.egg((0, 0.42, 0), (0.95, 0.92, 0.8), STONE, X, 0.12, turn(4, 25, 6), STONE2)
    c.egg((0.52, 0.16, -0.38), (0.52, 0.46, 0.46), '#7e839b', X, 0.08, None, STONE2)
    c.egg((-0.55, 0.1, -0.36), (0.42, 0.34, 0.38), STONE, X, 0.08, None, STONE2)
    c.egg((-0.03, 1.12, 0.03), (0.78, 0.32, 0.66), WHITE, X, 0.1, None, '#d6e5fc')
    c.egg((0.55, 0.55, -0.42), (0.38, 0.15, 0.32), WHITE, X, 0.08)
    c.rod((-0.3, 1.05, -0.45), (-0.36, 0.78, -0.62), 0.13, 0.06, WHITE, X, 0.1)


def bell(gold):
    def fn(f, c):
        a, b = ('#ff7d9b', '#d8466c') if gold else ('#ffc534', '#e08a1a')
        light = '#ffd0dc' if gold else '#ffe79a'
        f.lathe((0, -0.24, 0), [(0.4, 0), (0.41, 0.05), (0.33, 0.13), (0.28, 0.3), (0.23, 0.44), (0.12, 0.54), (0, 0.57)], a, 18, color2=b, vary=0)
        f.hoop((0, -0.2, 0), 0.395, 0.035, light, around=18, sides=6)
        f.hoop((0, 0.1, 0), 0.265, 0.02, light, around=16, sides=5)
        f.lathe((0, -0.42, 0), [(0, 0), (0.09, 0.03), (0.11, 0.1), (0.08, 0.18)], COAL, 10)
        f.hoop((0, 0.4, 0), 0.085, 0.03, light, (90, 0, 0), 10, 5)
        bow = '#fff3a8' if gold else RED
        for s in (-1, 1):  # a ribbon on both sides
            for z in (-1, 1):
                f.plate((0, 0.3, z * 0.13), [(0, 0), (0.3 * s, 0.14), (0.3 * s, -0.12)], 0.06, bow, 0.01)
        if gold:
            star = [(math.sin(i * math.pi / 5) * (0.3 if i % 2 == 0 else 0.13), math.cos(i * math.pi / 5) * (0.3 if i % 2 == 0 else 0.13)) for i in range(10)]
            f.plate((0, 0.76, 0), star, 0.12, '#fff3a8', 0.02, vary=0)
    return fn


# ── beside the slope and at the bottom ──
def pine(f, c):
    c.rod((0, -0.4, 0), (0, 1.3, 0), 0.32, 0.24, WOOD3, X, 0.08)
    for k, (y, q, h) in enumerate(((0.95, 1.75, 1.75), (2.25, 1.35, 1.55), (3.45, 0.95, 1.6))):
        c.rod((0, y, 0), (0, y + h, 0), q, 0.12, '#2f8a72' if k % 2 else '#2b7d69', X, 0.08, '#1f5f55')
        n = 8 - k
        for i in range(n):  # branches end in points, with snow on them
            a = i / n * 2 * math.pi + k * 0.5
            sx, sz = math.sin(a), math.cos(a)
            c.rod((sx * q * 0.6, y + 0.3, sz * q * 0.6), (sx * q * 1.1, y - 0.18, sz * q * 1.1), 0.3, 0.1, '#33927a', X, 0.1)
            c.egg((sx * q * 0.82, y + 0.3, sz * q * 0.82), (0.36 - k * 0.04, 0.17, 0.36 - k * 0.04), WHITE, X, 0.1, None, '#d3e3fc')
    c.egg((0, 4.75, 0), (0.42, 0.55, 0.42), WHITE, X, 0.12)


def house(wall_col, roof, roof2, trim):
    def fn(f, c):
        f.block((0, -0.1, 0), (4.8, 1.0, 4.4), STONE, 0.06, color2=STONE2)
        f.block((0, 1.5, 0), (4.4, 2.5, 4), wall_col, 0.04, color2='#cbb79c')
        for s in (-1, 1):
            for z in (-1, 1):
                f.block((s * 2.16, 1.5, z * 1.96), (0.28, 2.6, 0.28), trim, 0.03)
        f.plate((0, 2.7, 0), [(-2.2, 0), (2.2, 0), (0, 1.95)], 3.96, wall_col, 0)
        f.block((0, 2.72, -2.02), (4.5, 0.2, 0.14), trim, 0.02)
        for s in (-1, 1):
            f.block((s * 0.9, 3.36, -2.02), (0.18, 1.5, 0.12), trim, 0.02, turn=(0, 0, s * 48))
            f.block((s * 1.55, 3.5, 0), (3.6, 0.2, 5.0), roof, 0.04, turn=(0, 0, -s * 41), color2=roof2)
            c.box((s * 1.45, 3.78, 0), (1.72, 0.16, 2.42), WHITE, X, 0.05, 0.14, turn(0, 0, -s * 41), '#cfe0fb')
            for k in range(6):  # icicles
                f.lathe((s * 2.86, 2.38, -2.1 + k * 0.84), [(0, -0.36 - 0.12 * (k % 3)), (0.06, 0)], '#c9ecff', 5)
        c.rod((0, 4.85, -2.35), (0, 4.85, 2.35), 0.3, 0.3, WHITE, X, 0.15)
        f.block((1.3, 4.6, 0.7), (0.66, 1.7, 0.66), STONE2, 0.04)
        f.block((1.3, 5.45, 0.7), (0.84, 0.16, 0.84), '#50556f', 0.03)
        c.egg((1.3, 5.56, 0.7), (0.42, 0.13, 0.42), WHITE, X, 0.05)
        # Round-topped door, lit windows with shutters and boxes.
        f.block((0, 0.98, -2.02), (1.12, 1.9, 0.14), trim, 0.04)
        f.block((0, 0.94, -2.08), (0.86, 1.72, 0.12), RED if roof != RED else '#3f7fae', 0.04)
        f.lathe((0.28, 0.95, -2.16), [(0.06, 0), (0, 0.06)], GOLD, 8, turn=(-90, 0, 0))
        f.hoop((0, 1.42, -2.17), 0.2, 0.06, '#3a8f72', (90, 0, 0), 12, 5)
        f.block((0, 0.32, -2.42), (1.5, 0.22, 0.8), STONE, 0.04)
        for x in (-1.42, 1.42):
            f.block((x, 1.72, -2.02), (0.92, 1.0, 0.1), trim, 0.02)
            f.block((x, 1.72, -2.06), (0.72, 0.8, 0.08), '#ffe28a', 0, shine=True, color2='#ffb850')
            f.block((x, 1.72, -2.11), (0.06, 0.8, 0.04), trim, 0)
            f.block((x, 1.72, -2.11), (0.72, 0.06, 0.04), trim, 0)
            snowcap(c, x, 1.18, -2.2, 1.06, 0.34, 0.14)
        f.lathe((0, 3.75, -2.02), [(0.32, 0), (0.3, 0.08), (0, 0.08)], '#ffe28a', 14, turn=(-90, 0, 0), shine=True)
        f.hoop((0, 3.75, -2.08), 0.33, 0.05, trim, (90, 0, 0), 14, 5)
    return fn


def post(f, c):
    c.egg((0, 0, 0), (0.42, 0.2, 0.42), WHITE, X, 0.08)
    f.pipe([(0, 0, 0), (0, 2.55, 0)], [0.12, 0.09], WOOD3, 8)
    f.block((0, 2.4, 0), (1.1, 0.1, 0.12), WOOD3, 0.02)
    snowcap(c, 0, 2.5, 0, 1.1, 0.2, 0.1)
    for s in (-1, 1):
        f.pipe([(s * 0.44, 2.38, 0), (s * 0.44, 2.22, 0)], 0.02, COAL, 4)
        f.lathe((s * 0.44, 1.72, 0), [(0.1, 0), (0.2, 0.1), (0.21, 0.32), (0.12, 0.44)], '#ffe28a', 8, color2='#ffb347', shine=True)
        f.lathe((s * 0.44, 2.13, 0), [(0.27, 0), (0.16, 0.1), (0, 0.16)], RED, 8)


def arch(f, c):
    for s in (-1, 1):
        f.block((s * 6.6, 0.1, 0), (1.3, 0.9, 1.3), STONE, 0.08, color2=STONE2)
        f.lathe((s * 6.6, 0.5, 0), [(0.36, 0), (0.32, 4.6)], RED, 12, color2=RED2)
        for k in range(6):  # striped like a candy stick
            f.hoop((s * 6.6, 0.9 + k * 0.72, 0), 0.33, 0.09, WHITE, (0, 0, 16), 14, 6)
        c.egg((s * 6.6, 6.2, 0), (0.55, 0.3, 0.55), WHITE, X, 0.1)
        c.egg((s * 6.6, 0.58, 0), (0.75, 0.16, 0.75), WHITE, X, 0.08)
    f.block((0, 5.25, 0), (14.4, 1.15, 0.36), RED, 0.1, color2=RED2, vary=0)
    for y in (4.72, 5.78):
        f.block((0, y, 0), (14.5, 0.14, 0.5), GOLD, 0.03, vary=0)
    for k in range(9):
        c.egg(((k - 4) * 1.6, 5.94, 0), (0.95, 0.18 + 0.05 * (k % 2), 0.36), WHITE, X, 0.12, None, '#d3e3fc')
    star = [(math.sin(i * math.pi / 5) * (0.42 if i % 2 == 0 else 0.18), math.cos(i * math.pi / 5) * (0.42 if i % 2 == 0 else 0.18)) for i in range(10)]
    for k in range(5):
        f.plate(((k - 2) * 2.4, 5.25, -0.22), star, 0.12, GOLD, 0.02, shine=True, vary=0)
    for k in range(4):
        f.lathe(((k - 1.5) * 2.4, 5.25, -0.18), [(0.13, 0), (0, 0.08)], WHITE, 10, turn=(-90, 0, 0), shine=True)
    n = 14  # bunting
    at = lambda i: (-6.2 + i * 12.4 / n, 4.55 - 0.75 * (1 - ((i - n / 2) / (n / 2)) ** 2), -0.1)  # noqa: E731
    f.pipe([at(i) for i in range(n + 1)], 0.03, WHITE, 4)
    for i in range(n):
        a, b = at(i), at(i + 1)
        f.plate(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, -0.12), [(-0.32, 0), (0.32, 0), (0, -0.62)], 0.04, [GOLD, '#56c8b4', WHITE, '#6fb6ff'][i % 4], 0.008)


def head(f, c):
    c.egg((0, 0.62, 0), (0.8, 0.76, 0.78), WHITE, X, 0.02, None, '#d9e7fd')
    c.rod((0, 0.62, -0.7), (0.06, 0.56, -1.4), 0.14, 0.03, CARROT, X, 0.01, '#e0641e')
    for s in (-1, 1):
        c.egg((0.28 * s, 0.86, -0.69), (0.1, 0.13, 0.06), COAL, X, 0.004)
        c.egg((0.25 * s, 0.91, -0.745), (0.03, 0.035, 0.02), WHITE, X, 0.002)
        c.egg((0.45 * s, 0.58, -0.62), (0.13, 0.085, 0.05), '#ffb3b8', X, 0.01)
    for i in range(-2, 3):
        c.egg((i * 0.14, 0.31 + abs(i) * 0.055, -0.72 + abs(i) * 0.02), (0.06, 0.06, 0.05), COAL, X, 0.004)
    for i in range(12):  # scarf
        a, b = i / 12 * 2 * math.pi, (i + 1) / 12 * 2 * math.pi
        c.rod((math.sin(a) * 0.6, -0.02, math.cos(a) * 0.6), (math.sin(b) * 0.6, -0.02, math.cos(b) * 0.6), 0.16, 0.16, RED if i % 2 else '#fbe3c4', X, 0.02)
    c.rod((0.3, -0.05, -0.62), (0.42, -0.75, -0.95), 0.13, 0.16, RED, X, 0.04, RED2)
    c.rod((0.42, -0.72, -0.93), (0.44, -0.86, -0.98), 0.17, 0.17, '#fbe3c4', X, 0.01)
    # Top hat with a band, a feather of holly and a little snow.
    f.lathe((0, 1.18, 0), [(0.9, 0), (0.94, 0.05), (0.88, 0.11), (0.58, 0.12), (0.55, 0.5), (0.62, 0.98), (0.6, 1.03), (0, 1.0)], COAL, 20, turn=(0, 0, -6), color2='#1d2036')
    f.lathe((0.015, 1.31, 0), [(0.585, 0), (0.57, 0.22)], RED, 20, turn=(0, 0, -6))
    for s in (-1, 1):
        f.lathe((0.32 + s * 0.12, 1.45, -0.52), [(0, -0.03), (0.13, 0), (0, 0.04)], '#3a8f72', 6, turn=(-90, 0, s * 40), squash=1.6)
    f.lathe((0.32, 1.44, -0.57), [(0.065, 0), (0.05, 0.05), (0, 0.07)], RED, 8, turn=(-90, 0, 0))
    c.egg((-0.05, 2.24, 0), (0.5, 0.1, 0.5), WHITE, X, 0.04)


def twig(f, c):
    c.rod((0, 0, 0), (0.05, 0.8, 0), 0.085, 0.065, WOOD3, X, 0.02)
    c.rod((0.05, 0.8, 0), (-0.02, 1.3, 0), 0.065, 0.05, WOOD3, X, 0.02)
    c.rod((0.0, 1.22, 0), (0.3, 1.56, 0), 0.05, 0.03, WOOD3, X, 0.02)
    c.rod((-0.02, 1.26, 0), (-0.05, 1.72, 0.03), 0.05, 0.03, WOOD3, X, 0.02)
    c.rod((0, 1.18, 0), (-0.32, 1.46, 0), 0.05, 0.03, WOOD3, X, 0.02)
    c.egg((-0.01, 1.2, 0), (0.17, 0.15, 0.13), RED, X, 0.02)  # a mitten


ALL = {'ground0': (ground(11), 0, 40), 'ground1': (ground(28), 0, 40), 'ground2': (ground(45), 0, 40), 'powder': (powder, 0, 16), 'warm': (warm, 0, 16), 'ball': (ball, 0, 2.6)}
for go in (False, True):
    g = 'Go' if go else ''
    ALL.update({'fence' + g: (fence(go), 420, 9), 'ice' + g: (ice(go), 420, 9), 'crate' + g: (crate(go), 200, 2.4), 'lamp' + (g or 'No'): (lamp(go), 0, 1.6, dict(shine=True, reach=0.05))})
ALL.update({
    'wall': (wall, 420, 8), 'rock': (rock, 560, 3), 'bell': (bell(False), 0, 1.6, dict(shine=True, reach=0.1)), 'goldBell': (bell(True), 0, 2.2, dict(shine=True, reach=0.1)),
    'pine': (pine, 760, 6.5), 'house0': (house('#f3e3cc', RED, RED2, '#80502c'), 420, 10), 'house1': (house('#dfe9d8', '#3f7fae', '#2c5d86', '#5d4a3c'), 420, 10),
    'post': (post, 160, 3.6), 'arch': (arch, 700, 17), 'head': (head, 1700, 4.2, dict(step=0.026)), 'twig': (twig, 260, 2.4),
})
if __name__ == '__main__':
    run(ALL, os.path.join(here, '..', 'assets'), view=202, high=4.6)
