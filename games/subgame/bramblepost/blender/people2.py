"""The people of region 2, Slatemoor: Berthe, Ebba, Nils, Orlo, and Pepper the goat.

    Blender -b --factory-startup -P people2.py -- [m2-berthe ...] [--look folder]

Bodies and motions come from people.py; here is only what they wear. L is the right hand in the game.
"""

import os
import sys

import bpy

here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.join(here, "..", "..", "art-tool", "blender")]
from foes import at, join, loop, moved, T  # noqa: E402
from people import INK, PALE, S, TAN, WARM, WHITE, cos, hair, person, pi, resident_moves, sin  # noqa: E402
from sculpt import Clay, bake, dress, picture, save, skeleton, turn, weld  # noqa: E402

DEEP, LAMP, LEATHER = "#454d63", "#ffd98a", "#7a4a2c"


def tails(c, P, color, low, trim, flare=1.0):
    """A coat or a skirt of flat panels, three on every thigh, so that its seam is an edge and not a balloon."""
    c.egg(P(0, 0.65), (0.175, 0.09, 0.145), color, "hips", 0.02)
    mid, half = (0.66 + low) / 2, (0.66 - low) / 2
    out = 0.045 * flare * half / 0.13
    for side, q in (("L", -1), ("R", 1)):
        for x, z, a, b, rx, rz in ((0.155, 0.0, 0.022, 0.11, 0, 1), (0.08, -0.125, 0.092, 0.022, 1, 0.3), (0.08, 0.125, 0.09, 0.022, -1, 0.3)):
            lean = 57.3 * out / (2 * half)
            X, Z = x + out * 0.5 * (1 if rz == 1 else 0.35), z * (1 + out * 1.6 * abs(rx))
            how = turn(lean * rx, 0, lean * q * (1 if rz == 1 else 0.35))
            c.box(P(X * q, mid, Z), ((a + (out * 0.45 if rx else 0)) * P(1, 0)[0], half, (b + (0 if rx else out * 0.45)) * P(1, 0)[0]), color, "leg" + side, 0.03, 0.018, how)
            c.box(P((X + out * 0.42 * (1 if rz == 1 else 0.35)) * q, low, Z + out * 0.45 * -rx), ((a + (out * 0.75 if rx else 0)) * P(1, 0)[0], 0.016, (b + (0 if rx else out * 0.75)) * P(1, 0)[0]), trim, "leg" + side, 0.012, 0.01, how)


def berthe(o, c, f, P, H, R):
    """Foreman of a mine that has been shut for ten years; still wears the helmet every morning."""
    hair(c, o, H, R, "bob")
    c.egg(H(0, 0.1, -0.02), R(0.2, 0.15, 0.195), LEATHER, "head", 0.01)
    c.egg(H(0, 0.085, 0.0), R(0.235, 0.022, 0.23), "#5f3822", "head", 0.006)
    c.egg(H(0, 0.15, 0.175), R(0.062, 0.062, 0.05), DEEP, "head", 0.004)
    f.egg(H(0, 0.156, 0.236), R(0.046, 0.046, 0.02), LAMP, "head", 0.001)
    tails(c, P, "#55708f", 0.4, DEEP)
    c.egg(P(0, 0.72), (0.185, 0.03, 0.15), LEATHER, "hips", 0.004)
    c.egg(P(0, 1.06, 0.005), (0.125, 0.045, 0.11), "#d9482b", "chest", 0.008)
    for s in (-1, 1):
        c.rod(P(0.09 * s, 1.03, 0.105), P(0.09 * s, 0.74, 0.135), 0.02, 0.02, LEATHER, "chest", 0.004)
    # A roll of plans under the belt: she could open the mine tomorrow.
    c.rod(P(0.2, 0.62, 0.02), P(0.25, 0.92, -0.04), 0.035, 0.035, WHITE, "hips", 0.004)


def ebba(o, c, f, P, H, R):
    """Cuts peat: sleeves up, a scarf over the hair, the long narrow spade beside her."""
    hair(c, o, H, R, "bob")
    c.egg(H(0, 0.085, -0.045), R(0.19, 0.145, 0.17), "#c9603c", "head", 0.008)
    c.rod(H(0.03, 0.0, -0.2), H(0.1, -0.11, -0.22), 0.045, 0.02, "#c9603c", "head", 0.01)
    c.rod(H(-0.03, 0.0, -0.2), H(-0.09, -0.12, -0.21), 0.04, 0.018, "#b14f30", "head", 0.01)
    tails(c, P, "#6d5a3c", 0.24, "#4a3c2a", 0.8)
    c.box(P(0, 0.56, 0.17), (0.1, 0.15, 0.018), "#b8a77c", "hips", 0.02, 0.02, turn(-9))
    c.egg(P(0, 0.72), (0.175, 0.028, 0.14), "#b8a77c", "hips", 0.004)
    c.rod(P(0.34, 0.24, 0.12), P(0.34, 1.12, 0.1), 0.02, 0.02, "#8a6240", "root", 0.002)
    c.rod(P(0.28, 1.13, 0.1), P(0.4, 1.13, 0.1), 0.02, 0.02, "#8a6240", "root", 0.006)
    c.box(P(0.34, 0.13, 0.12), (0.055, 0.15, 0.012), "#a3abb8", "root", 0.004, 0.006)
    c.box(P(0.385, 0.13, 0.16), (0.012, 0.15, 0.04), "#7f8aa0", "root", 0.004, 0.006)


def nils(o, c, f, P, H, R):
    """The goat boy: a vest of goat hair, a hat too big for him, a hazel stick."""
    hair(c, o, H, R, "short")
    for x in (-0.09, -0.03, 0.04, 0.1):
        c.egg(H(x, 0.075, 0.135 - x * x), R(0.04, 0.045, 0.028), o["hair"], "head", 0.012)
    c.egg(H(0, 0.14, -0.035), R(0.2, 0.13, 0.185), "#8a4f9c", "head", 0.008)
    c.egg(H(0, 0.09, -0.02), R(0.205, 0.035, 0.19), "#a870b8", "head", 0.006)
    c.egg(H(0.03, 0.29, -0.1), R(0.062, 0.062, 0.062), WHITE, "head", 0.01)
    c.egg(P(0, 0.93, 0), (0.19, 0.16, 0.15), "#e6dcc4", "chest", 0.03)
    c.egg(P(0, 0.77, 0.005), (0.185, 0.1, 0.15), "#d6c8a8", "spine", 0.03)
    for i in range(9):
        a = i * 2 * pi / 9
        c.egg(P(0.165 * sin(a), 0.72 + 0.02 * (i % 2), 0.13 * cos(a)), (0.045, 0.055, 0.04), "#e6dcc4", "spine", 0.015)
    c.box(P(0, 0.9, 0.14), (0.018, 0.17, 0.02), "#7fae6a", "chest", 0.004, 0.006)
    c.rod(P(0.38, 0.0, 0.12), P(0.36, 1.3, 0.08), 0.02, 0.024, "#a5774a", "root", 0.002)


def orlo(o, c, f, P, H, R):
    """The last lamp keeper: thin and tall, long night-blue coat, a snuffer pole with a small roof on it."""
    hair(c, o, H, R, "bald")
    c.egg(H(0, -0.17, 0.09), R(0.085, 0.12, 0.06), o["hair"], "head", 0.02)
    c.egg(H(0, 0.1, -0.01), R(0.225, 0.024, 0.215), "#2c3550", "head", 0.006)
    c.rod(H(0, 0.1, -0.01), H(0.015, 0.175, -0.02), 0.155 * 1.17, 0.15 * 1.17, "#333f60", "head", 0.006)
    c.egg(H(0, 0.135, -0.01), R(0.166, 0.024, 0.166), "#d9a441", "head", 0.004)
    tails(c, P, "#333f60", 0.2, "#d9a441", 0.45)
    c.egg(P(0, 1.05, -0.01), (0.2, 0.075, 0.15), "#2c3550", "chest", 0.02)
    for y in (0.96, 0.87, 0.78, 0.68):
        for s in (-1, 1):
            c.egg(P(0.045 * s, y, 0.15 if y < 0.7 else 0.138), (0.016, 0.016, 0.012), "#f2c14a", "chest" if y > 0.85 else "spine" if y > 0.75 else "hips", 0.002)
    c.rod(P(0.36, 0.0, 0.14), P(0.36, 1.72, 0.1), 0.018, 0.018, "#4a3428", "root", 0.002)
    c.rod(P(0.36, 1.7, 0.1), P(0.36, 1.84, 0.1), 0.085, 0.012, "#d9a441", "root", 0.003)
    c.rod(P(0.36, 1.5, 0.1), P(0.46, 1.58, 0.1), 0.012, 0.012, "#4a3428", "root", 0.004)
    f.egg(P(0.47, 1.62, 0.1), (0.022, 0.04, 0.022), LAMP, "root", 0.001)


KINDS = {
    "m2-berthe": dict(wear=berthe, skin=PALE, hair="#8f8a86", shirt="#55708f", cuff=WHITE, legs="#3f4658", boots="#4a3626", boots2=LEATHER, tall=1.06, wide=1.2, belly=0.6, glove="#a5673c", glove2="#7a4a2c"),
    "m2-ebba": dict(wear=ebba, skin=TAN, hair="#5a2f1f", shirt="#8f9c5a", cuff="#a8b46c", legs="#4a3c2a", boots="#2f2624", boots2="#54382e", tall=0.98, wide=1.05),
    "m2-nils": dict(wear=nils, skin=WARM, hair="#d9a04a", shirt="#7fae6a", cuff="#7fae6a", legs="#5a6a8a", boots="#6b4a35", tall=0.76, wide=0.82, head=1.08),
    "m2-orlo": dict(wear=orlo, skin="#b9805a", hair="#ece8de", beard="tash", shirt="#333f60", cuff="#d9a441", legs="#2c3550", boots="#241f28", tall=1.12, wide=0.94, head=1.12, hy=1.32),
}


def pepper():
    """A goat, black before and white behind, with one horn shorter than the other and a small red bell collar."""
    c, fine = Clay(), Clay()
    fur, dark = "#efe8d8", "#3b3338"
    c.egg((0, 0.6, -0.16), (0.19, 0.2, 0.27), fur, "body", 0.05)
    c.egg((0, 0.62, 0.14), (0.175, 0.2, 0.2), dark, "body", 0.03)
    for i in range(6):  # wool that hangs from the belly
        c.egg((0.11 * (-1 if i % 2 else 1), 0.42, -0.3 + 0.11 * i), (0.07, 0.07, 0.07), fur if i < 4 else dark, "body", 0.03)
    c.rod((0, 0.7, 0.24), (0, 0.93, 0.4), 0.115, 0.085, dark, "neck", 0.04)
    c.rod((0, 0.98, 0.4), (0, 0.9, 0.62), 0.1, 0.062, dark, "head", 0.03)
    c.egg((0, 0.885, 0.64), (0.055, 0.045, 0.045), "#c98a7a", "head", 0.01)
    c.box((0, 0.985, 0.52), (0.022, 0.012, 0.1), fur, "head", 0.01, 0.01, turn(20))
    c.rod((0, 0.87, 0.53), (0, 0.75, 0.5), 0.034, 0.012, "#8a7f7c", "head", 0.02)
    for s, l in ((-1, 0.24), (1, 0.15)):
        c.rod((0.045 * s, 1.05, 0.37), (0.075 * s, 1.05 + l * 0.7, 0.3), 0.03, 0.022, "#c9b48a", "head", 0.006)
        c.rod((0.075 * s, 1.05 + l * 0.7, 0.3), (0.09 * s, 1.05 + l * 0.8, 0.22 - l * 0.2), 0.022, 0.007, "#c9b48a", "head", 0.006)
        c.rod((0.08 * s, 1.0, 0.38), (0.21 * s, 0.94, 0.36), 0.032, 0.014, dark, "ear" + "LR"[s > 0], 0.01)
        fine.egg((0.083 * s, 0.985, 0.47), (0.014, 0.025, 0.025), "#f2c14a", "head", 0.001)
        fine.box((0.094 * s, 0.985, 0.475), (0.006, 0.007, 0.018), INK, "head", 0.001, 0.002)
    c.egg((0, 0.8, 0.305), (0.122, 0.03, 0.122), "#d9482b", "neck", 0.004, turn(36))
    c.egg((0, 0.71, 0.385), (0.035, 0.04, 0.03), "#b9a88a", "neck", 0.004)
    c.rod((0, 0.72, -0.41), (0, 0.83, -0.47), 0.045, 0.015, fur, "tail", 0.02)
    bones = dict(root=(None, (0, 0, 0), (0, 0.2, 0)), body=("root", (0, 0.6, -0.05), (0, 0.6, 0.2)), neck=("body", (0, 0.68, 0.2), (0, 0.93, 0.4)), head=("neck", (0, 0.95, 0.38), (0, 0.9, 0.62)), tail=("body", (0, 0.72, -0.4), (0, 0.83, -0.47)))
    for n, s in (("L", -1), ("R", 1)):
        bones["ear" + n] = ("head", (0.08 * s, 1.0, 0.38), (0.21 * s, 0.94, 0.36))
        for k, z, col in (("fore", 0.17, dark), ("hind", -0.3, fur)):
            c.rod((0.1 * s, 0.55, z), (0.1 * s, 0.3, z - 0.02), 0.07, 0.042, col, k + n, 0.03)
            c.rod((0.1 * s, 0.3, z - 0.02), (0.1 * s, 0.06, z), 0.04, 0.032, col, k + "low" + n, 0.015)
            c.rod((0.1 * s, 0.06, z + 0.005), (0.1 * s, 0.0, z + 0.015), 0.04, 0.046, INK, k + "low" + n, 0.004)
            bones[k + n] = ("body", (0.1 * s, 0.55, z), (0.1 * s, 0.3, z - 0.02))
            bones[k + "low" + n] = (k + n, (0.1 * s, 0.3, z - 0.02), (0.1 * s, 0.03, z))
    arm = skeleton("m2-goat", bones)
    dress(arm, [weld([bake(c, "goat", 0.012, 900, crisp=True, shade=0.5, noise=0.04), bake(fine, "marks", 0.004, 80, crisp=True, shade=0.1, noise=0)])])

    def legs(k, swing, lift, pair):
        r = {}
        for part, base in (("fore", 0), ("hind", pair)):
            for n, q in (("L", 0), ("R", pi if pair != 0.6 else 0.35)):
                a = k + base + q
                r[part + n] = dict(turn=(-swing * sin(a), 0, 0))
                r[part + "low" + n] = dict(turn=(lift * max(0, cos(a)), 0, 0))
        return r

    def head(nod=0, side=0, ear=0):
        return T(neck=(nod, side * 0.5, 0), head=(-nod * 0.2, side * 0.6, 0), earL=(0, 0, -ear), earR=(0, 0, ear))
    loop(arm, "idle", 3.6, lambda k: join(at(0.006 * sin(2 * k)), head(4 * sin(k), 16 * sin(k), 14 * max(0, sin(3 * k)) ** 3), dict(tail=dict(turn=(0, 0, 26 * sin(4 * k) * max(0, sin(k)))))), 24)
    loop(arm, "graze", 3.0, lambda k: join(at(-0.05, 0, (9, 0, 0)), T(hindL=(-9, 0, 0), hindR=(-9, 0, 0), foreL=(-20, 0, 0), foreR=(2, 0, 0), neck=(104 + 4 * sin(3 * k), 8 * sin(k), 0), head=(-44 + 5 * sin(3 * k), 0, 0)), dict(tail=dict(turn=(0, 0, 20 * sin(3 * k))))), 18)
    loop(arm, "walk", 0.8, lambda k: join(at(0.012 * cos(2 * k), 0, (1.5 * sin(2 * k), 0, 2 * sin(k))), legs(k, 24, 34, pi / 2), head(6 * sin(2 * k), 0, 6)), 12)
    loop(arm, "run", 0.42, lambda k: join(at(0.07 * max(0, sin(k)), 0, (9 * cos(k), 0, 0)), legs(k, 46, 56, 0.6), head(10 * cos(k), 0, 26), dict(tail=dict(turn=(-20, 0, 0)))), 12)
    cry = join(at(0, 0, (-3, 0, 0)), T(neck=(-22, 0, 0), head=(-14, 0, 4), earL=(0, 0, 22), earR=(0, 0, -22)))
    moved(arm, "talk", [(0, join(at(), head())), (0.18, cry), (0.3, join(cry, T(head=(-20, 0, -4)))), (0.42, cry), (0.55, join(cry, T(head=(-20, 0, 4)))), (0.9, join(at(), head()))])
    hop = join(at(0.34, 0, (-10, 0, 0)), T(foreL=(-40, 0, 0), foreR=(-30, 0, 0), hindL=(34, 0, 0), hindR=(40, 0, 0), forelowL=(60, 0, 0), forelowR=(50, 0, 0)), head(-10, 0, 40))
    moved(arm, "hop", [(0, join(at(), head())), (0.12, join(at(-0.09, 0, (4, 0, 0)), head(14, 0, 0))), (0.3, hop), (0.48, join(at(-0.06, 0, (5, 0, 0)), head(12, 0, 20))), (0.65, join(at(), head()))])
    return arm


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
look = args[args.index("--look") + 1] if "--look" in args else None
names = [*KINDS, "m2-goat"]
for name in [a for a in args if a in names] or names:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S.MATERIALS.clear()
    if name in KINDS:
        arm = person(dict(KINDS[name], name=name, faces=1300))
        resident_moves(arm)
        shots, size, mid = [("idle", 0, 40), ("talk", 0.4, 20), ("wave", 0.25, 0)], 2.3, 0.9
    else:
        arm = pepper()
        shots, size, mid = [("idle", 0.9, 40), ("graze", 0.4, 60), ("walk", 0.2, 80), ("run", 0.1, 80), ("run", 0.3, 80), ("talk", 0.3, 50), ("hop", 0.3, 80)], 1.7, 0.6
    path = os.path.join(here, "..", "assets", name + ".glb")
    save(path)
    print("MADE", name, os.path.getsize(path) // 1024, "KB", {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"}, len(arm.data.bones), "bones")
    if look:
        picture(os.path.join(look, name + ".png"), arm, shots, (0, 35, 180), size, mid, 250, cols=6 if name in KINDS else 5)
