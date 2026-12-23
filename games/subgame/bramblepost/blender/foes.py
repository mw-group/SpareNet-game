"""What grows from letters nobody brought: the thornling and the stump, with bones and motions.

    Blender -b --factory-startup -P foes.py -- [thornling stump] [--look folder]
"""

import math
import os
import sys

import bpy

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "..", "art-tool", "blender"))
import sculpt as S  # noqa: E402
from sculpt import Clay, bake, dress, picture, save, skeleton, turn, weld  # noqa: E402

sin, cos, pi = math.sin, math.cos, math.pi
DARK, VINE, SPIKE, ROSE, GLOW, PAPER = "#4b2b40", "#84496a", "#d78aa8", "#e8508a", "#ffe36a", "#f6ead0"


def moved(arm, name, frames, loop=False):
    bones = [b.name for b in arm.data.bones]
    S.motion(arm, name, [(t, {**{b: {} for b in bones}, **p}) for t, p in frames], loop)


def loop(arm, name, long, pose, n=8):
    moved(arm, name, [(long * i / n, pose(2 * pi * i / n)) for i in range(n + 1)], True)


def T(**k):
    return {b: dict(turn=v) for b, v in k.items()}


def at(y=0, z=0, turn=(0, 0, 0), size=(1, 1, 1)):
    return dict(body=dict(move=(0, y, z), turn=turn, size=size))


def join(*poses):
    r = {}
    for p in poses:
        r.update(p)
    return r


def spike(c, a, d, long, bone, r=0.045):
    c.rod(a, tuple(a[i] + d[i] * long for i in range(3)), r, 0.008, SPIKE, bone, 0.008)


def thornling():
    """A seed on two roots: angry eyes, a crown of thorns, two whips for arms, and the corner of a letter on its back."""
    c, eyes = Clay(), Clay()
    c.egg((0, 0.5, 0), (0.3, 0.29, 0.28), VINE, "body", 0.05)
    c.egg((0, 0.38, 0.0), (0.27, 0.2, 0.25), DARK, "body", 0.08)
    c.egg((0, 0.66, -0.03), (0.24, 0.16, 0.22), DARK, "body", 0.06)
    for i in range(7):
        a = i * 0.9 + 0.45
        spike(c, (0.17 * sin(a), 0.72, 0.16 * cos(a) - 0.03), (0.5 * sin(a), 0.86, 0.5 * cos(a)), 0.24, "body", 0.05)
    c.rod((0, 0.76, -0.03), (0.05, 0.95, -0.1), 0.05, 0.02, "#5f9a3e", "body", 0.02)
    for s in (-1, 1):
        c.egg((0.1 * s, 0.97, -0.12), (0.1, 0.022, 0.06), "#7fbf4c", "body", 0.01, turn(0, 30 * s, 24 * s))
    # The brow makes the look: dark, falling to the middle.
    for s in (-1, 1):
        c.rod((0.04 * s, 0.565, 0.275), (0.19 * s, 0.64, 0.215), 0.034, 0.03, DARK, "body", 0.01)
        c.egg((0.1 * s, 0.52, 0.235), (0.062, 0.055, 0.03), "#2a1622", "body", 0.006)
        eyes.egg((0.1 * s, 0.515, 0.262), (0.04, 0.036, 0.016), GLOW, "body", 0.001)
    c.rod((-0.08, 0.395, 0.255), (0.08, 0.395, 0.255), 0.017, 0.017, "#2a1622", "body", 0.004)
    c.box((0.03, 0.52, -0.27), (0.13, 0.09, 0.014), PAPER, "body", 0.003, 0.006, turn(-12, 0, 18))
    c.egg((0.03, 0.52, -0.288), (0.026, 0.026, 0.01), "#d9482b", "body", 0.001)
    bones = dict(root=(None, (0, 0, 0), (0, 0.15, 0)), body=("root", (0, 0.32, 0), (0, 0.7, 0)))
    for n, s in (("L", -1), ("R", 1)):
        c.rod((0.12 * s, 0.34, 0), (0.17 * s, 0.17, 0.03), 0.07, 0.05, DARK, "leg" + n, 0.03)
        c.rod((0.17 * s, 0.17, 0.03), (0.16 * s, 0.05, 0.0), 0.05, 0.055, DARK, "foot" + n, 0.02)
        for k in (-0.4, 0.3, 1.0):
            c.rod((0.16 * s, 0.04, 0.02), (0.16 * s + 0.13 * sin(k) * s, 0.025, 0.02 + 0.14 * cos(k)), 0.035, 0.016, VINE, "foot" + n, 0.015)
        p = [(0.26 * s, 0.5, 0.02), (0.44 * s, 0.56, 0.05), (0.56 * s, 0.42, 0.16), (0.56 * s, 0.28, 0.32)]
        c.rod(p[0], p[1], 0.05, 0.045, DARK, "arm" + n, 0.02)
        c.rod(p[1], p[2], 0.045, 0.038, VINE, "arm" + n, 0.02)
        c.rod(p[2], p[3], 0.038, 0.012, VINE, "whip" + n, 0.02)
        spike(c, p[1], (0.3 * s, 0.9, 0), 0.13, "arm" + n, 0.03)
        spike(c, p[2], (0.95 * s, 0.2, 0), 0.12, "whip" + n, 0.028)
        bones["leg" + n] = ("root", (0.12 * s, 0.34, 0), (0.17 * s, 0.17, 0.03))
        bones["foot" + n] = ("leg" + n, (0.17 * s, 0.17, 0.03), (0.16 * s, 0.03, 0.02))
        bones["arm" + n] = ("body", p[0], p[2])
        bones["whip" + n] = ("arm" + n, p[2], p[3])
    ob = weld([bake(c, "seed", 0.013, 1150, crisp=True, shade=0.5, noise=0.05), bake(eyes, "eyes", 0.006, 80, glow=True)])
    arm = skeleton("thornling", bones)
    dress(arm, [ob])

    def limbs(up=0, out=0, whip=0):
        return T(armL=(-up, 0, -out), armR=(-up, 0, out), whipL=(-whip, 0, 0), whipR=(-whip, 0, 0))

    def legs(a, b, ka=0, kb=0):
        return T(legL=(-a, 0, 0), legR=(-b, 0, 0), footL=(ka, 0, 0), footR=(kb, 0, 0))
    loop(arm, "idle", 1.8, lambda k: join(at(0.012 * sin(k), 0, (0, 9 * sin(k), 0), (1 + 0.02 * sin(k), 1 - 0.02 * sin(k), 1)), limbs(6 * sin(k), 5 * cos(k), 8 * sin(k)), legs(0, 0)))

    def gait(name, pace, swing, hop, lean, arms):
        loop(arm, name, pace, lambda k: join(at(hop * abs(cos(k)), 0, (lean, 7 * sin(k), 9 * sin(k))), legs(swing * sin(k), -swing * sin(k), 24 * max(0, cos(k)), 24 * max(0, -cos(k))), limbs(arms + 10 * sin(2 * k), 8, 20 * sin(k))), 12)
    gait("walk", 0.6, 34, 0.03, 4, 0)
    gait("run", 0.34, 56, 0.07, 16, 34)
    moved(arm, "notice", [(0, at()), (0.12, join(at(-0.07, 0, (10, 0, 0), (1.12, 0.84, 1.1)), limbs(-20, -10))), (0.26, join(at(0.26, 0, (-14, 0, 0), (0.92, 1.12, 0.94)), limbs(70, 34, 40), legs(20, 20, 20, 20))), (0.42, join(at(-0.05, 0, (0, 0, 0), (1.08, 0.9, 1.06)), limbs(20, 10))), (0.55, at())])
    low = join(at(-0.13, -0.09, (-22, 0, 0), (1.16, 0.78, 1.12)), limbs(-46, 22, -30), legs(24, 24, -30, -30))
    moved(arm, "wind", [(0, at()), (0.28, low), (0.5, join(low, at(-0.15, -0.12, (-26, 0, 0), (1.18, 0.75, 1.14)))), (0.6, join(low, at(-0.12, -0.02, (0, 0, 0), (1.14, 0.8, 1.1))))])
    fly = join(at(0.05, 0, (46, 0, 0), (0.9, 1.0, 1.16)), limbs(120, 12, 20), legs(-50, -50, -20, -20))
    moved(arm, "leap", [(0, low), (0.08, fly), (0.5, fly)])
    puff = join(at(-0.12, 0, (20, 0, 0), (1.14, 0.8, 1.1)), limbs(24, -12, 30), legs(6, 6))
    moved(arm, "rest", [(0, join(puff, at(-0.17, 0, (30, 0, 0), (1.22, 0.68, 1.16)))), (0.16, puff), (0.4, join(puff, at(-0.09, 0, (22, 5, 0), (1.08, 0.88, 1.06)))), (0.62, puff), (0.9, at())])
    moved(arm, "hit", [(0, join(at(0.02, -0.08, (-40, 0, 10), (1.1, 0.88, 1.1)), limbs(-60, 50, -40), legs(30, -10))), (0.18, join(at(0, -0.04, (-24, 0, 6)), limbs(-30, 30, -20), legs(16, 0))), (0.45, at())])
    loop(arm, "dazed", 1.4, lambda k: join(at(-0.05, 0, (12 * sin(k), 0, 14 * cos(k)), (1.05, 0.93, 1.05)), limbs(-10 + 6 * sin(k), 26, 10), legs(8, -8)), 12)
    return arm, [("idle", 0, 30), ("walk", 0.15, 70), ("run", 0.08, 70), ("notice", 0.26, 30), ("wind", 0.4, 70), ("leap", 0.2, 70), ("rest", 0.1, 50), ("hit", 0.0, 60), ("dazed", 0.3, 20)], 1.9, 0.5


def stump():
    """An old gatepost of roots with a shield of bark before its chest and long arms that sweep."""
    c, eyes, shield = Clay(), Clay(), Clay()
    c.rod((0, 0.75, 0), (0, 1.75, -0.04), 0.52, 0.44, "#6b4a45", "body", 0.12, "#84606a")
    c.egg((0, 0.72, 0), (0.56, 0.3, 0.5), DARK, "body", 0.12)
    for i in range(8):
        a = i * pi / 4 + 0.2
        c.rod((0.33 * sin(a), 1.7, 0.33 * cos(a) - 0.04), (0.42 * sin(a), 2.0 + 0.13 * (i % 3), 0.42 * cos(a) - 0.04), 0.12, 0.05, "#7a565c", "body", 0.05)
    c.egg((0, 1.86, -0.04), (0.33, 0.07, 0.33), "#2a1622", "body", 0.03)
    for i in range(3):
        a = 2.4 + i * 0.75
        spike(c, (0.44 * sin(a), 1.3 + 0.1 * i, 0.44 * cos(a)), (0.8 * sin(a), 0.6, 0.8 * cos(a)), 0.36, "body", 0.08)
    for s in (-1, 1):
        c.rod((0.06 * s, 1.52, 0.43), (0.3 * s, 1.66, 0.33), 0.075, 0.06, DARK, "body", 0.03)
        c.egg((0.17 * s, 1.44, 0.38), (0.1, 0.085, 0.06), "#2a1622", "body", 0.01)
        eyes.egg((0.17 * s, 1.43, 0.425), (0.062, 0.052, 0.024), GLOW, "body", 0.001)
    c.box((0, 1.2, 0.42), (0.2, 0.035, 0.05), "#2a1622", "body", 0.02, 0.03)
    for i in range(3):
        c.egg((0.34 * sin(3.4 + i), 2.0, 0.3 * cos(3.4 + i) - 0.02), (0.13, 0.1, 0.13), ROSE, "body", 0.01)
    # Plates of bark, one over the other; they fall as one piece.
    for i, (x, y, w, h, r) in enumerate(((0, 0.98, 0.42, 0.3, 0), (-0.22, 0.72, 0.24, 0.24, 9), (0.23, 0.74, 0.24, 0.26, -8), (0.02, 1.2, 0.3, 0.16, -3))):
        shield.box((x, y, 0.58 + 0.025 * i - 0.3 * abs(x)), (w, h, 0.055), "#b98a5a" if i % 2 else "#a3743f", "body", 0.012, 0.04, turn(-4, x * 70, r), "#d6ab72")
    shield.box((0, 0.98, 0.69), (0.09, 0.3, 0.03), "#d9a441", "body", 0.004, 0.02)
    bones = dict(root=(None, (0, 0, 0), (0, 0.2, 0)), body=("root", (0, 0.62, 0), (0, 1.6, 0)))
    for n, s in (("L", -1), ("R", 1)):
        c.rod((0.28 * s, 0.62, 0), (0.33 * s, 0.14, 0.03), 0.22, 0.17, DARK, "leg" + n, 0.06, "#6b4a45")
        for k in (-0.5, 0.35, 1.2):
            c.rod((0.33 * s, 0.1, 0.05), (0.33 * s + 0.3 * sin(k) * s, 0.06, 0.05 + 0.32 * cos(k)), 0.11, 0.05, "#6b4a45", "leg" + n, 0.04)
        p = [(0.44 * s, 1.36, 0.0), (0.92 * s, 1.24, 0.1), (1.02 * s, 0.62, 0.3), (1.0 * s, 0.3, 0.42)]
        c.rod(p[0], p[1], 0.17, 0.13, "#6b4a45", "arm" + n, 0.06)
        c.rod(p[1], p[2], 0.13, 0.17, VINE, "fore" + n, 0.05)
        c.egg(p[3], (0.24, 0.25, 0.24), DARK, "fore" + n, 0.06)
        for q in range(4):
            a = q * 1.5 + 0.4
            spike(c, (p[3][0] + 0.17 * sin(a), p[3][1], p[3][2] + 0.17 * cos(a)), (sin(a), 0.1, cos(a)), 0.2, "fore" + n, 0.06)
        spike(c, p[1], (0.6 * s, 0.8, 0), 0.26, "arm" + n, 0.07)
        bones["leg" + n] = ("root", (0.28 * s, 0.62, 0), (0.33 * s, 0.1, 0.05))
        bones["arm" + n] = ("body", p[0], p[1])
        bones["fore" + n] = ("arm" + n, p[1], p[2])
    ob = weld([bake(c, "trunk", 0.026, 1700, crisp=True, shade=0.55, noise=0.05), bake(eyes, "eyes", 0.012, 80, glow=True)])
    plate = bake(shield, "shield", 0.02, 420, crisp=True, shade=0.4, noise=0.04)
    arm = skeleton("stump", bones)
    dress(arm, [ob, plate])

    def arms(fl=0, sl=0, fr=0, sr=0, bl=0, br=0):
        """Forward and sideways for the left and the right arm, then the bend of both."""
        return T(armL=[(-fl, 0, 0), (0, -sl, 0)], armR=[(-fr, 0, 0), (0, sr, 0)], foreL=(-bl, 0, 0), foreR=(-br, 0, 0))

    def legs(a, b):
        return T(legL=(-a, 0, 0), legR=(-b, 0, 0))
    loop(arm, "idle", 3, lambda k: join(at(0.02 * sin(k), 0, (0, 5 * sin(k), 0)), arms(4 * sin(k), 0, 4 * sin(k), 0, 6, 6)))
    loop(arm, "walk", 1.3, lambda k: join(at(0.05 * abs(cos(k)), 0, (5, 8 * sin(k), 7 * sin(k))), legs(24 * sin(k), -24 * sin(k)), arms(-16 * sin(k), 0, 16 * sin(k), 0, 12, 12)), 12)
    moved(arm, "notice", [(0, at()), (0.25, join(at(0.05, 0, (-14, 0, 0)), arms(60, 20, 60, 20, 30, 30))), (0.55, at())])
    back = join(at(-0.04, 0, (0, -46, 0)), arms(40, 70, 10, 10, 8, 40), legs(-10, 16))
    moved(arm, "wind-sweep", [(0, at()), (0.4, back), (0.75, join(back, at(-0.05, 0, (0, -54, 0)))), (0.85, join(back, at(-0.06, 0, (4, -50, 0))))])
    moved(arm, "sweep", [(0, back), (0.13, join(at(-0.06, 0, (10, 10, 0)), arms(66, 6, 10, 10, 0, 40), legs(8, -4))), (0.26, join(at(-0.05, 0, (8, 62, 0)), arms(60, -30, 0, 30, 0, 30), legs(14, -10))), (0.5, join(at(-0.04, 0, (8, 50, 0)), arms(40, -20, 0, 20, 10, 30), legs(10, -8)))])
    high = join(at(0.08, -0.06, (-20, 0, 0)), arms(165, -8, 165, -8, 20, 20), legs(-6, -6))
    moved(arm, "wind-stomp", [(0, at()), (0.5, high), (1.05, join(high, at(0.12, -0.08, (-24, 0, 0))))])
    down = join(at(-0.2, 0.08, (34, 0, 0), (1.06, 0.92, 1.04)), arms(76, -10, 76, -10, 0, 0))
    moved(arm, "stomp", [(0, high), (0.09, down), (0.5, join(down, at(-0.17, 0.06, (30, 0, 0))))])
    tired = join(at(-0.1, 0, (24, 0, 0)), arms(24, -6, 24, -6, 0, 0))
    moved(arm, "rest", [(0, down), (0.3, tired), (0.7, join(tired, at(-0.07, 0, (20, 0, 0)))), (1.0, tired), (1.3, at())])
    moved(arm, "hit", [(0, join(at(0, -0.08, (-16, 0, 5)), arms(-20, 30, -20, 30, 20, 20))), (0.3, at())])
    loop(arm, "dazed", 1.8, lambda k: join(at(-0.08, 0, (10 + 7 * sin(k), 0, 8 * cos(k))), arms(-6, 10, -6, 10, 4, 4), legs(6, -6)), 12)
    return arm, [("idle", 0, 30), ("walk", 0.3, 70), ("notice", 0.25, 30), ("wind-sweep", 0.7, 30), ("sweep", 0.13, 30), ("sweep", 0.26, 30), ("wind-stomp", 1, 60), ("stomp", 0.2, 60), ("dazed", 0.3, 20)], 3.6, 1.1


KINDS = dict(thornling=thornling, stump=stump)
if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    look = args[args.index("--look") + 1] if "--look" in args else None
    for name in [a for a in args if a in KINDS] or list(KINDS):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        S.MATERIALS.clear()
        arm, shots, size, mid = KINDS[name]()
        path = os.path.join(here, "..", "assets", name + ".glb")
        save(path)
        print("MADE", name, os.path.getsize(path) // 1024, "KB", {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"})
        if look:
            picture(os.path.join(look, name + ".png"), arm, shots, (0, 35, 180), size, mid, 300, cols=6)
