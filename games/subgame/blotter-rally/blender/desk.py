"""What land.py builds with: colours, papers, a track as rows of numbers, and the building stones."""

import json
import math
import os
from io import BytesIO

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from glb import File

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
WORLD = json.load(open(os.path.join(HERE, "world.json")))
DESK, SHEET = -0.6, -0.3  # heights of the wood and of what is spread on it


def rgb(t):
    return np.array([int(t[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = np.asarray(t)[..., None]
    return a * (1 - t) + b * t


def noise(x, z, size, seed):
    """Soft hills between -1 and 1."""
    net = np.random.default_rng(seed).uniform(-1, 1, (64, 64))
    u, v = np.asarray(x, float) / size + 500, np.asarray(z, float) / size + 500
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    g = lambda p, q: net[p % 64, q % 64]  # noqa: E731
    return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b


def cloth(kind, n=256):
    """A picture that repeats, in greys around white: the corners bring the colour."""
    rng = np.random.default_rng(sum(map(ord, kind)))
    f = np.fft.fftfreq(n) * n

    def band(lo, hi, sx=1.0, sy=1.0):
        q = np.hypot(*np.meshgrid(f * sx, f * sy))
        v = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * np.where((q >= lo) & (q <= hi), 1.0, 0)))
        return v / v.std()
    if kind == "wood":  # grain along the height of the picture
        v = 0.88 + 0.055 * band(6, 40, 1, 14) + 0.03 * band(30, 100, 1, 8) + 0.03 * band(1, 6, 1, 3)
    elif kind == "plank":
        v = 0.92 + 0.04 * band(6, 40, 1, 14) + 0.02 * band(30, 100, 1, 8)
        v[:, :2] *= 0.86
    elif kind == "graph":
        v = 0.97 + 0.012 * band(20, 90)
        for k in range(0, n, n // 4):
            v[:, k:k + 2] *= 0.88
            v[k:k + 2] *= 0.88
    elif kind == "felt":
        v = 0.93 + 0.035 * band(40, 120) + 0.02 * band(4, 14)
    else:  # paper
        v = 0.96 + 0.014 * band(20, 100) + 0.012 * band(2, 9)
    b = BytesIO()
    Image.fromarray(np.uint8(np.clip(v, 0, 1) * 255), "L").convert("RGB").save(b, "PNG")
    return b.getvalue()


def atlas(n=1024):
    """The map of a country that does not exist."""
    v, u = np.meshgrid(np.arange(n) / n * 10, np.arange(n) / n * 13, indexing="ij")
    h = noise(u, v, 2.6, 3) + 0.5 * noise(u, v, 1.1, 4) + 0.25 * noise(u, v, 0.45, 5) + 0.12 * noise(u, v, 0.2, 6)
    c = mix(rgb("#8fc3cf"), rgb("#b4d9dc"), smooth(-0.9, -0.05, h))
    land = mix(mix(rgb("#dfe0a8"), rgb("#c9cf8c"), smooth(0.05, 0.4, h)), rgb("#d8b684"), smooth(0.4, 0.85, h))
    c = np.where((h > 0.02)[..., None], land, c)
    c = np.where((np.abs(h - 0.02) < 0.014)[..., None], rgb("#7f9a86"), c)
    im = Image.fromarray(np.uint8(np.clip(c, 0, 1) * 255))
    d = ImageDraw.Draw(im)
    for k in range(0, n, n // 8):
        d.line([(k, 0), (k, n)], fill=(122, 150, 150), width=2)
        d.line([(0, k), (n, k)], fill=(122, 150, 150), width=2)
    rng = np.random.default_rng(8)
    for _ in range(26):
        x, y = rng.integers(30, n - 30, 2)
        if h[y, x] > 0.08:
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(190, 72, 60), outline=(255, 250, 235))
    b = BytesIO()
    im.filter(ImageFilter.GaussianBlur(0.6)).save(b, "JPEG", quality=80)
    return b.getvalue()


# How each track looks.
LOOK = {
    "mat": dict(desk="#b98350", road="#e6d2a2", worn="#ceb680", line="#7fae8a", edge="#fffaf0", soft="#4c9a78", cloth="paper", under="mat", rise="ruler", wall="pencils"),
    "books": dict(desk="#8a5a3a", road="#e4cd9a", worn="#cbb078", line="#c98a6a", edge="#fffaf0", soft="#a94b45", cloth="paper", under="pad", rise="books", wall="rulers"),
    "ink": dict(desk="#a8794e", road="#dde6f2", worn="#bccadf", line="#8fb0d8", edge="#ffffff", soft="#c9d5e4", cloth="graph", under="letters", rise="ruler", wall="erasers"),
    "paint": dict(desk="#9c7350", road="#dba968", worn="#bd884a", line="#b98650", edge="#fbeed3", soft="#8fb4c4", cloth="plank", under="splash", rise="ruler", wall="crayons"),
    "atlas": dict(desk="#7c5238", road="#cb985e", worn="#b07c46", line="#c9463c", edge="#f7ead0", soft="#e9dcb8", cloth="paper", under="atlas", rise="folds", wall="string"),
    "lamp": dict(desk="#39343f", road="#474a63", worn="#393b52", line="#ffd98a", edge="#ffc65c", soft="#2c2a3a", cloth="felt", under="night", rise="ruler", wall="tape"),
}
ROOMS = {  # the wall, the floor, the window, the curtains
    "mat": ("#7fb3ae", "#a4703f", ("#dff2fb", "#fffbe8"), "#e8c25a"), "books": ("#b5694a", "#6e4229", ("#ffd9a0", "#fff0c8"), "#7a3a34"), "ink": ("#7690b8", "#7a624c", ("#eaf4ff", "#ffffff"), "#d9dfe8"),
    "paint": ("#7fb59e", "#9a7350", ("#e6f6f0", "#fffbe8"), "#e8877a"), "atlas": ("#6f8c9a", "#7a5236", ("#ffdc9a", "#fff2cc"), "#b8593f"), "lamp": ("#322c52", "#221c30", ("#26386e", "#3f5a9c"), "#4a3a66"),
}
BRIGHT = ["#e8574a", "#f2b33d", "#3f9bd0", "#57b072", "#9a6fd0", "#f08a4b"]


class Track:
    def __init__(self, name):
        self.name, t = name, WORLD["tracks"][name]
        self.t, self.look = t, LOOK[name]
        self.x, self.y, self.z, self.turn, self.bend, self.bank, self.half, self.soft, self.line = np.array(t["marks"]).T
        self.n, self.length = len(self.x), t["length"]
        self.right = np.stack([np.cos(self.turn), -np.sin(self.turn)], 1)
        self.wide = self.half + self.soft
        self.low = self.y.copy()  # without the ramps
        for r in t["ramps"]:
            for i in range(self.n):
                u = (i * 2 - r["at"]) % self.length
                if u <= r["run"]:
                    k = u / r["run"]
                    self.low[i] -= r["high"] * k * k * (1.7 - 0.7 * k)
        self.box = (self.x.min(), self.x.max(), self.z.min(), self.z.max())

    def at(self, i, d, y):
        """Points d metres right of the middle at marks i, at heights y over the desk."""
        i = np.asarray(i) % self.n
        d, y = np.broadcast_to(d, i.shape), np.broadcast_to(y, i.shape)
        return np.stack([self.x[i] + self.right[i, 0] * d, y, self.z[i] + self.right[i, 1] * d], 1)

    def far(self, x, z):
        """Metres from the nearest bumper."""
        return float((np.hypot(self.x - x, self.z - z) - self.wide).min())


class Stones:
    """Pieces of one colour are painted with a white spot of the picture of the road and drawn together with it."""
    def __init__(self, t):
        self.t = t
        x0, x1, z0, z1 = t.box
        f = self.f = File(np.array([round((x0 + x1) / 2), 0, round((z0 + z1) / 2)], float))
        picture = cloth(t.look["cloth"])
        self.wood = f.material("desk", cloth("wood"), True)
        self.paper = f.material("road", picture, True)
        grey = np.asarray(Image.open(BytesIO(picture)).convert("L")) / 255
        near = sum(np.roll(grey, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9
        r, c = np.unravel_index(near.argmax(), grey.shape)
        self.white, self.bright = [(c + 0.5) / len(grey), (r + 0.5) / len(grey)], near.max()

    def plain(self, p, c, f):
        self.f.add(p, np.asarray(c) / self.bright, self.white, f, self.paper)

    def poly(self, points, color, y):
        """A flat piece with an outline of x and z, round its middle."""
        p = np.array(points, float)
        q, n = np.concatenate([[p.mean(0)], p]), len(p)
        self.plain(np.stack([q[:, 0], np.full(n + 1, y), q[:, 1]], 1), np.broadcast_to(color, (n + 1, 3)), [[0, i + 1, (i + 1) % n + 1] for i in range(n)])

    def quad(self, a, b, c, d, color, color2=None):
        e = color if color2 is None else color2
        self.plain(np.array([a, b, c, d]), np.array([color, color, e, e]), [[0, 1, 2], [0, 2, 3]])

    def block(self, x, y0, z, turn, w, h, l, color):
        """A box standing on height y0."""
        c, s = math.cos(turn), math.sin(turn)
        p = lambda a, b, y: np.array([x + c * a + s * b, y, z - s * a + c * b])  # noqa: E731
        k = [(-w / 2, -l / 2), (w / 2, -l / 2), (w / 2, l / 2), (-w / 2, l / 2)]
        for i, tone in enumerate((0.72, 0.9, 0.8, 0.98)):
            a, b = k[i], k[(i + 1) % 4]
            self.quad(p(*a, y0), p(*b, y0), p(*b, y0 + h), p(*a, y0 + h), color * tone * 0.85, color * tone)
        self.quad(*(p(*q, y0 + h) for q in k), color)

    def strip(self, idx, d0, d1, y0, y1, c0, c1, each=False, grain=False):
        """A band along the marks idx, from d0 at height y0 to d1 at height y1. One colour for each mark; `each` gives every piece its own."""
        t, m = self.t, len(idx)
        a, b = t.at(idx, d0, y0), t.at(idx, d1, y1)
        ca, cb = np.broadcast_to(c0, (m, 3)), np.broadcast_to(c1, (m, 3))
        s = np.asarray(idx) * 0.5
        ua, ub = np.stack([np.broadcast_to(d0, (m,)) / 4.0, s], 1), np.stack([np.broadcast_to(d1, (m,)) / 4.0, s], 1)
        i = np.arange(m - 1)
        if each:
            p, c, u = np.concatenate([a[:-1], b[:-1], b[1:], a[1:]]), np.concatenate([ca[:-1], cb[:-1], cb[:-1], ca[:-1]]), np.concatenate([ua[:-1], ub[:-1], ub[1:], ua[1:]])
            q = np.stack([i, i + m - 1, i + 2 * (m - 1), i + 3 * (m - 1)], 1)
        else:
            p, c, u = np.concatenate([a, b]), np.concatenate([ca, cb]), np.concatenate([ua, ub])
            q = np.stack([i, i + m, i + m + 1, i + 1], 1)
        f = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
        if grain:
            self.f.add(p, c, u, f, self.paper)
        else:
            self.plain(p, c, f)

    def bar(self, ax, az, bx, bz, wide, color, y=SHEET + 0.06):
        """A straight line on the desk, in pieces for the haze."""
        dx, dz = bx - ax, bz - az
        q = math.hypot(dx, dz)
        n = max(1, int(q / 40))
        sx, sz = dz / q * wide / 2, -dx / q * wide / 2
        p = lambda w, s: np.array([ax + dx * w + sx * s, y, az + dz * w + sz * s])  # noqa: E731
        for i in range(n):
            u, v = i / n, (i + 1) / n
            self.quad(p(u, -1), p(v, -1), p(v, 1), p(u, 1), color)

    def net(self, xs, zs, y, color, mat=None, uv=None, move=0):
        """A big flat sheet made of squares, so that light and haze run over it."""
        x, z = np.meshgrid(xs, zs, indexing="ij")
        ids = np.arange(x.size).reshape(x.shape)
        a, b, d, e = (q.ravel() for q in (ids[:-1, :-1], ids[1:, :-1], ids[1:, 1:], ids[:-1, 1:]))
        f = np.concatenate([np.stack([a, d, b], 1), np.stack([a, e, d], 1)])
        c = np.broadcast_to(color(x, z), (*x.shape, 3)).reshape(-1, 3)
        p = np.stack([x, np.full(x.shape, y), z], -1).reshape(-1, 3)
        if mat is None:
            self.plain(p, c, f)
        else:
            self.f.add(p, c, uv(x, z).reshape(-1, 2), f, mat)

    def blot(self, x, z, r, color, y, rng):
        n = 11
        self.poly([(x + math.cos(i / n * 6.2832) * r * rng.uniform(0.86, 1.12), z + math.sin(i / n * 6.2832) * r * rng.uniform(0.86, 1.12)) for i in range(n)], color, y)
