"""The people of region 3, the drowned coast: Femke, Joost and Mirre.

    Blender -b --factory-startup -P people3.py -- [m3-femke ...] [--look folder]
"""

import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.join(here, "..", "..", "art-tool", "blender")]
from people import BROWN, PALE, WHITE, hair, pi, sin, cos  # noqa: E402
from people2 import LEATHER, tails  # noqa: E402
from produce import produce, resident  # noqa: E402
from sculpt import turn  # noqa: E402

SEA, SEA2, STRAW, CORAL = "#3aa6a0", "#2f8791", "#e0c27a", "#e8804e"


def femke(o, c, f, P, H, R):
    """Mends nets: a wide straw hat, a turquoise dress, a net with floats over the shoulder."""
    hair(c, o, H, R, "short")
    c.egg(H(0, -0.03, -0.18), R(0.075, 0.07, 0.065), o["hair"], "head", 0.012)
    c.egg(H(0, 0.1, -0.02), R(0.3, 0.022, 0.29), STRAW, "head", 0.008)
    c.egg(H(0, 0.15, -0.02), R(0.185, 0.105, 0.18), STRAW, "head", 0.01)
    c.egg(H(0, 0.118, -0.02), R(0.194, 0.022, 0.19), CORAL, "head", 0.003)
    tails(c, P, SEA, 0.26, SEA2, 0.8)
    c.egg(P(0, 0.715), (0.17, 0.028, 0.135), WHITE, "hips", 0.004)
    c.egg(P(0, 1.055, 0.01), (0.12, 0.035, 0.105), WHITE, "chest", 0.006)
    # The net lies in a thick fold from one shoulder to the other hip.
    p = [(-0.16, 1.08, 0.05), (-0.03, 0.95, 0.15), (0.12, 0.79, 0.15), (0.2, 0.66, 0.03)]
    for i in range(3):
        c.rod(P(*p[i]), P(*p[i + 1]), 0.045, 0.045, "#54708a", ("chest", "chest", "spine")[i], 0.01)
        c.egg(P(*[(p[i][k] + p[i + 1][k]) / 2 + (0.035 if k == 2 else 0) for k in range(3)]), (0.036, 0.036, 0.03), (CORAL, STRAW, CORAL)[i], ("chest", "chest", "spine")[i], 0.003)


def joost(o, c, f, P, H, R):
    """A ferryman whose ferry the sea has taken: blue jacket, flat cap, white whiskers, and still the oar."""
    hair(c, o, H, R, "short")
    c.egg(H(0, 0.12, -0.01), R(0.205, 0.075, 0.2), "#33485f", "head", 0.01)
    c.box(H(0, 0.095, 0.185), R(0.12, 0.013, 0.07), "#26374a", "head", 0.006, 0.01, turn(12))
    # A blue jacket, open over the white shirt.
    c.box(P(0, 0.95, 0.105), (0.055, 0.12, 0.03), "#f3efe2", "chest", 0.01, 0.02)
    c.box(P(0, 0.77, 0.16), (0.032, 0.08, 0.03), "#f3efe2", "spine", 0.01, 0.02)
    c.egg(P(0, 0.64), (0.18, 0.05, 0.14), LEATHER, "hips", 0.004)
    c.egg(P(0, 1.08, 0.0), (0.105, 0.045, 0.095), CORAL, "chest", 0.008)
    c.rod(P(0.36, 0.35, 0.13), P(0.36, 1.75, 0.09), 0.022, 0.024, "#c4b596", "root", 0.002)
    c.box(P(0.36, 0.2, 0.135), (0.07, 0.22, 0.014), "#d9ccb0", "root", 0.01, 0.01)
    c.box(P(0.36, 0.06, 0.135), (0.072, 0.05, 0.016), SEA2, "root", 0.003, 0.01)


def mirre(o, c, f, P, H, R):
    """Collects bottles that the sea brings: two plaits, bare feet, a basket on her back full of green glass."""
    hair(c, o, H, R, "short")
    for s in (-1, 1):
        for i in range(3):
            c.egg(H((0.17 + 0.035 * i) * s, 0.02 - 0.07 * i, -0.06), R(0.045 - 0.006 * i, 0.05, 0.045 - 0.006 * i), o["hair"], "head", 0.008)
        c.egg(H(0.25 * s, -0.165, -0.06), R(0.03, 0.022, 0.03), CORAL, "head", 0.003)
    for x in (-0.08, 0.0, 0.08):
        c.egg(H(x, 0.085, 0.135 - x * x), R(0.05, 0.035, 0.026), o["hair"], "head", 0.012)
    tails(c, P, "#f0d9a8", 0.42, CORAL, 0.9)
    for s in (-1, 1):
        c.rod(P(0.1 * s, 1.05, 0.1), P(0.1 * s, 0.78, 0.13), 0.02, 0.02, LEATHER, "chest", 0.004)
    c.rod(P(0, 0.72, -0.2), P(0, 1.0, -0.23), 0.105, 0.135, "#b98a5a", "chest", 0.01)
    c.rod(P(0, 1.0, -0.23), P(0, 1.02, -0.232), 0.142, 0.142, "#8a5f38", "chest", 0.004)
    for x, z, h, k in ((-0.06, -0.26, 0.3, "#4f9a72"), (0.06, -0.25, 0.36, "#7fc0a8"), (0.0, -0.31, 0.24, "#3aa6a0")):
        f.rod(P(x, 1.0, z), P(x, 1.0 + h * 0.55, z), 0.042, 0.038, k, "chest", 0.002)
        f.rod(P(x, 1.0 + h * 0.55, z), P(x, 1.0 + h, z), 0.018, 0.018, k, "chest", 0.01)


KINDS = {
    "m3-femke": dict(wear=femke, skin=BROWN, cheek="#a2543c", hair="#2a1c1e", shirt=SEA, cuff=WHITE, legs="#2f6f78", boots="#8a5f38", boots2="#a5774a", tall=1.03, wide=1.0),
    "m3-joost": dict(wear=joost, skin="#d99a78", hair="#ece8de", beard="full", shirt="#33638e", cuff="#f3efe2", legs="#33485f", boots="#26374a", boots2="#54708a", tall=1.1, wide=1.18, belly=0.8, hand=1.3),
    "m3-mirre": dict(wear=mirre, skin=PALE, hair="#c9603c", shirt="#7fc0b4", cuff="#7fc0b4", legs="#f3c6a0", boots="#f3c6a0", boots2="#e8b088", tall=0.72, wide=0.8, head=1.08),
}
if __name__ == "__main__":
    produce({n: resident(n, k) for n, k in KINDS.items()})
