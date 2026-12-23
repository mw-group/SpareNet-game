"""The foes of region 2: the slate crab, the bog lantern and the spark it throws.

    Blender -b --factory-startup -P foes2.py -- [m2-crab m2-lantern m2-spark] [--look folder]
"""

import os
import sys

import bpy

here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.join(here, "..", "..", "art-tool", "blender")]
import foes  # noqa: E402
from foes import DARK, GLOW, PAPER, ROSE, S, SPIKE, T, VINE, at, cos, join, loop, moved, pi, sin, spike  # noqa: E402
from forge import Forge  # noqa: E402
from sculpt import Clay, bake, dress, picture, save, skeleton, turn, weld  # noqa: E402

SLATE, SLATE2, PALE, DEEP, MOSS = "#66718a", "#7f8aa0", "#a3abb8", "#454d63", "#76805f"


def crab():
    """A knot of brambles that has pulled the slates of a roof over itself: six thorn legs, two pincers of broken slate."""
    c, eyes, f = Clay(), Clay(), Forge(5)
    c.egg((0, 0.78, -0.05), (0.82, 0.36, 0.62), VINE, "body", 0.08)
    c.egg((0, 0.6, 0.0), (0.68, 0.26, 0.54), DARK, "body", 0.1)
    c.egg((0, 0.98, -0.12), (0.52, 0.3, 0.42), ROSE, "body", 0.05)  # the soft back, seen once the slates are gone
    for i in range(5):
        a = -1.2 + i * 0.6
        spike(c, (0.4 * sin(a), 1.16, -0.12 + 0.2 * cos(a)), (0.6 * sin(a), 0.8, -0.3), 0.2, "body", 0.05)
    c.box((0.0, 0.62, 0.55), (0.24, 0.04, 0.05), "#2a1622", "body", 0.02, 0.03)
    for s in (-1, 1):
        c.rod((0.2 * s, 0.9, 0.46), (0.27 * s, 1.2, 0.66), 0.07, 0.055, DARK, "body", 0.03)
        c.egg((0.28 * s, 1.27, 0.68), (0.125, 0.12, 0.11), DARK, "body", 0.02)
        eyes.egg((0.28 * s, 1.265, 0.765), (0.078, 0.07, 0.04), GLOW, "body", 0.001)
        c.rod((0.15 * s, 1.33, 0.78), (0.42 * s, 1.42, 0.7), 0.045, 0.04, DARK, "body", 0.015)
    bones = dict(root=(None, (0, 0, 0), (0, 0.2, 0)), body=("root", (0, 0.6, 0), (0, 1.1, 0)))
    for n, s in (("L", -1), ("R", 1)):
        for k, z in enumerate((0.24, -0.1, -0.44)):
            leg, d = f"leg{n}{k}", 1.8 * z + 0.12
            p = [(0.55 * s, 0.66, z), (1.1 * s, 1.02 - 0.08 * k, z * 1.45 + 0.03), (1.42 * s, 0.03, d)]
            c.rod(p[0], p[1], 0.13, 0.1, DARK, leg, 0.05)
            c.rod(p[1], p[2], 0.115, 0.03, VINE, leg, 0.03)
            spike(c, p[1], (0.35 * s, 0.9, 0), 0.2, leg, 0.055)
            bones[leg] = ("root", p[0], p[1])
        p = [(0.44 * s, 0.8, 0.5), (0.98 * s, 0.98, 0.82), (0.86 * s, 0.84, 1.2)]
        c.rod(p[0], p[1], 0.14, 0.11, DARK, "arm" + n, 0.05)
        c.rod(p[1], p[2], 0.11, 0.14, VINE, "arm" + n, 0.05)
        c.egg((0.84 * s, 0.84, 1.34), (0.24, 0.21, 0.26), DARK, "claw" + n, 0.05)
        bones["arm" + n] = ("body", p[0], p[1])
        bones["claw" + n] = ("arm" + n, p[2], (0.78 * s, 0.84, 1.85))
        bones["jaw" + n] = ("claw" + n, (1.0 * s, 0.82, 1.38), (1.0 * s, 0.8, 1.85))
    knot = [bake(c, "knot", 0.026, 780, crisp=True, shade=0.5, noise=0.05), bake(eyes, "eyes", 0.014, 80, glow=True)]
    # Pincers: two leaves of slate each, hard and pale, so that they are read before anything else.
    claws = []
    for n, s in (("L", -1), ("R", 1)):
        for bone, x, pts, col, r in (("claw", 0.72, [(-0.2, 0), (0.17, 0), (0.24, 0.42), (0.03, 0.86), (-0.02, 0.5), (-0.2, 0.36)], PALE, 0), ("jaw", 1.1, [(-0.1, 0), (0.12, 0), (0.17, 0.36), (-0.06, 0.74), (-0.05, 0.4)], SLATE2, 0)):
            g = Forge(3)
            g.plate((x * s, 0.86, 1.36), [(u * s * 1.4, v * 1.35) for u, v in pts], 0.34, col, 0.03, (90, r, 0))
            o = g.bake(bone + n + "x", reach=0.1)[0]
            o.vertex_groups.new(name=bone + n).add(list(range(len(o.data.vertices))), 1, "REPLACE")
            claws.append(o)
    # The roof on its back: rows of slates and three that stand up like the stones of the moor; a big one before the chest.
    f.block((0, 1.14, 0.2), (1.3, 0.15, 0.62), SLATE, 0.03, (24, 0, 3), rough=0.03)
    f.block((0, 1.3, -0.2), (1.56, 0.16, 0.66), SLATE2, 0.03, (6, 0, -3), rough=0.03)
    f.block((0, 1.2, -0.6), (1.34, 0.15, 0.62), SLATE, 0.03, (-28, 0, 2), rough=0.03)
    for s in (-1, 1):
        f.block((0.82 * s, 1.0, -0.15), (0.13, 0.72, 1.0), DEEP if s > 0 else SLATE, 0.03, (0, 0, 38 * s), rough=0.03)
    for x, h, w, z, r, col in ((-0.4, 0.95, 0.46, -0.34, 14, SLATE), (0.06, 1.35, 0.56, -0.24, -3, PALE), (0.5, 0.8, 0.42, -0.36, -17, SLATE2)):
        f.block((x, 1.24 + h / 2, z), (w, h, 0.16), col, 0.04, (-10, 0, r), MOSS, 0.78, rough=0.03)
    f.block((0, 0.62, 0.66), (1.0, 0.62, 0.15), PALE, 0.05, (-14, 0, 3), SLATE, rough=0.04)
    f.lathe((0.24, 0.72, 0.75), [(0.1, -0.02), (0.1, 0.03)], "#d9482b", 8, (76, 0, 0), smooth=False)  # the seal of a letter that lies below
    shield = f.bake("shield", reach=0.2)
    shield[0].vertex_groups.new(name="body").add(list(range(len(shield[0].data.vertices))), 1, "REPLACE")
    arm = skeleton("m2-crab", bones)
    dress(arm, [weld(knot + claws)] + shield)

    def arms(up=(0, 0), out=(0, 0), open=(0, 0), bend=(0, 0)):
        """Pairs for left and right: arm raised, swung outward, pincer opened, wrist raised."""
        r = {}
        for i, (n, s) in enumerate((("L", -1), ("R", 1))):
            r.update(T(**{"arm" + n: [(-up[i], 0, 0), (0, s * out[i], 0)], "claw" + n: (-bend[i] - 34, 0, 0), "jaw" + n: (0, s * open[i], 0)}))
        return r

    def legs(k=0, swing=0, lift=0, squat=0):
        """Six legs in two threes: one three stands while the other goes."""
        r = {}
        for n, s in (("L", -1), ("R", 1)):
            for j in range(3):
                q = k + (pi if (j + (s > 0)) % 2 else 0)
                r[f"leg{n}{j}"] = dict(turn=[(0, 0, s * (lift * max(0, cos(q)) + squat)), (0, s * swing * sin(q), 0)])
        return r
    loop(arm, "idle", 2.2, lambda k: join(at(0.03 * sin(k), 0, (2 * sin(k), 4 * cos(k), 0)), arms((4 * sin(k), -4 * sin(k)), (4, 4), (10 + 10 * sin(k), 10 - 10 * sin(k))), legs(squat=2 * sin(k))))
    loop(arm, "walk", 0.7, lambda k: join(at(0.04 * abs(cos(k)), 0, (3, 5 * sin(k), 5 * sin(k))), arms((8 * sin(k), -8 * sin(k)), (6, 6), (14, 14)), legs(k, 26, 24)), 12)
    moved(arm, "notice", [(0, join(at(), legs(), arms())), (0.14, join(at(-0.16, 0, (6, 0, 0)), arms((-10, -10), (0, 0)), legs(squat=12))), (0.32, join(at(0.2, 0, (-16, 0, 0)), arms((64, 64), (26, 26), (44, 44), (20, 20)), legs(squat=-10))), (0.55, join(at(), legs(), arms()))])
    back = join(at(-0.08, -0.06, (0, -44, -8)), arms((26, 6), (74, -8), (50, 10), (14, 0)), legs(squat=7))
    moved(arm, "wind-sweep", [(0, join(at(), legs(), arms())), (0.4, back), (0.75, join(back, at(-0.12, -0.1, (0, -54, -12)))), (0.85, join(back, at(-0.12, -0.08, (4, -50, -8))))])
    moved(arm, "sweep", [(0, join(back, at(-0.12, -0.08, (4, -50, -8)))), (0.12, join(at(-0.1, 0.1, (6, 8, 6)), arms((8, 6), (14, 0), (4, 20)), legs(squat=9))), (0.24, join(at(-0.08, 0.08, (4, 58, 4)), arms((4, 10), (-34, 30), (0, 30)), legs(squat=7))), (0.5, join(at(-0.04, 0.04, (2, 44, 0)), arms((2, 4), (-20, 20), (6, 20)), legs(squat=4)))])
    high = join(at(0.42, -0.16, (-40, 0, 0)), arms((88, 88), (20, 20), (46, 46), (24, 24)), legs(squat=-24))
    moved(arm, "wind-stomp", [(0, join(at(), legs(), arms())), (0.5, high), (0.9, join(high, at(0.5, -0.2, (-46, 0, 0)))), (1.05, join(high, at(0.52, -0.18, (-44, 0, 0))))])
    down = join(at(-0.32, 0.16, (16, 0, 0), (1.06, 0.92, 1.04)), arms((-22, -22), (-10, -10), (0, 0)), legs(squat=26))
    moved(arm, "stomp", [(0, join(high, at(0.52, -0.18, (-44, 0, 0)))), (0.1, down), (0.5, join(down, at(-0.28, 0.12, (12, 0, 0))))])
    tired = join(at(-0.2, 0, (12, 0, 0)), arms((-16, -16), (10, 10), (26, 26)), legs(squat=16))
    moved(arm, "rest", [(0, down), (0.3, tired), (0.7, join(tired, at(-0.15, 0, (8, 3, 0)))), (1.0, tired), (1.3, join(at(), legs(), arms()))])
    moved(arm, "hit", [(0, join(at(-0.06, -0.16, (-16, 0, 8)), arms((-14, 30), (30, 40), (40, 40)), legs(squat=10))), (0.2, join(at(-0.04, -0.08, (-8, 0, 4)), arms((-6, 14), (16, 20), (20, 20)), legs(squat=5))), (0.45, join(at(), legs(), arms()))])
    loop(arm, "dazed", 1.8, lambda k: join(at(-0.24, 0, (6 + 6 * sin(k), 0, 9 * cos(k))), arms((-18, -18), (24, 24), (34 + 8 * sin(k), 34 - 8 * sin(k))), legs(squat=20 + 3 * sin(k))), 12)
    return arm, [("idle", 0, 30), ("walk", 0.17, 60), ("notice", 0.32, 30), ("wind-sweep", 0.8, 30), ("sweep", 0.12, 30), ("sweep", 0.24, 30), ("wind-stomp", 1, 60), ("stomp", 0.12, 60), ("rest", 0.4, 30), ("hit", 0, 60), ("dazed", 0.3, 20), ("idle", 0.5, 210)], 4.0, 1.2


def lantern():
    """A lamp the bog has swallowed: a glowing seed in a cage of thorns under a hat of leaves; it hangs in the air and trails roots."""
    c, glow = Clay(), Clay()
    y = 1.35
    glow.egg((0, y, 0), (0.25, 0.3, 0.25), "#ffcf5e", "body", 0.01, color2="#fff2b0")
    for i in range(6):
        a = i * pi / 3 + pi / 6
        p = [(0.12 * sin(a), y - 0.4, 0.12 * cos(a)), (0.34 * sin(a), y - 0.12, 0.34 * cos(a)), (0.32 * sin(a), y + 0.18, 0.32 * cos(a)), (0.12 * sin(a), y + 0.38, 0.12 * cos(a))]
        for q in range(3):
            c.rod(p[q], p[q + 1], 0.034, 0.034, DARK if i % 2 else VINE, "body", 0.01)
        spike(c, p[1], (sin(a), -0.2, cos(a)), 0.14, "body", 0.032)
    c.egg((0, y - 0.42, 0), (0.17, 0.1, 0.17), DARK, "body", 0.03)
    # Eyes and mouth are dark holes in the light.
    for s in (-1, 1):
        c.egg((0.1 * s, y + 0.05, 0.235), (0.05, 0.075, 0.03), "#2a1622", "body", 0.002, turn(0, 0, 16 * s))
    c.egg((0, y - 0.13, 0.235), (0.07, 0.035, 0.03), "#2a1622", "mouth", 0.002)
    # The hat: leaves over each other, and a hook that has lost its post.
    c.egg((0, y + 0.42, 0), (0.24, 0.1, 0.24), "#5b7a3f", "body", 0.03)
    for i in range(6):
        a = i * pi / 3
        c.rod((0.12 * sin(a), y + 0.45, 0.12 * cos(a)), (0.47 * sin(a), y + 0.3, 0.47 * cos(a)), 0.1, 0.02, "#6f9148" if i % 2 else "#4d6b38", "body", 0.03, flat=1.0)
    c.rod((0, y + 0.48, 0), (0.05, y + 0.74, -0.02), 0.05, 0.035, VINE, "body", 0.02)
    c.rod((0.05, y + 0.74, -0.02), (0.22, y + 0.78, 0), 0.035, 0.015, VINE, "body", 0.015)
    c.egg((-0.2, y + 0.5, 0.12), (0.1, 0.08, 0.1), ROSE, "body", 0.01)
    c.box((0.24, y + 0.36, 0.26), (0.1, 0.07, 0.012), PAPER, "body", 0.003, 0.006, turn(-50, 30, 12))
    bones = dict(root=(None, (0, 0, 0), (0, 0.2, 0)), body=("root", (0, y - 0.1, 0), (0, y + 0.4, 0)), mouth=("body", (0, y - 0.13, 0.25), (0, y - 0.13, 0.45)))
    # Three roots that hang and drag behind.
    for i in range(3):
        a = i * 2 * pi / 3 + pi
        p = [(0.08 * sin(a), y - 0.48, 0.08 * cos(a)), (0.15 * sin(a), y - 0.78, 0.15 * cos(a)), (0.1 * sin(a), y - 1.1 + 0.08 * i, 0.1 * cos(a))]
        c.rod(p[0], p[1], 0.05, 0.036, DARK, f"root{i}", 0.02)
        c.rod(p[1], p[2], 0.036, 0.01, VINE, f"tip{i}", 0.02)
        bones[f"root{i}"] = ("body", p[0], p[1])
        bones[f"tip{i}"] = (f"root{i}", p[1], p[2])
    for n, s in (("L", -1), ("R", 1)):
        c.rod((0.3 * s, y - 0.1, 0.05), (0.56 * s, y - 0.22, 0.12), 0.04, 0.03, DARK, "arm" + n, 0.01)
        for k in (-0.6, 0.2, 1.0):
            c.rod((0.56 * s, y - 0.22, 0.12), (0.56 * s + 0.15 * cos(k) * s, y - 0.22 + 0.12 * sin(k), 0.2), 0.026, 0.01, SPIKE, "arm" + n, 0.01)
        bones["arm" + n] = ("body", (0.3 * s, y - 0.1, 0.05), (0.56 * s, y - 0.22, 0.12))
    ob = weld([bake(c, "cage", 0.014, 800, crisp=True, shade=0.45, noise=0.05), bake(glow, "glow", 0.03, 110, glow=True)])
    arm = skeleton("m2-lantern", bones)
    dress(arm, [ob])

    def trail(k=0, back=0, sway=10):
        r = {}
        for i in range(3):
            r[f"root{i}"] = dict(turn=(back + sway * sin(k + i), 0, sway * 0.6 * cos(k + i)))
            r[f"tip{i}"] = dict(turn=(back * 0.8 + sway * 1.5 * sin(k + i - 0.9), 0, sway * cos(k + i - 0.9)))
        return r

    def arms(up=0, out=0):
        return T(armL=[(-up, 0, 0), (0, 0, -out)], armR=[(-up, 0, 0), (0, 0, out)])
    loop(arm, "idle", 2.6, lambda k: join(at(0.08 * sin(k), 0, (0, 8 * cos(k), 3 * sin(k))), trail(k), arms(10 * sin(k), 10 * sin(k))), 12)
    loop(arm, "walk", 1.3, lambda k: join(at(0.06 * sin(k), 0, (15, 5 * cos(k), 5 * sin(k))), trail(k, 34, 9), arms(-20 + 8 * sin(k), 10)), 12)
    moved(arm, "notice", [(0, join(at(), trail())), (0.14, join(at(-0.12, 0, (8, 0, 0), (1.1, 0.86, 1.1)), trail(0, 10), arms(0, -30))), (0.32, join(at(0.24, -0.04, (-14, 0, 0), (0.94, 1.12, 0.94)), trail(0, -14), arms(50, 60))), (0.55, join(at(), trail(), arms()))])
    deep = join(at(0.2, -0.16, (-34, 0, 0), (1.2, 1.16, 1.2)), trail(0, -34), arms(-30, 70), dict(mouth=dict(size=(1.7, 2.4, 1))))
    moved(arm, "wind-throw", [(0, join(at(), trail(), arms())), (0.4, deep), (0.8, join(deep, at(0.26, -0.22, (-38, 0, 0), (1.28, 1.22, 1.28)))), (0.9, join(deep, at(0.25, -0.2, (-36, 0, 0), (1.26, 1.2, 1.26))))])
    spit = join(at(-0.04, 0.2, (26, 0, 0), (0.86, 0.94, 1.1)), trail(0, 36), arms(60, 10), dict(mouth=dict(size=(2.0, 2.6, 1))))
    moved(arm, "throw", [(0, join(deep, at(0.25, -0.2, (-36, 0, 0), (1.26, 1.2, 1.26)))), (0.1, spit), (0.24, join(spit, at(-0.02, 0.14, (18, 0, 0), (0.92, 0.96, 1.04)))), (0.5, join(at(-0.06, 0.04, (8, 0, 0)), trail(0, 12), arms(20, 0)))])
    low = join(at(-0.3, 0, (16, 0, 0), (0.94, 0.94, 0.94)), trail(0, 4), arms(-10, -40))
    moved(arm, "rest", [(0, join(at(-0.06, 0.04, (8, 0, 0)), trail(0, 12), arms(20, 0))), (0.3, low), (0.65, join(low, at(-0.24, 0, (12, 6, 0), (0.98, 0.98, 0.98)))), (1.0, low), (1.3, join(at(), trail(), arms()))])
    moved(arm, "hit", [(0, join(at(0.05, -0.2, (-36, 0, 14), (1.08, 0.88, 1.08)), trail(0, -40), arms(-40, 70))), (0.18, join(at(0.02, -0.1, (-18, 0, 7)), trail(0, -18), arms(-20, 40))), (0.45, join(at(), trail(), arms()))])
    loop(arm, "dazed", 1.8, lambda k: join(at(-0.62, 0, (14 * sin(k), 0, 16 * cos(k)), (0.96, 0.96, 0.96)), trail(k, 0, 5), arms(-10, -40)), 12)
    return arm, [("idle", 0, 30), ("walk", 0.3, 70), ("notice", 0.32, 30), ("wind-throw", 0.85, 60), ("wind-throw", 0.85, 0), ("throw", 0.1, 60), ("rest", 0.4, 30), ("hit", 0, 60), ("dazed", 0.3, 20)], 2.5, 1.2


def spark():
    """The ball it throws: a seed of light with thorns, turned by the game."""
    glow, c = Clay(), Clay()
    glow.egg((0, 0, 0), (0.17, 0.17, 0.17), "#ffcf5e", "all", 0.01, color2="#fff2b0")
    for i in range(5):
        a = i * 2.4
        d = (sin(a) * 0.9, -0.8 + 0.4 * i, cos(a) * 0.9)
        n = sum(v * v for v in d) ** 0.5
        spike(c, tuple(v / n * 0.13 for v in d), tuple(v / n for v in d), 0.15, "all", 0.045)
    obs = [bake(glow, "glow", 0.03, 60, glow=True), bake(c, "thorns", 0.014, 60, crisp=True)]
    for o in obs:
        o.vertex_groups.clear()
    weld(obs)
    return None, [], 0.8, 0


KINDS = {"m2-crab": crab, "m2-lantern": lantern, "m2-spark": spark}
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
            picture(os.path.join(look, name + ".png"), arm, shots, (0, 35, 180), size, mid, 300, cols=5)
            if "shield" in bpy.data.objects:
                bpy.data.objects["shield"].hide_render = True
                picture(os.path.join(look, name + "-bare.png"), arm, [("idle", 0, 30), ("dazed", 0.3, 60)], (0,), size, mid, 300, cols=3)
