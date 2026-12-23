"""Paints everything that stands or crawls on the hills, in the light and from the angle of hill.py.

    Blender -b --factory-startup -P things.py -- [devices] [fields] [bugs] [--quick] [--out folder]

Sheets: devices (112 px a frame), fields (232 x 132), bugs (72, seen from straight above, heading up). What each frame is
stands in look.ts.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hill as H
from hill import ball, linear, material, mesh, mix

args = H.args
OUT = args[args.index('--out') + 1] if '--out' in args else os.path.join(H.HERE, '..', 'assets', 'img')


def tube(a, b, r1, r2, color, mat='plain', sides=14, color2=None):
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    w = d.cross(u)
    v = [(p + (u * math.cos(t) + w * math.sin(t)) * r)[:] for p, r in ((a, r1), (b, r2)) for t in [2 * math.pi * i / sides for i in range(sides)]] + [a[:], b[:]]
    f = [(i, (i + 1) % sides, sides + (i + 1) % sides, sides + i) for i in range(sides)]
    f += [((i + 1) % sides, i, 2 * sides) for i in range(sides)] + [(sides + i, sides + (i + 1) % sides, 2 * sides + 1) for i in range(sides)]
    c, e = linear(color), linear(color2 or color)
    col = np.array([c] * sides + [e] * sides + [c * 0.6, e * 0.6])
    ob = mesh('tube', np.array(v), f, col, stuff(mat))
    return ob


def stuff(name):
    return {'plain': lambda: material('plain', 0.75, bump=0.25, scale=22), 'wood': lambda: material('wood', 0.7, bump=0.35, scale=16), 'shell': lambda: material('shell', 0.28, spec=0.6), 'soft': lambda: material('soft', 0.8),
            'stone': lambda: material('stone', 0.9, bump=0.5), 'leaf': lambda: material('leaf', 0.95, bump=0.9, scale=9), 'water': lambda: material('water', 0.16, spec=0.9, bump=0.25, scale=9)}[name]()


def box(at, size, color, turn=(0, 0, 0), mat='wood'):
    m = Matrix.Translation(at) @ Matrix.Rotation(turn[2], 4, 'Z') @ Matrix.Rotation(turn[1], 4, 'Y') @ Matrix.Rotation(turn[0], 4, 'X')
    v = np.array([(m @ Vector((x * size[0] / 2, y * size[1] / 2, z * size[2] / 2)))[:] for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)])
    return mesh('box', v, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], np.tile(linear(color), (8, 1)), stuff(mat), True)


def egg(at, size, color, mat='soft', low=None, bumpy=0.0):
    return ball(at, size, color, stuff(mat), 3, bumpy, 12, low)


def frame(maker, wide, high, foot, scale, above=False, shadow=True):
    """One picture. The point (0, 0, 0) lies `foot` pixels above the lower edge."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    H.setup(True)
    maker()
    if shadow:
        bpy.ops.mesh.primitive_plane_add(size=30)
        bpy.context.object.is_shadow_catcher = True
    H.camera(wide, high, 0, H.LOW + high / 2 - foot, scale)
    sc = bpy.context.scene
    if above:
        sc.camera.matrix_world = Matrix.Translation((0, 0, 20))
    path = os.path.join(bpy.app.tempdir, 'f.png')
    H.shoot(path)
    a = H.read(path)
    # A shadow that runs out of the frame would end in a straight line: it fades away before the rim.
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    near = np.clip(np.minimum(np.minimum(x, w - 1 - x) / (w * 0.22), np.minimum(y, h - 1 - y) / (h * 0.12)), 0, 1)
    dark = np.clip((0.12 - a[..., :3].max(2)) / 0.08, 0, 1) * (a[..., 3] < 0.97)
    a[..., 3] *= 1 - dark * (1 - near)
    return a


def rimmed(a, wide=5, color='#3b2114'):
    """A warm dark line all round, so that it is seen on green, earth and water alike."""
    al = a[..., 3]
    grown = al.copy()
    for dy in range(-wide, wide + 1):
        for dx in range(-wide, wide + 1):
            if dx * dx + dy * dy <= wide * wide + 1:
                grown = np.maximum(grown, np.roll(np.roll(al, dy, 0), dx, 1))
    dark = np.array([int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    out = np.empty_like(a)
    out[..., :3] = a[..., :3] * al[..., None] + dark * (1 - al[..., None])
    out[..., 3] = grown
    return out


def sheet(name, frames, columns):
    h, w = frames[0].shape[:2]
    rows = math.ceil(len(frames) / columns)
    out = np.zeros((rows * h, columns * w, 4), np.float32)
    for i, a in enumerate(frames):
        a = rimmed(a) if name == 'bugs' else a
        r, c = rows - 1 - i // columns, i % columns
        # Colours behind clear pixels must not be black, or edges turn dark.
        out[r * h:(r + 1) * h, c * w:(c + 1) * w] = a
    os.makedirs(OUT, exist_ok=True)
    H.write(os.path.join(OUT, name + '.png'), out)
    print('SHEET', name, len(frames), out.shape)


# ───────── Devices ─────────

BAMBOO, DARK, WOOD, PALE = '#a9b35c', '#6a4527', '#9a6a3c', '#d9b27a'


def wheel(k):
    def make():
        a0, r, tilt = k / 8 * math.pi / 4, 0.62, 0.42
        m = Matrix.Translation((0, 0, 0.62)) @ Matrix.Rotation(-tilt, 4, 'X')
        at = lambda a, q, y: (m @ Vector((math.cos(a) * q, y, math.sin(a) * q)))[:]
        for y in (-0.13, 0.13):
            for i in range(24):
                a, b = i / 24 * 2 * math.pi, (i + 1) / 24 * 2 * math.pi
                tube(at(a, r, y), at(b, r, y), 0.05, 0.05, WOOD, 'wood', 8)
        for i in range(8):
            a = a0 + i * math.pi / 4
            tube(at(a, 0.05, 0), at(a, r, 0), 0.035, 0.035, PALE, 'wood', 8)
            p = m @ Matrix.Rotation(-a, 4, 'Y')
            c = p @ Vector((r + 0.03, 0, 0))
            box(c[:], (0.2, 0.34, 0.05), '#b9834a', (-tilt, -a, 0))
        tube(at(0, 0, -0.3), at(0, 0, 0.3), 0.07, 0.07, DARK, 'wood')
        for s in (-1, 1):
            tube((s * 0.42, -0.3, 0), (0, -0.28, 0.72), 0.05, 0.045, DARK, 'wood', 8)
            tube((s * 0.42, 0.34, 0), (0, 0.3, 0.6), 0.05, 0.045, DARK, 'wood', 8)
    return make


def knocker(k):
    def make():
        a = math.radians(28 - k * 11)  # from raised to struck down
        for y in (-0.16, 0.16):
            tube((0.05, y, 0), (0.05, y, 0.72), 0.045, 0.045, DARK, 'wood', 8)
        tube((0.05, -0.22, 0.6), (0.05, 0.22, 0.6), 0.035, 0.035, DARK, 'wood', 8)
        d = Vector((-math.cos(a), 0, math.sin(a)))
        c = Vector((0.05, 0, 0.6))
        tube((c - d * 0.5)[:], (c + d * 0.62)[:], 0.105, 0.105, '#b9c26a', 'plain', 16, '#c8cf7e')
        for t in (-0.3, 0.06, 0.4):
            tube((c + d * t)[:], (c + d * (t + 0.03))[:], 0.115, 0.115, '#7f8a3e', 'plain', 16)
        ball((0.52, 0, 0.1), (0.24, 0.2, 0.15), '#aaa698', stuff('stone'), 4, 0.25, 8)
        ball((-0.42, 0.02, 0.08), (0.3, 0.26, 0.12), '#8f8c80', stuff('stone'), 9, 0.2, 8)
        egg((-0.42, 0, 0.17), (0.2, 0.17, 0.03), '#58b5d6', 'water')
        tube((-0.75, 0.42, 0.95), (-0.42, 0.1, 0.86), 0.06, 0.06, BAMBOO, 'plain', 12)
        tube((-0.72, 0.4, 0), (-0.72, 0.4, 0.95), 0.05, 0.05, BAMBOO, 'plain', 12)
    return make


def ducks():
    box((0, 0.1, 0.32), (0.86, 0.62, 0.5), '#c98f56')
    for x in (-0.36, -0.12, 0.12, 0.36):
        box((x, -0.215, 0.32), (0.035, 0.02, 0.5), '#8f5f35')
    box((0, -0.22, 0.27), (0.34, 0.03, 0.38), '#4a3020')
    for s in (-1, 1):
        box((0, 0.1 + s * 0.24, 0.72), (1.05, 0.56, 0.07), '#c2a05a', (-s * 0.62, 0, 0), 'plain')
    tube((-0.54, 0.1, 0.9), (0.54, 0.1, 0.9), 0.05, 0.05, '#8a6a34', 'wood', 8)
    box((0, -0.42, 0.06), (0.3, 0.42, 0.03), '#b57f49', (0.25, 0, 0))
    for x, y in ((-0.6, -0.25), (0.62, -0.1)):
        ball((x, y, 0.05), (0.13, 0.11, 0.09), '#e6cf84', stuff('plain'), 2, 0.3, 6)


def lamp(on):
    def make():
        ball((0, 0, 0.1), (0.46, 0.4, 0.14), '#a7a294', stuff('stone'), 7, 0.12, 9)
        egg((0, 0, 0.205), (0.36, 0.3, 0.04), '#4fb0d4' if on else '#8a7a63', 'water' if on else 'soft')
        for x in (-0.42, 0.42):
            tube((x, 0.1, 0), (x * 0.25, 0.1, 1.2), 0.04, 0.035, DARK, 'wood', 8)
        tube((0, 0.1, 1.15), (0, 0.02, 0.98), 0.012, 0.012, DARK)
        egg((0, 0, 0.78), (0.19, 0.19, 0.22), '#ffd873' if on else '#d9cdb0', 'soft', '#ff9d3a' if on else '#b5a583')
        for z in (0.58, 0.98):
            tube((0, 0, z - 0.02), (0, 0, z + 0.02), 0.11, 0.11, DARK, 'wood')
    return make


def pump(fired):
    def make():
        back = 0.12 if fired else 0
        for x, y in ((-0.3, -0.25), (0.3, -0.25), (0, 0.38)):
            tube((x, y, 0), (0, 0, 0.5), 0.05, 0.05, DARK, 'wood', 8)
        d = Vector((0, -0.8, 0.45)).normalized()
        c = Vector((0, 0.05, 0.6)) - d * back
        tube((c - d * 0.55)[:], (c + d * 0.62)[:], 0.17, 0.15, '#8fa04a', 'plain', 18, '#a5b45c')
        for t in (-0.4, 0.0, 0.5):
            tube((c + d * t)[:], (c + d * (t + 0.05))[:], 0.185, 0.18, '#c9a24a', 'shell', 18)
        tube((c + d * 0.6)[:], (c + d * 0.625)[:], 0.11, 0.11, '#2f3a22', 'soft', 18)
        tube((c - d * 0.55)[:], (c - d * (0.6 + 0.25 - back * 1.5))[:], 0.05, 0.05, WOOD, 'wood', 10)
        ball((0.42, 0.2, 0.18), (0.2, 0.2, 0.2), '#a9793f', stuff('wood'), 5, 0.02, 9)
        egg((0.42, 0.2, 0.34), (0.15, 0.15, 0.03), '#58b5d6', 'water')
    return make


def gate(shut):
    def make():
        for x in (-0.44, 0.44):
            box((x, 0, 0.42), (0.13, 0.15, 0.95), '#7a5230')
            box((x, 0, 0.92), (0.17, 0.19, 0.07), '#c9a25c')
        box((0, 0, 0.86), (1.12, 0.12, 0.1), '#8d6037')
        # Down it fills the frame like a wall, up it stands high over the beam and the way below is free.
        z = 0.38 if shut else 1.32
        box((0, -0.06, z), (0.8, 0.08, 0.76), '#dc4f33')
        for h in (-0.2, 0.2):
            box((0, -0.12, z + h), (0.8, 0.05, 0.1), '#f0b45a')
        if not shut:
            for x in (-0.24, 0.24):
                box((x, -0.02, 0.98), (0.05, 0.05, 0.3), '#c9a25c')
    return make


def duck(k):
    def make():
        egg((0, 0, 0.2), (0.3, 0.2, 0.17), '#fff9ea', 'soft', '#d9cba8')
        egg((-0.27, 0, 0.3), (0.12, 0.1, 0.07), '#fff9ea')
        for s in (-1, 1):
            egg((-0.05, s * 0.17, 0.24 + (0.02 if k else 0)), (0.19, 0.05, 0.1), '#eadfc0')
        egg((0.25, 0, 0.44 + 0.03 * k), (0.13, 0.125, 0.13), '#fffdf4')
        egg((0.41 + 0.02 * k, 0, 0.41 + 0.03 * k), (0.1, 0.07, 0.03), '#f39a2c')
        for s in (-1, 1):
            egg((0.32, s * 0.09, 0.48 + 0.03 * k), (0.022, 0.022, 0.026), '#2a2118', 'shell')
    return make


# ───────── Fields ─────────

def rice(share, tone, tall, lying=0.0):
    def make():
        r = np.random.default_rng(6)
        v, f, col = [], [], []
        a, b = linear(tone[0]), linear(tone[1])
        for j in range(8):
            for i in range(17):
                x, y = (i - 8) * 0.2 + r.uniform(-0.03, 0.03), (j - 3.5) * 0.2 + r.uniform(-0.03, 0.03)
                if (abs(x) / 1.58) ** 2.6 + (abs(y) / 0.7) ** 2.6 > 1 or r.random() > share:
                    continue
                for _ in range(9):
                    t, lean, h = r.uniform(0, 6.28), r.uniform(0.04, 0.13) + lying * 0.25, tall * r.uniform(0.75, 1.1)
                    d, s = np.array([math.cos(t), math.sin(t), 0]), np.array([-math.sin(t), math.cos(t), 0]) * 0.017
                    p0, p1, p2 = np.array([x, y, -0.02]), np.array([x, y, h * 0.6]) + d * lean * 0.5, np.array([x, y, h * (1 - lying * 0.6)]) + d * lean * 1.6
                    n = len(v)
                    v += [p0 - s, p0 + s, p1 - s, p1 + s, p2]
                    f += [(n, n + 1, n + 3, n + 2), (n + 2, n + 3, n + 4)]
                    q = r.uniform(0.85, 1.15)
                    col += [a * 0.6 * q, a * 0.6 * q, a * q, a * q, b * q]
                if tone[2]:
                    for _ in range(3):
                        t = r.uniform(0, 6.28)
                        p = np.array([x + math.cos(t) * 0.09, y + math.sin(t) * 0.09, tall * 0.92])
                        ball(p, (0.022, 0.022, 0.05), tone[2], stuff('soft'), 1, 0, 3)
        mesh('rice', np.array(v), f, np.array(col), stuff('soft'))
    return make


def pool(half, color):
    def make():
        n, v = 64, [(0, 0, 0)]
        for i in range(n):
            t = i / n * 2 * math.pi
            c, s = math.cos(t), math.sin(t)
            v.append((half[0] * 0.965 * math.copysign(abs(c) ** (2 / 2.6), c), half[1] * 0.965 * math.copysign(abs(s) ** (2 / 2.6), s), 0))
        mesh('pool', np.array(v), [(0, i + 1, (i + 1) % n + 1) for i in range(n)], np.tile(linear(color), (n + 1, 1)), stuff('water'))
    return make


# ───────── Insects: heading up (+y), seen from straight above ─────────

def legs(k, color, reach, body=0.1, z=0.1, pairs=(-0.12, 0.02, 0.15), thick=0.018):
    for i, y in enumerate(pairs):
        for s in (-1, 1):
            swing = math.sin((k / 4 + (i % 2) * 0.5 + (0.5 if s > 0 else 0)) * 2 * math.pi) * 0.07
            knee = (s * (body + reach * 0.5), y + swing * 0.6 + (i - 1) * 0.05, z + 0.08)
            foot = (s * (body + reach), y + swing + (i - 1) * 0.12, 0.0)
            tube((s * body * 0.5, y, z), knee, thick, thick, color, 'shell', 6)
            tube(knee, foot, thick, thick * 0.6, color, 'shell', 6)


def eyes(x, y, z, r, color='#241a14'):
    for s in (-1, 1):
        egg((s * x, y, z), (r, r, r), color, 'shell')
        egg((s * x + r * 0.3, y + r * 0.2, z + r * 0.8), (r * 0.3,) * 3, '#ffffff', 'soft')


def feel(y, z, spread, length, color):
    for s in (-1, 1):
        tube((s * 0.04, y, z), (s * spread, y + length, z + 0.05), 0.012, 0.006, color, 'shell', 6)


def hopper(k):
    legs(k, '#8a4a1c', 0.15, 0.09)
    egg((0, -0.05, 0.14), (0.13, 0.24, 0.1), '#ffd23a', 'shell', '#e09a22')
    for s in (-1, 1):
        egg((s * 0.06, -0.12, 0.21), (0.075, 0.23, 0.035), '#fff3b8', 'shell')
    egg((0, 0.19, 0.15), (0.13, 0.09, 0.09), '#ffb52e', 'shell')
    eyes(0.1, 0.22, 0.2, 0.045, '#7a1f2a')


def locust(k):
    legs(k, '#8a5a1f', 0.13, 0.08, pairs=(0.05, 0.17))
    for s in (-1, 1):
        q = 0.04 * math.sin(k / 4 * 2 * math.pi) * s
        tube((s * 0.08, -0.05, 0.14), (s * 0.24, 0.1 + q, 0.26), 0.045, 0.028, '#c9562a', 'shell', 8)
        tube((s * 0.24, 0.1 + q, 0.26), (s * 0.25, -0.33 + q, 0.02), 0.022, 0.014, '#93381a', 'shell', 8)
    egg((0, -0.1, 0.14), (0.095, 0.33, 0.1), '#d9682f', 'shell', '#a3401c')
    for s in (-1, 1):
        egg((s * 0.045, -0.17, 0.215), (0.06, 0.3, 0.03), '#f0a05a', 'shell')
    egg((0, 0.17, 0.17), (0.11, 0.12, 0.1), '#e2733a', 'shell')
    egg((0, 0.29, 0.17), (0.09, 0.08, 0.09), '#d9682f', 'shell')
    eyes(0.075, 0.31, 0.21, 0.04)
    feel(0.35, 0.2, 0.12, 0.13, '#8a5a1f')


def snail(k):
    q = 0.03 * math.sin(k / 4 * 2 * math.pi)
    egg((0, 0.02, 0.05), (0.13, 0.36 + q, 0.05), '#e8c79a', 'soft')
    egg((0, 0.28 + q, 0.08), (0.1, 0.11, 0.07), '#f2d6ac')
    for s in (-1, 1):
        tube((s * 0.04, 0.33 + q, 0.1), (s * 0.1, 0.47 + q, 0.17), 0.018, 0.014, '#e8c79a', 'soft', 6)
        egg((s * 0.1, 0.48 + q, 0.18), (0.026,) * 3, '#3a2418', 'shell')
    egg((0, -0.07, 0.17), (0.24, 0.25, 0.17), '#d9774a', 'shell', '#8a3d26')
    for i in range(34):
        t = i * 0.36
        d = 0.215 * (1 - i / 38)
        egg((math.cos(t) * d, -0.07 + math.sin(t) * d, 0.24 + 0.1 * i / 34), (0.034, 0.034, 0.03), '#ffd29a' if i % 2 else '#f6b878', 'shell')


def beetle(k):
    legs(k, '#2b2436', 0.17, 0.16, thick=0.026)
    egg((0, -0.07, 0.17), (0.23, 0.29, 0.17), '#4a54a8', 'shell', '#232650')
    box((0, -0.09, 0.335), (0.014, 0.46, 0.02), '#1b1c3c', mat='shell')
    for s in (-1, 1):
        for y in (-0.2, 0.0):
            egg((s * 0.11, y, 0.31), (0.045, 0.05, 0.02), '#f2c14a', 'shell')
    egg((0, 0.2, 0.15), (0.17, 0.1, 0.12), '#363d86', 'shell')
    egg((0, 0.31, 0.13), (0.1, 0.07, 0.08), '#2b2f63', 'shell')
    tube((0, 0.33, 0.14), (0, 0.5, 0.2), 0.035, 0.018, '#2b2f63', 'shell', 8)
    eyes(0.085, 0.33, 0.17, 0.03, '#ffffff')


def moth(k):
    up = [0.0, 0.5, 0.95, 0.5][k]
    v, f, col = [], [], []
    for s in (-1, 1):
        for pts, c in (([(0, 0.1), (0.42, 0.34), (0.47, 0.1), (0.3, -0.06), (0, -0.04)], '#efe3c4'), ([(0, 0.0), (0.3, -0.05), (0.32, -0.27), (0.12, -0.3), (0, -0.1)], '#dcc79a')):
            n = len(v)
            for x, y in pts:
                v.append((s * x * math.cos(up), y, 0.18 + abs(x) * math.sin(up) + (0.01 if c == '#efe3c4' else 0)))
                col.append(linear(c) * (1 if x < 0.3 else 0.75))
            f.append(tuple(range(n, n + 5)))
        egg((s * 0.27 * math.cos(up), 0.13, 0.2 + 0.27 * math.sin(up)), (0.05, 0.05, 0.012), '#a8642e')
    mesh('wing', np.array(v), f, np.array(col), stuff('soft'), True)
    egg((0, -0.05, 0.2), (0.055, 0.2, 0.06), '#b98f5a')
    egg((0, 0.14, 0.21), (0.07, 0.08, 0.07), '#f4ead0')
    eyes(0.05, 0.19, 0.24, 0.028)
    feel(0.2, 0.23, 0.13, 0.14, '#8a6a3a')


def mole(k):
    legs(k, '#6a3f22', 0.13, 0.13, pairs=(-0.16, 0.0))
    egg((0, -0.12, 0.14), (0.14, 0.27, 0.12), '#a8693a', 'shell', '#6a3f22')
    for y in (-0.28, -0.18, -0.08):
        egg((0, y, 0.215), (0.12, 0.018, 0.045), '#7d4a28', 'shell')
    egg((0, 0.13, 0.16), (0.15, 0.15, 0.13), '#8f5630', 'shell')
    egg((0, 0.28, 0.13), (0.1, 0.08, 0.09), '#a8693a', 'shell')
    for s in (-1, 1):
        q = 0.05 * math.sin(k / 4 * 2 * math.pi) * s
        egg((s * 0.2, 0.27 + q, 0.1), (0.075, 0.13, 0.05), '#d99a5a', 'shell')
        for t in (-0.04, 0.0, 0.04):
            tube((s * 0.2 + t, 0.36 + q, 0.1), (s * 0.2 + t * 1.5, 0.45 + q, 0.06), 0.018, 0.006, '#f2dcb4', 'shell', 6)
    eyes(0.06, 0.33, 0.18, 0.026)


if __name__ == '__main__':
    want = [a for a in args if a in ('devices', 'fields', 'bugs', 'marks')] or ['devices', 'fields', 'bugs', 'marks']
    if 'devices' in want:
        makers = [wheel(k) for k in range(8)] + [knocker(k) for k in range(6)] + [ducks, lamp(True)] + [lamp(False), pump(False), pump(True), gate(False), gate(True), duck(0), duck(1)]
        sheet('devices', [frame(m, 112, 112, 30, 1.5) for m in makers], 8)
    if 'fields' in want:
        green, gold, dry, straw = ('#5d9a34', '#a9cf57', '#f0d060'), ('#6fa03a', '#c2cf5a', '#e8c04a'), ('#a89a48', '#d9c070', None), ('#9a7f4a', '#c2a468', None)
        list_ = [rice(1, green, 0.44), rice(0.62, gold, 0.4), rice(0.32, gold, 0.34), rice(0.3, straw, 0.12, 1), rice(1, dry, 0.36, 0.5), rice(0.45, dry, 0.32, 0.6), pool(H.FIELD, '#3d9dbb'), pool(H.POND, '#2b8fb5')]
        sheet('fields', [frame(m, 232, 132, 56, 1.5, shadow=i < 6) for i, m in enumerate(list_)], 2)
    if 'bugs' in want:
        sheet('bugs', [frame(lambda: fn(k), 72, 72, 36, 8 / 3, above=True, shadow=False) for fn in (hopper, locust, snail, beetle, moth, mole) for k in range(4)], 8)
    if 'marks' in want:
        # Soft white marks, made of numbers alone.
        def mark(name, w, h, fn, tone=1.0):
            x, y = np.meshgrid((np.arange(w) + 0.5) / w * 2 - 1, (np.arange(h) + 0.5) / h * 2 - 1)
            a = np.clip(fn(x, y), 0, 1)
            H.write(os.path.join(OUT, name + '.png'), np.dstack([np.full((h, w, 3), tone), a]))
        mark('streak', 64, 16, lambda x, y: np.clip(1 - x ** 2, 0, 1) ** 1.5 * np.clip(1 - y ** 2 * 1.3, 0, 1) ** 1.5)
        mark('shade', 48, 48, lambda x, y: np.clip(1 - np.hypot(x, y), 0, 1) ** 0.8 * 0.5, 0.0)
        mark('drop', 32, 32, lambda x, y: np.clip((0.8 - np.hypot(x, y)) * 6, 0, 1))
        mark('halo', 160, 160, lambda x, y: np.clip(1 - np.abs(np.hypot(x, y) - 0.86) * 13, 0, 1))
        mark('disc', 256, 256, lambda x, y: np.where(np.hypot(x, y) < 0.985, 0.16 + 0.75 * H.smooth(0.955, 0.97, np.hypot(x, y)), 0) * np.clip((0.99 - np.hypot(x, y)) * 90, 0, 1))
        # The ring round what keys and gamepad have chosen on the hill: a rounded square with a dark line on both sides.
        def ring(x, y):
            q = np.hypot(np.maximum(np.abs(x) - 0.5, 0), np.maximum(np.abs(y) - 0.5, 0)) + 0.5
            return np.abs(q - 0.86) * 80
        for name, tone in (('ring', '#ffd35e'), ('ring2', '#8fdcff')):
            x, y = np.meshgrid((np.arange(160) + 0.5) / 80 - 1, (np.arange(160) + 0.5) / 80 - 1)
            far = ring(x, y)
            light, dark = [np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]) for c in (tone, '#3b2114')]
            t = np.clip(6 - far, 0, 1)[..., None]
            H.write(os.path.join(OUT, name + '.png'), np.dstack([light * t + dark * (1 - t), np.clip(9.5 - far, 0, 1)]))
