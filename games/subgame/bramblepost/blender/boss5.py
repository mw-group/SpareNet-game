"""The last foe of Bramblepost, the Unopened: an arm, the heart, the ring of thorns, the letter that flies. The moves are told in
../regions.md, last chapter.

    Blender -b --factory-startup -P boss5.py -- [m5-arm m5-heart m5-thorn m5-page] [--look folder]

As in all these files x is mirrored in the game: what lies at +x here lies at -x there.
"""

import math
import os
import sys

import bpy

here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.join(here, "..", "..", "art-tool", "blender")]
from foes import cos, loop, moved, pi, sin  # noqa: E402
from foes3 import only  # noqa: E402
from forge import Forge  # noqa: E402
from produce import produce  # noqa: E402
from region5 import GOLD, INKY, PAPER, PAPER2, ROSY, SEAL, SPIKE, THORN, THORN2, WINE, WINE2, letter  # noqa: E402
from sculpt import dress, skeleton, weld  # noqa: E402

deg = math.degrees


def beat():
    """sculpt.py counts 30 pictures a second, a fresh Blender 24: without this every clip is a quarter too long."""
    bpy.context.scene.render.fps = 30


def point(f, at, way, r, h, color=SPIKE):
    """A thorn at a place, pointing along `way`."""
    x, y, z = way
    n = math.sqrt(x * x + y * y + z * z)
    # A lathe stands along y: lean it with z over x, then turn it round y.
    f.lathe(at, [(r, 0), (0, h)], color, 5, (deg(math.acos(max(-1, min(1, y / n)))), deg(math.atan2(x, z)), 0), smooth=False)


# ── the arm ──
LONG, BONES = 1.05, 8


def arm():
    """A vine as thick as a trunk, two thinner ones wound round it, thorns, and letters it never let go."""
    beat()
    f = Forge(5)
    high = LONG * BONES
    thick = lambda y: 0.1 + 0.37 * (1 - max(0, y) / high) ** 0.6  # noqa: E731
    bend = lambda y: (0.1 * sin(y * 1.7), 0.1 * cos(y * 1.3))  # noqa: E731
    ys = [-0.9 + (high + 0.9) * i / 21 for i in range(22)]
    f.pipe([(bend(y)[0], y, bend(y)[1]) for y in ys], [thick(y) for y in ys[:-1]] + [0.02], THORN, 8, color2=THORN2)
    for k, (tone, r) in enumerate(((THORN2, 0.13), (WINE, 0.1))):
        p, q = [], []
        for i in range(24):
            y = -0.9 + (high - 0.5 - k) * i / 23
            a, o = y * 1.5 + k * pi + 0.4, thick(y) + 0.03
            p.append((bend(y)[0] + o * sin(a), y, bend(y)[1] + o * cos(a)))
            q.append(r * (1 - 0.7 * i / 23))
        f.pipe(p, q, tone, 5)
    for i in range(15):
        y, a = 0.5 + 0.5 * i, i * 2.4
        r = thick(y)
        point(f, (bend(y)[0] + r * 0.8 * sin(a), y, bend(y)[1] + r * 0.8 * cos(a)), (sin(a), 0.45, cos(a)), 0.06 + 0.2 * r, 0.3 + 0.75 * r)
    for i in range(9):
        y, a = 0.75 + 0.78 * i, i * 2.1 + 1.0
        r = thick(y) + 0.07
        letter(f, bend(y)[0] + r * sin(a), y, bend(y)[1] + r * cos(a), (78, deg(a), 0), (PAPER, ROSY, PAPER2)[i % 3], 1.9 - 0.09 * i, i % 3 == 0)
    ob = weld(f.bake("arm", reach=0.35))
    names = [f"b{i}" for i in range(BONES)]
    bones = {n: (names[i - 1] if i else None, (0, i * LONG, 0), (0, (i + 1) * LONG, 0)) for i, n in enumerate(names)}
    groups = [ob.vertex_groups.new(name=n) for n in names]
    for v in ob.data.vertices:
        t = max(0.0, min(BONES - 1.0, v.co.z / LONG - 0.5))
        i = min(int(t), BONES - 2)
        k = t - i
        k = k * k * (3 - 2 * k)
        groups[i].add([v.index], 1 - k, "REPLACE")
        groups[i + 1].add([v.index], k, "REPLACE")
    rig = skeleton("m5-arm", bones)
    dress(rig, [ob])

    def pose(tilts, yaw=0, curl=0, lean=0, size=1.0, y=0.0, thin=1.0):
        """`tilts`: how far each piece leans forward from upright. `curl` bends it sideways, more towards the tip; `yaw` turns it."""
        r = {}
        for i, n in enumerate(names):
            b = tilts[i] - (tilts[i - 1] if i else 0)
            side = curl * (0.3 + i / BONES) if i else lean
            r[n] = dict(turn=[(0, 0, side), (b, 0, 0)] + ([(0, yaw, 0)] if not i else []))
        if size != 1 or y:
            r["b0"].update(size=(size,) * 3, move=(0, y, 0))
        if thin != 1:
            r["b2"].update(size=(thin, 1, thin))
        return r
    stand = [-26, -30, -6, 22, 38, 52, 66, 84]
    flat = [58, 93, 96, 93, 91, 90, 90, 88]
    sway = lambda k: pose([a + (2 + 0.9 * i) * sin(k - 0.55 * i) for i, a in enumerate(stand)], 5 * sin(k), 3.5 * cos(k - 0.6), 2 * cos(k))  # noqa: E731
    first, lying = sway(0), pose(flat)
    loop(rig, "idle", 4.0, sway, 12)
    moved(rig, "grow", [(0, pose([10, 40, 70, 95, 120, 130, 140, 150], -40, 10, size=0.12, y=-1.0)), (0.4, pose([-6, 4, 30, 62, 92, 112, 130, 146], -24, 8, size=0.6, y=-0.2)), (0.8, pose([-20, -34, -26, -8, 10, 24, 40, 60], 4, -4, size=1.0)), (1.0, pose([-28, -26, 0, 30, 46, 60, 74, 92])), (1.2, first)])
    back = [-16, -34, -44, -38, -24, -12, -2, 2]
    moved(rig, "wind-slam", [(0, first), (0.2, pose([-12, -14, 0, 20, 34, 46, 58, 74])), (0.6, pose(back)), (0.9, pose([a - 3 for a in back])), (1.1, pose([-14, -36, -48, -44, -32, -20, -8, 0]))])
    moved(rig, "slam", [(0, pose([-14, -36, -48, -44, -32, -20, -8, 0])), (0.067, pose([14, 26, 30, 30, 26, 18, 8, -4])), (0.133, pose([58, 94, 97, 94, 92, 91, 90, 90])), (0.2, pose([44, 86, 92, 88, 87, 86, 84, 78])), (0.3, pose([58, 93, 97, 94, 91, 90, 91, 92])), (0.5, lying)])
    loop(rig, "lie", 2.0, lambda k: pose([a - (1.2 * (1 + sin(k - 0.7 * i)) if 0 < i < 6 else 0) + (1.2 * (1 + sin(k - 0.7 * (i - 1))) if 1 < i < 7 else 0) for i, a in enumerate(flat)], 0, 1.2 * sin(k)), 8)
    moved(rig, "rise", [(0, lying), (0.2, pose([40, 78, 88, 98, 104, 108, 112, 114])), (0.5, pose([-4, 8, 40, 70, 92, 104, 112, 118])), (0.8, first)])
    # From the game's -x over the front to +x. `low` keeps the arm 0.6 m over the floor, the tip lags behind.
    low = [40, 88, 93, 92, 90, 89, 88, 86]
    wound = pose([34, 84, 92, 92, 91, 90, 88, 84], 86, 9)
    moved(rig, "wind-sweep", [(0, first), (0.35, pose([-10, 10, 40, 66, 78, 82, 84, 88], 30, -4)), (0.7, pose([28, 78, 92, 93, 92, 90, 88, 84], 76, 6)), (1.1, wound)])
    run = [(0.05 + 0.4 * i / 6, pose(low, 78 - 26 * i, -7)) for i in range(7)]
    moved(rig, "sweep", [(0, wound)] + run + [(0.52, pose([0, 20, 44, 62, 74, 80, 86, 94], -52, 5)), (0.6, first)])
    moved(rig, "hit", [(0, lying), (0.067, pose([42, 80, 86, 104, 106, 98, 84, 74], 3, 5)), (0.2, pose([58, 94, 98, 90, 88, 90, 93, 92], -1, -2)), (0.35, lying)])
    moved(rig, "wilt", [(0, lying), (0.3, pose([42, 82, 90, 104, 106, 100, 90, 80], 0, 4)), (0.7, pose(flat, 0, -5, size=0.9, y=-0.12, thin=0.55)), (1.4, pose([50, 92, 97, 94, 91, 90, 90, 90], 0, -9, size=0.7, y=-1.1, thin=0.25))])
    return rig, [("idle", 0, 90), ("grow", 0.4, 90), ("grow", 0.8, 90), ("wind-slam", 0.6, 90), ("wind-slam", 1.1, 90), ("slam", 0.067, 90), ("slam", 0.133, 90), ("lie", 0.5, 90), ("rise", 0.5, 90),
                 ("wind-sweep", 1.1, 0), ("sweep", 0.05, 0), ("sweep", 0.25, 0), ("sweep", 0.25, 90), ("sweep", 0.45, 0), ("hit", 0.067, 90), ("wilt", 0.7, 90), ("wilt", 1.4, 90), ("idle", 1, 0)], 13.5, 3.4


# ── the heart ──
HANG, WIDE, TALL = 3.25, 1.5, 1.05


def cracks(f, z, gap, away, lost=(), halves=False):
    """The seal in five pieces that fit together; `gap` moves them apart."""
    ends = [0.3, 1.5, 2.9, 4.0, 5.2]
    for i in range(5):
        if i in lost:
            continue
        a, b = ends[i], ends[(i + 1) % 5] + (2 * pi if i == 4 else 0)
        zig = lambda e, r: (r * cos(e + (0.22 if 0.2 < r < 0.35 else 0)), r * sin(e + (0.22 if 0.2 < r < 0.35 else 0)))  # noqa: E731
        rim = [(0.5 * cos(a + (b - a) * k / 3), 0.5 * sin(a + (b - a) * k / 3)) for k in range(4)]
        # Broken only once, two pieces go one way and three the other.
        m = (a + b) / 2 if not halves else 1.6 if i < 2 else 1.6 + pi
        f.plate((gap * cos(m), HANG + gap * sin(m) - away * (i in (3, 4)), z), [(0, 0), zig(a, 0.28)] + rim + [zig(b, 0.28)], 0.12, GOLD, 0, (3 * sin(m) * gap * 40, -3 * cos(m) * gap * 40, 0), vary=0.05)


def heart():
    """The letter that was never opened, as large as a cart. The writing is on the side one does not see."""
    beat()
    f, lid = Forge(7), Forge(8)
    f.block((0, HANG, 0), (2 * WIDE, 2 * TALL, 0.42), PAPER, 0.05)
    f.plate((0, HANG, 0.22), [(-1.44, -1.0), (1.44, -1.0), (0, 0.12)], 0.05, PAPER2, 0)
    for s in (-1, 1):
        f.plate((0, HANG, 0.215), [(1.46 * s, -0.98), (1.46 * s, 0.98), (0.12 * s, 0.0)], 0.03, "#f7ebd2", 0)
    f.plate((0, HANG, 0.225), [(-1.1, 0.74), (1.1, 0.74), (0, -0.12)], 0.03, INKY, 0)
    for i, w in enumerate((1.3, 1.7, 0.9)):
        f.block((0.1, HANG + 0.25 - 0.3 * i, -0.215), (w, 0.07, 0.02), INKY, 0)
    f.block((-1.1, HANG + 0.62, -0.215), (0.42, 0.5, 0.02), WINE2, 0)
    lid.plate((0, HANG, 0.29), [(-1.47, 1.02), (1.47, 1.02), (0.1, -0.12), (-0.1, -0.12)], 0.06, PAPER2, 0.01)
    lid.lathe((0, HANG, 0.32), [(0.43, 0), (0.43, 0.04)], "#7a3a1e", 12, (90, 0, 0), smooth=False)
    parts = [only(o, "body") for o in f.bake("letter", reach=0.3)] + [only(o, "lid") for o in lid.bake("lid", reach=0.2)]
    # Vines go all the way round, past the seal; each has a bone of its own and can let go.
    bones = dict(root=(None, (0, 0, 0), (0, 0.5, 0)), body=("root", (0, HANG, 0), (0, HANG + 1, 0)), lid=("body", (0, HANG + 1.0, 0.29), (0, HANG, 0.29)))
    for n, (a, o, r) in enumerate(((0.62, 0.74, 0.15), (-0.7, 0.72, 0.13), (0.5, -0.82, 0.14), (-0.55, -0.78, 0.15))):
        g, d, q = Forge(20 + n), (cos(a), sin(a)), (-sin(a) * o, cos(a) * o)
        cut = lambda s: min(((WIDE + 0.06) * (1 if s * d[0] > 0 else -1) - q[0]) / (s * d[0]), ((TALL + 0.06) * (1 if s * d[1] > 0 else -1) - q[1]) / (s * d[1]))  # noqa: E731
        u, v = cut(1), -cut(-1)
        mid, p = (u + v) / 2, lambda t, z: (q[0] + d[0] * t, HANG + q[1] + d[1] * t, z)  # noqa: E731
        ring = [p(u, 0.3), p(mid + 0.1, 0.42), p(v, 0.3), p(v - 0.12, 0), p(v, -0.3), p(mid, -0.36), p(u, -0.3), p(u + 0.12, 0)]
        g.pipe(ring, [r, r * 1.15, r, r * 0.9, r, r, r, r * 0.9], THORN if n % 2 else THORN2, 6, closed=True)
        for t, way in ((0.2, (0, 0, 1)), (0.5, (-d[1], d[0], 1.4)), (0.8, (d[1], -d[0], 1.4))):
            point(g, p(v + (u - v) * t, 0.42), way, 0.075, 0.34)
        point(g, p(u + 0.12, 0), (d[0], d[1], 0.2), 0.08, 0.4)
        point(g, p(v - 0.12, 0), (-d[0], -d[1], 0.2), 0.08, 0.4)
        name = f"vine{n}"
        parts += [only(b, name) for b in g.bake(name, reach=0.2)]
        c = p(mid, 0)
        bones[name] = ("body", c, (c[0], c[1] + 0.5, c[2]))
    # Four long ends hang down from it.
    for n, x in enumerate((-1.15, -0.42, 0.5, 1.2)):
        g, long = Forge(30 + n), (1.5, 1.95, 1.8, 1.35)[n]
        y0 = HANG - TALL + 0.05
        g.pipe([(x, y0 + 0.1, 0), (x + 0.08, y0 - long * 0.33, 0.08), (x - 0.07, y0 - long * 0.66, 0.0), (x + 0.05, y0 - long, 0.1)], [0.13, 0.1, 0.07, 0.015], THORN2 if n % 2 else THORN, 5)
        for t in (0.3, 0.6):
            point(g, (x, y0 - long * t, 0.05), ((-1) ** (n + int(t * 10)), 0.3, 0.6), 0.05, 0.22)
        name = f"end{n}"
        parts += [only(b, name) for b in g.bake(name, reach=0.1)]
        bones[name] = ("body", (x, y0, 0), (x, y0 - long, 0))
    seals = []
    for n in range(4):
        w = Forge(40 + n)
        if n == 0:
            w.lathe((0, HANG, 0.34), [(0.5, 0), (0.5, 0.09), (0.44, 0.14), (0.36, 0.1), (0, 0.1)], GOLD, 14, (90, 0, 0), smooth=False)
            w.plate((0, HANG, 0.455), [(-0.24, 0.16), (0.24, 0.16), (0, -0.04)], 0.04, GOLD, 0)
            w.plate((0, HANG, 0.45), [(-0.24, 0.1), (0, -0.1), (0.24, 0.1), (0.24, -0.17), (-0.24, -0.17)], 0.03, GOLD, 0)
        else:
            cracks(w, 0.4, (0.022, 0.035, 0.1)[n - 1], (0, 0.0, 0.05)[n - 1], ((), (), (1, 4))[n - 1], n == 1)
        ob = weld([only(o, "lid") for o in w.bake(f"wax-{n}", reach=0.05)])
        ob.name = f"wax-{n}"
        seals.append(ob)
    rig = skeleton("m5-heart", bones)
    whole = weld(parts)
    whole.name = "heart"
    dress(rig, [whole] + seals)

    def pose(y=0.0, z=0.0, turn=(0, 0, 0), size=1.0, lid=0.0, squeeze=0.0, ends=(0, 0, 0, 0), wave=0.0):
        """`lid` lifts the flap, `squeeze` pulls the vines tighter, `ends` spreads the hanging ends outward."""
        r = dict(body=dict(move=(0, y, z), turn=turn, size=(size,) * 3), lid=dict(turn=(-lid, 0, 0)))
        for n in range(4):
            r[f"vine{n}"] = dict(size=(1 - squeeze,) * 3)
            r[f"end{n}"] = dict(turn=(7 * sin(wave + n), 0, ends[n] + 5 * cos(wave + 1.3 * n)))
        return r
    out = (-78, -84, 84, 78)
    hang = lambda k: pose(0.07 * sin(k), 0, (1.5 * cos(k), 3 * sin(k), 1.5 * sin(k)), wave=k)  # noqa: E731
    down = lambda k=0.0, y=0.0: pose(1.15 - HANG + y, 0.16, (-6, 0, 0), 1 + 0.012 * sin(k), 1.5 + 1.5 * sin(k), ends=[a + 3 * sin(k) for a in out])  # noqa: E731
    first = hang(0)
    loop(rig, "idle", 4.0, hang, 12)
    tight = pose(0.12, -0.16, (-9, 0, 0), 0.93, 7, 0.05, (14, 6, -6, -14))
    moved(rig, "wind-rain", [(0, first), (0.4, pose(0.02, -0.08, (-5, 0, 0), 0.96, 2, 0.03, (8, 3, -3, -8))), (0.8, tight), (1.0, tight)])
    wide = pose(0.0, 0.14, (5, 0, 0), 1.03, 26, 0, (-14, -6, 6, 14))
    moved(rig, "rain", [(0, tight), (0.1, wide), (0.4, pose(0.0, 0.06, (2, 0, 0), 1.0, 20, 0, (-8, -3, 3, 8))), (0.6, first)])
    moved(rig, "bow", [(0, first), (0.2, pose(0.1, 0, (6, 0, -4), ends=(-10, -10, 10, 10))), (0.7, pose(1.0 - HANG, 0.16, (4, 0, 2), 1.02, 3, ends=out)), (0.85, pose(1.2 - HANG, 0.16, (-8, 0, -1), 1.0, 1, ends=out)), (1.0, down())])
    loop(rig, "open", 2.4, down, 8)
    moved(rig, "hit", [(0, down()), (0.067, pose(1.15 - HANG, 0.0, (-14, 3, 3), 0.97, 8, ends=out)), (0.2, pose(1.15 - HANG, 0.2, (-3, -1, -1), 1.01, 2, ends=out)), (0.35, down())])
    moved(rig, "up", [(0, down()), (0.2, pose(1.05 - HANG, 0.1, (2, 0, 0), 0.97, 0, 0.03, out)), (0.6, pose(0.15, 0, (-5, 0, 2), 1.02, ends=(-16, -8, 8, 16))), (0.9, first)])
    frames = []
    for i in range(16):
        t = i * 0.2
        k = lambda a, b: max(0.0, min(1.0, (t - a) / (b - a)))  # noqa: E731
        soft = lambda a, b: k(a, b) ** 2 * (3 - 2 * k(a, b))  # noqa: E731
        q = pose(1.15 - HANG + 0.25 * soft(1.6, 3.0), 0.16, (-6 + 6 * soft(1.4, 2.6), 0, 0), 1.0, 1.5 + 5 * soft(2.0, 3.0), ends=out)
        for n in range(4):
            e, s = soft(0.3 + 0.4 * n, 1.2 + 0.4 * n), (-1, 1, -1, 1)[n]
            q[f"vine{n}"] = dict(move=(0.35 * s * e, -(1.0 + bones[f"vine{n}"][1][1] - HANG) * e * e, 0.35 * e), turn=(70 * e, 0, 20 * s * e), size=(1 - 0.75 * e * e, 1 - 0.75 * e * e, 1 - 0.55 * e))
            q[f"end{n}"] = dict(turn=(0, 0, out[n]), size=(1 - 0.9 * soft(1.2 + 0.2 * n, 2.4 + 0.2 * n),) * 3)
        frames.append((t, q))
    moved(rig, "end", frames)
    for s in seals[1:]:
        s.hide_render = True
    return rig, [("idle", 1, 0), ("wind-rain", 0.9, 30), ("rain", 0.1, 30), ("bow", 0.7, 30), ("open", 0, 0), ("open", 0, 40), ("hit", 0.067, 50), ("up", 0.6, 30), ("end", 1.0, 25), ("end", 1.8, 25), ("end", 3.0, 25), ("rain", 0.1, 90)], 6.6, 2.4


def thorn():
    """A ring of thorns that comes out of the floor; its foot lies a little under it."""
    f = Forge(9)
    f.pipe([(1.15 * cos(a * pi / 5), 0.02, 1.15 * sin(a * pi / 5)) for a in range(10)], 0.14, THORN, 4, closed=True, color2=THORN2)
    for i in range(10):
        a, h = i * 2 * pi / 10 + 0.2, (1.45, 1.1, 1.3)[i % 3]
        point(f, (1.2 * cos(a), -0.1, 1.2 * sin(a)), (0.36 * cos(a), 1, 0.36 * sin(a)), 0.2, h + 0.1, (WINE2, THORN2, WINE)[i % 3])
    for i in range(5):
        a = i * 2 * pi / 5
        point(f, (0.5 * cos(a), -0.1, 0.5 * sin(a)), (0.2 * cos(a + 1), 1, 0.2 * sin(a + 1)), 0.22, (1.6, 1.25)[i % 2], (THORN2, WINE2)[i % 2])
    f.bake("thorn", reach=0.5)
    return None, [], 4.2, 0.7


def page():
    """A letter folded in two that flies along +z."""
    f = Forge(3)
    for s in (-1, 1):
        f.plate((0, 0, 0), [(0, 0.2), (0.2 * s, 0.2), (0.2 * s, -0.2), (0, -0.2)], 0.02, PAPER, 0, (90, 0, 24 * s), PAPER2)
    f.plate((0.0, 0.028, 0), [(0.05, 0), (0, 0.05), (-0.05, 0), (0, -0.05)], 0.02, SEAL, 0, (90, 0, 0))
    f.bake("page", reach=0.1)
    return None, [], 0.7, 0


if __name__ == "__main__":
    produce({"m5-arm": arm, "m5-heart": heart, "m5-thorn": thorn, "m5-page": page})
