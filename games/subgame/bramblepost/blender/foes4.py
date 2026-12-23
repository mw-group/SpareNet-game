"""The foes of region 4: the ice boar, the owl folded of letters, and the page it throws.

    Blender -b --factory-startup -P foes4.py -- [m4-boar m4-owl m4-page] [--look folder]
"""

import math
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.join(here, "..", "..", "art-tool", "blender")]
from foes import DARK, GLOW, PAPER, ROSE, T, VINE, at, cos, join, loop, moved, pi, sin, spike  # noqa: E402
from foes3 import only  # noqa: E402
from forge import Forge  # noqa: E402
from produce import produce  # noqa: E402
from sculpt import Clay, bake, dress, skeleton, turn, weld  # noqa: E402

FUR, FUR2, SNOW, ICE, ICE2 = "#6c6480", "#8d86a2", "#f0f6fc", "#7fd2f2", "#d2f4ff"


def boar():
    """A knot of brambles that has frozen over: a heavy head, tusks of ice, a comb of ice along its back."""
    c, eyes = Clay(), Clay()
    c.egg((0, 0.92, 0.22), (0.46, 0.46, 0.5), FUR, "body", 0.08, color2=FUR2)
    c.egg((0, 0.82, -0.42), (0.38, 0.38, 0.48), FUR, "body", 0.1, color2=FUR2)
    c.egg((0, 0.66, 0.0), (0.36, 0.26, 0.6), DARK, "body", 0.1)
    c.egg((0, 0.84, 0.74), (0.32, 0.31, 0.34), FUR, "head", 0.06, color2=FUR2)
    c.rod((0, 0.74, 0.92), (0, 0.64, 1.28), 0.2, 0.15, FUR2, "head", 0.05)
    c.egg((0, 0.64, 1.33), (0.155, 0.13, 0.05), "#c98aa0", "head", 0.012)
    for s in (-1, 1):
        c.egg((0.055 * s, 0.645, 1.375), (0.03, 0.042, 0.02), "#2a1622", "head", 0.004)
        c.rod((0.2 * s, 1.08, 0.7), (0.34 * s, 1.36, 0.62), 0.1, 0.02, FUR, "head", 0.02, flat=0.6)
        c.rod((0.05 * s, 1.0, 1.02), (0.28 * s, 1.06, 0.88), 0.05, 0.04, DARK, "head", 0.015)
        c.egg((0.18 * s, 0.93, 0.98), (0.075, 0.06, 0.05), "#2a1622", "head", 0.006)
        eyes.egg((0.185 * s, 0.925, 1.015), (0.048, 0.038, 0.024), GLOW, "head", 0.001)
    c.rod((-0.13, 0.52, 1.14), (0.13, 0.52, 1.14), 0.05, 0.05, "#3a2030", "jaw", 0.02)
    c.rod((0, 0.54, 0.86), (0, 0.51, 1.16), 0.13, 0.1, FUR, "jaw", 0.03)
    # Snow on the back, brambles that come through the hide.
    c.egg((0, 1.31, 0.18), (0.26, 0.09, 0.4), SNOW, "body", 0.03)
    c.egg((0, 1.13, -0.46), (0.22, 0.08, 0.32), SNOW, "body", 0.03)
    for i in range(6):
        s, z = (1 if i % 2 else -1), 0.42 - 0.2 * i
        spike(c, (0.4 * s, 0.98, z), (0.9 * s, 0.35, -0.2), 0.22, "body", 0.05)
    c.egg((0.3, 1.2, -0.12), (0.12, 0.09, 0.12), ROSE, "body", 0.01)
    c.rod((0, 0.98, -0.84), (0.05, 1.08, -1.02), 0.035, 0.03, VINE, "tail", 0.01)
    c.rod((0.05, 1.08, -1.02), (-0.02, 0.94, -1.14), 0.03, 0.045, DARK, "tail", 0.01)
    bones = dict(root=(None, (0, 0, 0), (0, 0.2, 0)), body=("root", (0, 0.75, -0.1), (0, 1.25, -0.1)), head=("body", (0, 0.88, 0.55), (0, 0.8, 1.0)), jaw=("head", (0, 0.6, 0.84), (0, 0.52, 1.18)), tail=("body", (0, 0.98, -0.84), (0.05, 1.08, -1.02)))
    for n, x, z in (("FL", -0.27, 0.36), ("FR", 0.27, 0.36), ("BL", -0.25, -0.58), ("BR", 0.25, -0.58)):
        c.rod((x, 0.68, z), (x * 1.06, 0.36, z + 0.03), 0.16, 0.1, FUR, "leg" + n, 0.05)
        c.rod((x * 1.06, 0.36, z + 0.03), (x * 1.06, 0.1, z), 0.085, 0.075, DARK, "shin" + n, 0.03)
        c.egg((x * 1.06, 0.055, z + 0.03), (0.095, 0.06, 0.11), "#3b3148", "shin" + n, 0.015)
        bones["leg" + n] = ("body", (x, 0.68, z), (x * 1.06, 0.36, z + 0.03))
        bones["shin" + n] = ("leg" + n, (x * 1.06, 0.36, z + 0.03), (x * 1.06, 0.06, z))
    # Ice, clear and sharp: tusks, the comb.
    f, g = Forge(4), Forge(5)
    for i, (z, h, l) in enumerate(((0.5, 0.34, 16), (0.26, 0.5, 4), (0.0, 0.44, -8), (-0.26, 0.34, -16), (-0.52, 0.26, -24))):
        y = 1.28 if z > -0.1 else 1.12
        f.lathe((0.03 * (-1) ** i, y, z), [(0.13, 0), (0.15, h * 0.35), (0, h)], ICE2, 5, (l, 30 * i, 6 * (-1) ** i), ICE, smooth=False)
        for s in (-1, 1):
            f.lathe((0.17 * s, y - 0.05, z + 0.1), [(0.08, 0), (0.08, h * 0.25), (0, h * 0.62)], ICE2, 4, (l, 20 * i, -24 * s), ICE, smooth=False)
    for s in (-1, 1):
        g.pipe([(0.13 * s, 0.55, 1.12), (0.27 * s, 0.56, 1.26), (0.32 * s, 0.72, 1.4), (0.27 * s, 0.92, 1.46)], [0.065, 0.07, 0.05, 0.01], ICE2, 6, ICE, shine=True)
    # The comb is a part of its own: it is what breaks off under heavy blows.
    comb = [only(o, "body") for o in f.bake("shield", reach=0.1)]; ice = [only(o, "head") for o in g.bake("tusks", reach=0.1)]
    arm = skeleton("m4-boar", bones)
    dress(arm, [weld([bake(c, "boar", 0.021, 1080, crisp=True, shade=0.5, noise=0.05), bake(eyes, "eyes", 0.01, 60, glow=True)] + ice)] + comb)

    def head(nod=0, side=0, tilt=0, jaw=0):
        return T(head=(nod, side, tilt), jaw=(jaw, 0, 0))

    def legs(**k):
        """For FL, FR, BL, BR: (forward, bent)."""
        r = {}
        for n in ("FL", "FR", "BL", "BR"):
            a, b = k.get(n, (0, 0))
            r.update(T(**{"leg" + n: (-a, 0, 0), "shin" + n: (b, 0, 0)}))
        return r

    def step(k, swing, lift, off):
        return legs(**{n: (swing * sin(k + o), lift * max(0, cos(k + o))) for n, o in zip(("FL", "FR", "BL", "BR"), off)})
    stand = join(at(), head(), legs())
    loop(arm, "idle", 2.4, lambda k: join(at(0.012 * sin(k), 0, (1.5 * sin(k), 0, 0)), head(4 + 5 * sin(k), 12 * sin(k), 0, 5 + 5 * sin(2 * k)), legs(), T(tail=(0, 26 * sin(2 * k), 0))), 12)
    loop(arm, "walk", 0.9, lambda k: join(at(0.02 * abs(cos(k)), 0, (2, 0, 4 * sin(k))), head(8 + 4 * sin(2 * k), 0, -4 * sin(k), 6), step(k, 26, 34, (0, pi, pi, 0)), T(tail=(0, 20 * sin(k), 0))), 12)
    loop(arm, "run", 0.46, lambda k: join(at(0.07 * abs(cos(k / 1)), 0, (6 * sin(k), 0, 0)), head(2 - 8 * sin(k), 0, 0, 10), step(k, 44, 50, (0, 0.6, pi, pi + 0.6)), T(tail=(-30, 0, 0))), 12)
    moved(arm, "notice", [(0, stand), (0.14, join(at(-0.06, -0.05, (6, 0, 0)), head(18, 0, 0, 0), legs(FL=(10, 16), FR=(10, 16)))), (0.34, join(at(0.08, -0.06, (-15, 0, 0)), head(-26, 0, 8, 30), legs(FL=(34, 30), FR=(14, 8), BL=(14, 10), BR=(14, 10)), T(tail=(-40, 0, 0)))), (0.55, stand)])
    # The warning: it goes down in front, sweeps the snow with one foot, twice; then the head lies low, tusks ahead.
    low = join(at(-0.1, -0.16, (13, 0, 0)), head(16, 0, 0, 12), legs(FL=(34, 44), FR=(26, 40), BL=(-12, 6), BR=(-12, 6)), T(tail=(-50, 0, 0)))
    scrape = lambda a, b, r: join(low, at(-0.1, -0.17, (12, 0, r)), legs(FL=(34, 44), FR=(a, b), BL=(-12, 6), BR=(-12, 6)), head(16, 0, -r * 1.5, 16))  # noqa: E731
    run0 = lambda k: join(at(-0.04 + 0.06 * abs(cos(k)), 0.05, (9 + 5 * sin(k), 0, 0)), head(20 - 5 * sin(k), 0, 0, 14), step(k, 54, 56, (0, 0.5, pi, pi + 0.5)), T(tail=(-46, 0, 0)))  # noqa: E731
    moved(arm, "wind-charge", [(0, stand), (0.18, low), (0.32, scrape(58, 30, 3)), (0.44, scrape(-20, 60, -3)), (0.58, scrape(58, 30, 3)), (0.7, scrape(-20, 60, -3)), (0.86, join(low, at(-0.16, -0.26, (15, 0, 0)), head(20, 0, 0, 22))), (1.0, run0(0))])
    loop(arm, "charge", 0.36, run0, 12)
    down = join(at(-0.2, 0.06, (10, 0, 5)), head(10, 0, 12, 24), legs(FL=(40, 66), FR=(30, 60), BL=(24, 34), BR=(20, 30)))
    moved(arm, "rest", [(0, run0(0)), (0.12, join(at(0.05, -0.1, (-12, 0, 0)), head(-20, 0, 0, 20), legs(FL=(48, 10), FR=(44, 10), BL=(30, 20), BR=(30, 20)))), (0.36, down), (0.7, join(down, at(-0.17, 0.05, (8, 0, 4)), head(16, 0, 10, 14))), (1.05, down), (1.4, stand)])
    moved(arm, "hit", [(0, join(at(0.02, -0.16, (-10, 0, 9)), head(-24, 22, 14, 34), legs(FL=(-16, 10), FR=(20, 30)))), (0.2, join(at(0.01, -0.08, (-5, 0, 5)), head(-12, 10, 7, 18), legs(FL=(-8, 5), FR=(10, 15)))), (0.45, stand)])
    loop(arm, "dazed", 1.8, lambda k: join(at(-0.24, 0, (4 * sin(k), 0, 8 * cos(k))), head(14 + 8 * sin(k), 18 * cos(k), 12 * sin(k), 22), legs(FL=(46, 78), FR=(40, 74), BL=(34, 60), BR=(30, 56))), 12)
    return arm, [("idle", 0.4, 40), ("walk", 0.2, 80), ("run", 0.1, 80), ("notice", 0.33, 40), ("wind-charge", 0.32, 60), ("wind-charge", 0.44, 60), ("wind-charge", 0.86, 80), ("charge", 0.1, 80), ("rest", 0.4, 50), ("hit", 0, 60), ("dazed", 0.3, 30), ("idle", 0.4, 0)], 3.0, 0.8


def owl():
    """Folded from letters nobody has read: a round face, stamps for eyes, wings of envelopes with a coloured edge."""
    c, eyes = Clay(), Clay()
    lilac, line, teal, coral = "#d9d2e4", "#a59ab8", "#3f8fa3", "#e2725a"
    c.egg((0, 0.62, 0), (0.33, 0.42, 0.29), PAPER, "body", 0.05, color2="#fbf5e6")
    c.egg((0, 1.12, 0.05), (0.33, 0.26, 0.27), PAPER, "head", 0.05)
    # Three envelopes lie on the breast like feathers, the middle one still sealed.
    f = Forge(6)
    for x, y, r, k in ((-0.13, 0.76, 12, lilac), (0.13, 0.74, -14, "#efe2c4"), (0.0, 0.56, 3, "#fffaf0")):
        z = 0.285 - 0.9 * x * x
        f.block((x, y, z), (0.25, 0.18, 0.03), k, 0, (12, x * 150, r))
        f.plate((x, y + 0.02, z + 0.02), [(-0.12, 0.07), (0.12, 0.07), (0, -0.045)], 0.014, "#c9bfd8" if k == lilac else "#e2cfa8", 0, (12, x * 150, r))
    f.lathe((0.0, 0.545, 0.318), [(0.032, 0), (0.032, 0.02)], "#d9482b", 7, (78, 0, 0), smooth=False)
    for s in (-1, 1):
        # Stamps round the eyes, corners of envelopes for ears.
        c.box((0.135 * s, 1.14, 0.28), (0.13, 0.125, 0.02), lilac, "head", 0.006, 0.014, turn(0, 16 * s, 8 * s))
        c.egg((0.135 * s, 1.13, 0.302), (0.09, 0.09, 0.022), teal, "head", 0.003, turn(0, 16 * s, 0))
        eyes.egg((0.135 * s, 1.125, 0.322), (0.06, 0.06, 0.02), GLOW, "head", 0.001)
        c.rod((0.02 * s, 1.21, 0.33), (0.27 * s, 1.31, 0.22), 0.036, 0.03, DARK, "head", 0.008)
        c.rod((0.18 * s, 1.3, 0.05), (0.3 * s, 1.55, 0.0), 0.11, 0.012, PAPER, "head", 0.02, flat=0.4, color2=coral)
    c.rod((0, 1.08, 0.32), (0, 0.99, 0.39), 0.045, 0.012, "#e8904e", "mouth", 0.006)
    for i in range(5):
        a = -1.2 + 0.6 * i
        spike(c, (0.24 * sin(a), 1.3, -0.1 * cos(a)), (0.6 * sin(a), 0.7, -0.5), 0.15, "head", 0.035)
    c.box((0, 0.36, -0.36), (0.17, 0.02, 0.2), lilac, "tail", 0.02, 0.012, turn(-28))
    c.box((0, 0.29, -0.5), (0.18, 0.018, 0.045), coral, "tail", 0.006, 0.012, turn(-28))
    bones = dict(root=(None, (0, 0, 0), (0, 0.2, 0)), body=("root", (0, 0.6, 0), (0, 0.98, 0)), head=("body", (0, 0.98, 0.02), (0, 1.35, 0.02)), mouth=("head", (0, 1.05, 0.36), (0, 1.05, 0.6)), tail=("body", (0, 0.42, -0.24), (0, 0.28, -0.55)))
    for n, s in (("L", -1), ("R", 1)):
        c.box((0.52 * s, 0.84, -0.04), (0.28, 0.026, 0.21), lilac, "wing" + n, 0.02, 0.018)
        c.box((0.52 * s, 0.838, -0.27), (0.27, 0.018, 0.05), teal, "wing" + n, 0.006, 0.012)
        c.box((0.95 * s, 0.845, -0.07), (0.2, 0.024, 0.17), PAPER, "hand" + n, 0.02, 0.016, turn(0, 8 * s, 0))
        for i in range(4):
            a = math.radians(6 + 26 * i)
            x = (1.08 - 0.12 * i) * s
            p, q = (x, 0.845, -0.12), (x + 0.5 * cos(a) * s, 0.84, -0.12 - 0.5 * sin(a))
            m = tuple(p[k] * 0.3 + q[k] * 0.7 for k in range(3))
            c.rod(p, m, 0.085, 0.092, "#fffaf0" if i % 2 else lilac, "hand" + n, 0.006, flat=0.28)
            c.rod(m, q, 0.092, 0.035, coral if i % 2 else teal, "hand" + n, 0.004, flat=0.28)
        bones["wing" + n] = ("body", (0.24 * s, 0.84, -0.03), (0.78 * s, 0.84, -0.04))
        bones["hand" + n] = ("wing" + n, (0.78 * s, 0.84, -0.04), (1.35 * s, 0.84, -0.1))
        c.rod((0.13 * s, 0.26, 0.02), (0.14 * s, 0.06, 0.04), 0.05, 0.035, VINE, "leg" + n, 0.02)
        for k in (-0.6, 0.0, 0.6):
            c.rod((0.14 * s, 0.04, 0.04), (0.14 * s + 0.16 * sin(k), 0.03, 0.04 + 0.16 * cos(k)), 0.03, 0.012, DARK, "leg" + n, 0.015)
        bones["leg" + n] = ("body", (0.13 * s, 0.3, 0.02), (0.14 * s, 0.05, 0.04))
    arm = skeleton("m4-owl", bones)
    dress(arm, [weld([bake(c, "owl", 0.015, 1320, crisp=True, shade=0.45, noise=0.02), bake(eyes, "eyes", 0.01, 70, glow=True)] + [only(o, "body") for o in f.bake("mail", reach=0.1)])])

    def body(y=0, z=0, turned=(0, 0, 0)):
        return dict(body=dict(move=(0, y, z), turn=turned))

    def wings(up=0, fold=0, sweep=0, tip=0):
        r = {}
        for n, s in (("L", -1), ("R", 1)):
            r["wing" + n] = dict(turn=[(0, s * (sweep + 66 * fold), 0), (0, 0, s * (up - 72 * fold)), (6 * fold, 0, 0)], size=(1 - 0.15 * fold, 1, 1))
            r["hand" + n] = dict(turn=[(0, s * (sweep * 0.4 + 10 * fold), 0), (0, 0, s * tip)], size=(1 - 0.5 * fold, 1, 1))
        return r

    def head(nod=0, side=0, tilt=0, mouth=1.0):
        return dict(head=dict(turn=(nod, side, tilt)), mouth=dict(size=(mouth, mouth, mouth)))

    def feet(a=0, b=None):
        return T(legL=(a, 0, 0), legR=(a if b is None else b, 0, 0))
    stand = join(body(), wings(0, 1), head(), feet())
    loop(arm, "idle", 3.2, lambda k: join(body(0.01 * sin(2 * k), 0, (0, 0, 0)), wings(2 * sin(k), 1), head(0, 58 * sin(k) * abs(sin(k)), 14 * sin(2 * k)), feet()), 16)
    fly = lambda k: join(body(-0.06 * sin(k), 0, (16, 0, 0)), wings(32 * sin(k) + 8, 0, 4, 24 * sin(k - 0.9)), head(-16 + 3 * sin(k)), feet(60), T(tail=(8 * sin(k), 0, 0)))  # noqa: E731
    loop(arm, "fly", 0.9, fly, 14)
    loop(arm, "walk", 0.6, lambda k: join(body(0.025 * abs(cos(k)), 0, (0, 8 * sin(k), 9 * sin(k))), wings(4, 1), head(0, -8 * sin(k), -9 * sin(k)), feet(24 * sin(k), -24 * sin(k))), 12)
    moved(arm, "notice", [(0, fly(0)), (0.2, join(body(0.08, -0.05, (-14, 0, 0)), wings(58, 0, 0, 22), head(-6, 0, 26), feet(20))), (0.36, join(body(0.06, -0.04, (-10, 0, 0)), wings(48, 0, 0, 16), head(-2, 0, -20), feet(20))), (0.55, fly(0))])
    # Throwing: it stands up in the air, wings wide like a cross, the head drawn back; then everything snaps forward.
    drawn = join(body(0.14, -0.14, (-26, 0, 0)), wings(20, 0, -22, 14), head(-34, 0, 0, 1.6), feet(-10))
    moved(arm, "wind-throw", [(0, fly(0)), (0.4, drawn), (0.78, join(drawn, body(0.18, -0.2, (-32, 0, 0)), wings(26, 0, -28, 18))), (0.9, join(drawn, body(0.17, -0.18, (-30, 0, 0)), head(-34, 0, 0, 1.9)))])
    spit = join(body(-0.02, 0.18, (32, 0, 0)), wings(-14, 0, 46, -18), head(14, 0, 0, 2.2), feet(50))
    moved(arm, "throw", [(0, join(drawn, body(0.17, -0.18, (-30, 0, 0)), head(-34, 0, 0, 1.9))), (0.1, spit), (0.26, join(spit, body(-0.02, 0.13, (24, 0, 0)))), (0.5, fly(0))])
    # Diving: high up, folded narrow like a paper plane.
    high = join(body(0.24, -0.14, (-46, 0, 0)), wings(68, 0, -6, 20), head(36), feet(30))
    moved(arm, "wind-dive", [(0, fly(0)), (0.36, high), (0.7, join(high, body(0.3, -0.2, (-52, 0, 0)), wings(76, 0, -10, 24))), (0.8, join(high, body(0.29, -0.17, (-46, 0, 0))))])
    arrow = join(body(-0.06, 0.1, (62, 0, 0)), wings(10, 0, 58, -6), head(-44), feet(80), T(tail=(-20, 0, 0)))
    moved(arm, "dive", [(0, join(high, body(0.29, -0.17, (-46, 0, 0)))), (0.1, arrow), (0.4, join(arrow, body(-0.1, 0.12, (54, 0, 0)))), (0.5, join(arrow, body(-0.1, 0.1, (46, 0, 0))))])
    flat = join(body(-0.2, 0.06, (34, 0, 0)), wings(-12, 0, 30, -16), head(-10, 0, 20), feet(-30, -14))
    moved(arm, "rest", [(0, join(arrow, body(-0.1, 0.1, (46, 0, 0)))), (0.22, flat), (0.5, join(flat, head(-16, 30, 10))), (0.75, join(flat, head(-16, -30, -10))), (1.0, flat), (1.3, stand)])
    moved(arm, "hit", [(0, join(body(0.05, -0.16, (-34, 0, 16)), wings(50, 0, -20, 36), head(-20, 40, 20), feet(-16, 22))), (0.2, join(body(0.03, -0.07, (-14, 0, 8)), wings(18, 0.3, 0, 10), head(-10, 18, 8), feet(-8, 10))), (0.45, stand)])
    loop(arm, "dazed", 1.8, lambda k: join(body(-0.14, 0, (10 + 6 * sin(k), 0, 12 * cos(k))), wings(-24 + 5 * sin(k), 0.25, 20, -14), head(12 * sin(k), 0, 24 * cos(k)), feet(-20, -12)), 12)
    return arm, [("idle", 0.5, 30), ("fly", 0.22, 30), ("fly", 0.68, 40), ("walk", 0.15, 60), ("notice", 0.2, 20), ("wind-throw", 0.8, 30), ("throw", 0.1, 50), ("wind-dive", 0.75, 50), ("dive", 0.2, 60), ("rest", 0.5, 40), ("hit", 0, 60), ("dazed", 0.3, 20)], 3.0, 0.85


def page():
    """A folded page with a thorn at its tip; it flies along +z and turns round z."""
    f = Forge(3)
    for s in (-1, 1):
        f.plate((0.0, 0, 0), [(0, 0.34), (0.2 * s, -0.24), (0, -0.16)], 0.022, "#fffaf0", 0, (90, 0, 16 * s), "#d9d2e4")
    f.plate((0, -0.05, 0), [(0, 0.3), (0.028, -0.18), (-0.028, -0.18)], 0.09, PAPER, 0, (90, 0, 0))
    f.lathe((0, 0, 0.3), [(0.035, 0), (0, 0.2)], "#d78aa8", 5, (90, 0, 0), smooth=False)
    f.lathe((0, 0.03, -0.06), [(0.045, -0.01), (0.045, 0.02)], "#d9482b", 7, smooth=False)
    f.bake("page", reach=0.1)
    return None, [], 1.1, 0


if __name__ == "__main__":
    produce({"m4-boar": boar, "m4-owl": owl, "m4-page": page})
