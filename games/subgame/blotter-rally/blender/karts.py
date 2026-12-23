"""The eight drivers in their vehicles, and the axle with its two wheels.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P karts.py -- [names] [--look folder]

Writes ../assets/kart-<name>.glb and axle.glb. Everybody is made of something found on a desk. Bones: cart, body, head and
two arms. The clip `lean` is not a movement but a row of poses from far left (0 s) over upright (0.5 s) to far right (1 s):
the game chooses the time by how hard the kart turns.
"""

import math
import os
import sys

import bpy
import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "..", "art-tool", "blender"))
import forge  # noqa: E402
import sculpt as S  # noqa: E402
from forge import Forge, count  # noqa: E402
from sculpt import Clay, bake, dress, motion, picture, save, skeleton  # noqa: E402

forge.FRONT = S.FRONT = -1  # mostly seen from behind
OUT = os.path.join(here, "..", "assets")
V = lambda *a: np.array(a, float)  # noqa: E731
SIDES = ((-1, "L"), (1, "R"))
BONES = {"cart": (None, V(0, 0.3, 0), V(0, 0.6, 0)), "body": ("cart", V(0, 0.55, -0.25), V(0, 0.95, -0.25)), "head": ("body", V(0, 1.0, -0.25), V(0, 1.4, -0.25)),
         "armL": ("body", V(-0.24, 0.9, -0.2), V(-0.17, 0.82, 0.16)), "armR": ("body", V(0.24, 0.9, -0.2), V(0.17, 0.82, 0.16))}
DARK, STEEL, CREAM, WOOD, INK = "#343844", "#c3c9d2", "#fbf3e0", "#ecc796", "#23262e"
TAU = 2 * math.pi


# ───────── vehicles ─────────

def base(f, color=DARK, trim=STEEL):
    f.block((0, 0.3, 0), (0.86, 0.14, 1.5), color, 0.04)
    f.block((0, 0.3, 0.8), (1.02, 0.13, 0.12), trim, 0.03)
    f.block((0, 0.3, -0.8), (1.02, 0.13, 0.12), trim, 0.03)
    f.pipe([(0, 0.62, 0.42), (0, 0.8, 0.22)], 0.03, DARK, 5)
    f.hoop((0, 0.82, 0.2), 0.15, 0.028, DARK, (-55, 0, 0), 10, 5)


def sharpener(f):
    f.plate((0, 0.52, 0), [(-0.72, -0.17), (0.78, -0.17), (0.5, 0.18), (0.12, 0.18), (0, 0.02), (-0.42, 0.02), (-0.52, 0.3), (-0.72, 0.24)], 0.92, "#e8574a", 0.05, turn=(0, -90, 0))
    f.block((0, 0.68, 0.5), (0.72, 0.04, 0.5), STEEL, 0.01, turn=(28, 0, 0))
    f.lathe((0, 0.7, 0.48), [(0.08, 0), (0.06, 0.05), (0, 0.06)], DARK, 7, turn=(28, 0, 0))
    f.pipe([(0.3, 0.5, -0.76), (0.42, 0.62, -0.86), (0.36, 0.78, -0.94), (0.22, 0.8, -0.9)], [0.06, 0.05, 0.04, 0.02], WOOD, 5)


def matchbox(f):
    f.block((0, 0.5, 0.05), (1.0, 0.36, 1.36), "#f2b33d", 0.03)
    for s in (-1, 1):
        f.block((s * 0.5, 0.5, 0.05), (0.03, 0.24, 1.2), "#6a4a3a", 0)
    f.block((0, 0.7, 0.42), (0.7, 0.03, 0.5), CREAM, 0)
    f.lathe((0, 0.72, 0.42), [(0.18, 0), (0, 0.02)], "#e8574a", 9)
    f.block((0, 0.68, -0.3), (0.8, 0.04, 0.6), "#d8c49a", 0)
    for i in range(5):
        x = -0.32 + i * 0.16
        t = (-32 + (i * 13 % 9), (i - 2) * 5, 0)
        f.lathe((x, 0.6, -0.56), [(0.035, 0), (0.035, 0.46)], WOOD, 4, turn=t)
        f.lathe((x, 0.6, -0.56), [(0.03, 0.44), (0.062, 0.5), (0.05, 0.58), (0, 0.62)], "#e0452f", 6, turn=t)


def paper(f):
    a, b = "#fff6ec", "#f29ab0"
    f.plate((0, 0.52, 0), [(-0.78, 0.3), (-0.66, -0.16), (0.5, -0.16), (0.98, -0.1), (0.36, 0.2), (0, 0.06), (-0.5, 0.06)], 0.8, a, 0, turn=(0, -90, 0), color2="#ffe3dc")
    for s in (-1, 1):
        f.plate((s * 0.44, 0.5, 0), [(-0.92, 0.34), (-0.6, -0.12), (0.7, -0.12), (0.2, 0.16)], 0.05, b, 0, turn=(0, -90 - s * 7, 0))
        f.plate((s * 0.5, 0.72, -0.72), [(-0.3, -0.12), (0.22, -0.18), (-0.3, 0.32)], 0.04, a, 0, turn=(0, -90, s * 14))
    f.plate((0, 0.6, 0.55), [(-0.3, 0), (0.3, 0), (0, 0.5)], 0.03, b, 0, turn=(74, 0, 0))


def spool(f):
    f.lathe((0, 0.58, 0), [(0.0, -0.78), (0.44, -0.78), (0.5, -0.72), (0.5, -0.6), (0.34, -0.55)], WOOD, 14, turn=(90, 0, 0))
    f.lathe((0, 0.58, 0), [(0.34, 0.55), (0.5, 0.6), (0.5, 0.72), (0.44, 0.78), (0.0, 0.78)], WOOD, 14, turn=(90, 0, 0))
    for i in range(7):
        y = -0.55 + i * 0.157
        f.lathe((0, 0.55, 0), [(0.36, y), (0.41, y + 0.03), (0.41, y + 0.127), (0.36, y + 0.157)], "#3f9bd0" if i % 2 else "#58b0e0", 14, turn=(90, 0, 0), vary=0)
    f.lathe((0, 0.58, 0), [(0.14, 0.785), (0, 0.79)], "#7a5a3a", 9, turn=(90, 0, 0))
    f.block((0, 0.86, -0.42), (0.6, 0.3, 0.1), "#e8574a", 0.04, turn=(-12, 0, 0))


def stapler(f):
    f.plate((0, 0.5, 0), [(-0.74, -0.14), (0.84, -0.14), (0.9, 0), (0.7, 0.12), (0.1, 0.2), (0, 0.06), (-0.45, 0.06), (-0.56, 0.4), (-0.78, 0.36)], 0.72, "#2f9a90", 0.05, turn=(0, -90, 0))
    f.block((0, 0.44, 0.84), (0.56, 0.2, 0.16), STEEL, 0.02)
    f.block((0, 0.74, -0.68), (0.74, 0.14, 0.2), "#f2b33d", 0.04)
    for s in (-1, 1):
        f.block((s * 0.38, 0.46, 0.05), (0.05, 0.12, 1.2), "#f2b33d", 0)
        f.lathe((s * 0.26, 0.62, 0.72), [(0.09, 0), (0.07, 0.05), (0, 0.06)], "#fff3b0", 8, turn=(70, 0, 0), shine=True)


def dispenser(f):
    f.plate((0, 0.52, 0), [(-0.76, -0.16), (0.86, -0.16), (0.92, 0.02), (0.5, 0.1), (0.1, 0.12), (0, 0.04), (-0.4, 0.04), (-0.44, 0.34), (-0.62, 0.42), (-0.78, 0.3)], 0.8, "#5b4a86", 0.05, turn=(0, -90, 0))
    f.lathe((0, 0.68, -0.62), [(0.14, -0.2), (0.34, -0.2), (0.34, 0.2), (0.14, 0.2)], "#f7d85a", 14, turn=(0, 0, 90))
    for i in range(7):
        f.plate((-0.33 + i * 0.11, 0.6, 0.92), [(-0.055, 0), (0.055, 0), (0, 0.1)], 0.03, STEEL, 0)
    f.block((0, 0.615, 0.62), (0.6, 0.02, 0.5), "#f7d85a", 0, turn=(8, 0, 0))


def cap(f):
    f.lathe((0, 0.36, 0), [(0.0, 0), (0.62, 0), (0.86, 0.1), (0.8, 0.24), (0.62, 0.33), (0.5, 0.33), (0.46, 0.2), (0, 0.2)], "#e8574a", 18, squash=1.0)
    for i in range(18):
        a = i * TAU / 18
        f.block((math.sin(a) * 0.86, 0.44, math.cos(a) * 0.86), (0.13, 0.16, 0.09), CREAM if i % 2 else "#e8574a", 0.02, turn=(0, math.degrees(a), 0))
    f.lathe((0, 0.66, 0.62), [(0.13, 0), (0.09, 0.06), (0, 0.08)], "#fff3b0", 9, turn=(50, 0, 0), shine=True)


def bottle(f):
    f.block((0, 0.54, -0.06), (0.98, 0.4, 1.16), "#3f55b0", 0.12, color2="#5f7ad0")
    f.lathe((0, 0.56, 0.5), [(0.26, 0), (0.2, 0.14), (0.24, 0.18)], "#5f7ad0", 12, turn=(90, 0, 0))
    f.lathe((0, 0.56, 0.66), [(0.22, 0), (0.19, 0.24), (0, 0.26)], "#c98f58", 11, turn=(90, 0, 0))
    f.block((0, 0.755, 0.24), (0.6, 0.02, 0.36), CREAM, 0)
    f.lathe((0, 0.77, 0.24), [(0.1, 0), (0, 0.015)], "#3f55b0", 7)
    f.block((0, 0.82, -0.56), (0.7, 0.24, 0.1), "#3f55b0", 0.05, turn=(-12, 0, 0))


# ───────── drivers ─────────
# c: soft pieces on any bone; h: hard pieces that turn with the head; b: hard pieces of the body.

def eyes(c, z, y=1.2, x=0.1, r=0.042, color=INK, bone="head"):
    for s, _ in SIDES:
        c.egg((s * x, y, z), (r, r * 1.35, r * 0.7), color, bone, 0.004)


def arms(c, color, hand, r=0.06):
    for s, n in SIDES:
        a, m, e = V(0.24 * s, 0.9, -0.2), V(0.33 * s, 0.79, 0.0), V(0.17 * s, 0.84, 0.17)
        c.rod(a, m, r, r * 0.9, color, "arm" + n, 0.02)
        c.rod(m, e, r * 0.9, r * 0.8, color, "arm" + n, 0.02)
        c.egg(e, (r * 1.15,) * 3, hand, "arm" + n, 0.01)


def stub(c, h, b):
    b.lathe((0, 0.5, -0.25), [(0.25, 0.0), (0.26, 0.5)], "#f2b33d", 6, smooth=False, color2="#f8c65a")
    b.lathe((0, 0.5, -0.25), [(0.27, 0.0), (0.27, 0.1)], STEEL, 6, smooth=False)
    h.lathe((0, 1.0, -0.25), [(0.26, 0), (0.26, 0.22), (0.1, 0.56)], "#f8c65a", 6, smooth=False)
    h.lathe((0, 1.22, -0.25), [(0.265, 0), (0.1, 0.35)], WOOD, 6, smooth=False)
    h.lathe((0, 1.56, -0.25), [(0.105, 0), (0, 0.24)], "#3a3f4c", 6)
    eyes(c, 0.0, 1.16, 0.1, 0.04)
    arms(c, "#f2b33d", CREAM, 0.05)


def gomu(c, h, b):
    c.egg((0, 0.78, -0.25), (0.27, 0.32, 0.25), "#ffffff", "body", 0.03)
    b.lathe((0, 0.62, -0.25), [(0.285, 0), (0.3, 0.14), (0.285, 0.28)], "#4a7fd0", 12)
    c.egg((0, 1.26, -0.25), (0.31, 0.28, 0.27), "#ffffff", "head", 0.03)
    c.egg((0, 1.18, -0.02), (0.11, 0.08, 0.08), "#f7cfcf", "head", 0.03)
    c.egg((0, 1.22, 0.06), (0.035, 0.025, 0.02), INK, "head", 0.004)
    for s, _ in SIDES:
        c.egg((s * 0.22, 1.5, -0.27), (0.1, 0.1, 0.06), "#ffffff", "head", 0.03)
        c.egg((s * 0.22, 1.5, -0.32), (0.06, 0.06, 0.03), "#f3b6b4", "head", 0.01)
    eyes(c, -0.01, 1.29, 0.12, 0.034)
    arms(c, "#ffffff", "#f7cfcf", 0.075)


def orizu(c, h, b):
    b.plate((0, 0.78, -0.27), [(-0.3, 0.1), (0, -0.3), (0.3, 0.1), (0, 0.34)], 0.34, "#fff6ec", 0, turn=(0, 90, 0), color2="#f7c3cc")
    h.plate((0, 1.16, -0.2), [(-0.14, -0.22), (0.12, -0.24), (0.1, 0.22), (0.42, 0.12), (0.12, 0.4), (-0.12, 0.3)], 0.2, "#fff6ec", 0, turn=(0, -90, 0), color2="#ffffff")
    h.plate((0, 1.42, 0.16), [(-0.12, 0.08), (0.2, -0.04), (-0.12, -0.03)], 0.1, "#e8574a", 0, turn=(0, -90, 0))
    b.plate((0, 0.95, -0.6), [(-0.1, -0.2), (0.12, -0.16), (-0.34, 0.42)], 0.12, "#f29ab0", 0, turn=(0, -90, 0))
    for s, _ in SIDES:
        c.egg((s * 0.105, 1.42, -0.06), (0.02, 0.045, 0.035), INK, "head", 0.004)
    arms(c, "#fff6ec", "#f29ab0", 0.055)


def pim(c, h, b):
    b.lathe((0, 0.5, -0.25), [(0.2, 0), (0.3, 0.06), (0.17, 0.22), (0.16, 0.5)], "#e0452f", 12)
    h.lathe((0, 1.0, -0.25), [(0.16, 0), (0.17, 0.05), (0.32, 0.14), (0.34, 0.36), (0.29, 0.44), (0, 0.48)], "#ff6a52", 14)
    h.lathe((0, 1.46, -0.25), [(0.05, 0), (0.035, 0.24), (0, 0.3)], STEEL, 6)
    eyes(c, 0.08, 1.24, 0.11, 0.042, "#fffaf0")
    eyes(c, 0.105, 1.235, 0.105, 0.024)
    arms(c, "#e0452f", CREAM, 0.05)


def bolt(c, h, b):
    b.block((0, 0.76, -0.25), (0.44, 0.48, 0.34), "#9fb2c2", 0.05, color2="#c2d2de")
    b.block((0, 0.78, -0.43), (0.26, 0.2, 0.04), "#f2b33d", 0.01)
    h.block((0, 1.26, -0.24), (0.56, 0.42, 0.42), "#b9cad6", 0.06)
    h.block((0, 1.27, -0.02), (0.44, 0.22, 0.03), "#2b3b55", 0.01)
    for s, _ in SIDES:
        h.block((s * 0.11, 1.27, 0.0), (0.09, 0.1, 0.02), "#8ff0e0", 0.01, shine=True)
        h.lathe((s * 0.28, 1.26, -0.24), [(0.09, 0), (0.07, 0.07), (0, 0.08)], "#f2b33d", 8, turn=(0, 0, -90 * s))
    h.pipe([(0, 1.46, -0.24), (0, 1.66, -0.24)], 0.02, STEEL, 5)
    h.lathe((0, 1.68, -0.24), [(0, -0.05), (0.055, 0), (0, 0.055)], "#e8574a", 7, shine=True)
    arms(c, "#8ea2b2", "#f2b33d", 0.05)


def moku(c, h, b):
    w, d = "#e2b77e", "#a8743f"
    c.egg((0, 0.62, -0.25), (0.18, 0.13, 0.15), w, "body", 0.01)
    c.egg((0, 0.74, -0.25), (0.09, 0.07, 0.09), d, "body", 0.01)
    c.egg((0, 0.9, -0.25), (0.23, 0.16, 0.16), w, "body", 0.01)
    c.egg((0, 1.05, -0.25), (0.07, 0.06, 0.07), d, "head", 0.01)
    c.egg((0, 1.31, -0.24), (0.22, 0.27, 0.22), w, "head", 0.01, None, "#f2d3a2")
    h.lathe((0, 1.34, -0.24), [(0.228, 0), (0.235, 0.05), (0.21, 0.1)], "#5b4a86", 14, turn=(-8, 0, 0))
    eyes(c, -0.045, 1.27, 0.08, 0.03)
    arms(c, w, d, 0.055)


def wata(c, h, b):
    for x, y, z, r in ((0, 0.76, -0.27, 0.27), (0.17, 0.68, -0.2, 0.17), (-0.17, 0.68, -0.2, 0.17), (0.12, 0.86, -0.38, 0.17), (-0.14, 0.84, -0.38, 0.17)):
        c.egg((x, y, z), (r, r * 0.92, r), "#ffffff", "body", 0.02, None, "#eef3fb")
    c.egg((0, 1.18, -0.16), (0.19, 0.22, 0.19), "#4a4456", "head", 0.01)
    for x, y, z, r in ((0, 1.42, -0.24, 0.2), (0.16, 1.36, -0.26, 0.14), (-0.16, 1.36, -0.26, 0.14), (0, 1.3, -0.38, 0.17)):
        c.egg((x, y, z), (r, r * 0.9, r), "#ffffff", "head", 0.02)
    for s, _ in SIDES:
        c.egg((s * 0.25, 1.2, -0.18), (0.1, 0.045, 0.06), "#4a4456", "head", 0.02, S.turn(0, 0, -s * 24))
    eyes(c, 0.02, 1.2, 0.08, 0.036, "#fffaf0")
    eyes(c, 0.04, 1.195, 0.077, 0.02)
    arms(c, "#4a4456", "#4a4456", 0.05)


def nib(c, h, b):
    d = "#2f3f74"
    c.egg((0, 0.8, -0.25), (0.27, 0.34, 0.25), d, "body", 0.03)
    c.egg((0, 0.78, -0.12), (0.2, 0.27, 0.16), "#ffffff", "body", 0.01)
    c.egg((0, 1.26, -0.24), (0.25, 0.25, 0.24), d, "head", 0.03)
    for s, _ in SIDES:
        c.egg((s * 0.09, 1.25, -0.1), (0.11, 0.13, 0.11), "#ffffff", "head", 0.01)
    c.egg((0, 1.2, 0.05), (0.06, 0.035, 0.09), "#f2a52c", "head", 0.005)
    eyes(c, 0.005, 1.28, 0.09, 0.03)
    b.hoop((0, 1.03, -0.24), 0.2, 0.06, "#e8574a", (0, 0, 0), 12, 6)
    b.block((0.12, 0.94, -0.47), (0.11, 0.26, 0.05), "#e8574a", 0.02, turn=(-14, 0, 10))
    arms(c, d, d, 0.06)


KARTS = {
    "stub": (sharpener, stub), "gomu": (matchbox, gomu), "orizu": (paper, orizu), "pim": (spool, pim),
    "bolt": (stapler, bolt), "moku": (dispenser, moku), "wata": (cap, wata), "nib": (bottle, nib),
}


# ───────── movements ─────────

def pose(body=(0, 0, 0), head=(0, 0, 0), left=(0, 0, 0), right=(0, 0, 0), up=0.0, cart=(0, 0, 0)):
    return {"cart": dict(turn=cart), "body": dict(turn=body, move=(0, up, 0)), "head": dict(turn=head), "armL": dict(turn=left), "armR": dict(turn=right)}


def motions(arm):
    motion(arm, "lean", [(i / 8, pose((-3 - 2 * abs(k), 6 * k, -15 * k), (2, 20 * k, 9 * k), (4 * k, 10 * k, 9 * k), (-4 * k, 10 * k, 9 * k), 0, (0, 0, 4 * k))) for i, k in ((i, i / 4 - 1) for i in range(9))])
    wave = lambda i, n: math.sin(TAU * i / n)  # noqa: E731
    motion(arm, "idle", [(2.2 * i / 12, pose((1.5 * wave(i, 12), 0, 0), (-1.5 * wave(i, 12), 10 * wave(i, 12), 3 * wave(i, 12)), up=0.008 * wave(i, 12))) for i in range(13)], True)
    motion(arm, "cheer", [(0.9 * i / 10, pose((-4, 0, 5 * wave(i, 10)), (-10, 0, -6 * wave(i, 10)), (-125 + 12 * wave(i, 10), 0, 12), (-125 - 12 * wave(i, 10), 0, -12), 0.05 + 0.03 * abs(wave(i, 10)))) for i in range(11)], True)
    motion(arm, "air", [(0, pose((-6, 0, 0), (-6, 0, 0), (-60, 0, 18), (-60, 0, -18), 0.1)), (0.3, pose((-6, 0, 0), (-6, 0, 0), (-66, 0, 20), (-66, 0, -20), 0.1))])
    fade = lambda t: min(1, t / 0.15) * min(1, max(0, (1.15 - t) / 0.3))  # noqa: E731
    motion(arm, "hit", [(t, pose((14 * fade(t) * math.cos(t * 9), 0, 14 * fade(t) * math.sin(t * 9)), (12 * fade(t) * math.cos(t * 9 - 1), 0, 16 * fade(t) * math.sin(t * 9 - 1)), (-70 * fade(t), 0, 30 * fade(t)), (-70 * fade(t), 0, -30 * fade(t)))) for t in (1.15 * i / 22 for i in range(23))])


def axle():
    """Two wheels: coat buttons with a rubber ring."""
    f = Forge(3)
    for s in (-1, 1):
        x = 0.52 * s
        f.lathe((x, 0, 0), [(0.2, -0.1), (0.29, -0.11), (0.32, -0.05), (0.32, 0.05), (0.29, 0.11), (0.2, 0.1)], "#3a3d48", 14, turn=(0, 0, 90), vary=0)
        f.lathe((x, 0, 0), [(0.21, 0.07), (0.17, 0.12), (0.12, 0.08), (0, 0.08)], "#f7ead0", 12, turn=(0, 0, -90 * s), vary=0)
        for a in range(4):
            u, v = 0.055 * math.sin(a * 1.571 + 0.785), 0.055 * math.cos(a * 1.571 + 0.785)
            f.lathe((x + 0.085 * s, u, v), [(0.024, 0), (0, 0.006)], "#8a6a4a", 5, turn=(0, 0, -90 * s), vary=0)
    f.pipe([(-0.5, 0, 0), (0.5, 0, 0)], 0.04, DARK, 5)
    return f


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
look = args[args.index("--look") + 1] if "--look" in args else None
for name in [a for a in args if a in KARTS or a == "axle"] or [*KARTS, "axle"]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S.MATERIALS.clear()
    if name == "axle":
        axle().bake("axle", reach=0.05, shade=0.4)
        path = os.path.join(OUT, "axle.glb")
    else:
        car, who = KARTS[name]
        arm = skeleton("driver", BONES)
        f, h, b, c = Forge(4), Forge(5), Forge(6), Clay()
        base(f)
        car(f)
        who(c, h, b)
        hard = []
        for g, bone in ((f, "cart"), (h, "head"), (b, "body")):
            if g.pieces:
                for ob in g.bake(bone, reach=0.18, shade=0.6):
                    ob.vertex_groups.new(name=bone).add(range(len(ob.data.vertices)), 1.0, "REPLACE")
                    hard.append(ob)
        soft = bake(c, "soft", 0.018, 1100, noise=0.01, shade=0.5, crisp=True)
        dress(arm, [soft, *hard])
        motions(arm)
        path = os.path.join(OUT, f"kart-{name}.glb")
    save(path)
    print("MADE", name, os.path.getsize(path) // 1024, "KB", count([o for o in bpy.data.objects if o.type == "MESH"]), "faces")
    if look and name in KARTS:
        picture(os.path.join(look, "k-" + name + ".png"), arm, [("lean", 0.5, 205), ("lean", 0.5, 25), ("lean", 1, 180), ("cheer", 0.2, 20)], (180, 215, 90, 20), 2.6, 0.95, 300, 0, 2.2)
