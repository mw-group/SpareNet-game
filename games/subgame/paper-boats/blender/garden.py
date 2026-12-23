"""The garden stream: folded boats and who sits in them, duck, lily pads, stones, flowers and grass on the banks.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P garden.py -- [name ...] [--look folder]

Writes assets/<name>.glb. One unit is about half the length of a paper boat. Boats, crew and duck look along +z and are
mostly seen from behind.
"""

import math
import os
import sys

import bmesh
import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
import forge  # noqa: E402
import sculpt  # noqa: E402
from kit import run  # noqa: E402
from sculpt import turn  # noqa: E402

forge.FRONT = sculpt.FRONT = -1
X = 'x'
TEAM = [('#ee4035', '#b52a26'), ('#3f7fe0', '#2a58a6'), ('#f5b301', '#c98600'), ('#3fae5a', '#2a8044')]
PAPER = [('#fffdf4', '#dcd8cb'), ('#dbe4e6', '#b4c5cb'), ('#aec3cc', '#87a2af')]
WOOD, WOOD2, STONE, STONE2, LEAF, LEAF2, INK, FOAM = '#a8794c', '#75502f', '#a7adba', '#6d7488', '#5fb548', '#3d8a34', '#2b2b3a', '#d8f3fc'


def rng(seed):
    return np.random.default_rng(seed)


# ── the boats ──
def fold(f, a, b, c, color, color2=None, thick=0.03, shine=False):
    """A stiff triangle of paper between three corners, fine enough to take shade."""
    p = [np.array(v, float) for v in (a, b, c)]
    n = np.cross(p[1] - p[0], p[2] - p[0])
    n = n / np.linalg.norm(n) * thick / 2
    bm = bmesh.new()
    v = [bm.verts.new(q + n) for q in p] + [bm.verts.new(q - n) for q in p]
    bm.faces.new([v[0], v[1], v[2]])
    bm.faces.new([v[5], v[4], v[3]])
    for i in range(3):
        j = (i + 1) % 3
        bm.faces.new([v[i], v[i + 3], v[j + 3], v[j]])
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > thick * 2], cuts=2, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[q for q in bm.faces if len(q.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    f._keep(bm, color, (0, 0, 0), (0, 0, 0), color2, shine, False, 1.0, 0.0)


def boat(team, wet):
    def fn(f, c):
        paper, shade = PAPER[wet]
        flag, flag2 = TEAM[team]
        lean = wet * 0.05  # wet paper sags
        mix = lambda a, b, t: tuple(a[i] + (b[i] - a[i]) * t for i in range(3))  # noqa: E731
        for d in (-1, 1):
            k1, k2, bow, stern = (0, 0, 0.62), (0, 0, -0.62), (0, 0.74 - lean, 1.38), (0, 0.74 - lean * 1.5, -1.38)
            s1, s2 = (0.5 * d, 0.47 - lean, 0.36), (0.5 * d, 0.47 - lean, -0.36)
            hull = [(k1, bow, s1), (k1, s1, s2), (k1, s2, k2), (k2, s2, stern)]
            for i, (a, b, e) in enumerate(hull):
                fold(f, a, b, e, paper, shade)
            # The turned-up rim in the colour of the team, and a thin line below it.
            out = lambda q, t=0.02: (q[0] + t * d, q[1] + 0.004, q[2])  # noqa: E731
            for (a, ka), (b, kb) in (((bow, k1), (s1, k1)), ((s1, k1), (s2, k2)), ((s2, k2), (stern, k2))):
                for t0, t1, col in ((-0.02, 0.24, flag), (0.31, 0.36, flag)):
                    a0, a1, b0, b1 = (out(mix(*q)) for q in ((a, ka, t0), (a, ka, t1), (b, kb, t0), (b, kb, t1)))
                    fold(f, a0, b0, b1, col, None, 0.016)
                    fold(f, a0, b1, a1, col, None, 0.016)
            # The peak in the middle: two sheets that meet in a crease.
            top, p1, p2, q = (0.05 * wet * 0.8, 1.2 - wet * 0.09, 0), (0, 0.45, 0.8), (0, 0.45, -0.8), (0.3 * d, 0.2, 0)
            fold(f, top, p1, q, paper, shade)
            fold(f, top, q, p2, paper, shade)
            for z in (-1, 1):  # printed marks on the sail: two stripes
                e = p1 if z > 0 else p2
                for t in (0.52, 0.66):
                    a0, a1, b0, b1 = (out(mix(*w)) for w in ((top, e, t), (top, e, t + 0.05), (top, q, t), (top, q, t + 0.05)))
                    fold(f, a0, b0, b1, flag, None, 0.014)
                    fold(f, a0, b1, a1, flag, None, 0.014)
        x, y = 0.05 * wet * 0.8, 1.2 - wet * 0.09
        f.pipe([(x, y - 0.14, 0), (x + 0.03 * wet, y + 0.62, 0)], 0.024, WOOD, 6)
        f.lathe((x + 0.03 * wet, y + 0.61, 0), [(0.045, 0), (0.05, 0.04), (0, 0.08)], '#ffd257', 7)
        for i in range(4):  # the flag waves backwards
            a, b = i * 0.15, (i + 1) * 0.15
            f.plate((x + 0.012 * math.sin(i * 1.7) + 0.03 * wet, y + 0.4 - wet * 0.03 * i, 0), [(a, 0.19 - a * 0.28), (b, 0.19 - b * 0.28), (b, -0.19 + b * 0.28), (a, -0.19 + a * 0.28)], 0.035, flag, 0, (0, 90, 0), color2=flag2, vary=0)
    return fn


def eyes(c, x, y, z, s=0.05):
    for d in (-1, 1):
        c.egg((x * d, y, z), (s, s * 1.2, s * 0.7), '#ffffff', X, 0.002)
        c.egg((x * d * 0.95, y, z + s * 0.55), (s * 0.55, s * 0.75, s * 0.4), INK, X, 0.002)


def ladybird(f, c):
    c.egg((0, 0.4, 0.4), (0.27, 0.24, 0.3), '#ee4035', X, 0.004, None, '#b52a26')
    c.egg((0, 0.46, 0.66), (0.17, 0.16, 0.14), INK, X, 0.004)
    c.rod((0, 0.652, 0.24), (0, 0.6, 0.62), 0.016, 0.016, INK, X, 0.002)
    c.rod((0, 0.4, 0.1), (0, 0.655, 0.26), 0.016, 0.016, INK, X, 0.002)
    for x, y, z in ((-0.13, 0.6, 0.33), (0.13, 0.6, 0.33), (-0.2, 0.52, 0.5), (0.2, 0.52, 0.5), (-0.13, 0.5, 0.16), (0.13, 0.5, 0.16), (-0.245, 0.4, 0.3), (0.245, 0.4, 0.3)):
        c.egg((x, y, z), (0.05, 0.05, 0.05), INK, X, 0.002)
    for d in (-1, 1):
        c.rod((0.05 * d, 0.6, 0.68), (0.13 * d, 0.76, 0.72), 0.014, 0.012, INK, X, 0.002)
        c.egg((0.135 * d, 0.77, 0.725), (0.032, 0.032, 0.032), INK, X, 0.002)
    eyes(c, 0.08, 0.5, 0.78, 0.045)


def snail(f, c):
    c.rod((0, 0.2, 0.1), (0, 0.24, 0.62), 0.09, 0.12, '#f3dcb8', X, 0.06, '#dcb98c')
    c.egg((0, 0.4, 0.7), (0.12, 0.15, 0.12), '#f3dcb8', X, 0.05)
    # The shell is a coil that leans back, so its spiral shows from behind and above.
    n, m = 34, turn(-38, 0, 0)
    for i in range(n):
        def p(k):
            q, a = 0.215 * (1 - k / n) ** 0.85 + 0.004, k / n * 5.2 * math.pi + 0.8
            v = m @ np.array([math.cos(a) * q * 1.05, 0.12 * (k / n) ** 1.3, math.sin(a) * q * 1.05])
            return (v[0], 0.45 + v[1], 0.32 + v[2])
        thick = lambda k: 0.03 + 0.055 * (1 - k / n)  # noqa: E731
        c.rod(p(i), p(i + 1), thick(i), thick(i + 1), ('#c9743a', '#dd9354')[i // 3 % 2], X, 0.003)
    c.egg((0, 0.43, 0.32), (0.2, 0.13, 0.2), '#6f3f22', X, 0.004)
    for d in (-1, 1):
        c.rod((0.05 * d, 0.5, 0.74), (0.1 * d, 0.7, 0.78), 0.022, 0.018, '#f3dcb8', X, 0.01)
        c.egg((0.1 * d, 0.73, 0.785), (0.045, 0.045, 0.045), INK, X, 0.004)


def bee(f, c):
    for i in range(5):
        z = 0.16 + i * 0.11
        q = [0.13, 0.2, 0.225, 0.21, 0.17][i]
        c.egg((0, 0.44, z), (q, q, 0.09), '#ffc21a' if i % 2 else INK, X, 0.006)
    c.egg((0, 0.44, 0.36), (0.2, 0.2, 0.28), '#ffc21a', X, 0.004)
    c.egg((0, 0.5, 0.7), (0.155, 0.15, 0.14), '#ffd24a', X, 0.01)
    for d in (-1, 1):
        c.egg((0.23 * d, 0.7, 0.36), (0.22, 0.03, 0.13), '#eaf7ff', X, 0.01, turn(0, 24 * d, 24 * d))
        c.rod((0.05 * d, 0.62, 0.74), (0.12 * d, 0.78, 0.8), 0.014, 0.012, INK, X, 0.002)
        c.egg((0.125 * d, 0.79, 0.805), (0.03, 0.03, 0.03), INK, X, 0.002)
    c.rod((0, 0.44, 0.12), (0, 0.44, 0.0), 0.04, 0.008, INK, X, 0.004)
    eyes(c, 0.075, 0.53, 0.815, 0.042)


def caterpillar(f, c):
    for i, (y, z, q) in enumerate(((0.28, 0.1, 0.13), (0.38, 0.24, 0.16), (0.47, 0.4, 0.17), (0.42, 0.56, 0.17))):
        c.egg((0, y, z), (q, q, q * 0.82), '#5fbf45' if i % 2 else '#8ad65a', X, 0.01, None, '#3f9a35')
        c.egg((0, y + q * 0.95, z), (0.04, 0.03, 0.04), '#ffd257', X, 0.004)
    c.egg((0, 0.52, 0.74), (0.19, 0.18, 0.16), '#9be36a', X, 0.006)
    for d in (-1, 1):
        c.rod((0.07 * d, 0.66, 0.74), (0.12 * d, 0.8, 0.76), 0.015, 0.012, '#3f9a35', X, 0.002)
        c.egg((0.125 * d, 0.81, 0.765), (0.036, 0.036, 0.036), '#ee4035', X, 0.002)
        c.egg((0.13 * d, 0.47, 0.86), (0.04, 0.028, 0.02), '#ff9aa2', X, 0.003)
    eyes(c, 0.085, 0.55, 0.88, 0.046)


# ── on the water ──
def ring(f, q):
    f.lathe((0, 0.012, 0), [(q, 0), (q * 0.86, 0.02), (q * 0.84, 0)], FOAM, 20, shine=True, vary=0)


def duck(f, c):
    c.egg((0, 0.36, 0), (0.66, 0.52, 0.86), '#ffd84a', X, 0.08, None, '#eeb325')
    c.rod((0, 0.5, -0.6), (0, 0.86, -1.0), 0.3, 0.08, '#ffd84a', X, 0.1)
    c.rod((0, 0.6, 0.42), (0, 0.95, 0.5), 0.34, 0.34, '#ffd84a', X, 0.1)
    c.egg((0, 1.12, 0.52), (0.44, 0.42, 0.44), '#ffdf5c', X, 0.05)
    c.rod((0, 1.5, 0.46), (0.03, 1.68, 0.3), 0.09, 0.03, '#ffdf5c', X, 0.05)
    c.egg((0, 1.04, 0.98), (0.2, 0.07, 0.2), '#ff8a2b', X, 0.01)
    c.egg((0, 0.96, 0.94), (0.15, 0.05, 0.15), '#e06a1c', X, 0.01)
    for d in (-1, 1):
        c.egg((0.62 * d, 0.46, -0.1), (0.15, 0.27, 0.5), '#f6c431', X, 0.03, turn(-14, 0, 0), '#dfa21c')
        c.rod((0.68 * d, 0.5, -0.45), (0.66 * d, 0.62, -0.72), 0.1, 0.03, '#f6c431', X, 0.05)
        c.egg((0.23 * d, 1.22, 0.87), (0.09, 0.11, 0.06), '#ffffff', X, 0.004)
        c.egg((0.225 * d, 1.22, 0.915), (0.055, 0.075, 0.04), '#22222e', X, 0.003)
        c.egg((0.33 * d, 1.04, 0.83), (0.09, 0.055, 0.05), '#ffab6b', X, 0.01)
    ring(f, 0.98)


def rock(f, c):
    c.egg((0, 0.1, 0), (0.98, 0.84, 0.95), '#98a0b2', X, 0.1, turn(5, 30, 4), STONE2)
    c.egg((0.46, 0.05, -0.5), (0.5, 0.45, 0.46), '#868ea2', X, 0.08, None, STONE2)
    c.egg((-0.12, 0.72, 0.04), (0.66, 0.26, 0.6), '#7cc858', X, 0.07, None, '#569e41')
    c.egg((0.5, 0.42, -0.48), (0.28, 0.1, 0.25), '#8fd46a', X, 0.05)
    c.rod((-0.5, 0.66, -0.3), (-0.66, 0.36, -0.46), 0.12, 0.05, '#7cc858', X, 0.06)
    for x, z in ((-0.2, 0.1), (0.12, -0.12)):
        f.pipe([(x, 0.85, z), (x + 0.02, 1.12, z)], 0.02, LEAF2, 4)
        f.lathe((x + 0.02, 1.1, z), [(0.09, 0), (0.07, 0.04), (0, 0.05)], '#ffffff', 7)
        f.lathe((x + 0.02, 1.14, z), [(0.04, 0), (0, 0.03)], '#ffc93c', 6)
    ring(f, 1.2)


def pad(f, c):
    n, cut = 26, 14
    rim = [(cut + (360 - 2 * cut) * i / n) for i in range(n + 1)]
    f.plate((0, 0.045, 0), [(0.06, 0)] + [(math.cos(math.radians(a)) * (1 + 0.015 * math.sin(a * 0.2)), math.sin(math.radians(a))) for a in rim], 0.06, '#3f9d56', 0.012, (90, 0, 0), vary=0)
    f.plate((0, 0.082, 0), [(0.12, 0)] + [(math.cos(math.radians(a)) * 0.86, math.sin(math.radians(a)) * 0.86) for a in (rim[1:-1])], 0.01, '#53b468', 0, (90, 0, 0), vary=0)
    f.pipe([(math.cos(math.radians(a)) * 0.99, 0.085, math.sin(math.radians(a)) * 0.99) for a in rim], 0.035, '#79cc82', 4, vary=0)
    for i in range(9):
        a = math.radians(30 + i * 37.5)
        f.pipe([(0.05 * math.cos(a), 0.09, 0.05 * math.sin(a)), (0.5 * math.cos(a), 0.094, 0.5 * math.sin(a)), (0.88 * math.cos(a + 0.06), 0.09, 0.88 * math.sin(a + 0.06))], [0.022, 0.016, 0.006], '#8fdc98', 4, vary=0)
    for x, z in ((0.45, 0.3), (-0.3, -0.5)):
        f.lathe((x, 0.085, z), [(0.06, 0), (0.05, 0.035), (0, 0.05)], '#e4fbff', 8, shine=True)


def lotus(f, c):
    f.lathe((0, 0.06, 0), [(0.1, 0), (0.12, 0.12), (0, 0.13)], LEAF, 8)
    for ring_, (n, tilt, l, col, low) in enumerate(((8, 24, 0.5, '#ffc7df', '#ff8dbd'), (7, 48, 0.46, '#ffb3d4', '#ff7db2'), (5, 70, 0.4, '#ffd9ea', '#ff9cc6'))):
        for i in range(n):
            a, t = 2 * math.pi * i / n + ring_ * 0.4, math.radians(tilt)
            o = lambda k, up: (math.sin(a) * math.cos(t) * k, 0.12 + math.sin(t) * k + up, math.cos(a) * math.cos(t) * k)  # noqa: E731
            c.rod(o(0.08, 0), o(l * 0.65, 0), 0.05, 0.095, low, X, 0.01, col, 0.6)
            c.rod(o(l * 0.65, 0), o(l, 0.03), 0.095, 0.02, col, X, 0.01)
    c.egg((0, 0.32, 0), (0.12, 0.1, 0.12), '#ffd95c', X, 0.006)


def dream(f, c):
    for x, y, q in ((0.35, 0.64, 0.3), (0.08, 0.6, 0.22), (0.62, 0.6, 0.23), (0.22, 0.8, 0.2), (0.48, 0.8, 0.2), (0.35, 0.48, 0.22)):
        c.egg((x, y, 0), (q, q * 0.9, q * 0.7), '#ffffff', X, 0.05, None, '#dfeaf6')
    c.egg((0.1, 0.26, 0), (0.1, 0.09, 0.09), '#ffffff', X, 0.004)
    c.egg((0.0, 0.1, 0), (0.06, 0.055, 0.055), '#ffffff', X, 0.004)
    for x in (-0.2, 0, 0.2):
        f.lathe((0.35 + x, 0.64, -0.21), [(0.055, 0), (0.05, 0.03), (0, 0.04)], '#4a5a70', 8, turn=(-90, 0, 0))


def goal(f, c):
    for d in (-1, 1):
        c.egg((d * 6.3, 0.1, 0), (0.55, 0.4, 0.5), STONE, X, 0.1, None, STONE2)
        for k in range(5):  # bamboo
            f.lathe((d * 6.3, 0.0 + k * 1.0, 0), [(0.17, 0), (0.15, 0.06), (0.145, 0.92), (0.17, 0.98)], '#9ccf5e', 9, color2='#6fa53f')
        f.lathe((d * 6.3, 4.98, 0), [(0.2, 0), (0.24, 0.14), (0.14, 0.3), (0, 0.34)], '#ffd257', 10)
        for k in range(3):
            f.pipe([(d * 6.3, 2.2 + k, 0), (d * (6.3 + 0.35), 2.5 + k, 0.1 * (-1) ** k)], 0.03, LEAF2, 4)
            f.plate((d * 6.68, 2.55 + k, 0.1 * (-1) ** k), [(0, 0), (d * 0.3, 0.12), (d * 0.62, -0.05), (d * 0.3, -0.1)], 0.03, LEAF, 0)
    n = 16
    at = lambda i: (-6.2 + 12.4 * i / n, 4.75 - 1.05 * (1 - ((i - n / 2) / (n / 2)) ** 2), 0)  # noqa: E731
    f.pipe([at(i) for i in range(n + 1)], 0.03, '#ffffff', 4)
    cols = ['#ee4035', '#ffffff', '#3f7fe0', '#ffd257', '#3fae5a']
    for i in range(n):
        a, b = at(i), at(i + 1)
        lean = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        f.plate(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.02, 0), [(-0.36, 0), (0.36, 0), (0, -0.78)], 0.05, cols[i % 5], 0.01, (0, 0, lean), vary=0)
        f.lathe(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.26, -0.03), [(0.09, 0), (0, 0.02)], cols[(i + 1) % 5], 8, turn=(-90, 0, 0), vary=0)
    for i in range(12):  # chequered line on the water
        for k in (0, 1):
            f.block(((i - 5.5) * 0.86, 0.04, 0.23 if k else -0.23), (0.86, 0.03, 0.45), '#ffffff' if (i + k) % 2 else '#173a4a', 0, shine=True, vary=0)


# ── on the banks ──
def tuft(seed, n, tall, cols):
    def fn(f, c):
        r = rng(seed)
        for i in range(n):
            a = i / n * 2 * math.pi + float(r.uniform(-0.3, 0.3))
            q, h = float(r.uniform(0.03, 0.3)), tall * float(r.uniform(0.6, 1.05))
            bend = float(r.uniform(0.25, 0.6)) * h * 0.55
            x, z = math.sin(a) * q, math.cos(a) * q
            f.pipe([(x, -0.1, z), (x + math.sin(a) * bend * 0.12, h * 0.4, z + math.cos(a) * bend * 0.12), (x + math.sin(a) * bend * 0.5, h * 0.78, z + math.cos(a) * bend * 0.5), (x + math.sin(a) * bend * 1.15, h * 0.98, z + math.cos(a) * bend * 1.15)], [0.1, 0.1, 0.065, 0.01], cols[i % len(cols)], 4, color2='#3d8a34', vary=0.05)
    return fn


def mushroom(f, c):
    c.rod((0, -0.1, 0), (0.05, 1.35, 0), 0.3, 0.2, '#fff3e0', X, 0.06, '#e2cdb0')
    c.egg((0.05, 1.45, 0), (0.98, 0.62, 0.98), '#e8503f', X, 0.05, None, '#b8332b')
    c.hole((0.05, 1.0, 0), (0.8, 0.34, 0.8), '#ffe6cf')
    r = rng(6)
    for i in range(9):
        a, y = i * 2.4 + 0.3, 1.45 + 0.6 * float(r.uniform(0.1, 0.95))
        q, s = 0.98 * math.sqrt(1 - ((y - 1.45) / 0.62) ** 2), float(r.uniform(0.11, 0.18))
        c.egg((0.05 + math.sin(a) * q, y, math.cos(a) * q), (s, s * 0.7, s), '#fffaf0', X, 0.006)
    c.rod((0.62, -0.1, -0.35), (0.66, 0.5, -0.36), 0.12, 0.09, '#fff3e0', X, 0.03)
    c.egg((0.66, 0.56, -0.36), (0.36, 0.24, 0.36), '#f0705c', X, 0.02)


def flower(petal, petal2, heart):
    def fn(f, c):
        f.pipe([(0, -0.1, 0), (0.08, 0.9, 0), (0, 2.0, 0)], [0.07, 0.06, 0.05], LEAF2, 6)
        for s, y in ((1, 0.5), (-1, 0.85)):
            f.plate((0.05, y, 0), [(0, 0), (s * 0.32, 0.26), (s * 0.72, 0.3), (s * 0.4, 0.02)], 0.04, LEAF, 0.008)
        for i in range(9):
            a = i / 9 * 2 * math.pi
            c.rod((math.sin(a) * 0.18, 2.02, math.cos(a) * 0.18), (math.sin(a) * 0.55, 2.1, math.cos(a) * 0.55), 0.09, 0.15, petal2, X, 0.012, petal, 0.8)
        c.egg((0, 2.1, 0), (0.26, 0.17, 0.26), heart, X, 0.01)
    return fn


def pebbles(f, c):
    r = rng(12)
    for x, z, q, col in ((0, 0, 0.74, STONE), (0.82, -0.32, 0.44, '#c4c8d2'), (-0.66, -0.42, 0.34, '#b9a992'), (0.5, 0.55, 0.3, '#d6d9e0')):
        c.egg((x, 0.08, z), (q * 1.15, q * 0.72, q), col, X, 0.04, turn(0, float(r.uniform(0, 90)), 0), STONE2)
    c.egg((-0.1, 0.52, 0.05), (0.42, 0.12, 0.36), '#7cc858', X, 0.05)


def clover(f, c):
    for k, (x, z, h) in enumerate(((0, 0, 1.2), (0.45, -0.3, 0.8), (-0.42, 0.2, 0.9))):
        f.pipe([(x * 0.3, -0.1, z * 0.3), (x * 0.8, h * 0.6, z * 0.8), (x, h, z)], 0.045, LEAF2, 5)
        for i in range(3):
            a = i * 2.094 + 0.5 + k
            for s in (-1, 1):  # every leaf is a heart
                c.egg((x + math.sin(a + 0.26 * s) * 0.34, h + 0.06, z + math.cos(a + 0.26 * s) * 0.34), (0.2, 0.06, 0.2), '#58bb52', X, 0.03, None, '#3d9440')
            c.egg((x + math.sin(a) * 0.24, h + 0.085, z + math.cos(a) * 0.24), (0.1, 0.045, 0.1), '#a5e29a', X, 0.02)


def cap(f, c):
    """A bottle cap that somebody lost."""
    t = (22, 0, 12)
    f.lathe((0, 0.28, 0), [(0.8, -0.2), (0.76, 0.05), (0.66, 0.16), (0, 0.18)], '#e0b64a', 28, turn=t, color2='#a87c25')
    f.lathe((0, 0.28, 0), [(0.56, 0.17), (0.54, 0.2), (0, 0.205)], '#d9483c', 24, turn=t)
    star = [(math.sin(i * math.pi / 5) * (0.36 if i % 2 == 0 else 0.15), math.cos(i * math.pi / 5) * (0.36 if i % 2 == 0 else 0.15)) for i in range(10)]
    m = turn(*t) @ np.array([0, 0.21, 0])
    f.plate((m[0], 0.28 + m[1], m[2]), star, 0.03, '#ffe9a8', 0, (112, 0, 0))
    for i in range(14):
        a = i / 14 * 2 * math.pi
        p = turn(*t) @ np.array([math.sin(a) * 0.79, -0.1, math.cos(a) * 0.79])
        f.lathe((p[0], 0.28 + p[1], p[2]), [(0.07, -0.09), (0.05, 0.1)], '#f7d673', 5)


def lantern(f, c):
    f.pipe([(0, -0.1, 0), (0.05, 1.8, 0), (-0.1, 3.3, 0), (0.25, 3.75, 0), (0.7, 3.65, 0)], [0.1, 0.08, 0.06, 0.05, 0.03], '#7a5638', 6)
    f.pipe([(0.68, 3.64, 0), (0.68, 3.35, 0)], 0.015, INK, 4)
    f.lathe((0.68, 2.3, 0), [(0.25, 0), (0.48, 0.2), (0.56, 0.5), (0.48, 0.8), (0.25, 1.0)], '#ffc058', 14, color2='#ff8f3a', shine=True, vary=0)
    for y, q in ((2.48, 0.49), (2.65, 0.55), (2.82, 0.57), (2.98, 0.54), (3.13, 0.46)):
        f.hoop((0.68, y, 0), q, 0.014, '#d9702a', around=14, sides=4)
    for y in (2.24, 3.26):
        f.lathe((0.68, y, 0), [(0.27, 0), (0.25, 0.11)], '#5a3b2a', 10)
    f.pipe([(0.68, 2.24, 0), (0.68, 1.85, 0)], [0.05, 0.02], '#d9483c', 5)


ALL = {}
for i in range(4):
    for k in range(3):
        ALL[f'boat{i}-{k}'] = (boat(i, k), 0, 3.6)
    ALL[f'crew{i}'] = ((ladybird, snail, bee, caterpillar)[i], 1000, 1.3, dict(step=0.0105, noise=0.01))
ALL.update({
    'duck': (duck, 1500, 3, dict(step=0.024, noise=0.01)), 'rock': (rock, 640, 3), 'pad': (pad, 0, 2.6), 'padFlower': (lotus, 900, 1.6), 'dream': (dream, 420, 1.6, dict(shine=True, soft=True)), 'goal': (goal, 160, 15),
    'grass0': (tuft(1, 8, 2.9, ['#6cc04f', '#7fd05c', '#5aae44']), 0, 4), 'grass1': (tuft(2, 6, 1.9, ['#82d163', '#6cc04f']), 0, 3), 'turf': (tuft(3, 6, 0.85, ['#8fdb6c', '#74c655']), 0, 1.8),
    'mushroom': (mushroom, 440, 3.2), 'flower0': (flower('#ffffff', '#e9eefc', '#ffb930'), 280, 3.4), 'flower1': (flower('#ffc2e0', '#ff86bd', '#ffe27a'), 280, 3.4), 'flower2': (flower('#cdbcff', '#9a80ec', '#ffd257'), 280, 3.4), 'flower3': (flower('#ffe27a', '#ffb62e', '#b8662a'), 280, 3.4),
    'pebbles': (pebbles, 420, 3), 'clover': (clover, 300, 2.2), 'cap': (cap, 0, 2.4), 'lantern': (lantern, 0, 4.6),
})
if __name__ == '__main__':
    run(ALL, os.path.join(here, '..', 'assets'), view=205, high=4.2)
