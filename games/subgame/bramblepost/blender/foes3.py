"""The foes of region 3: the crab that lives in a mailbox, and the gull that steals letters.

    Blender -b --factory-startup -P foes3.py -- [m3-crab m3-gull] [--look folder]
"""

import math
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.join(here, "..", "..", "art-tool", "blender")]
from foes import DARK, GLOW, PAPER, SPIKE, T, cos, join, loop, moved, pi, sin, spike  # noqa: E402
from forge import Forge  # noqa: E402
from produce import produce  # noqa: E402
from sculpt import Clay, bake, dress, skeleton, turn, weld  # noqa: E402

CORAL, CORAL2, PALE = "#c9604e", "#e08a68", "#f0c0a0"
BOX, BOX2, RUST = "#4f9a8c", "#3b7d74", "#a8683c"


def only(ob, bone):
    ob.vertex_groups.new(name=bone).add(list(range(len(ob.data.vertices))), 1, "REPLACE")
    return ob


def hermit():
    """The sea took a row of old green mailboxes; this crab took one of them. The lid is its shield."""
    c, eyes, f, g = Clay(), Clay(), Forge(5), Forge(6)
    c.egg((0, 0.56, 0.35), (0.42, 0.3, 0.42), CORAL, "body", 0.06, color2=CORAL2)
    c.egg((0, 0.6, 0.0), (0.36, 0.26, 0.4), PALE, "body", 0.06)
    c.box((0.0, 0.5, 0.76), (0.13, 0.025, 0.04), "#4a1f22", "body", 0.012, 0.02)
    for s in (-1, 1):
        c.rod((0.13 * s, 0.75, 0.55), (0.19 * s, 1.0, 0.72), 0.05, 0.042, CORAL, "body", 0.02)
        c.egg((0.2 * s, 1.05, 0.74), (0.095, 0.095, 0.085), CORAL, "body", 0.015)
        eyes.egg((0.2 * s, 1.05, 0.808), (0.06, 0.055, 0.03), GLOW, "body", 0.001)
        c.rod((0.1 * s, 1.09, 0.81), (0.3 * s, 1.16, 0.76), 0.034, 0.03, DARK, "body", 0.01)
        c.rod((0.07 * s, 0.7, 0.72), (0.4 * s, 1.12, 1.15), 0.018, 0.008, CORAL2, "body", 0.01)
    # Brambles have grown through the lock: this is what makes it angry.
    for i in range(4):
        a = -1.0 + 0.66 * i
        spike(c, (0.3 * sin(a), 0.78, 0.3), (0.7 * sin(a), 0.75, 0.2), 0.18, "body", 0.045)
    bones = dict(root=(None, (0, 0, 0), (0, 0.2, 0)), core=("root", (0, 0.45, 0), (0, 0.9, 0)), box=("core", (0, 0.5, -0.3), (0, 1.0, -0.3)), body=("core", (0, 0.55, 0.1), (0, 0.55, 0.6)), lid=("box", (0, 1.62, 0.52), (0, 1.0, 0.6)))
    for n, s in (("L", -1), ("R", 1)):
        for k, z in enumerate((0.55, 0.2, -0.15)):
            leg = f"leg{n}{k}"
            p = [(0.32 * s, 0.46, z), (0.82 * s, 0.68 - 0.05 * k, z * 1.3 + 0.05), (1.08 * s, 0.02, z * 1.6 + 0.02)]
            c.rod(p[0], p[1], 0.09, 0.075, CORAL, leg, 0.03)
            c.rod(p[1], p[2], 0.08, 0.022, CORAL2, leg, 0.02)
            bones[leg] = ("core", p[0], p[1])
        # The right pincer (in the file at +x) is much bigger: it is the one that sweeps.
        k = 1.35 if s > 0 else 0.95
        p = [(0.34 * s, 0.6, 0.62), (0.74 * s, 0.72, 0.86), (0.62 * s, 0.68, 1.12)]
        c.rod(p[0], p[1], 0.1, 0.085, CORAL, "arm" + n, 0.03)
        c.rod(p[1], p[2], 0.085, 0.11 * k, CORAL, "arm" + n, 0.03)
        c.egg((0.6 * s, 0.7, 1.12 + 0.2 * k), (0.2 * k, 0.17 * k, 0.26 * k), CORAL, "claw" + n, 0.03, color2=CORAL2)
        c.rod((0.52 * s, 0.7, 1.12 + 0.36 * k), (0.56 * s, 0.72, 1.12 + 0.76 * k), 0.1 * k, 0.03, PALE, "claw" + n, 0.02)
        c.rod((0.72 * s, 0.7, 1.12 + 0.32 * k), (0.68 * s, 0.7, 1.12 + 0.68 * k), 0.075 * k, 0.025, PALE, "jaw" + n, 0.02)
        bones["arm" + n] = ("body", p[0], p[1])
        bones["claw" + n] = ("arm" + n, p[2], (0.56 * s, 0.7, 1.12 + 0.7 * k))
        bones["jaw" + n] = ("claw" + n, (0.72 * s, 0.7, 1.12 + 0.3 * k), (0.68 * s, 0.7, 1.12 + 0.68 * k))
    # The box: five plates and a round top, open to the front, a slot in its lid.
    W, H0, H1, Z0, Z1 = 0.66, 0.36, 1.2, -1.15, 0.5
    f.block((0, H0, (Z0 + Z1) / 2), (2 * W, 0.1, Z1 - Z0), BOX2, 0)
    for s in (-1, 1):
        f.block((W * s, (H0 + H1) / 2, (Z0 + Z1) / 2), (0.1, H1 - H0, Z1 - Z0), BOX, 0, color2=BOX2)
    for i in range(6):
        a0, a1 = pi * i / 6, pi * (i + 1) / 6
        x, y = W * (cos(a0) + cos(a1)) / 2, H1 + 0.6 * (sin(a0) + sin(a1)) / 2
        l = math.hypot(W * (cos(a0) - cos(a1)), 0.6 * (sin(a0) - sin(a1)))
        f.block((x, y, (Z0 + Z1) / 2), (l + 0.06, 0.1, Z1 - Z0), BOX, 0, (0, 0, -math.degrees(math.atan2(0.6 * (sin(a0) - sin(a1)), W * (cos(a1) - cos(a0)) * -1)) * -1), vary=0.03)
    dome = [(-W, H0)] + [(W * cos(pi * i / 6) * -1, H1 + 0.6 * sin(pi * i / 6)) for i in range(7)] + [(W, H0)]
    f.plate((0, 0, Z0), dome, 0.1, BOX2, 0)
    for z in (-0.95, 0.42):  # iron bands with rust, a tuft of weed, barnacles
        f.pipe([(-W - 0.05, H0, z), (-W - 0.05, H1, z)] + [(-(W + 0.05) * cos(pi * i / 6), H1 + 0.65 * sin(pi * i / 6), z) for i in range(1, 6)] + [(W + 0.05, H1, z), (W + 0.05, H0, z)], 0.05, RUST, 4)
    for i in range(7):
        f.lathe((0.7 * (1 if i % 2 else -1), 0.55 + 0.12 * i, -0.8 + 0.2 * ((i * 3) % 5)), [(0.085, 0), (0.04, 0.08)], "#f0e6d0", 5, (0, 0, -90 if i % 2 else 90), smooth=False)
    for i in range(4):
        f.plate((0.15 * i - 0.3, 1.78 - 0.1 * abs(i - 1.5), -0.5 + 0.1 * i), [(-0.07, 0), (0.07, 0), (0.09, 0.2), (0, 0.42), (-0.08, 0.24)], 0.03, "#6b7a34", 0, (-20 + 14 * i, 40 * i, 22 * (i - 1.5)))
    box = [only(o, "box") for o in f.bake("box", reach=0.4)]
    g.plate((0, 0, 0.57), [(x * 0.98, y) for x, y in dome], 0.1, BOX, 0.02, color2=BOX2)
    g.block((0, 1.28, 0.63), (0.78, 0.13, 0.05), "#1f3a3a", 0)
    g.block((0, 1.39, 0.66), (0.86, 0.07, 0.12), RUST, 0.01)
    g.block((0, 0.92, 0.64), (0.56, 0.34, 0.04), PAPER, 0)
    g.plate((0, 0.95, 0.67), [(-0.26, 0.13), (0.26, 0.13), (0, -0.06)], 0.02, "#d9c9a4", 0)
    shield = only(g.bake("shield", reach=0.12)[0], "lid")
    ob = weld([bake(c, "crab", 0.02, 950, crisp=True, shade=0.45, noise=0.05), bake(eyes, "eyes", 0.012, 80, glow=True)] + box)
    arm = skeleton("m3-crab", bones)
    dress(arm, [ob, shield])

    def core(y=0, z=0, turned=(0, 0, 0)):
        return dict(core=dict(move=(0, y, z), turn=turned))

    def crab(out=0, lid=74, up=(0, 0), side=(0, 0), open=(8, 8), bend=(20, 20), nod=0):
        """`out` moves the crab out of its box, `lid` opens it: 0 is shut."""
        r = dict(body=dict(move=(0, 0, out), turn=(nod, 0, 0)), lid=dict(turn=(-lid, 0, 0)))
        for i, (n, s) in enumerate((("L", -1), ("R", 1))):
            r.update(T(**{"arm" + n: [(-up[i], 0, 0), (0, s * side[i], 0)], "claw" + n: (-bend[i], 0, 0), "jaw" + n: (0, s * open[i], 0)}))
        return r

    def legs(k=0, swing=0, lift=0, squat=0, fold=0):
        r = {}
        for n, s in (("L", -1), ("R", 1)):
            for j in range(3):
                q = k + (pi if (j + (s > 0)) % 2 else 0)
                r[f"leg{n}{j}"] = dict(turn=[(0, 0, s * (lift * max(0, cos(q)) + squat)), (0, s * swing * sin(q), 0)], size=(1 - fold,) * 3)
        return r
    loop(arm, "idle", 2.4, lambda k: join(core(0.025 * sin(k), 0, (2 * sin(k), 3 * cos(k), 0)), crab(0.03 * sin(k), 74 + 5 * sin(k), (3 * sin(k), -4 * sin(k)), (2, 2), (12 + 10 * sin(k), 10 - 8 * sin(k))), legs(squat=2 * sin(k))))
    loop(arm, "walk", 0.62, lambda k: join(core(0.04 * abs(cos(k)), 0, (2, 4 * sin(k), 7 * sin(k))), crab(0.02, 70 + 10 * sin(2 * k), (7 * sin(k), -7 * sin(k)), (4, 4)), legs(k, 28, 26)), 12)
    shut = join(core(-0.36, 0, (0, 0, 0)), crab(-0.6, 0), legs(squat=30, fold=0.55), {b: dict(size=(0.3, 0.3, 0.3)) for b in ("armL", "armR")})
    loop(arm, "hide", 1.6, lambda k: join(shut, core(-0.36, 0, (0, 0, 3 * sin(k) * max(0, sin(2 * k)))), dict(lid=dict(turn=(-5 * max(0, sin(2 * k)) ** 2, 0, 0)))), 16)
    stand = join(core(), crab(), legs())
    moved(arm, "notice", [(0, stand), (0.12, join(core(-0.1, -0.04), crab(-0.2, 30, (-6, -6)), legs(squat=8))), (0.3, join(core(0.16, 0, (-12, 0, 0)), crab(0.12, 112, (60, 60), (30, 30), (44, 44), (40, 40)), legs(squat=-10))), (0.55, stand)])
    back = join(core(-0.05, -0.08, (0, 46, 8)), crab(0.06, 96, (0, 30), (0, 72), (10, 52), (20, 30)), legs(squat=7))
    moved(arm, "wind-sweep", [(0, stand), (0.4, back), (0.75, join(back, core(-0.09, -0.12, (0, 56, 12)))), (0.85, join(back, core(-0.08, -0.1, (2, 52, 10))))])
    moved(arm, "sweep", [(0, join(back, core(-0.08, -0.1, (2, 52, 10)))), (0.12, join(core(-0.08, 0.12, (6, -8, -6)), crab(0.16, 70, (4, 8), (0, 10), (20, 4), (10, 6)), legs(squat=9))), (0.24, join(core(-0.06, 0.1, (4, -58, -4)), crab(0.14, 66, (10, 4), (24, -34), (20, 0), (20, 10)), legs(squat=7))), (0.5, join(core(-0.03, 0.04, (2, -42, 0)), crab(0.06, 72, (4, 2), (16, -20)), legs(squat=4)))])
    tired = join(core(-0.18, 0, (10, 0, 0)), crab(0.18, 58, (-14, -20), (10, 6), (24, 30), (4, 0), 12), legs(squat=17))
    moved(arm, "rest", [(0, join(core(-0.03, 0.04, (2, -42, 0)), crab(0.06, 72, (4, 2), (16, -20)), legs(squat=4))), (0.3, tired), (0.7, join(tired, core(-0.13, 0, (6, 3, 0)))), (1.0, tired), (1.3, stand)])
    moved(arm, "hit", [(0, join(core(-0.05, -0.16, (-14, 0, -8)), crab(-0.2, 100, (30, -10), (40, 30), (40, 40)), legs(squat=10))), (0.2, join(core(-0.03, -0.07, (-6, 0, -4)), crab(-0.1, 86, (14, -4), (20, 14)), legs(squat=5))), (0.45, stand)])
    loop(arm, "dazed", 1.8, lambda k: join(core(-0.22, 0, (8 + 5 * sin(k), 0, 9 * cos(k))), crab(0.22, 60 + 8 * cos(k), (-18, -22), (24, 20), (34, 34), (0, 0), 10 * sin(k)), legs(squat=21)), 12)
    return arm, [("idle", 0, 30), ("walk", 0.15, 60), ("hide", 0.0, 30), ("notice", 0.3, 30), ("wind-sweep", 0.8, 330), ("sweep", 0.12, 330), ("sweep", 0.24, 330), ("rest", 0.4, 30), ("hit", 0, 60), ("dazed", 0.3, 20)], 3.6, 1.0


def gull():
    """A gull as big as a goat with a stolen satchel and a crown of thorns; its feathers are letters it has torn up."""
    c, eyes = Clay(), Clay()
    white, grey, black = "#f4efe4", "#93a3b4", "#33363f"
    c.egg((0, 0.78, -0.05), (0.27, 0.27, 0.42), white, "body", 0.06)
    c.egg((0, 0.9, -0.16), (0.24, 0.16, 0.36), grey, "body", 0.02)
    c.rod((0, 0.92, 0.22), (0, 1.14, 0.38), 0.16, 0.14, white, "neck", 0.05)
    c.egg((0, 1.22, 0.42), (0.19, 0.18, 0.2), white, "head", 0.04)
    c.rod((0, 1.2, 0.58), (0, 1.17, 0.84), 0.075, 0.045, "#f0a53a", "head", 0.01)
    c.rod((0, 1.17, 0.84), (0, 1.1, 0.88), 0.045, 0.015, "#e07a2e", "head", 0.01)
    c.rod((0, 1.12, 0.56), (0, 1.09, 0.78), 0.05, 0.025, "#d98a2c", "jaw", 0.005)
    for s in (-1, 1):
        c.egg((0.13 * s, 1.27, 0.53), (0.05, 0.05, 0.045), black, "head", 0.006)
        eyes.egg((0.145 * s, 1.27, 0.555), (0.035, 0.035, 0.03), GLOW, "head", 0.001)
        c.rod((0.06 * s, 1.33, 0.6), (0.2 * s, 1.35, 0.5), 0.032, 0.028, DARK, "head", 0.008)
    for i in range(5):
        a = -1.3 + 0.65 * i
        spike(c, (0.12 * sin(a), 1.36, 0.38 - 0.05 * cos(a)), (0.55 * sin(a), 0.9, -0.25), 0.18, "head", 0.04)
    c.box((0, 0.86, -0.56), (0.16, 0.025, 0.2), white, "tail", 0.02, 0.02, turn(8))
    c.box((0, 0.835, -0.72), (0.17, 0.022, 0.06), black, "tail", 0.01, 0.015, turn(8))
    # Satchel, open, with letters looking out.
    c.rod((-0.2, 1.02, 0.12), (0.24, 0.62, 0.12), 0.025, 0.025, "#7a4a2c", "body", 0.004)
    c.box((0.28, 0.62, 0.02), (0.06, 0.13, 0.17), "#8a5432", "body", 0.006, 0.02, turn(0, 0, 10))
    c.box((0.27, 0.78, 0.06), (0.012, 0.08, 0.1), PAPER, "body", 0.002, 0.005, turn(20, 0, 10))
    c.box((0.25, 0.76, -0.05), (0.012, 0.08, 0.09), "#e8d8b4", "body", 0.002, 0.005, turn(-14, 0, 10))
    bones = dict(root=(None, (0, 0, 0), (0, 0.2, 0)), body=("root", (0, 0.72, -0.05), (0, 0.72, 0.3)), neck=("body", (0, 0.92, 0.22), (0, 1.14, 0.38)), head=("neck", (0, 1.16, 0.4), (0, 1.2, 0.7)), jaw=("head", (0, 1.13, 0.54), (0, 1.09, 0.78)), tail=("body", (0, 0.86, -0.4), (0, 0.84, -0.75)))
    for n, s in (("L", -1), ("R", 1)):
        # Wings are made spread; two bones each and long feathers at the end.
        c.box((0.52 * s, 0.94, -0.06), (0.32, 0.032, 0.2), grey, "wing" + n, 0.04, 0.03)
        c.box((0.52 * s, 0.93, -0.3), (0.3, 0.018, 0.12), white, "wing" + n, 0.02, 0.015)
        c.box((1.08 * s, 0.95, -0.1), (0.3, 0.026, 0.16), grey, "hand" + n, 0.04, 0.024, turn(0, 10 * s, 0))
        for i in range(4):
            a = math.radians(8 + 24 * i)
            x, z = 1.22 * s, -0.16
            c.rod((x - 0.14 * i * s, 0.945, z), (x - 0.14 * i * s + 0.5 * cos(a) * s, 0.94, z - 0.5 * sin(a)), 0.055, 0.028, black if i < 2 else white, "hand" + n, 0.01, flat=1.0)
        bones["wing" + n] = ("body", (0.2 * s, 0.94, -0.05), (0.8 * s, 0.94, -0.05))
        bones["hand" + n] = ("wing" + n, (0.8 * s, 0.94, -0.05), (1.4 * s, 0.94, -0.12))
        c.rod((0.12 * s, 0.58, -0.02), (0.13 * s, 0.05, 0.0), 0.04, 0.03, "#e07a2e", "leg" + n, 0.02)
        for k in (-0.5, 0.1, 0.7):
            c.rod((0.13 * s, 0.03, 0.0), (0.13 * s + 0.17 * sin(k) * s, 0.02, 0.17 * cos(k)), 0.028, 0.02, "#e07a2e", "leg" + n, 0.02)
        bones["leg" + n] = ("body", (0.12 * s, 0.58, -0.02), (0.13 * s, 0.05, 0.0))
    arm = skeleton("m3-gull", bones)
    dress(arm, [weld([bake(c, "gull", 0.017, 1100, crisp=True, shade=0.45, noise=0.03), bake(eyes, "eyes", 0.008, 60, glow=True)])])

    def body(y=0, z=0, turned=(0, 0, 0)):
        return dict(body=dict(move=(0, y, z), turn=turned))

    def wings(up=0, fold=0, sweep=0, tip=0):
        """`up` lifts the wings, `fold` lays them to the body (1 is shut), `sweep` draws them back, `tip` bends the hand."""
        r = {}
        for n, s in (("L", -1), ("R", 1)):
            r["wing" + n] = dict(turn=[(0, s * (sweep + 80 * fold), 0), (0, 0, s * (up - 62 * fold)), (8 * fold, 0, 0)])
            r["hand" + n] = dict(turn=[(0, s * (sweep * 0.4 + 8 * fold), 0), (0, 0, s * tip)], size=(1 - 0.45 * fold, 1, 1))
        return r

    def head(nod=0, side=0, jaw=0, neck=0):
        return T(neck=(neck, side * 0.4, 0), head=(nod, side * 0.6, 0), jaw=(jaw, 0, 0))

    def feet(a=0, b=None):
        return T(legL=(a, 0, 0), legR=(a if b is None else b, 0, 0))
    stand = join(body(), wings(0, 1), head(), feet())
    loop(arm, "idle", 2.8, lambda k: join(body(0.012 * sin(2 * k), 0, (2 * sin(k), 0, 0)), wings(2 * sin(k), 1), head(-4 * sin(k), 26 * sin(k), 14 * max(0, sin(3 * k)) ** 4), feet(-2 * sin(k)), T(tail=(6 * sin(2 * k), 0, 0))), 16)
    fly = lambda k: join(body(-0.07 * sin(k), 0, (6, 0, 0)), wings(34 * sin(k) + 6, 0, 4, 26 * sin(k - 0.9)), head(-8 + 4 * sin(k), 0, 0, 6), feet(82), T(tail=(-6 + 5 * sin(k), 0, 0)))  # noqa: E731
    loop(arm, "fly", 0.8, fly, 14)
    loop(arm, "walk", 0.5, lambda k: join(body(0.02 * abs(cos(k)), 0, (3, 0, 7 * sin(k))), wings(3, 1), head(10 * sin(2 * k), 0, 0, -6 * sin(2 * k)), feet(26 * sin(k), -26 * sin(k))), 12)
    cry = join(body(0.05, 0, (-20, 0, 0)), wings(52, 0, 0, 20), head(-26, 0, 34, -10), feet(18))
    moved(arm, "notice", [(0, fly(0)), (0.18, cry), (0.34, join(cry, T(jaw=(24, 0, 0), head=(-18, 8, 0)))), (0.55, fly(0))])
    high = join(body(0.2, -0.16, (-52, 0, 0)), wings(66, 0, -6, 22), head(44, 0, 26, 24), feet(40))
    moved(arm, "wind-dive", [(0, fly(0)), (0.36, high), (0.7, join(high, body(0.27, -0.22, (-58, 0, 0)), wings(72, 0, -10, 26))), (0.8, join(high, body(0.26, -0.18, (-50, 0, 0))))])
    arrow = join(body(-0.1, 0.1, (44, 0, 0)), wings(16, 0.0, 52, -8), head(-24, 0, 0, -8), feet(86))
    moved(arm, "dive", [(0, join(high, body(0.26, -0.18, (-50, 0, 0)))), (0.1, arrow), (0.4, join(arrow, body(-0.14, 0.12, (38, 0, 0)))), (0.5, join(arrow, body(-0.12, 0.1, (30, 0, 0))))])
    down = join(body(-0.32, 0.08, (24, 0, 0)), wings(-14, 0.0, 40, -22), head(10, 0, 18, 26), feet(-30, -10))
    moved(arm, "rest", [(0, join(arrow, body(-0.12, 0.1, (30, 0, 0)))), (0.22, down), (0.5, join(down, head(-6, 24, 0, 14))), (0.75, join(down, head(-6, -24, 0, 14))), (1.0, down), (1.3, stand)])
    moved(arm, "hit", [(0, join(body(0.06, -0.16, (-34, 0, 16)), wings(58, 0, -20, 40), head(-22, 0, 36), feet(-20, 24))), (0.2, join(body(0.03, -0.07, (-14, 0, 8)), wings(20, 0.3, 0, 10), head(-10, 0, 18), feet(-8, 10))), (0.45, stand)])
    loop(arm, "dazed", 1.8, lambda k: join(body(-0.3, 0, (12 + 5 * sin(k), 0, 9 * cos(k))), wings(-18 + 5 * sin(k), 0, 26, -18), head(14 * sin(k), 20 * cos(k), 12, 12), feet(-34, -26)), 12)
    return arm, [("idle", 0.4, 40), ("fly", 0.2, 40), ("fly", 0.6, 40), ("walk", 0.1, 70), ("notice", 0.2, 30), ("wind-dive", 0.75, 60), ("dive", 0.2, 60), ("rest", 0.25, 40), ("hit", 0, 60), ("dazed", 0.3, 20)], 3.4, 0.9


if __name__ == "__main__":
    produce({"m3-crab": hermit, "m3-gull": gull})
