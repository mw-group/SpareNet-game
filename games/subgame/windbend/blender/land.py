"""The land of the six tracks: ground, road, kerbs and fences, and where the scenery stands.

    python3 land.py [track ...] [--look folder]        (plain Python with numpy and Pillow, no Blender needed)

Reads world.json (make-world.mjs). Writes ../assets/land-<track>.glb and ../assets/set-<track>.json. The things that stand
there are made by props.py; the game puts them together, so every tree is in the files only once.
Coordinates are those of the game: metres, x to the right, y up, z forward.
"""

import json
import math
import os
import struct
import sys
from io import BytesIO

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'assets')
WORLD = json.load(open(os.path.join(HERE, 'world.json')))
VERGE = WORLD['verge']
CELL, TILE, CHUNK = 8, 20, 32  # metres; cells of one piece of land; marks the road is worked out for at a time
WIDE, HIGH = 800, 160  # half the size of the box all land files are measured in, metres
SUN = np.array([0.45, 0.78, -0.42]) / np.linalg.norm([0.45, 0.78, -0.42])


def rgb(t):
    return np.array([int(t[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = np.asarray(t)[..., None]
    return a * (1 - t) + b * t


# ───────── noise and pictures ─────────

def noise(x, z, size, seed):
    """Soft hills between -1 and 1."""
    rng = np.random.default_rng(seed)
    net = rng.uniform(-1, 1, (64, 64))
    u, v = np.asarray(x, float) / size + 500, np.asarray(z, float) / size + 500
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    g = lambda p, q: net[p % 64, q % 64]  # noqa: E731
    return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b


def hills(x, z, size, seed, n=3):
    return sum(noise(x, z, size / 2 ** k, seed + k) / 2 ** k for k in range(n)) / 1.75


def cloth(kind, n=256):
    """A picture that repeats: grain of the road or of the ground, in greys around white (the corners bring the colour)."""
    rng = np.random.default_rng(len(kind) * 31)
    f = np.fft.fftfreq(n) * n
    r = np.hypot(*np.meshgrid(f, f))

    def band(lo, hi, stretch=1):
        q = np.hypot(*np.meshgrid(f, f * stretch)) if stretch != 1 else r
        w = np.where((q >= lo) & (q <= hi), 1.0, 0)
        v = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * w))
        return v / v.std()
    if kind == 'tar':
        v = 0.9 + 0.045 * band(30, 90) + 0.03 * band(3, 12, 0.4)
        v = v - 0.1 * (band(24, 50) > 2.1)
    elif kind == 'plates':  # concrete with joints
        v = 0.92 + 0.03 * band(20, 80) + 0.03 * band(2, 8)
        v[:3] *= 0.8
        v[:, :3] *= 0.8
    elif kind == 'snow':
        v = 0.95 + 0.02 * band(3, 14) + 0.012 * band(30, 80)
    elif kind == 'sand':
        v = 0.92 + 0.035 * band(4, 20, 0.3) + 0.03 * band(30, 90)
    else:  # grass
        v = 0.86 + 0.07 * band(10, 40, 0.5) + 0.05 * band(40, 100) + 0.05 * band(2, 7)
    im = Image.fromarray(np.uint8(np.clip(v, 0, 1) * 255), 'L').convert('RGB')
    b = BytesIO()
    im.save(b, 'PNG')
    return b.getvalue()


# ───────── the file ─────────

class File:
    def __init__(self, middle):
        self.middle, self.lots = middle, {}
        self.bin, self.views, self.acc, self.meshes, self.nodes = b'', [], [], [], []
        self.mats, self.images, self.faces = [], [], 0

    def view(self, data, target=None):
        self.bin += b'\0' * (-len(self.bin) % 4)
        self.views.append(dict(buffer=0, byteOffset=len(self.bin), byteLength=len(data), **({'target': target} if target else {})))
        self.bin += data
        return len(self.views) - 1

    def material(self, name, picture=None, both=False, color=(1, 1, 1, 1)):
        m = dict(name=name, doubleSided=both, pbrMetallicRoughness=dict(baseColorFactor=color))
        if picture:
            self.images.append(dict(mimeType='image/png', bufferView=self.view(picture)))
            m['pbrMetallicRoughness']['baseColorTexture'] = dict(index=len(self.images) - 1)
        self.mats.append(m)
        return len(self.mats) - 1

    def add(self, p, c, uv, f, mat):
        """p, c (0 to 1, as seen), uv for every corner; f triangles, seen from above in the game when they turn the other way than a clock there."""
        if len(f):
            p, f = np.asarray(p, float), np.asarray(f)
            self.lots.setdefault(mat, []).append((p, np.clip(np.asarray(c, float), 0, 1), np.broadcast_to(np.asarray(uv, float), (len(p), 2)), f))

    def cut(self):
        """Everything of one material becomes one mesh per square of the map: few draws, and what is behind the viewer costs nothing."""
        side = CELL * TILE
        for mat, lots in self.lots.items():
            start = np.cumsum([0] + [len(q[0]) for q in lots])
            p, c, uv = (np.concatenate([q[k] for q in lots]) for k in range(3))
            f = np.concatenate([q[3] + s for q, s in zip(lots, start)])
            where = np.floor(p[f].mean(1)[:, [0, 2]] / side).astype(int)
            for key in np.unique(where, axis=0):
                self.piece(f"{self.mats[mat]['name']}{key[0]}_{key[1]}", p, c, uv, f[(where == key).all(1)], mat)

    def piece(self, name, p, c, uv, f, mat):
        used, f = np.unique(f, return_inverse=True)
        f = f.reshape(-1, 3)[:, ::-1]
        # Whole numbers on one grid for all pieces, so that neighbours meet; colours in the steps a screen has; both also pack well.
        q = np.int16(np.round((p[used] - self.middle) * [-1, 1, 1] / [WIDE, HIGH, WIDE] * 32767))
        seen = np.round(c[used] * 255) / 255
        lin = np.where(seen <= 0.04045, seen / 12.92, ((seen + 0.055) / 1.055) ** 2.4)
        col = np.uint16(np.round(np.concatenate([lin, np.ones((len(lin), 1))], 1) * 65535))
        t = uv[used]
        t = np.float32(np.round((t - np.floor(t.min(0))) * 256) / 256)

        def acc(a, comp, kind, target, **k):
            self.acc.append(dict(bufferView=self.view(a.tobytes(), target), componentType=comp, count=len(a), type=kind, **k))
            return len(self.acc) - 1
        at = dict(POSITION=acc(q, 5122, 'VEC3', 34962, normalized=True, min=q.min(0).tolist(), max=q.max(0).tolist()), COLOR_0=acc(col, 5123, 'VEC4', 34962, normalized=True), TEXCOORD_0=acc(t, 5126, 'VEC2', 34962))
        big = len(used) > 65535
        ix = acc((np.uint32 if big else np.uint16)(f.ravel()).reshape(-1, 1), 5125 if big else 5123, 'SCALAR', 34963)
        self.meshes.append(dict(name=name, primitives=[dict(attributes=at, indices=ix, material=mat)]))
        m = self.middle
        self.nodes.append(dict(name=name, mesh=len(self.meshes) - 1, translation=[-m[0], m[1], m[2]], scale=[WIDE, HIGH, WIDE]))
        self.faces += len(f)

    def save(self, path):
        self.cut()
        doc = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=list(range(len(self.nodes))))], nodes=self.nodes, meshes=self.meshes, materials=self.mats, accessors=self.acc, bufferViews=self.views, buffers=[dict(byteLength=len(self.bin))])
        if self.images:
            doc.update(images=self.images, textures=[dict(source=i, sampler=0) for i in range(len(self.images))], samplers=[dict(wrapS=10497, wrapT=10497)])
        j = json.dumps(doc, separators=(',', ':')).encode()
        j += b' ' * (-len(j) % 4)
        b = self.bin + b'\0' * (-len(self.bin) % 4)
        with open(path, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(b), 0x004E4942) + b)


# ───────── how each track looks ─────────

LOOK = {
    'cape': dict(tar='#5f636b', worn='#4a4d55', edge='#f4f1e6', dash='#f4f1e6', kerb=('#e2503c', '#f7f2e4'), verge='#8fb457', verge2='#c2b377', cloth='tar', ground='grass', fence='rail', fence_color=('#f2efe4', '#d5d2c6')),
    'cedar': dict(tar='#53585a', worn='#404547', edge='#dfe3d2', dash='#e8c860', kerb=('#3f7a55', '#e8ead8'), verge='#5a7a3e', verge2='#6d5b3c', cloth='tar', ground='grass', fence='wood', fence_color=('#8a6440', '#6e4e31')),
    'mesa': dict(tar='#ecc896', worn='#cf9f6c', edge='#fbe6c0', dash='#ecc896', kerb=('#d8b58a', '#b9774a'), verge='#c9804a', verge2='#a85f38', cloth='sand', ground='sand', fence='wood', fence_color=('#9a6a48', '#7c5338')),
    'harbour': dict(tar='#56607a', worn='#475069', edge='#c9d2e2', dash='#e8c24a', kerb=('#e8c24a', '#2c3140'), verge='#4a5060', verge2='#3f4555', cloth='tar', ground='plates', fence='wall', fence_color=('#7d8596', '#e0b43c')),
    'pass': dict(tar='#b9c6d8', worn='#97a6bd', edge='#d7e0ec', dash='#b9c6d8', kerb=('#d9523f', '#f4f7fb'), verge='#e9eff7', verge2='#d3deec', cloth='snow', ground='snow', fence='poles', fence_color=('#f3f7fc', '#d8e3f0')),
    'terraces': dict(tar='#6b665f', worn='#54504b', edge='#f6ebcf', dash='#f6ebcf', kerb=('#e39a35', '#f8efd8'), verge='#8bb04a', verge2='#b7a45a', cloth='tar', ground='grass', fence='stone', fence_color=('#b9a98c', '#988a70')),
}


class Track:
    def __init__(self, name):
        self.name, t = name, WORLD['tracks'][name]
        self.t, m = t, np.array(t['marks'])
        self.x, self.y, self.z, self.turn, self.bend, self.bank, self.half, self.line = m.T
        self.n = len(m)
        self.look = LOOK[name]
        self.right = np.stack([np.cos(self.turn), -np.sin(self.turn)], 1)  # x and z of the way to the right
        self.inside_sign = 1 if np.sum(self.bend) > 0 else -1
        # The road without its ramps, for the land beside it.
        self.low = self.y.copy()
        for r in t['ramps']:
            for i in range(self.n):
                u = (i * 2 - r['at']) % t['length']
                if u <= r['run']:
                    k = u / r['run']
                    self.low[i] -= r['high'] * k * k * (1.7 - 0.7 * k)

    def at(self, i, d, up=0.0):
        """Points d metres right of the middle at marks i."""
        i = np.asarray(i) % self.n
        d = np.broadcast_to(d, i.shape)
        return np.stack([self.x[i] + self.right[i, 0] * d, self.y[i] - np.sin(self.bank[i]) * d + up, self.z[i] + self.right[i, 1] * d], 1)

    def near(self, x, z):
        """The nearest mark to every point, the distance, and the side: positive to the right."""
        shape, p = np.shape(x), np.stack([np.ravel(x), np.ravel(z)], 1)
        best, who = np.full(len(p), 1e18), np.zeros(len(p), int)
        for s in range(0, len(p), 4000):
            q = p[s:s + 4000]
            d = (q[:, :1] - self.x) ** 2 + (q[:, 1:] - self.z) ** 2
            who[s:s + 4000] = d.argmin(1)
            best[s:s + 4000] = d.min(1)
        side = (p[:, 0] - self.x[who]) * self.right[who, 0] + (p[:, 1] - self.z[who]) * self.right[who, 1]
        return who.reshape(shape), np.sqrt(best).reshape(shape), side.reshape(shape)

    def wild(self, x, z, dist, side, base):
        """The land away from the road."""
        inside = side * self.inside_sign > 0
        n = self.name
        if n == 'cape':
            hill = base + 3 + 15 * smooth(30, 110, dist) * (0.6 + 0.8 * hills(x, z, 90, 3))
            sea = np.maximum(-9, base - 1 - smooth(24, 62, dist) * (base + 12) + 3 * hills(x, z, 30, 5))
            return np.where(inside | ((z > 120) & (x > 150) & ~inside & (x < 480)), hill, sea)
        if n == 'cedar':
            return base + 4 + 26 * smooth(25, 120, dist) * (0.55 + hills(x, z, 100, 11)) + 3 * hills(x, z, 30, 12)
        if n == 'mesa':
            wall = 46 * smooth(-0.05, 0.12, hills(x, z, 120, 21, 2) + 0.55 * smooth(50, 130, dist) - 0.28)
            return base * 0.75 + 4 * hills(x, z, 50, 22) + wall * smooth(34, 58, dist)
        if n == 'harbour':
            north = smooth(70, 78, dist) * ~inside
            return np.where(north > 0, base * 0 + 3.2 - 9 * north, 3.2)
        if n == 'pass':
            up = np.where(inside, 14, 62) * smooth(26, 150, dist) * (0.75 + 0.7 * hills(x, z, 80, 31))
            return base + up + 5 * hills(x, z, 34, 32)
        up = base + np.where(inside, 9, 30) * smooth(20, 140, dist) * (0.8 + 0.5 * hills(x, z, 130, 41)) + 4 * hills(x, z, 60, 42)
        step = 2.6
        k = up / step
        return (np.floor(k) + smooth(0.72, 1.0, k - np.floor(k))) * step

    def height(self, x, z):
        who, dist, side = self.near(x, z)
        base = self.low[who] - np.sin(self.bank[who]) * np.clip(side, -12, 12)
        flat = self.half[who] + VERGE + 6 + CELL * 0.9
        return np.where(dist < flat, base - 1.1, 0) + np.where(dist < flat, 0, 1) * ((base - 1.1) * (1 - smooth(flat, flat + 18, dist)) + self.wild(x, z, dist, side, self.low[who]) * smooth(flat, flat + 18, dist)), dist, side, who

    def paint(self, x, y, z, up, dist):
        """Colour of the land; `up` is 1 where it is level."""
        a, b = hills(x, z, 40, 71), hills(x, z, 14, 72)
        n = self.name
        if n == 'cape':
            c = mix(rgb('#86b04e'), rgb('#a9bf5e'), 0.5 + 0.5 * a)
            c = mix(c, rgb('#e8d9a6'), smooth(2.6, 0.8, y))
            return mix(c, mix(rgb('#d9c8a4'), rgb('#b89f7c'), 0.5 + 0.5 * b), smooth(0.86, 0.7, up))
        if n == 'cedar':
            c = mix(rgb('#4d6b35'), rgb('#667f3f'), 0.5 + 0.5 * a)
            return mix(c, rgb('#6b5a3e'), np.clip(smooth(0.88, 0.7, up) + smooth(0.35, 0.8, b) * 0.5, 0, 1))
        if n == 'mesa':
            c = mix(rgb('#d9975a'), rgb('#c67a45'), 0.5 + 0.5 * a)
            bands = 0.5 + 0.5 * np.sin(y * 0.9 + 1.5 * a)
            return mix(c, mix(rgb('#b4512f'), rgb('#dd8a55'), bands), smooth(0.93, 0.72, up))
        if n == 'harbour':
            return mix(rgb('#454c5e'), rgb('#525a6c'), 0.5 + 0.5 * a)
        if n == 'pass':
            c = mix(rgb('#f1f5fa'), rgb('#d9e4f1'), 0.5 + 0.5 * a)
            return mix(c, mix(rgb('#7b8598'), rgb('#98a2b3'), 0.5 + 0.5 * b), smooth(0.8, 0.62, up))
        c = mix(rgb('#7fae43'), rgb('#9cc04f'), 0.5 + 0.5 * a)
        return mix(c, mix(rgb('#8a6a3e'), rgb('#6f8f3a'), 0.4 + 0.4 * b), smooth(0.93, 0.76, up))


def ground(t, f):
    """The land as a net of squares."""
    side = CELL * TILE
    margin = 190
    x0, x1 = math.floor((t.x.min() - margin) / side), math.ceil((t.x.max() + margin) / side)
    z0, z1 = math.floor((t.z.min() - margin) / side), math.ceil((t.z.max() + margin) / side)
    xs, zs = np.arange(x0 * TILE, x1 * TILE + 1) * CELL, np.arange(z0 * TILE, z1 * TILE + 1) * CELL
    x, z = np.meshgrid(xs, zs, indexing='ij')
    # Corners a little out of line, so that the net is not seen.
    rng = np.random.default_rng(5)
    x = x + rng.uniform(-1.6, 1.6, x.shape)
    z = z + rng.uniform(-1.6, 1.6, z.shape)
    y, dist, s, who = t.height(x, z)
    gx, gz = np.gradient(y, CELL)
    nrm = np.stack([-gx, np.ones_like(y), -gz], -1)
    nrm /= np.linalg.norm(nrm, axis=-1)[..., None]
    c = t.paint(x, y, z, nrm[..., 1], dist)
    c = c * (0.74 + 0.36 * np.clip(nrm @ SUN, 0, 1))[..., None]
    if t.name == 'harbour':
        c = c * (1 + 0.1 * hills(x, z, 60, 9))[..., None]
    mat = f.material('ground', cloth(t.look['ground']))
    w = y.shape[1]
    ids = np.arange(y.size).reshape(y.shape)
    p, col, uv = np.stack([x, y, z], -1).reshape(-1, 3), c.reshape(-1, 3), np.stack([x, z], -1).reshape(-1, 2) / 7
    sea = t.name in ('cape', 'harbour')
    for i in range(x1 - x0):
        for j in range(z1 - z0):
            k = ids[i * TILE:(i + 1) * TILE + 1, j * TILE:(j + 1) * TILE + 1]
            a, b, d, e = (q.ravel() for q in (k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]))
            flip = (np.arange(TILE)[:, None] + np.arange(TILE)[None]).ravel() % 2 == 0
            tri = np.concatenate([np.where(flip[:, None], np.stack([a, e, d], 1), np.stack([a, e, b], 1)), np.where(flip[:, None], np.stack([a, d, b], 1), np.stack([b, e, d], 1))])
            q = p[tri]
            if sea:  # nothing below the water, nothing too far away
                tri = tri[q[:, :, 1].max(1) > (-2.5 if t.name == 'cape' else 0)]
            dd = dist.ravel()[tri].min(1) if len(tri) else np.zeros(0)
            tri = tri[dd < 185]
            f.add(p, col, uv, tri, mat)
    return mat


def road(t, f, soft):
    k = t.look
    rng = np.random.default_rng(9)
    # Lines, kerbs and fences are painted with one white spot of the road's picture: so they are drawn together with it.
    picture = cloth(k['cloth'])
    tar = f.material('road', picture, True)
    grey = np.asarray(Image.open(BytesIO(picture)).convert('L')) / 255
    around = sum(np.roll(grey, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9
    row, col = np.unravel_index(around.argmax(), grey.shape)
    white, bright = [(col + 0.5) / len(grey), (row + 0.5) / len(grey)], around.max()
    plain, both = 'plain', 'both'
    n = t.n
    wet = {'wet': '#3c4350', 'dirt': '#d9ae78', 'snow': '#dfe8f3', 'road': k['tar']}
    for start in range(0, n, CHUNK):
        rows = np.arange(start, min(n, start + CHUNK) + 1)
        half = rows[::2] if (len(rows) - 1) % 2 == 0 else np.concatenate([rows[:-1:2], rows[-1:]])
        bins = {tar: ([], [], [], []), soft: ([], [], [], []), plain: ([], [], [], []), both: ([], [], [], [])}

        def strip(mat, idx, d0, d1, u0, u1, color0, color1, each=False, flip=False):
            """A band along the rows from d0 to d1 (numbers or one per row); colours are functions of the marks. `each`: one colour per piece."""
            P, C, U, F = bins[mat]
            base = sum(map(len, P))
            m = len(idx)
            a, b = t.at(idx, d0, u0), t.at(idx, d1, u1)
            ca, cb = np.broadcast_to(color0(idx), (m, 3)), np.broadcast_to(color1(idx), (m, 3))
            s = idx * 2.0
            ua, ub = np.stack([np.broadcast_to(d0, (m,)) / 4.0, s / 4], 1), np.stack([np.broadcast_to(d1, (m,)) / 4.0, s / 4], 1)
            if mat == soft:
                ua, ub = a[:, [0, 2]] / 7, b[:, [0, 2]] / 7
            if each:
                P += [a[:-1], b[:-1], b[1:], a[1:]]
                C += [ca[:-1], cb[:-1], cb[:-1], ca[:-1]]
                U += [ua[:-1], ub[:-1], ub[1:], ua[1:]]
                e = m - 1
                i = np.arange(e) + base
                q = np.stack([i, i + e, i + 2 * e, i + 3 * e], 1)
            else:
                P += [a, b]
                C += [ca, cb]
                U += [ua, ub]
                i = np.arange(m - 1) + base
                q = np.stack([i, i + m, i + m + 1, i + 1], 1)
            tri = np.concatenate([q[:, [0, 3, 2]], q[:, [0, 2, 1]]])
            F.append(tri[:, ::-1] if flip else tri)

        # Light falls on the road by its lean, soft spots make it look used.
        lit = lambda i: (0.97 + 0.5 * np.sin(t.bank[i % n]) * np.where(t.right[i % n, 0] > 0, 1, -1) * 0.4 + 0.05 * hills(t.x[i % n], t.z[i % n], 20, 8))[:, None]  # noqa: E731

        def tarry(d):
            def fn(i):
                j = i % n
                c = np.repeat(rgb(k['tar'])[None], len(i), 0)
                for p in t.t['patches']:
                    on = smooth(p['from'] - 6, p['from'] + 6, i * 2.0 % t.t['length']) * smooth(p['to'] + 6, p['to'] - 6, i * 2.0 % t.t['length'])
                    c = mix(c, rgb(wet[p['ground']]), on)
                rubber = np.exp(-((d - t.line[j]) / 1.3) ** 2)
                c = mix(c, rgb(k['worn']), 0.75 * rubber)
                for r in t.t['ramps']:
                    u = (i * 2.0 - r['at']) % t.t['length']
                    c = np.where(((u <= r['run'] + 0.1))[:, None], rgb('#e8a33a') if t.name != 'pass' else rgb('#e2604a'), c)
                return c * lit(i)
            return fn
        h = float(t.half[rows % n].min())
        inner = np.linspace(-1, 1, 9)
        edge = 0.16
        for a, b in zip(inner[:-1], inner[1:]):
            w0 = t.half[half % n] - edge
            lo, hi = a * w0, b * w0
            if abs(a) < 1e-6:
                lo = lo + 0.08
            if abs(b) < 1e-6:
                hi = hi - 0.08
            strip(tar, half, lo, hi, 0, 0, tarry(a * h), tarry(b * h))
        dash = lambda i: np.where(((i // 2) % 3 == 0)[:, None], rgb(k['dash']), tarry(0)(i))  # noqa: E731
        strip(tar, half, -0.08, 0.08, 0, 0, dash, dash, each=True)
        for s in (-1, 1):
            hw = t.half
            flip = s < 0
            e = lambda i: np.repeat(rgb(k['edge'])[None], len(i), 0) * lit(i)  # noqa: E731
            strip(plain, half, s * (hw[half % n] - edge), s * hw[half % n], 0, 0, e, e, flip=flip)
            # Kerbs in the bends: stripes two metres long.
            sharp = np.abs(t.bend[rows % n]) > 1 / 95
            wide = np.where(sharp, 0.75, 0.0)
            stripe = lambda i: np.where((i % 2 == 0)[:, None], rgb(k['kerb'][0]), rgb(k['kerb'][1]))  # noqa: E731
            if sharp.any():
                strip(plain, rows, s * hw[rows % n], s * (hw[rows % n] + wide), 0, 0.05 * sharp, stripe, stripe, each=True, flip=flip)
            v1 = lambda i: mix(rgb(k['verge']), rgb(k['verge2']), 0.5 + 0.5 * hills(t.x[i % n], t.z[i % n], 16, 4 + s))  # noqa: E731
            v2 = lambda i: v1(i) * 0.93  # noqa: E731
            w = hw[half % n]
            kh = np.where(np.abs(t.bend[half % n]) > 1 / 95, 0.7, 0.0)
            low = t.low[half % n] - t.y[half % n]  # beside a ramp the verge stays below
            strip(soft, half, s * (w + kh), s * (w + 1.5), -0.02, -0.06 + low, v2, v1, flip=flip)
            strip(soft, half, s * (w + 1.5), s * (w + VERGE + 0.6), -0.06 + low, 0.1 + low, v1, v2, flip=flip)
            strip(soft, half, s * (w + VERGE + 0.6), s * (w + VERGE + 5.5), 0.1 + low, -2.6 + low, v2, v2, flip=flip)
            fence(t, k, strip, rows, half, s, both, plain, rng)
        # Boards that close the back and the sides of the ramps.
        for r in t.t['ramps']:
            i0, i1 = r['at'] // 2, (r['at'] + r['run']) // 2
            idx = np.arange(i0, i1 + 1)
            idx = idx[(idx >= rows[0]) & (idx < rows[-1])] if i1 < rows[-1] else idx[(idx >= rows[0]) & (idx <= rows[-1])]
            if len(idx) > 1:
                for s in (-1, 1):
                    dark = lambda i: np.repeat(rgb('#9a5a2c')[None], len(i), 0)  # noqa: E731
                    strip(both, idx, s * t.half[idx % n], s * t.half[idx % n], 0, t.low[idx % n] - t.y[idx % n] - 0.1, dark, dark)
        for mat, (P, C, U, F) in bins.items():
            if P:
                own = mat in (tar, soft)
                f.add(np.concatenate(P), np.concatenate(C) / (1 if own else bright), np.concatenate(U) if own else white, np.concatenate(F), mat if own else tar)
    # The chequered line of the start.
    P, C, F = [], [], []
    w = t.half[0]
    m = int(w * 2 / 0.75)
    for a in range(m):
        for b in range(3):
            d0, d1 = -w + a * 2 * w / m, -w + (a + 1) * 2 * w / m
            o = np.array([t.x[0], t.y[0] + 0.05, t.z[0]])
            r = np.array([t.right[0, 0], -np.sin(t.bank[0]), t.right[0, 1]])
            g = np.array([math.sin(t.turn[0]), 0, math.cos(t.turn[0])])
            q = [o + r * d + g * (b * 0.75 + e) for d, e in ((d0, 0), (d1, 0), (d1, 0.75), (d0, 0.75))]
            F += [[len(P), len(P) + 3, len(P) + 2], [len(P), len(P) + 2, len(P) + 1]]
            P += q
            C += [rgb('#f6f4ee') if (a + b) % 2 else rgb('#23262e')] * 4
    f.add(np.array(P), np.array(C) / bright, white, np.array(F), tar)


def fence(t, k, strip, rows, half, s, both, plain, rng):
    n = t.n
    one, two = rgb(k['fence_color'][0]), rgb(k['fence_color'][1])
    d = lambda i, more=0.0: s * (t.half[i % n] + VERGE + more)  # noqa: E731
    low = lambda i: t.low[i % n] - t.y[i % n]  # noqa: E731
    flat = lambda c: (lambda i: np.repeat(c[None], len(i), 0))  # noqa: E731
    kind = k['fence']
    if kind in ('rail', 'wood', 'poles'):
        bands = {'rail': [(0.42, 0.78)], 'wood': [(0.3, 0.46), (0.72, 0.9)], 'poles': []}[kind]
        for a, b in bands:
            strip(both, half, d(half), d(half), low(half) + a, low(half) + b, flat(two), flat(one))
        for i in rows[:-1:2]:
            e = np.array([i, i])
            tall = {'rail': 0.8, 'wood': 1.0, 'poles': 1.5}[kind]
            red = kind == 'poles' and (i // 2) % 2 == 0
            c = rgb('#d8503c') if red else two * 0.9
            # A post of two crossed boards.
            strip(both, e, d(e) - 0.05, d(e) + 0.05, low(e) - 0.3, low(e) + tall, flat(c), flat(c)) if False else None
            post(t, strip, both, i, d(np.array([i]))[0], low(np.array([i]))[0], tall, c)
        if kind == 'poles':  # a bank of cleared snow
            hump = 0.55 + 0.25 * hills(t.x[half % n], t.z[half % n], 14, 6)
            strip(both, half, d(half, 0.1), d(half, 1.2), low(half), low(half) + hump, flat(two), flat(one))
            strip(both, half, d(half, 1.2), d(half, 2.8), low(half) + hump, low(half) - 0.4, flat(one), flat(two))
    else:
        tall, thick = (0.95, 0.35) if kind == 'wall' else (0.7, 0.5)
        if kind == 'wall':
            c = lambda i: np.where((i % 8 < 1)[:, None], two, one)  # noqa: E731
            strip(both, rows, d(rows), d(rows, 0.12), low(rows), low(rows) + tall, lambda i: c(i) * 0.75, c, each=True)
            strip(both, half, d(half, 0.12), d(half, thick), low(half) + tall, low(half) + tall, flat(one * 1.08), flat(one * 1.08))
        else:
            shade = {int(i): rng.uniform(0.86, 1.08) for i in rows}
            c = lambda i: np.array([mix(one, two, (int(j) * 7 % 5) / 5) * shade[int(j)] for j in i])  # noqa: E731
            strip(both, rows, d(rows), d(rows, 0.08), low(rows) - 0.1, low(rows) + tall, lambda i: c(i) * 0.72, c, each=True)
            strip(both, rows, d(rows, 0.08), d(rows, thick), low(rows) + tall, low(rows) + tall, lambda i: c(i) * 1.12, lambda i: c(i) * 1.05, each=True)
        strip(both, half, d(half, thick), d(half, thick + 0.1), low(half) + tall, low(half) - 0.4, flat(one * 0.7), flat(one * 0.6))


def post(t, strip, mat, i, d, low, tall, c):
    """An upright board across the way, 12 cm wide."""
    e = np.array([i, i])
    strip(mat, e, np.array([d - 0.06, d + 0.06]), np.array([d - 0.06, d + 0.06]), low - 0.3, low + tall, lambda q: np.repeat(c[None], 2, 0) * 0.8, lambda q: np.repeat(c[None], 2, 0))


# ───────── scenery ─────────

def scatter(t):
    """Where everything stands: name, x, y, z, turn in degrees, size."""
    rng = np.random.default_rng(sum(map(ord, t.name)))
    out = []
    taken = []

    def free(x, z, r):
        for a, b, q in taken:
            if (a - x) ** 2 + (b - z) ** 2 < (q + r) ** 2:
                return False
        return True

    def stand(name, x, z, turn, size=1.0, r=0.0, sink=0.15, y=None):
        h, dist, side, who = t.height(np.array([x]), np.array([z]))
        out.append([name, round(float(x), 2), round(float(h[0] if y is None else y) - sink, 2), round(float(z), 2), round(float(turn) % 360, 1), round(float(size), 2)])
        if r:
            taken.append((x, z, r))
        return float(h[0])

    def beside(name, i, d, turn=0.0, size=1.0, r=0.0, up=0.0, sink=0.1):
        """d counts from the fence, right of the road if positive; the thing is turned with the road."""
        j = int(i) % t.n
        s = 1 if d > 0 else -1
        dd = s * (t.half[j] + VERGE) + d
        x, z = t.x[j] + t.right[j, 0] * dd, t.z[j] + t.right[j, 1] * dd
        h, dist, _, _ = t.height(np.array([x]), np.array([z]))
        if dist[0] < t.half[j] + VERGE + abs(d) * 0.75:
            return False
        y = max(float(h[0]), float(t.low[j]) - 0.5 if abs(d) < 4 else -99)
        if r and not free(x, z, r):
            return False
        stand(name, x, z, math.degrees(t.turn[j]) + turn, size, r, sink, y + up)
        return True

    def wood(names, count, size, near, far, r, level=0.75, low=0.6, face=False):
        """Many of one kind, everywhere between near and far metres from the fence."""
        done = tries = 0
        while done < count and tries < count * 14:
            tries += 1
            i = rng.integers(t.n)
            s = rng.choice([-1, 1])
            d = s * (near + (far - near) * rng.random() ** 1.5)
            dd = s * (t.half[i] + VERGE) + d
            x, z = t.x[i] + t.right[i, 0] * dd, t.z[i] + t.right[i, 1] * dd
            h, dist, _, who = t.height(np.array([x, x + 2, x]), np.array([z, z, z + 2]))
            if dist[0] < t.half[who[0]] + VERGE + near or h[0] < low or abs(h[1] - h[0]) + abs(h[2] - h[0]) > 2 / level or not free(x, z, r):
                continue
            name = names[rng.integers(len(names))]
            stand(name, x, z, math.degrees(t.turn[i]) + (90 if s > 0 else -90) + 180 if face else rng.uniform(0, 360), size * rng.uniform(0.78, 1.25), r)
            done += 1

    # The gate over the start, signs before the sharp bends, on the outside.
    stand('gate', t.x[0], t.z[0], math.degrees(t.turn[0]), t.half[0] / 6, 0, 0, t.y[0])
    i = 0
    while i < t.n:
        if abs(t.bend[i]) > 1 / 60 and abs(t.bend[(i - 4) % t.n]) <= 1 / 60:
            s = -1 if t.bend[i] > 0 else 1
            for q in range(0, 26, 5):
                if abs(t.bend[(i + q) % t.n]) > 1 / 75:
                    beside('arrow-r' if t.bend[i] > 0 else 'arrow-l', i + q, s * 1.0, 0, 1, 0, 0.25)
            i += 30
        i += 1
    n = t.name
    if n == 'cape':
        h = stand('lighthouse', 585, 262, 20, 1, 14)
        for i in range(0, t.n, 75):
            beside('house', i + 20, -16 if t.inside_sign < 0 else 16, 90 if t.inside_sign > 0 else -90, 1, 9)
        wood(['pine'], 150, 1, 5, 80, 4)
        wood(['bush', 'bush2'], 170, 1, 2, 60, 2)
        wood(['rock'], 70, 1, 3, 40, 3, 0.4, -1)
        for _ in range(26):
            a = rng.uniform(0, 6.28)
            x, z = 260 + math.cos(a) * rng.uniform(420, 560), 110 + math.sin(a) * rng.uniform(380, 520)
            hh, dist, _, _ = t.height(np.array([x]), np.array([z]))
            if hh[0] < -2 and dist[0] > 70:
                stand('boat', x, z, rng.uniform(0, 360), rng.uniform(0.9, 1.5), 20, 0, 0)
        assert h
    elif n == 'cedar':
        for q, i in enumerate(range(25, t.n, 90)):
            beside('shrine' if q % 3 == 0 else 'lantern', i, 9 if q % 2 else -9, -90 if q % 2 else 90, 1, 6 if q % 3 == 0 else 2)
        wood(['cedar', 'cedar2'], 520, 1, 3.5, 75, 3.2)
        wood(['fern'], 260, 1, 1.4, 22, 1)
        wood(['logs', 'moss'], 60, 1, 3, 30, 3)
    elif n == 'mesa':
        for q, i in enumerate(range(40, t.n, 130)):
            beside('pump' if q % 2 else 'cabin', i, 16 if q % 2 else -16, -90 if q % 2 else 90, 1, 8)
        wood(['pillar', 'pillar2'], 34, 1, 26, 90, 14)
        wood(['cactus'], 110, 1, 3, 60, 2)
        wood(['boulder', 'boulder2'], 130, 1, 2.5, 60, 3, 0.4)
        wood(['dry'], 90, 1, 2, 50, 1.5)
    elif n == 'harbour':
        for i in range(0, t.n, 11):
            beside('lamp', i, 1.2 if (i // 11) % 2 else -1.2, 90 if (i // 11) % 2 else -90, 1, 0.5)
        for q, i in enumerate(range(18, t.n, 85)):
            beside('crane' if q % 2 == 0 else 'shed', i, 26 if q % 4 < 2 else -26, -90 if q % 4 < 2 else 90, 1, 18)
        for i in range(0, t.n, 7):
            for s in (-1, 1):
                if rng.random() < 0.75:
                    beside(['box-red', 'box-blue', 'box-green', 'box-sand'][rng.integers(4)] + ('2' if rng.random() < 0.45 else ''), i + rng.integers(3), s * (6.5 + 4 * (rng.random() < 0.35)), 90 * (rng.random() < 0.15), 1, 5.5)
        wood(['drums', 'bollard'], 80, 1, 2.5, 20, 2)
        for x, z, a in ((-150, 60, 0), (330, 480, 90), (560, 150, 5)):
            stand('ship', x, z, a, 1, 30, 0, 1)
    elif n == 'pass':
        for q, i in enumerate(range(60, t.n, 170)):
            beside('hut', i, 15 if q % 2 else -15, -90 if q % 2 else 90, 1, 9)
        for q, i in enumerate(range(20, t.n, 60)):
            beside('pylon', i, -22, 0, 1, 4)
        wood(['fir', 'fir2'], 420, 1, 4, 75, 3.4)
        wood(['crag'], 90, 1, 5, 70, 5, 0.35)
    else:
        for q, i in enumerate(range(30, t.n, 105)):
            beside('farm', i, 17 if q % 2 else -17, -90 if q % 2 else 90, 1, 9)
        for i in range(0, t.n, 16):
            beside('paperlamp', i, 1.0 if (i // 16) % 2 else -1.0, 0, 1, 0.5)
        wood(['tea'], 420, 1, 2.6, 60, 2.3, 0.9, face=True)
        wood(['bamboo'], 130, 1, 5, 60, 3.5)
        wood(['maple'], 110, 1, 5, 60, 4)
        wood(['rock'], 40, 1, 3, 40, 3)
    return out


LAMPS = {'harbour': '#ffb45c'}


def pools(f, things, color):
    """The light of the street lamps on the ground."""
    soft = f.material('pool_glow', open(os.path.join(OUT, 'soft.png'), 'rb').read(), True, (1, 1, 1, 0.88))
    for name, x, y, z, turn, size in things:
        if name == 'lamp':
            a, reach = math.radians(turn), 3.4 * size
            m, q = np.array([x - math.sin(a) * reach, y + 0.85, z - math.cos(a) * reach]), np.array([[0, 0], [1, 0], [1, 1], [0, 1]])
            f.add(m + np.stack([q[:, 0] - 0.5, q[:, 0] * 0, q[:, 1] - 0.5], 1) * 19, np.repeat(rgb(color)[None], 4, 0), q * [1, 1], [[0, 3, 2], [0, 2, 1]], soft)


def main():
    names = [a for a in sys.argv[1:] if a in LOOK] or list(LOOK)
    for name in names:
        t = Track(name)
        f = File(np.array([round((t.x.min() + t.x.max()) / 2), 0, round((t.z.min() + t.z.max()) / 2)], float))
        road(t, f, ground(t, f))
        things = scatter(t)
        if name in LAMPS:
            pools(f, things, LAMPS[name])
        path = os.path.join(OUT, f'land-{name}.glb')
        f.save(path)
        kinds = sorted({q[0] for q in things})
        # Pieces of a hundred metres, each of which becomes one model.
        parts = {}
        for q in things:
            parts.setdefault((int(q[1] // 110), int(q[3] // 110)), []).append([kinds.index(q[0]), *q[1:]])
        json.dump(dict(kinds=kinds, parts=list(parts.values())), open(os.path.join(OUT, f'set-{name}.json'), 'w'), separators=(',', ':'))
        print(f'{name}: {f.faces} faces in {len(f.meshes)} pieces, {os.path.getsize(path) // 1024} KB; {len(things)} things in {len(parts)} pieces:', ', '.join(kinds))


main()
