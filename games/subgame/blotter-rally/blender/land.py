"""The land of the six tracks: the desk, what lies on it, the road with its bumpers, and where the big things stand.

    python3 land.py [track ...]        (plain Python with numpy and Pillow, no Blender needed)

Reads world.json (make-world.mjs). Writes ../assets/land-<track>.glb and ../assets/set-<track>.json. The things that stand
there are made by props.py; the game puts them together, so each one is in the files only once.
Coordinates are those of the game: metres, x to the right, y up, z forward. One metre of the game is six millimetres of desk.
"""

import json
import math
import os
import sys

import numpy as np

from desk import BRIGHT, DESK, LOOK, OUT, ROOMS, SHEET, Stones, Track, atlas, mix, noise, rgb
from things import POOL, scatter, shadows

CHUNK = 32
EDGE, WALL, FLOOR = 60, 150, -112  # from the road to the edge of the desk and to the wall; how far below the floor lies


class Land(Stones):
    def light(self, x, z):
        """How bright the desk is: even by day, a pool at night."""
        return 0.6 + 0.75 * np.exp(-(np.hypot(x - POOL[0], z - POOL[1]) / 95) ** 2) if self.t.name == "lamp" else np.ones(np.shape(x))

    def desk(self):
        t = self.t
        x0, x1, z0, z1 = t.box
        xs, zs = np.arange(x0 - EDGE, x1 + WALL + 12, 16), np.arange(z0 - 260, z1 + 276, 16)
        self.net(xs, zs, DESK, lambda x, z: rgb(t.look["desk"]) * ((1 + 0.07 * noise(x, z, 60, 4) + 0.04 * noise(x, z, 22, 5)) * self.light(x, z))[..., None], self.wood, lambda x, z: np.stack([z, x], -1) / 42)

    def room(self):
        """The desk stands at a wall; on its open side the floor lies far below, and there is a window."""
        t, f = self.t, self.f
        x0, x1, z0, z1 = t.box
        wall, floor, sky, cloth = ROOMS[t.name]
        wall, floor, cloth = rgb(wall), rgb(floor), rgb(cloth)
        cz, edge, far, back = (z0 + z1) / 2, x0 - EDGE, x0 - EDGE - 210, x1 + WALL
        keep = self.paper, self.white, self.bright
        self.paper, self.white, self.bright = f.material("room", None, True), [0, 0], 1
        f.whole.add(self.paper)

        def sheet(x, za, zb, ya, yb, c, m=1, n=1):
            z, y = np.meshgrid(np.linspace(za, zb, m + 1), np.linspace(ya, yb, n + 1), indexing="ij")
            ids = np.arange(z.size).reshape(z.shape)
            a, b, d, e = (q.ravel() for q in (ids[:-1, :-1], ids[1:, :-1], ids[1:, 1:], ids[:-1, 1:]))
            self.plain(np.stack([np.full(z.size, x), y.ravel(), z.ravel()], 1), np.clip(c(z, y) if callable(c) else np.broadcast_to(c, (*z.shape, 3)), 0, 1).reshape(-1, 3), np.concatenate([np.stack([a, b, d], 1), np.stack([a, d, e], 1)]))
        glow = lambda z, y: wall * (0.8 + 0.42 * np.exp(-((z - cz) / 170) ** 2 - ((y - 50) / 130) ** 2))[..., None]  # noqa: E731
        sheet(far, cz - 620, cz + 620, FLOOR, 170, glow, 24, 6)
        sheet(back, cz - 620, cz + 620, DESK - 4, 170, lambda z, y: wall * (0.92 + 0.12 * np.clip(y / 170, 0, 1))[..., None], 24, 3)
        z, w = np.linspace(cz - 620, cz + 620, 21), rgb("#f6efe0") * (0.55 if t.name == "lamp" else 1)
        for a, b in zip(z[:-1], z[1:]):  # the floor in broad boards
            self.quad(*(np.array(q, float) for q in ((far, FLOOR, a), (edge + 60, FLOOR, a), (edge + 60, FLOOR, b), (far, FLOOR, b))), floor * (0.94 if round((a - z[0]) / 62) % 2 else 1.05))
        sheet(edge, z0 - 260, z1 + 270, DESK - 7, DESK, rgb(t.look["desk"]) * 0.62, 10, 1)
        # The window with its bars and curtains.
        sheet(far + 2, cz - 118, cz + 118, -34, 142, w)
        for k in range(3):
            a = cz - 108 + k * 74
            for lo, hi in ((-24, 74), (82, 132)):
                sheet(far + 3, a, a + 68, lo, hi, lambda z, y: mix(rgb(sky[1]), rgb(sky[0]), np.clip((y + 24) / 156, 0, 1)))
        for s in (-1, 1):
            for k in range(7):
                a = cz + s * (104 + k * 9)
                sheet(far + 6 + 2 * (k % 2), a, a + s * 9, -44, 150, cloth * (0.86 if k % 2 else 1.04))
        # A chair looks over the edge; papers are pinned to the wall.
        wood = floor * 1.25 + 0.04
        for s in (-1, 1):
            self.block(edge - 40, FLOOR, cz + 95 + s * 34, 0, 7, 150, 7, wood)
        for h in (-2, 14, 30):
            self.block(edge - 40, h, cz + 95, 0, 4, 9, 64, wood * 1.06)
        rng = np.random.default_rng(5)
        for k in range(16):
            a, y, b = cz - 300 + k * 40 + rng.uniform(-8, 8), rng.uniform(34, 92), rng.uniform(13, 21)
            c = rgb(BRIGHT[k % 6]) if k % 3 == 0 else rgb("#fff8e6")
            sheet(back - 1, a - b, a + b, y - b * 1.2, y + b * 1.2, c * (0.6 if t.name == "lamp" else 0.96))
            sheet(back - 1.6, a - 1.6, a + 1.6, y + b * 1.2 - 5, y + b * 1.2 - 2, rgb("#e8574a"))
        self.paper, self.white, self.bright = keep

    def rug(self, a, b, c, d, color, y=SHEET):
        n, m = max(2, round((b - a) / 24)), max(2, round((d - c) / 24))
        self.net(np.linspace(a, b, n + 1), np.linspace(c, d, m + 1), y, lambda x, z: color * ((1 + 0.04 * noise(x, z, 50, 9)) * self.light(x, z))[..., None])

    def under(self):
        t, kind = self.t, self.t.look["under"]
        x0, x1, z0, z1 = t.box
        a, b, c, d = x0 - 34, x1 + 34, z0 - 34, z1 + 34
        rng = np.random.default_rng(12)
        spot = lambda m: (rng.uniform(a + m, b - m), rng.uniform(c + m, d - m))  # noqa: E731
        if kind == "mat":
            self.rug(a, b, c, d, rgb("#377f64"))
            self.rug(a + 5, b - 5, c + 5, d - 5, rgb("#3f8f70"), SHEET + 0.04)
            for i, x in enumerate(np.arange(a + 11, b - 6, 10)):
                self.bar(x, c + 5, x, d - 5, 0.5 if i % 5 == 0 else 0.22, rgb("#8cc9a8"), SHEET + 0.1)
            for i, z in enumerate(np.arange(c + 11, d - 6, 10)):
                self.bar(a + 5, z, b - 5, z, 0.5 if i % 5 == 0 else 0.22, rgb("#8cc9a8"), SHEET + 0.1)
        elif kind == "pad":
            self.rug(a, b, c, d, rgb("#4d6b5c"))
            self.rug(a + 9, b - 9, c + 9, d - 9, rgb("#e6dcc4"), SHEET + 0.05)
            for _ in range(26):
                self.blot(*spot(20), rng.uniform(1.5, 5), rgb("#c6bfae"), SHEET + 0.12, rng)
        elif kind == "letters":
            for i in range(26):
                self.letter(*spot(10), rng.uniform(-0.6, 0.6), rng, SHEET - 0.26 + 0.011 * i)
        elif kind == "splash":
            self.rug(a, b, c, d, rgb("#cfdbe0"))
            for i in range(90):
                self.blot(*spot(8), rng.uniform(1, 8) * rng.uniform(0.4, 1), rgb(BRIGHT[i % 6]) * 0.7 + 0.27, SHEET + 0.05 + 0.001 * i, rng)
        elif kind == "atlas":
            m, n = self.f.material("atlas", atlas(), True, mime="image/jpeg"), 10
            self.f.whole.add(m)
            for i in range(n):  # folds of the paper: some strips lie a little darker
                self.net(np.linspace(a + (b - a) * i / n, a + (b - a) * (i + 1) / n, 2), np.linspace(c, d, n + 1), SHEET, lambda x, z: np.ones(3) * (0.93 if (i // 2) % 2 else 1.0), m,
                         lambda x, z: np.stack([(x - a) / (b - a), 1 - (z - c) / (d - c)], -1) * 0.998 + 0.001)
        else:
            self.rug(a, b, c, d, rgb("#4a4560"))
            for x in np.arange(a + 14, b - 8, 26):
                self.bar(x, c + 4, x, d - 4, 0.25, rgb("#6d6690"), SHEET + 0.06)

    def letter(self, x, z, turn, rng, y):
        c, s, w, l = math.cos(turn), math.sin(turn), 25, 36
        p = lambda a, b: (x + c * a + s * b, z - s * a + c * b)  # noqa: E731
        self.poly([p(-w, -l), p(w, -l), p(w, l), p(-w, l)], rgb(("#f4efe2", "#eef1f4", "#f6f0dc")[rng.integers(3)]) * rng.uniform(0.94, 1), y)
        for k in range(9):
            b = -l + 9 + k * 6.4
            self.bar(*p(-w + 5, b), *p(rng.uniform(4, w - 5), b), 0.8, rgb("#93a4bd"), y + 0.055)

    # ── the road ──
    def edge(self, i, s):
        """Height of the paper at its edge, ramps left out."""
        t = self.t
        return t.low[i % t.n] - np.sin(t.bank[i % t.n]) * s * t.half[i % t.n]

    def road(self):
        t, k, n = self.t, self.t.look, self.t.n
        ramp = np.zeros(n, bool)
        for r in t.t["ramps"]:
            for i in range(n):
                ramp[i] |= (i * 2.0 - r["at"]) % t.length <= r["run"] + 0.1
        y = lambda i, d: t.y[i % n] - np.sin(t.bank[i % n]) * d  # noqa: E731

        def tone(d, i):
            j = i % n
            c = mix(np.repeat(rgb(k["road"])[None], len(i), 0), rgb(k["worn"]), 0.7 * np.exp(-((d - t.line[j]) / 1.7) ** 2))
            lit = 1 + 0.24 * np.sin(t.bank[j]) * np.where(t.right[j, 0] > 0, 1, -1)
            return np.where(ramp[j][:, None], rgb("#f2b33d"), c) * lit[:, None]
        felt, white = rgb(k["soft"]), rgb("#fffaf0")
        for start in range(0, n, CHUNK):
            rows = np.arange(start, min(n, start + CHUNK) + 1)
            half = rows[::2] if (len(rows) - 1) % 2 == 0 else np.concatenate([rows[:-1:2], rows[-1:]])
            j, q = half % n, rows % n
            h, w = t.half[j], t.wide[j]
            grid = np.linspace(-1, 1, 7)
            for a, b in zip(grid[:-1], grid[1:]):
                e = h - 0.35
                self.strip(half, a * e, b * e, y(half, a * e), y(half, b * e), tone(a * h.mean(), half), tone(b * h.mean(), half), grain=True)
            for i in rows[:-1][(rows[:-1] // 2) % 3 == 0]:  # the line in the middle
                e = np.array([i, i + 1])
                self.strip(e, -0.13, 0.13, y(e, 0) + 0.04, y(e, 0) + 0.04, rgb(k["line"]), rgb(k["line"]))
            for s in (-1, 1):
                self.strip(half, s * (h - 0.35), s * h, y(half, s * h), y(half, s * h), rgb(k["edge"]), rgb(k["edge"]))
                low = self.edge(half, s)
                self.strip(half, s * h, s * (h + w) / 2, low - 0.03, low - 0.05, felt * 0.88, felt)
                self.strip(half, s * (h + w) / 2, s * w, low - 0.05, low - 0.05, felt, felt * 0.8)
                sharp = np.abs(t.bend[q]) > 1 / 45
                if sharp.any():
                    one, two = (rgb("#ff8a4c"), rgb("#5a5470")) if t.name == "lamp" else (rgb("#e8574a"), white)
                    c, e = np.where((rows % 2 == 0)[:, None], one, two), self.edge(rows, s) + 0.02
                    self.strip(rows, s * t.half[q], s * (t.half[q] + 0.9 * sharp), e, e, c, c, each=True)
                self.wall(rows, s)
                self.side(rows, s)
        for r in t.t["ramps"]:
            idx = np.arange(int(r["at"] // 2), int((r["at"] + r["run"]) // 2) + 1)
            for s in (-1, 1):
                self.strip(idx, s * t.half[idx % n], s * t.half[idx % n], t.low[idx % n] - 0.05, t.y[idx % n], rgb("#b9791f"), rgb("#d9982c"))
            e = idx[-1] % n
            for q in range(8):
                a, b = (-1 + q / 4) * t.half[e], (-1 + (q + 1) / 4) * t.half[e]
                self.quad(*t.at(np.array([e] * 4), np.array([a, b, b, a]), np.array([t.low[e], t.low[e], t.y[e], t.y[e]])), rgb("#a56a1a" if q % 2 else "#c4852a"))
            for q in range(1, 5):  # arrows up the ramp
                i = np.array([idx[0] + q, idx[0] + q + 1])
                if i[1] <= idx[-1]:
                    for s in (-1, 1):
                        self.strip(i, s * np.array([2.4, 1.2]), s * np.array([1.2, 0.0]), t.y[i % n] + 0.05, t.y[i % n] + 0.05, white, white)
        self.pillars()
        self.line()
        self.spots()

    def wall(self, rows, s):
        """The bumper: something long lying on the edge."""
        t, kind = self.t, self.t.look["wall"]
        q = rows % t.n
        any6 = lambda k, m: (k * 7919 + 13) % m  # noqa: E731
        color = np.zeros((len(rows), 3))
        for a, i in enumerate(q + (3 if s > 0 else 0)):
            i = int(i)
            if kind == "pencils":
                part, c = i % 14, rgb(BRIGHT[any6(i // 14, 6)])
                c = rgb("#f0b8b0") if part == 0 else rgb("#cfd3d8") if part == 1 else rgb("#ecc796") if part == 13 else c
            elif kind == "crayons":
                part, c = i % 7, rgb(BRIGHT[any6(i // 7, 6)])
                c = rgb("#fff6e4") if part in (1, 5) else c * 0.8 if part == 6 else c
            elif kind == "erasers":
                c = rgb("#f7f7f7") if i % 5 < 2 else rgb(("#4a7fd0", "#e8574a", "#3f9a72")[any6(i // 5, 3)])
            elif kind == "rulers":
                c = rgb("#7a5320" if i % 10 == 0 else "#e9b85a" if i % 2 else "#d9a040")
            elif kind == "string":
                c = rgb("#e8574a" if (i // 2) % 2 else "#fbf4e2")
            else:
                c = rgb("#ffd07a" if i % 4 < 3 else "#5a5470")
            color[a] = c
        w, low = t.wide[q], self.edge(rows, s)
        for d0, d1, h0, h1, a, b in ((0, 0.15, -0.1, 0.62, 0.66, 0.86), (0.15, 0.5, 0.62, 1.0, 0.92, 1.08), (0.5, 0.95, 1.0, 0.5, 1.04, 0.8), (0.95, 1.0, 0.5, -0.4, 0.7, 0.55)):
            self.strip(rows, s * (w + d0), s * (w + d1), low + h0, low + h1, color * a, color * b, each=True)

    def side(self, rows, s):
        """What is below a road that lies higher than the desk."""
        t, kind = self.t, self.t.look["rise"]
        up = self.edge(rows, s) - 0.1
        if up.max() < 0.12:
            return
        w = t.wide[rows % t.n] + 0.95
        if kind == "books":
            y, k, page = DESK, 0, rgb("#f2e6c8")
            while y < up.max():
                c = np.array([rgb(["#a83f3a", "#2f5f8a", "#3f7a55", "#c98a2e", "#5b4a86", "#8a4a2e"][(int(b) * 5 + k * 7) % 6]) for b in rows // 18])
                for h, cover in ((0.35, True), (2.1, False), (0.35, True)):
                    if cover:
                        lo, hi = np.minimum(y, up), np.minimum(y + h, up)
                        self.strip(rows, s * w, s * w, lo, hi, c * 0.85, c, each=True)
                        self.strip(rows, s * (w - 0.4), s * w, hi, hi, c, c * 1.05, each=True)
                    else:
                        self.strip(rows, s * (w - 0.35), s * (w - 0.35), np.minimum(y, up), np.minimum(y + h, up), page * 0.74, page, each=True)
                    y += h
                k += 1
        elif kind == "folds":
            self.strip(rows, s * (w + 1.2), s * (w - 0.1), np.minimum(SHEET, up), up + 0.02, rgb("#cdbb8c"), rgb("#efe3c0"))
        else:
            thick = np.clip(up - SHEET, 0, 0.9)
            tick = np.where((rows % 5 == 0)[:, None], rgb("#6b4a22"), rgb("#e9c07a"))
            self.strip(rows, s * w, s * w, up - thick, up + 0.05, tick * 0.8, tick, each=True)
            self.strip(rows, 0 * w, s * w, up - thick, up - thick, rgb("#6e5530"), rgb("#8a6a3c"))

    def pillars(self):
        t, last = self.t, -99
        if t.look["rise"] != "ruler":
            return
        for i in range(t.n):
            if t.low[i] < 2.2 or i - last < 7:
                continue
            d = np.hypot(t.x - t.x[i], t.z - t.z[i])
            if (d[t.low < t.low[i] - 3] < t.wide[i] + 9).any():
                continue
            last, high, y, k = i, t.low[i] - 1.0 - SHEET, SHEET, 0
            while high > 0.05:
                h = min(2.6, high)
                self.block(t.x[i], y, t.z[i], t.turn[i] + 0.06 * (k % 3 - 1), t.half[i] * 1.5, h, 4.4, rgb(("#f7f3ea", "#4a7fd0", "#e8574a")[(k + i) % 3]))
                y, high, k = y + h, high - h, k + 1

    def line(self):
        t, m = self.t, 18
        w = t.half[0]
        g, r, o = np.array([math.sin(t.turn[0]), 0, math.cos(t.turn[0])]), np.array([t.right[0, 0], 0, t.right[0, 1]]), np.array([t.x[0], t.y[0] + 0.06, t.z[0]])
        for a in range(m):
            for b in range(3):
                d0, d1, e = -w + a * 2 * w / m, -w + (a + 1) * 2 * w / m, b * 0.8
                self.quad(o + r * d0 + g * e, o + r * d1 + g * e, o + r * d1 + g * (e + 0.8), o + r * d0 + g * (e + 0.8), rgb("#fffaf0" if (a + b) % 2 else "#2f3340"))

    def spots(self):
        """Ink, glue and the strokes of the marker."""
        t = self.t

        def point(s, d, up):
            a, f = int(math.floor(s / 2)) % t.n, s / 2 - math.floor(s / 2)
            b = (a + 1) % t.n
            x, y, z = (v[a] * (1 - f) + v[b] * f for v in (t.x, t.y, t.z))
            r = t.right[a] * (1 - f) + t.right[b] * f
            return np.array([x + r[0] * d, y - math.sin(t.bank[a]) * d + up, z + r[1] * d])

        def fan(rings, colors):
            for a, b, c, e in zip(rings, rings[1:], colors, colors[1:]):
                for i in range(len(a)):
                    k = (i + 1) % len(a)
                    self.quad(a[i], a[k], b[k], b[i], c, e)
        for p in t.t["patches"]:
            s, l, m, w = (p["from"] + p["to"]) / 2, (p["to"] - p["from"]) / 2, (p["left"] + p["right"]) / 2, (p["right"] - p["left"]) / 2
            if p["ground"] == "dash":
                for q in range(3):
                    a = p["from"] + 0.4 + q * 3
                    for g in (-1, 1):
                        self.quad(point(a, m + g * w, 0.07), point(a + 1.7, m + g * w, 0.07), point(a + 2.6, m, 0.07), point(a + 0.9, m, 0.07), rgb("#ff7f3f" if t.name != "lamp" else "#ffb04a"))
                continue
            if p["ground"] == "plank":  # a ruler over the felt
                m0, n = max(2, int((p["to"] - p["from"]) / 2)), 0
                for q in range(m0):
                    a, b = p["from"] + (p["to"] - p["from"]) * q / m0, p["from"] + (p["to"] - p["from"]) * (q + 1) / m0
                    self.quad(point(a, p["left"], 0.04), point(b, p["left"], 0.04), point(b, p["right"], 0.04), point(a, p["right"], 0.04), rgb("#f4c65a") * (1 if q % 2 else 0.94))
                    e = p["left"] if m < 0 else p["right"]
                    self.quad(point(a, e, 0.06), point(a + 0.22, e, 0.06), point(a + 0.22, e - math.copysign(1.1 if q % 5 == 0 else 0.6, m), 0.06), point(a, e - math.copysign(1.1 if q % 5 == 0 else 0.6, m), 0.06), rgb("#6b4a22"))
                continue
            n, ink = 26, p["ground"] == "ink"
            wave = [1 + 0.07 * math.sin(i * 1.45 + s) for i in range(n)]
            ring = lambda k, up: [point(s + math.cos(i / n * 6.2832) * l * k * wave[i], m + math.sin(i / n * 6.2832) * w * k * wave[i], up) for i in range(n)]  # noqa: E731
            fan([ring(1.04, 0.05), ring(0.93, 0.1), ring(0.74, 0.12), ring(0.5, 0.12), ring(0.01, 0.12)], [rgb(v) for v in (("#1d2a66", "#22327a", "#2a3f94", "#22327a", "#1b2658") if ink else ("#fffdf2", "#f3eccf", "#fbf5df", "#f0e7c6", "#efe5c2"))])
            shine = [point(s + l * (0.15 + 0.4 * math.cos(i / 9 * 6.2832)), m + w * (-0.35 + 0.13 * math.sin(i / 9 * 6.2832)), 0.16) for i in range(9)]
            fan([shine, [sum(shine) / 9] * 9], [rgb("#7f95e0" if ink else "#ffffff")] * 2)


for name in [a for a in sys.argv[1:] if a in LOOK] or list(LOOK):
    land = Land(Track(name))
    land.f.whole.add(land.wood)  # a few hundred faces: cheaper as one piece than looked through
    land.desk()
    land.room()
    land.under()
    land.road()
    things = scatter(land.t)
    shadows(land.f, things, land.t)
    path = os.path.join(OUT, f"land-{name}.glb")
    land.f.save(path)
    kinds, parts = sorted({q[0] for q in things}), {}
    for q in things:
        parts.setdefault((int(q[1] // 90), int(q[3] // 90)), []).append([kinds.index(q[0]), *q[1:]])
    json.dump(dict(kinds=kinds, parts=list(parts.values())), open(os.path.join(OUT, f"set-{name}.json"), "w"), separators=(",", ":"))
    print(f"{name}: {land.f.faces} faces in {len(land.f.meshes)} pieces, {os.path.getsize(path) // 1024} KB; {len(things)} things in {len(parts)} pieces")
