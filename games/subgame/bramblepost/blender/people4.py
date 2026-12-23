"""The people of region 4, the high pass: Halvar, Signe and Tove.

    Blender -b --factory-startup -P people4.py -- [m4-halvar ...] [--look folder]
"""

import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.join(here, "..", "..", "art-tool", "blender")]
from people import PALE, WARM, WHITE, cos, hair, pi, sin  # noqa: E402
from people2 import LEATHER, tails  # noqa: E402
from produce import produce, resident  # noqa: E402

FLEECE, NAVY, TEAL, BERRY, MOSS, ICE = "#efe6d4", "#38507c", "#3f8fa3", "#9c3f5c", "#6f8a5a", "#8cc4e0"


def fur(c, at, r, n, size, bone, color=FLEECE):
    """A thick ring of fleece."""
    for i in range(n):
        a = 2 * pi * i / n
        c.egg((at[0] + r[0] * sin(a), at[1], at[2] + r[1] * cos(a)), (size,) * 3, color, bone, 0.02)


def sleeves(c, P, color, cuff):
    """Long sleeves: person() makes them end at the elbow."""
    for side, s in (("L", -1), ("R", 1)):
        el, ha = (0.295 * s, 0.848, 0.0), (0.404 * s, 0.692, 0.015)
        c.rod(P(*el), P(*ha), 0.062, 0.058, color, "fore" + side, 0.012)
        c.rod(P(0.392 * s, 0.71, 0.013), P(0.404 * s, 0.692, 0.015), 0.068, 0.068, cuff, "fore" + side, 0.006)


def halvar(o, c, f, P, H, R):
    """Has kept the cable for thirty years: a long navy coat with fleece, a cap with ear flaps, a coil of cable on his shoulder."""
    hair(c, o, H, R, "short")
    c.egg(H(0, 0.115, -0.015), R(0.215, 0.115, 0.215), LEATHER, "head", 0.012)
    c.box(H(0, 0.125, 0.175), R(0.135, 0.055, 0.035), FLEECE, "head", 0.02, 0.03)
    for s in (-1, 1):
        c.egg(H(0.195 * s, -0.02, -0.01), R(0.04, 0.12, 0.085), LEATHER, "head", 0.012)
        c.egg(H(0.2 * s, -0.09, 0.0), R(0.045, 0.045, 0.08), FLEECE, "head", 0.01)
    tails(c, P, NAVY, 0.3, FLEECE, 0.5)
    sleeves(c, P, NAVY, FLEECE)
    p = P(0, 1.085, 0.0)
    fur(c, p, (0.12, 0.105), 9, 0.055, "chest")
    c.egg(P(0, 0.715), (0.185, 0.03, 0.15), LEATHER, "hips", 0.004)
    c.box(P(0, 0.715, 0.15), (0.035, 0.03, 0.014), "#aab4c0", "hips", 0.003, 0.006)
    # Cable over the shoulder: rings that hang from the left side to the hip.
    for k in (0.0, 0.03):
        q = [(-0.17, 1.1, 0.02 + k), (-0.06, 1.0, 0.15 + k), (0.1, 0.84, 0.175 + k), (0.2, 0.72, 0.06 + k)]
        for i in range(3):
            c.rod(P(*q[i]), P(*q[i + 1]), 0.02, 0.02, "#59677a", ("chest", "chest", "spine")[i], 0.003)
    # A wrench at the belt.
    c.rod(P(-0.2, 0.72, 0.08), P(-0.22, 0.5, 0.1), 0.017, 0.017, "#8a97a8", "hips", 0.002)
    c.egg(P(-0.225, 0.47, 0.1), (0.045, 0.04, 0.018), "#8a97a8", "hips", 0.004)


def signe(o, c, f, P, H, R):
    """Bakes in the hut: a wide apron over a berry red dress, a kerchief, sleeves rolled up."""
    hair(c, o, H, R, "bun")
    c.egg(H(0, 0.09, -0.03), R(0.2, 0.125, 0.2), WHITE, "head", 0.012)
    c.rod(H(0, 0.0, -0.2), H(0, -0.09, -0.25), 0.05, 0.012, WHITE, "head", 0.012)
    c.egg(H(0, 0.045, -0.02), R(0.204, 0.026, 0.202), BERRY, "head", 0.006)
    tails(c, P, BERRY, 0.2, "#7f3049", 0.9)
    c.box(P(0, 0.9, 0.165), (0.1, 0.15, 0.016), WHITE, "chest", 0.01, 0.015)
    c.box(P(0, 0.52, 0.21), (0.13, 0.17, 0.014), WHITE, "hips", 0.012, 0.014)
    c.egg(P(0, 0.715), (0.185, 0.026, 0.155), WHITE, "hips", 0.004)
    c.egg(P(0, 1.07, 0.0), (0.12, 0.035, 0.1), FLEECE, "chest", 0.01)


def tove(o, c, f, P, H, R):
    """Waits for the snow post: a cap with a bobble, a scarf that is too long, mittens on a string."""
    hair(c, o, H, R, "short")
    for s in (-1, 1):
        c.egg(H(0.17 * s, -0.09, 0.03), R(0.05, 0.075, 0.05), o["hair"], "head", 0.02)
    c.egg(H(0, 0.12, -0.02), R(0.205, 0.13, 0.205), "#e8904e", "head", 0.012)
    c.egg(H(0, 0.075, -0.01), R(0.222, 0.04, 0.22), FLEECE, "head", 0.01)
    c.egg(H(0, 0.285, -0.03), R(0.07, 0.07, 0.07), FLEECE, "head", 0.008)
    tails(c, P, ICE, 0.46, FLEECE, 0.8)
    sleeves(c, P, ICE, FLEECE)
    c.egg(P(0, 1.07, 0.01), (0.135, 0.06, 0.12), TEAL, "chest", 0.012)
    c.box(P(0.07, 0.86, 0.165), (0.045, 0.17, 0.02), TEAL, "chest", 0.014, 0.012)
    c.box(P(0.07, 0.68, 0.17), (0.046, 0.03, 0.02), FLEECE, "chest", 0.003, 0.01)
    c.box(P(-0.03, 0.78, -0.2), (0.13, 0.13, 0.045), LEATHER, "chest", 0.012, 0.025)
    c.box(P(-0.03, 0.82, -0.25), (0.08, 0.055, 0.01), WHITE, "chest", 0.003, 0.004)


KINDS = {
    "m4-halvar": dict(wear=halvar, skin=WARM, hair="#b9b2ae", beard="full", shirt=NAVY, cuff=NAVY, glove=LEATHER, glove2=FLEECE, legs="#4a4458", boots="#5b4030", boots2=FLEECE, tall=1.16, wide=1.22, belly=0.5),
    "m4-signe": dict(wear=signe, skin=PALE, cheek="#e58a78", hair="#d9a860", shirt=BERRY, cuff=WHITE, legs="#5b4a5e", boots="#6e4630", boots2="#8a5f38", tall=1.0, wide=1.18, belly=0.7),
    "m4-tove": dict(wear=tove, skin=WARM, cheek="#e0705a", hair="#5b3a2c", shirt=ICE, cuff=ICE, glove="#e8904e", glove2=FLEECE, legs="#4f6a8a", boots=LEATHER, boots2=FLEECE, tall=0.72, wide=0.86, head=1.08),
}
if __name__ == "__main__":
    produce({n: resident(n, k) for n, k in KINDS.items()})
