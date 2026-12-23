"""The islands with their woods, houses, strips and lights, from the numbers in world.json (made by make-world.mjs).

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P isles.py -- [island ...] [--look folder]

Writes assets/isle-<id>.glb: one object for everything that takes the light of the hour, one that shines by itself
(windows, lamps along the strip), which the game shows from dusk on. The 0 of a model is the middle of its island at sea level;
the scale is ten metres to the unit, as in the game's picture.
A run over all islands also writes solids.ts, the places and sizes of what can be flown into; `--solids` writes only that.
Afterwards `python3 ../../windbend/blender/pack.py ../assets/*.glb` makes the files light (a third of the size).
"""

import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import sculpt as S  # noqa: E402
from forge import Forge  # noqa: E402
from sculpt import linear, material, picture, rgb, save, to_blender  # noqa: E402

W = json.load(open(os.path.join(here, 'world.json')))
CELL = W['cell']
SCALE = 0.1
SUN = np.array([-0.55, 0.62, -0.42])
SUN /= np.linalg.norm(SUN)

SAND, SAND2, GRASS, GRASS2, MEADOW, ROCK, ROCK2, ASH, SNOW = (rgb(c) for c in ('#f0dca6', '#d9bd84', '#79b04f', '#4f8f45', '#a9c763', '#9a8f86', '#6f6a6c', '#5a5257', '#efe9e4'))
WET, SEA = rgb('#8fdcc8'), rgb('#2b8fb0')


# What stands about, in metres of the world: houses (x, foot, z, width, height of the walls, depth, turn, 1 with a pitched
# roof), trees (x, foot, z, half width, height, shape) and boulders (x, foot, z, radius, height).
SOLID = {'HOUSES': [], 'TREES': [], 'ROCKS': []}
HERE = [0.0, 0.0]


def stands(kind, x, y, z, *rest):
    SOLID[kind].append([round(float(v), 1) for v in (x + HERE[0], y, z + HERE[1], *rest)])


class Mesh:
    """Triangles with a colour at every corner."""

    def __init__(self):
        self.v, self.f, self.c = [], [], []

    def add(self, points, faces, colors):
        base = len(self.v)
        self.v += [tuple(p) for p in points]
        for f, c in zip(faces, colors):
            self.f.append([base + i for i in f])
            self.c.append(c if isinstance(c, list) else [c] * len(f))

    def make(self, name, mat):
        if not self.f:
            return None
        m = bpy.data.meshes.new(name)
        # A .glb file has its right hand where the game has its left: x changes its sign, and with it the order of the corners.
        self.f, self.c = [f[::-1] for f in self.f], [c[::-1] for c in self.c]
        m.from_pydata(to_blender(np.array(self.v, float) * SCALE * [-1, 1, 1]).tolist(), [], self.f)
        o = bpy.data.objects.new(name, m)
        bpy.context.collection.objects.link(o)
        layer = m.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        flat = np.array([c for cs in self.c for c in cs], float)
        layer.data.foreach_set('color', np.concatenate([linear(np.clip(flat, 0, 1)), np.ones((len(flat), 1))], 1).ravel())
        m.color_attributes.active_color = layer
        m.materials.append(material(mat))
        return o


def lit(n, k=1.0):
    """Light on a surface: the sun of an early afternoon and the sky."""
    return 0.60 + 0.5 * k * max(0.0, float(n @ SUN)) + 0.08 * float(n[1])


def tree(m, rng, x, y, z, s, kind):
    """Six- or five-sided and short of faces: there are hundreds."""
    n = 5
    a0 = rng.uniform(0, 6)
    ring = [(math.sin(a0 + i / n * 2 * math.pi), math.cos(a0 + i / n * 2 * math.pi)) for i in range(n)]
    if kind == 'fir':
        parts = [(0.12, 1.0, 0.36), (0.45, 1.35, 0.25)]
        dark, light = rgb('#2f6b46'), rgb('#4e9a58')
    elif kind == 'palm':
        parts = [(0.95, 1.18, 0.5)]
        dark, light = rgb('#4f8f45'), rgb('#8cc25a')
    else:
        parts = None
        dark, light = rgb('#3f8044'), rgb('#7fb654')
    t = rng.uniform(0.88, 1.12)
    h, w = s * rng.uniform(0.85, 1.2), s
    stands('TREES', x, y, z, w * {'fir': 0.36, 'palm': 0.5}.get(kind, 0.48), h, {'round': 0, 'fir': 1, 'palm': 2}[kind])
    if parts:
        for low, top, r in parts:
            pts = [(x + a * r * w, y + low * h, z + b * r * w) for a, b in ring] + [(x, y + top * h, z)]
            faces, cols = [], []
            for i in range(n):
                j = (i + 1) % n
                nrm = np.array([ring[i][0] + ring[j][0], 0.9, ring[i][1] + ring[j][1]])
                nrm /= np.linalg.norm(nrm)
                k = lit(nrm) * t
                faces.append([i, j, n])
                cols.append([dark * k, dark * k, light * k])
            m.add(pts, faces, cols)
        if kind == 'palm':
            m.add([(x - 0.6, y, z), (x + 0.6, y, z), (x, y + h, z), (x, y, z - 0.6), (x, y, z + 0.6)], [[0, 1, 2], [3, 4, 2], [1, 0, 2], [4, 3, 2]], [rgb('#9a7b52')] * 4)
        return
    rows = [(0.12, 0.3), (0.5, 0.48), (0.88, 0.3)]
    pts = [(x + a * r * w, y + q * h, z + b * r * w) for q, r in rows for a, b in ring] + [(x, y + 1.02 * h, z)]
    faces, cols = [], []
    for k in range(2):
        for i in range(n):
            j = (i + 1) % n
            nrm = np.array([ring[i][0] + ring[j][0], 0.2 if k else -0.5, ring[i][1] + ring[j][1]])
            nrm /= np.linalg.norm(nrm)
            g = lit(nrm) * t
            lo, hi = (dark * 0.8, dark * 0.6 + light * 0.4) if k == 0 else (dark * 0.6 + light * 0.4, light)
            faces.append([k * n + i, k * n + j, k * n + n + j, k * n + n + i])
            cols.append([lo * g, lo * g, hi * g, hi * g])
    for i in range(n):
        faces.append([2 * n + i, 2 * n + (i + 1) % n, 3 * n])
        cols.append(light * 1.08 * t)
    m.add(pts, faces, cols)


def block(m, at, size, color, turn=0.0, top=None, roof=None, over=0.6):
    """A house or a shed: walls, and a flat or a pitched roof."""
    x, y, z = at
    w, h, d = size
    if d > 1:
        stands('HOUSES', x, y, z, w, h, d, turn, 1 if roof else 0)
    a = math.radians(turn)
    s, c = math.sin(a), math.cos(a)

    def put(px, py, pz):
        return (x + px * c + pz * s, y + py, z - px * s + pz * c)

    def face(ps, n, col):
        nn = np.array([n[0] * c + n[2] * s, n[1], -n[0] * s + n[2] * c])
        k = lit(nn / np.linalg.norm(nn))
        m.add([put(*p) for p in ps], [list(range(len(ps)))], [np.clip(col * k, 0, 1)])
    w, d = w / 2, d / 2
    col = rgb(color)
    face([(-w, 0, -d), (-w, h, -d), (w, h, -d), (w, 0, -d)][::1], (0, 0, -1), col)
    face([(w, 0, d), (w, h, d), (-w, h, d), (-w, 0, d)], (0, 0, 1), col)
    face([(w, 0, -d), (w, h, -d), (w, h, d), (w, 0, d)], (1, 0, 0), col)
    face([(-w, 0, d), (-w, h, d), (-w, h, -d), (-w, 0, -d)], (-1, 0, 0), col)
    if roof:
        r, e = rgb(roof), over
        face([(-w - e, h, -d - e), (-w - e, h + w * 0.8, 0), (w + e, h + w * 0.8, 0), (w + e, h, -d - e)] if False else [(-w - e, h, -d - e), (0, h + w * 0.75, -d - e), (0, h + w * 0.75, d + e), (-w - e, h, d + e)][::-1], (-0.6, 1, 0), r)
        face([(w + e, h, d + e), (0, h + w * 0.75, d + e), (0, h + w * 0.75, -d - e), (w + e, h, -d - e)][::-1], (0.6, 1, 0), r)
        face([(-w, h, -d), (0, h + w * 0.72, -d), (w, h, -d)], (0, 0, -1), col)
        face([(w, h, d), (0, h + w * 0.72, d), (-w, h, d)], (0, 0, 1), col)
    else:
        face([(-w, h, -d), (-w, h, d), (w, h, d), (w, h, -d)], (0, 1, 0), rgb(top or color) * 1.02)


def drum(m, x, y, z, rows, colors, n=10):
    """Turned shape: rows of (radius, height), a colour for every band."""
    for (r0, y0), (r1, y1), col in zip(rows, rows[1:], colors):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            mid = (a + b) / 2
            nrm = np.array([math.sin(mid) * max(0.01, y1 - y0), r0 - r1, math.cos(mid) * max(0.01, y1 - y0)])
            nrm = nrm / max(1e-6, np.linalg.norm(nrm))
            pts = [(x + math.sin(a) * r0, y + y0, z + math.cos(a) * r0), (x + math.sin(b) * r0, y + y0, z + math.cos(b) * r0), (x + math.sin(b) * r1, y + y1, z + math.cos(b) * r1), (x + math.sin(a) * r1, y + y1, z + math.cos(a) * r1)]
            m.add(pts, [[0, 1, 2, 3]], [rgb(col) * lit(nrm)])


def bulb(m, x, y, z, s, color):
    p = [(x, y + s, z), (x + s, y, z), (x, y, z + s), (x - s, y, z), (x, y, z - s), (x, y - s, z)]
    m.add(p, [[1, 0, 2], [2, 0, 3], [3, 0, 4], [4, 0, 1], [2, 5, 1], [3, 5, 2], [4, 5, 3], [1, 5, 4]], [rgb(color)] * 8)


def strip(m, shine, f, ox, oz):
    """The level field with its runway: pieces side by side, none on top of another, so that nothing flickers from afar."""
    a = math.radians(f['heading'])
    s, c = math.sin(a), math.cos(a)
    hl, hw = f['apron']
    L, B = f['length'] / 2, f['width'] / 2

    def at(u, v, y=0.0):  # u along, v to the right
        return (f['x'] - ox + s * u + c * v, f['y'] + y, f['z'] - oz + c * u - s * v)

    kind = f['surface']
    road = rgb({'hard': '#5b5f68', 'grass': '#b9cf74', 'sand': '#d8bc85'}[kind])
    side = rgb({'hard': '#8dbf5a', 'grass': '#86b552', 'sand': '#ecd8a4'}[kind])
    mark = rgb('#f7f3e6')
    lines_u = sorted(set([-hl, -L, -L + 6, -L + 30, L - 30, L - 6, L, hl] + [u for u in np.arange(-L + 60, L - 59, 40)] + [u + 20 for u in np.arange(-L + 60, L - 59, 40)]))
    lines_v = sorted(set([-hw, -B, -B + 1.4, -B * 0.62, -B * 0.42, -B * 0.22, -1.1, 1.1, B * 0.22, B * 0.42, B * 0.62, B - 1.4, B, hw]))
    rng = np.random.default_rng(int(f['heading']) + 3)
    for u0, u1 in zip(lines_u, lines_u[1:]):
        for v0, v1 in zip(lines_v, lines_v[1:]):
            u, v = (u0 + u1) / 2, abs(v0 + v1) / 2
            on = abs(u) < L and v < B
            # The turf is mown in stripes.
            col = road if on else side * (1.0 if int(math.floor((u0 + 4000) / 40 + 0.01)) % 2 else 0.93)
            if on:
                t = rng.uniform(0.97, 1.03)
                if v > B - 1.4:
                    col = mark if kind == 'hard' else mark * 0.95
                elif L - 30 < abs(u) < L - 6 and (B * 0.22 < v < B * 0.42 or B * 0.62 < v < B - 1.4):
                    col = mark
                elif v < 1.1 and abs(u) < L - 58 and int(round((u0 + L - 60) / 20)) % 2 == 0:
                    col = mark
                col = col * t
            m.add([at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)], [[0, 1, 2, 3]], [col * lit(np.array([0, 1.0, 0]))])
    # Tufts and flowers, so that the eye feels the speed and the height close to the ground.
    n = int(hl * (hw - B) / 170)
    for _ in range(n):
        u, v = rng.uniform(-hl + 4, hl - 4), rng.uniform(B + 7, hw - 3) * rng.choice([-1, 1])
        x, y, z = at(u, v)
        s0, t0 = rng.uniform(0.5, 1.15), rng.uniform(0, 3)
        c0 = {'hard': '#5f9a45', 'grass': '#5d9440', 'sand': '#b7b36a'}[kind]
        for k in range(2):
            dx, dz = math.sin(t0 + k * 1.57) * s0, math.cos(t0 + k * 1.57) * s0
            m.add([(x - dx, y, z - dz), (x + dx, y, z + dz), (x + dx * 0.5, y + s0 * 1.1, z + dz * 0.5), (x - dx * 0.4, y + s0 * 0.9, z - dz * 0.4)], [[0, 1, 2, 3], [3, 2, 1, 0]], [rgb(c0) * rng.uniform(0.85, 1.12)] * 2)
        if kind != 'sand' and rng.uniform() < 0.4:
            bulb(m, x, y + s0 * 1.1, z, 0.28, str(rng.choice(['#fff6e0', '#ffd34e', '#ff9d8a'])))
    for p, q in (((-hl, -hw), (hl, -hw)), ((hl, -hw), (hl, hw)), ((hl, hw), (-hl, hw)), ((-hl, hw), (-hl, -hw))):
        m.add([at(*p), at(*q), at(*q, -3), at(*p, -3)], [[0, 1, 2, 3]], [side * 0.72])
        m.add([at(*p), at(*q), at(*q, -3), at(*p, -3)], [[3, 2, 1, 0]], [side * 0.72])
    # Lamps: white along the edges, green where one comes in, red where it ends (seen from the usual side).
    for u in np.arange(-L, L + 1, 40 if L > 200 else 30):
        for v in (-B - 3, B + 3):
            bulb(shine, *at(u, v, 1.1), 1.3, '#fff0c0')
    for v in np.arange(-B, B + 0.1, B / 3):
        bulb(shine, *at(-L - 4, v, 1.1), 1.3, '#66ffa6')
        bulb(shine, *at(L + 4, v, 1.1), 1.3, '#66ffa6')
    for e in (-1, 1):
        for k in range(1, 7):
            bulb(shine, *at(e * (L + 12 + k * 4), 0, 1.4), 1.5, '#ffd98a')


def village(m, shine, isle, height, ox, oz, spots):
    rng = np.random.default_rng(isle['seed'])
    walls, roofs = ['#fbf1dd', '#f3d9b8', '#e8eef0', '#f6e3c2'], ['#d9603f', '#c94a3b', '#3f7f9a', '#e08a3e']
    for cx, cz, n, spread in spots:
        done = []
        for _ in range(n * 6):
            if len(done) >= n:
                break
            x, z = cx + rng.normal() * spread, cz + rng.normal() * spread
            y = min(height(x + dx, z + dz) for dx in (-6, 6) for dz in (-6, 6))
            top = max(height(x + dx, z + dz) for dx in (-6, 6) for dz in (-6, 6))
            if y < 3 or top - y > 5 or any(math.hypot(x - a, z - b) < 21 for a, b in done) or W_near(x, z):
                continue
            done.append((x, z))
            turn, w, d, h = rng.uniform(0, 180), rng.uniform(8, 11), rng.uniform(10, 15), rng.uniform(5, 8)
            block(m, (x - ox, y - 1.5, z - oz), (w, h + 1.5 + (top - y), d), str(rng.choice(walls)), turn, roof=str(rng.choice(roofs)))
            a = math.radians(turn)
            for e in (1, -1):
                bulb(shine, x - ox + math.sin(a) * (d / 2 + 0.3) * e, y + 3.2, z - oz + math.cos(a) * (d / 2 + 0.3) * e, 1.2, '#ffcf7a')


def W_near(x, z, more=14):
    """On a landing field, or too close to one?"""
    for f in W['fields']:
        a = math.radians(f['heading'])
        dx, dz = x - f['x'], z - f['z']
        u, v = dx * math.sin(a) + dz * math.cos(a), dx * math.cos(a) - dz * math.sin(a)
        if abs(u) < f['apron'][0] + more and abs(v) < f['apron'][1] + more:
            return True
        # The way in and out stays free of trees.
        if abs(u) < f['apron'][0] + 320 and abs(v) < 46:
            return True
    return False


SPOTS = {'anchor': [(180, -210, 16, 70), (-620, 60, 9, 60), (420, 230, 9, 60)], 'sands': [(3480, 760, 7, 45)], 'meadow': [(-2380, 3300, 6, 55), (-2800, 3500, 5, 45)], 'combs': [(1560, 4700, 7, 50)], 'lantern': [(5560, 4210, 3, 22)], 'cinder': [(-4150, -1750, 9, 60), (-5500, -1500, 7, 60)]}


def build(isle):
    n, k, h = isle['n'], isle['m'], np.array(isle['h'])
    h = h.reshape(k, n)
    ox, oz = isle['x'], isle['z']
    m, shine = Mesh(), Mesh()

    def height(x, z):
        u, v = (x - isle['x0']) / CELL, (z - isle['z0']) / CELL
        i, j = int(math.floor(u)), int(math.floor(v))
        if i < 0 or j < 0 or i >= n - 1 or j >= k - 1:
            return -40.0
        a, b = u - i, v - j
        if a + b < 1:
            return float(h[j, i] + (h[j, i + 1] - h[j, i]) * a + (h[j + 1, i] - h[j, i]) * b)
        return float(h[j + 1, i + 1] + (h[j + 1, i] - h[j + 1, i + 1]) * (1 - a) + (h[j, i + 1] - h[j + 1, i + 1]) * (1 - b))

    # Light that stays: smooth normals, and the sun's shadow of the hills.
    gz, gx = np.gradient(h, CELL)
    nrm = np.stack([-gx, np.ones_like(h), -gz], 2)
    nrm /= np.linalg.norm(nrm, axis=2)[:, :, None]
    shade = np.zeros_like(h)
    for d in range(1, 26):
        x, z = SUN[0] / math.hypot(SUN[0], SUN[2]) * d, SUN[2] / math.hypot(SUN[0], SUN[2]) * d
        jj, ii = np.meshgrid(np.arange(k), np.arange(n), indexing='ij')
        a, b = np.clip(jj + z, 0, k - 1).round().astype(int), np.clip(ii + x, 0, n - 1).round().astype(int)
        over = h[a, b] - (h + d * CELL * SUN[1] / math.hypot(SUN[0], SUN[2]))
        shade = np.maximum(shade, np.clip(over / 40, 0, 1))
    rng = np.random.default_rng(isle['seed'] + 100)
    speck = rng.uniform(-1, 1, h.shape)
    volcano, snowy = isle['id'] == 'cinder', False
    col = np.zeros((k, n, 3))
    for j in range(k):
        for i in range(n):
            y, up = h[j, i], nrm[j, i, 1]
            rock = np.clip((0.86 - up) / 0.12, 0, 1)
            if y < 0:
                t = np.clip(-y / 7, 0, 1)
                c = WET * (1 - t) + SEA * t
                col[j, i] = c
                continue
            if isle.get('lagoon'):
                c = SAND * 0.9 + GRASS * 0.1 if y < 4.6 else SAND * 0.35 + MEADOW * 0.65
            else:
                green = GRASS * (0.55 + 0.45 * speck[j, i] * 0.6) + GRASS2 * (0.45 - 0.45 * speck[j, i] * 0.6)
                t = np.clip((y - 2.5) / 4, 0, 1) if not isle.get('cliff') else 1
                c = SAND * (1 - t) + green * t
                if isle['id'] == 'meadow' and y > 200:
                    c = c * 0.45 + MEADOW * 0.55
            c = c * (1 - rock) + (ROCK * (0.6 + 0.4 * speck[j, i] * 0.5) + ROCK2 * (0.4 - 0.2 * speck[j, i])) * rock
            if volcano:
                t = np.clip((y - 230) / 240, 0, 1)
                c = c * (1 - t) + (ASH * (1 + 0.12 * speck[j, i])) * t
                r = math.hypot(isle['x0'] + i * CELL - (isle['x'] - 80), isle['z0'] + j * CELL - (isle['z'] + 200))
                if r < 110:
                    c = c * 0.5 + rgb('#d2603a') * 0.5
            light = 0.60 + 0.52 * max(0, float(nrm[j, i] @ SUN)) * (1 - 0.75 * shade[j, i]) + 0.06 * up
            col[j, i] = c * light
    corner = lambda j, i: (isle['x0'] + i * CELL - ox, h[j, i], isle['z0'] + j * CELL - oz)  # noqa: E731
    used = {}
    pts, faces, cols = [], [], []

    def vid(j, i):
        if (j, i) not in used:
            used[(j, i)] = len(pts)
            pts.append(corner(j, i))
        return used[(j, i)]
    for j in range(k - 1):
        for i in range(n - 1):
            for tri in (((j, i), (j, i + 1), (j + 1, i)), ((j + 1, i + 1), (j + 1, i), (j, i + 1))):
                if max(h[a, b] for a, b in tri) < -7:
                    continue
                faces.append([vid(*q) for q in tri][::-1])
                cols.append([col[q] for q in tri][::-1])
    m.add(pts, faces, cols)

    for f in W['fields']:
        if f['id'] == isle['id']:
            strip(m, shine, f, ox, oz)
    village(m, shine, isle, height, ox, oz, SPOTS.get(isle['id'], []))
    # Low bushes and stones on the open land.
    for _ in range(int(isle['rx'] * isle['rz'] / 3400)):
        x, z = ox + rng.uniform(-1, 1) * isle['rx'], oz + rng.uniform(-1, 1) * isle['rz']
        y = height(x, z)
        if y < 3.5 or W_near(x, z, 2) or abs(height(x + 10, z) - height(x - 10, z)) + abs(height(x, z + 10) - height(x, z - 10)) > 14:
            continue
        r, rocky = rng.uniform(1.6, 4.2), rng.uniform() < (0.7 if volcano else 0.25)
        c0 = rgb('#a39a90' if rocky else str(rng.choice(['#4f8f45', '#6aa84a', '#8bb552'])))
        a0 = rng.uniform(0, 6)
        ring = [(x - ox + math.sin(a0 + i * 1.257) * r, y - 0.6, z - oz + math.cos(a0 + i * 1.257) * r) for i in range(5)]
        top = (x - ox + rng.uniform(-0.5, 0.5), y + r * rng.uniform(0.5, 0.8), z - oz)
        if rocky:
            stands('ROCKS', x - ox, y, z - oz, r, r * 0.65)
        m.add(ring + [top], [[i, (i + 1) % 5, 5] for i in range(5)], [[c0 * 0.72, c0 * 0.72, c0 * 1.12]] * 5)
    # Trees stand in woods, not evenly.
    want, made, tries = isle['trees'], 0, 0
    middle = [(ox + rng.uniform(-0.85, 0.85) * isle['rx'], oz + rng.uniform(-0.85, 0.85) * isle['rz']) for _ in range(max(3, want // 16))]
    while made < want and tries < want * 14:
        tries += 1
        cx, cz = middle[tries % len(middle)]
        x, z = cx + rng.normal() * 75, cz + rng.normal() * 75
        y = height(x, z)
        steep = abs(height(x + 15, z) - height(x - 15, z)) + abs(height(x, z + 15) - height(x, z - 15))
        if y < 4 or steep > 34 or (volcano and y > 330) or W_near(x, z) or any(math.hypot(x - a, z - b) < 62 for a, b, *_ in SPOTS.get(isle['id'], []) if made % 3):
            continue
        kind = 'palm' if isle.get('lagoon') or y < 7 else 'fir' if y > 90 or rng.uniform() < 0.3 else 'round'
        tree(m, rng, x - ox, y - 1, z - oz, rng.uniform(11, 19), kind)
        made += 1
    for p in W['posts']:
        if math.hypot((p['x'] - ox) / isle['rx'], (p['z'] - oz) / isle['rz']) > 1.7 or min(W['isles'], key=lambda q: math.hypot(p['x'] - q['x'], p['z'] - q['z']))['id'] != isle['id']:
            continue
        x, z, r, t = p['x'] - ox, p['z'] - oz, p['r'], p['top']
        y = max(height(p['x'], p['z']), -8)
        if p['kind'] == 'needle':
            g = np.random.default_rng(int(p['x']))
            rows = [(r * 1.25, -14)] + [(r * (1.02 - 0.55 * q ** 1.6) * g.uniform(0.9, 1.1), t * q) for q in (0.02, 0.2, 0.42, 0.63, 0.82, 0.95)] + [(0.1, t * 1.02)]
            drum(m, x, 0, z, rows, ['#6f6a6c', '#8d827b', '#9a8f86', '#a3978c', '#9a8f86', '#79b04f', '#79b04f'], 9)
        elif p['kind'] == 'lighthouse':
            g = t - y
            if y < 2:
                drum(m, x, 0, z, [(18, -10), (15, 3), (11, 5), (0.1, 5.2)], ['#7d7672', '#8f8680', '#9a8f86'], 9)
                y, g = 5, t - 5
            drum(m, x, y - 1, z, [(5.4, 0), (4.6, g * 0.2), (4.1, g * 0.4), (3.7, g * 0.6), (3.4, g * 0.78), (4.6, g * 0.79), (4.6, g * 0.82), (2.6, g * 0.82), (2.6, g * 0.93), (3.4, g * 0.93), (0.1, g * 1.02)], ['#fbf6ea', '#d9483a', '#fbf6ea', '#d9483a', '#3a3f4a', '#3a3f4a', '#3a3f4a', '#ffe6a0', '#d9483a', '#d9483a'], 12)
            bulb(shine, x, y + g * 0.87, z, 3.4, '#fff3b8')
        elif p['kind'] == 'tower':
            drum(m, x, y - 1, z, [(3.2, 0), (2.7, 17), (5.2, 19), (5.8, 24), (6.1, 24), (0.1, 27.5)], ['#fbf1dd', '#fbf1dd', '#7fb4cc', '#d9603f', '#d9603f'], 8)
            bulb(shine, x, y + 27.6, z, 1.2, '#ff6a5a')
            for q in range(3):
                block(m, (x - 60 - q * 46, y - 1, z + 8), (30, 11, 26), ['#e8eef0', '#f3d9b8', '#fbf1dd'][q], 0, roof=['#3f7f9a', '#d9603f', '#e08a3e'][q])
                block(m, (x - 60 - q * 46, y - 1, z - 5.6), (22, 9, 0.6), '#5b5f68', 0)
        elif p['kind'] == 'mill':
            drum(m, x, y - 1, z, [(5, 0), (3.8, 14), (4.6, 14.4), (0.1, 19)], ['#fbf1dd', '#8a5a3a', '#8a5a3a'], 8)
            for q in range(4):
                a = q * math.pi / 2 + 0.4
                dx, dy = math.cos(a), math.sin(a)
                m.add([(x - dy * 0.3, y + 13 + dx * 0.3, z - 5.4), (x + dx * 12 - dy * 0.3, y + 13 + dy * 12 + dx * 0.3, z - 5.4), (x + dx * 12 + dy * 2.4, y + 13 + dy * 12 - dx * 2.4, z - 5.4), (x + dx * 2 + dy * 2.4, y + 13 + dy * 2 - dx * 2.4, z - 5.4)], [[0, 1, 2, 3], [3, 2, 1, 0]], [rgb('#f6ecd2')] * 2)
    return m, shine


def solids():
    for isle in W['isles']:
        HERE[:] = isle['x'], isle['z']
        build(isle)
    with open(os.path.join(here, '..', 'solids.ts'), 'w') as f:
        f.write('// Written by blender/isles.py, do not edit: what stands on the islands and can be flown into. Metres.\n')
        for name, note in (('HOUSES', 'x, foot, z, width, height of the walls, depth, turn (degrees), 1 with a pitched roof'), ('TREES', 'x, foot, z, half width, height, shape: 0 round, 1 fir, 2 palm'), ('ROCKS', 'x, foot, z, radius, height')):
            rows = [','.join(f'{v:g}' for v in q) for q in SOLID[name]]
            f.write(f'\n/** Each: {note}. */\nexport const {name}: readonly (readonly number[])[] = [\n')
            for i in range(0, len(rows), 6):
                f.write('  ' + ', '.join(f'[{r}]' for r in rows[i:i + 6]) + ',\n')
            f.write('];\n')
    print('MADE solids.ts', {k: len(v) for k, v in SOLID.items()})


def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    look = args[args.index('--look') + 1] if '--look' in args else None
    some = [a for a in args if a in [i['id'] for i in W['isles']]]
    if not some:
        solids()
    for isle in W['isles']:
        if '--solids' in args or (some and isle['id'] not in args):
            continue
        for part in (0, 1):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            S.MATERIALS.clear()
            mesh = build(isle)[part]
            ob = mesh.make('land' if part == 0 else 'lamps', 'solid' if part == 0 else 'lit_shine')
            if not ob:
                continue
            path = os.path.join(here, '..', 'assets', ('isle-' if part == 0 else 'lamps-') + isle['id'] + '.glb')
            save(path)
            print('MADE', isle['id'], part, os.path.getsize(path) // 1024, 'KB', len(mesh.f), 'faces')
            if look and part == 0:
                picture(os.path.join(look, isle['id'] + '.png'), None, (), (200, 20), max(isle['rx'], isle['rz']) * 0.27, 6, 500, 0, 5, 2)


main()
