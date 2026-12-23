"""The one new face of region 5: Jorun, the last courier, Odila's daughter.

    Blender -b --factory-startup -P people5.py -- [m5-jorun] [--look folder]
"""

import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.join(here, "..", "..", "art-tool", "blender")]
from people import PALE, WHITE, hair  # noqa: E402
from people2 import LEATHER, tails  # noqa: E402
from people4 import sleeves  # noqa: E402
from produce import produce, resident  # noqa: E402
from sculpt import turn  # noqa: E402

WINE, WINE2, BRASS = "#8a2f4c", "#6e2440", "#a07a48"


def jorun(o, c, f, P, H, R):
    """Ten years inside the bramble: a courier's coat that has faded to wine red, a grey lock in the plait, letters in the bag."""
    hair(c, o, H, R, "short")
    # A long plait over the shoulder and a fringe.
    for i in range(6):
        c.egg(H(0.13 + 0.012 * i, -0.02 - 0.075 * i, 0.0 + 0.028 * min(i, 4)), R(0.052 - 0.004 * i, 0.052, 0.048 - 0.004 * i), "#cfc6bf" if i in (2, 4) else o["hair"], "head" if i < 3 else "chest", 0.008)
    for x in (-0.09, 0.0, 0.09):
        c.egg(H(x, 0.105, 0.125 - 1.2 * x * x), R(0.06, 0.04, 0.03), o["hair"], "head", 0.012)
    tails(c, P, WINE, 0.34, WINE2, 0.7)
    sleeves(c, P, WINE, "#f2e4c6")
    # A wide collar, a double row of dull buttons, the belt of the bag.
    c.egg(P(0, 1.075, 0.0), (0.15, 0.05, 0.13), "#f2e4c6", "chest", 0.01)
    for s in (-1, 1):
        for y in (0.97, 0.89, 0.81):
            c.egg(P(0.055 * s, y, 0.128), (0.014, 0.014, 0.01), BRASS, "chest", 0.002)
    p = [(-0.16, 1.07, 0.05), (-0.02, 0.93, 0.15), (0.13, 0.78, 0.145), (0.21, 0.68, 0.04)]
    for i in range(3):
        c.rod(P(*p[i]), P(*p[i + 1]), 0.022, 0.022, LEATHER, ("chest", "chest", "spine")[i], 0.003)
    c.box(P(0.25, 0.56, 0.0), (0.05, 0.12, 0.14), LEATHER, "hips", 0.008, 0.02, turn(0, 0, 8))
    c.box(P(0.235, 0.7, 0.03), (0.012, 0.07, 0.09), WHITE, "hips", 0.002, 0.004, turn(14, 0, 8))
    c.box(P(0.255, 0.69, -0.05), (0.012, 0.07, 0.08), "#f0b8b4", "hips", 0.002, 0.004, turn(-12, 0, 8))
    c.egg(P(0, 0.715), (0.17, 0.026, 0.135), LEATHER, "hips", 0.004)


KINDS = {
    "m5-jorun": dict(wear=jorun, skin=PALE, cheek="#d98a7c", hair="#7a3a2c", shirt=WINE, cuff=WINE, legs="#4a3a4e", boots="#4a2f28", boots2="#8a5432", tall=1.08, wide=0.98),
}
if __name__ == "__main__":
    produce({n: resident(n, k) for n, k in KINDS.items()})
