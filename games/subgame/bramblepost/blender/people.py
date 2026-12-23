"""The people of Bramblepost: the courier with every move, and those who wait for letters.

    Blender -b --factory-startup -P people.py -- [name ...] [--look folder]

Careful with the sides: the stage turns the files round, so what is called L here is the right hand in the game. The
courier holds the blade in L.
"""

import math
import os
import sys

import bpy
import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "..", "art-tool", "blender"))
import sculpt as S  # noqa: E402
from forge import Forge  # noqa: E402
from sculpt import Clay, bake, dress, picture, save, skeleton, turn, weld  # noqa: E402

INK, WHITE = "#2a1d22", "#f6efe0"


def calm(ob):
    """Corners of one point share a colour where the faces round it are painted alike: a third of the size."""
    mesh = ob.data
    col, at = np.empty(len(mesh.loops) * 4), np.empty(len(mesh.loops), int)
    layer = mesh.color_attributes['Col']
    layer.data.foreach_get('color', col)
    mesh.loops.foreach_get('vertex_index', at)
    col = col.reshape(-1, 4)
    n = len(mesh.vertices)
    total = np.zeros((n, 4))
    np.add.at(total, at, col)
    mean = total / np.maximum(np.bincount(at, minlength=n), 1)[:, None]
    far = np.zeros(n)
    np.maximum.at(far, at, np.abs(np.sqrt(np.maximum(col, 0)) - np.sqrt(np.maximum(mean[at], 0))).max(1))
    col = np.where((far[at] < 0.075)[:, None], mean[at], col)
    layer.data.foreach_set('color', col.ravel())


def person(o):
    """One figure: big head, big hands and boots, so that one can read it from afar."""
    t, w = o.get('tall', 1.0), o.get('wide', 1.0)
    P = lambda x, y, z=0.0: (x * w, y * t, z * w)  # noqa: E731
    skin, shirt, legs, boots = o['skin'], o['shirt'], o['legs'], o['boots']
    belly = o.get('belly', 0)
    c, fine = Clay(), Clay()

    # ── trunk ──
    c.egg(P(0, 0.92), (0.17 * w, 0.18 * t, 0.12 * w), shirt, 'chest', 0.05)
    c.egg(P(0, 0.76, 0.02 * belly), ((0.155 + 0.03 * belly) * w, 0.14 * t, (0.115 + 0.055 * belly) * w), shirt, 'spine', 0.05)
    c.egg(P(0, 0.64), ((0.155 + 0.02 * belly) * w, 0.1 * t, 0.12 * w), legs, 'hips', 0.03)
    c.rod(P(-0.13, 1.03), P(0.13, 1.03), 0.062 * w, 0.062 * w, shirt, 'chest', 0.05)
    c.rod(P(0, 1.02), P(0, 1.14, 0.01), 0.055 * w, 0.05 * w, skin, 'neck', 0.015)

    # ── arms ──
    sx, cx = math.sin(math.radians(35)), math.cos(math.radians(35))
    glove = o.get('glove')
    for side, s in (('L', -1), ('R', 1)):
        sh = (0.175 * s, 1.02, 0.0)
        el = (sh[0] + sx * 0.21 * s, sh[1] - cx * 0.21, 0.0)
        ha = (el[0] + sx * 0.19 * s, el[1] - cx * 0.19, 0.015)
        c.rod(P(*sh), P(*el), 0.062 * w, 0.056 * w, shirt, 'arm' + side, 0.03)
        roll = tuple(el[i] + (ha[i] - el[i]) * 0.18 for i in range(3))
        c.rod(P(*el), P(*roll), 0.06 * w, 0.06 * w, o.get('cuff', shirt), 'fore' + side, 0.006)
        c.rod(P(*roll), P(*ha), 0.044 * w, 0.038 * w, skin, 'fore' + side, 0.006)
        big = 1.55 if glove else o.get('hand', 1.12)
        d = (sx * s, -cx)
        hand = glove or skin
        c.egg(P(ha[0] + d[0] * 0.045 * big, ha[1] + d[1] * 0.045 * big, 0.02), (0.046 * w * big, 0.062 * t * big, 0.036 * w * big), hand, 'hand' + side, 0.014, turn(rz=35 * s))
        c.rod(P(ha[0] + d[0] * 0.02, ha[1] + d[1] * 0.02, 0.035 * big), P(ha[0] + d[0] * 0.06 * big - 0.02 * s, ha[1] + d[1] * 0.06 * big, 0.062 * big), 0.018 * w * big, 0.016 * w * big, hand, 'hand' + side, 0.01)
        if glove:
            c.rod(P(ha[0] - d[0] * 0.03, ha[1] - d[1] * 0.03, 0.013), P(ha[0], ha[1], 0.013), 0.058 * w, 0.052 * w, o.get('glove2', WHITE), 'hand' + side, 0.004)

    # ── legs and boots ──
    for side, s in (('L', -1), ('R', 1)):
        x = 0.082 * s
        c.rod(P(x, 0.62), P(x * 1.12, 0.36, 0.012), 0.082 * w, 0.066 * w, legs, 'leg' + side, 0.03)
        c.rod(P(x * 1.12, 0.36, 0.012), P(x * 1.12, 0.2), 0.066 * w, 0.056 * w, legs, 'shin' + side, 0.02)
        c.rod(P(x * 1.12, 0.235), P(x * 1.12, 0.1), 0.066 * w, 0.06 * w, boots, 'shin' + side, 0.004)
        c.rod(P(x * 1.12, 0.245), P(x * 1.12, 0.238), 0.072 * w, 0.072 * w, o.get('boots2', boots), 'shin' + side, 0.003)
        c.egg(P(x * 1.15, 0.065, 0.055), (0.07 * w, 0.07 * t, 0.125 * w), boots, 'foot' + side, 0.02)
        c.box(P(x * 1.15, 0.014, 0.05), (0.068 * w, 0.016, 0.125 * w), INK, 'foot' + side, 0.003, 0.015)

    # ── head ──
    big = o.get('head', 1.17)
    hy = o.get('hy', 1.33) * t
    H = lambda x, y, z=0.0: (x * big, hy + y * big, 0.02 + z * big)  # noqa: E731
    R = lambda a, b, d: (a * big, b * big, d * big)  # noqa: E731
    c.egg(H(0, 0.02, -0.005), R(0.165, 0.17, 0.16), skin, 'head', 0.03)
    c.egg(H(0, -0.07, 0.03), R(0.135 * o.get('jaw', 1), 0.1, 0.12), skin, 'head', 0.05)
    for s in (-1, 1):
        c.egg(H(0.165 * s, -0.01, -0.01), R(0.026, 0.042, 0.03), skin, 'head', 0.01)
        c.egg(H(0.09 * s, -0.05, 0.115), R(0.036, 0.03, 0.028), o.get('cheek', '#e88f73'), 'head', 0.03)
    c.egg(H(0, -0.02, 0.165), R(0.03, 0.028, 0.03), o.get('nose', skin), 'head', 0.012)
    for s in (-1, 1):
        fine.egg(H(0.058 * s, 0.018, 0.146), R(0.022, 0.031, 0.014), INK, 'head', 0.001)
        fine.egg(H(0.063 * s, 0.03, 0.158), R(0.008, 0.009, 0.005), WHITE, 'head', 0.001)
        fine.rod(H(0.034 * s, 0.072, 0.148), H(0.088 * s, 0.07 + o.get('brow', 0), 0.132), 0.0095 * big, 0.007 * big, o['hair'], 'head', 0.001)
    grin = '#7c2b2a'
    if o.get('beard') != 'full':
        fine.rod(H(-0.045, -0.083, 0.142), H(0, -0.1, 0.151), 0.008 * big, 0.011 * big, grin, 'head', 0.004)
        fine.rod(H(0, -0.1, 0.151), H(0.045, -0.083, 0.142), 0.011 * big, 0.008 * big, grin, 'head', 0.004)
    else:
        fine.egg(H(0, -0.088, 0.152), R(0.04, 0.012, 0.012), WHITE, 'head', 0.002)
    o['wear'](o, c, fine, P, H, R)

    bones = {
        'root': (None, (0, 0, 0), (0, 0.2 * t, 0)),
        'hips': ('root', P(0, 0.64), P(0, 0.72)),
        'spine': ('hips', P(0, 0.72), P(0, 0.86)),
        'chest': ('spine', P(0, 0.86), P(0, 1.08)),
        'neck': ('chest', P(0, 1.08), P(0, 1.16, 0.01)),
        'head': ('neck', P(0, 1.16, 0.01), P(0, 1.45, 0.01)),
    }
    for side, s in (('L', -1), ('R', 1)):
        sh = (0.175 * s, 1.02, 0.0)
        el = (sh[0] + sx * 0.21 * s, sh[1] - cx * 0.21, 0.0)
        ha = (el[0] + sx * 0.19 * s, el[1] - cx * 0.19, 0.015)
        x = 0.082 * s
        bones['arm' + side] = ('chest', P(*sh), P(*el))
        bones['fore' + side] = ('arm' + side, P(*el), P(*ha))
        bones['hand' + side] = ('fore' + side, P(*ha), P(ha[0] + sx * 0.1 * s, ha[1] - cx * 0.1, 0.02))
        bones['leg' + side] = ('hips', P(x, 0.62), P(x * 1.12, 0.36, 0.012))
        bones['shin' + side] = ('leg' + side, P(x * 1.12, 0.36, 0.012), P(x * 1.12, 0.09))
        bones['foot' + side] = ('shin' + side, P(x * 1.12, 0.09), P(x * 1.12, 0.03, 0.12))
    # Head and body are thinned out apart, so that the face keeps its share of corners.
    top, low = Clay(), Clay()
    for s in c.shapes:
        (top if s['bone'] == 'head' else low).shapes.append(s)
    body = bake(low, 'body', 0.0125, o.get('faces', 1900), crisp=True, shade=0.6, noise=0.03)
    skull = bake(top, 'skull', 0.012, o.get('skull', 800), crisp=True, shade=0.5, noise=0.03)
    marks = bake(fine, 'marks', 0.0045, 380, crisp=True, shade=0.1, noise=0)
    for ob in (body, skull, marks):
        calm(ob)
    arm = skeleton(o['name'], {**bones, **o.get('bones', {})})
    dress(arm, [weld([body, skull, marks])])
    return arm


def hair(c, o, H, R, kind):
    k = o['hair']
    if kind == 'short':
        c.egg(H(0, 0.07, -0.035), R(0.172, 0.145, 0.155), k, 'head', 0.008)
    elif kind == 'bob':
        c.egg(H(0, 0.065, -0.04), R(0.18, 0.15, 0.16), k, 'head', 0.008)
        for s in (-1, 1):
            c.egg(H(0.145 * s, -0.05, -0.045), R(0.05, 0.12, 0.09), k, 'head', 0.03)
        c.egg(H(0, -0.05, -0.12), R(0.14, 0.12, 0.07), k, 'head', 0.03)
    elif kind == 'tail':
        c.egg(H(0, 0.07, -0.035), R(0.174, 0.145, 0.155), k, 'head', 0.008)
        c.egg(H(0, 0.05, -0.2), R(0.05, 0.05, 0.05), k, 'head', 0.02)
        c.rod(H(0, 0.03, -0.225), H(0, -0.14, -0.23), 0.045, 0.02, k, 'head', 0.02)
    elif kind == 'bun':
        c.egg(H(0, 0.07, -0.035), R(0.174, 0.145, 0.155), k, 'head', 0.008)
        c.egg(H(0, 0.2, -0.09), R(0.07, 0.065, 0.07), k, 'head', 0.012)
    elif kind == 'bald':
        for s in (-1, 1):
            c.egg(H(0.14 * s, 0.0, -0.06), R(0.045, 0.055, 0.08), k, 'head', 0.02)
    if o.get('beard') == 'full':
        c.egg(H(0, -0.125, 0.06), R(0.125, 0.075, 0.095), k, 'head', 0.02)
    elif o.get('beard') == 'tash':
        for s in (-1, 1):
            c.rod(H(0.01 * s, -0.057, 0.163), H(0.065 * s, -0.068, 0.135), 0.018, 0.009, k, 'head', 0.008)


sin, cos, pi = math.sin, math.cos, math.pi


# ── what they wear ──
def coat(c, P, color, low, trim=None, half=0.15):
    """Tails of a coat: one piece on every thigh, so that they go along with the legs."""
    c.egg(P(0, 0.61), (0.175 * P(1, 0)[0], 0.13, 0.142 * P(1, 0)[0]), color, "hips", 0.03)
    for side, s in (("L", -1), ("R", 1)):
        c.rod(P(0.07 * s, 0.68), P(0.105 * s, low, -0.005), 0.115 * P(1, 0)[0], (half - 0.01) * P(1, 0)[0], color, "leg" + side, 0.03)
        if trim:
            c.rod(P(0.105 * s, low + 0.012, -0.005), P(0.105 * s, low - 0.005, -0.005), half * P(1, 0)[0], half * P(1, 0)[0], trim, "leg" + side, 0.003)


def courier(o, c, f, P, H, R):
    """Blue cap with a wax seal, mustard coat to the knee, a long red cape, and the letter bag at the hip."""
    k = o["hair"]
    c.egg(H(0, 0.05, -0.045), R(0.185, 0.15, 0.165), k, "head", 0.008)
    # Thick hair that looks out below the cap all round.
    for x, y, z, a in ((0.155, -0.03, -0.01, 0.05), (0.13, -0.09, -0.08, 0.06), (0.05, -0.12, -0.13, 0.06)):
        for q in (-1, 1):
            c.egg(H(x * q, y, z), R(a, a * 1.35, a), k, "head", 0.02)
    for x, w in ((-0.1, 0.045), (-0.03, 0.05), (0.05, 0.045), (0.11, 0.035)):
        c.egg(H(x, 0.072, 0.135 - 0.25 * x * x * 4), R(w, 0.035, 0.03), k, "head", 0.015)
    c.egg(H(0, 0.135, -0.02), R(0.205, 0.085, 0.2), "#2f6ea8", "head", 0.01)
    c.egg(H(0.015, 0.18, -0.045), R(0.222, 0.085, 0.205), "#3a82c0", "head", 0.02)
    c.box(H(0, 0.09, 0.19), R(0.13, 0.013, 0.08), "#1f4a78", "head", 0.006, 0.01, turn(14))
    c.egg(H(0, 0.148, 0.182), R(0.04, 0.04, 0.016), "#d9482b", "head", 0.002)
    c.rod(H(0.18, 0.16, -0.05), H(0.27, 0.34, -0.16), 0.026, 0.007, WHITE, "head", 0.004)
    # The coat: panels that hang from the belt and go along with the thighs, open in front.
    c.egg(P(0, 0.65), (0.172, 0.09, 0.14), "#e0a030", "hips", 0.02)
    for side, q in (("L", -1), ("R", 1)):
        for at, half, how in (((0.158 * q, 0.53, 0.0), (0.02, 0.135, 0.105), turn(0, 0, 13 * q)), ((0.078 * q, 0.52, -0.128), (0.092, 0.14, 0.02), turn(12, 0, 4 * q)), ((0.112 * q, 0.53, 0.118), (0.062, 0.135, 0.02), turn(-11, 0, 9 * q))):
            c.box(P(*at), half, "#e0a030", "leg" + side, 0.028, 0.018, how)
        c.box(P(0.178 * q, 0.405, 0.0), (0.021, 0.014, 0.112), "#b9761f", "leg" + side, 0.012, 0.01, turn(0, 0, 13 * q))
        c.box(P(0.082 * q, 0.39, -0.152), (0.096, 0.014, 0.021), "#b9761f", "leg" + side, 0.012, 0.01, turn(12, 0, 4 * q))
        c.box(P(0.128 * q, 0.405, 0.14), (0.064, 0.014, 0.021), "#b9761f", "leg" + side, 0.012, 0.01, turn(-11, 0, 9 * q))
    c.egg(P(0, 0.715), (0.17, 0.03, 0.135), "#6b3f2a", "hips", 0.004)
    c.box(P(0, 0.715, 0.13), (0.034, 0.03, 0.013), "#f2c14a", "hips", 0.002, 0.004)
    for y in (0.95, 0.86, 0.79):
        c.egg(P(0, y, 0.122), (0.016, 0.016, 0.011), "#f2c14a", "chest" if y > 0.8 else "spine", 0.002)
    # A red mantle lies round the shoulders, thick at the neck.
    c.egg(P(0, 1.1, 0.005), (0.135, 0.06, 0.12), "#e2502f", "chest", 0.012)
    c.egg(P(0, 1.035, -0.02), (0.218, 0.072, 0.152), "#d9482b", "chest", 0.02)
    # The bag hangs on the side away from the blade, its strap goes over the other shoulder.
    c.rod(P(-0.12, 1.085, 0.075), P(0.15, 0.74, 0.135), 0.02, 0.02, "#7a4a2c", "chest", 0.004)
    c.box(P(0.25, 0.6, 0.01), (0.062, 0.115, 0.15), "#8a5432", "hips", 0.004, 0.025)
    c.box(P(0.292, 0.645, 0.01), (0.034, 0.078, 0.156), "#a5673c", "hips", 0.004, 0.018)
    c.egg(P(0.328, 0.585, 0.01), (0.012, 0.026, 0.026), "#f2c14a", "hips", 0.002)
    c.box(P(0.24, 0.73, 0.03), (0.034, 0.05, 0.09), WHITE, "hips", 0.002, 0.005, turn(0, 0, 8))
    # The cape: three bones swing it, one below the other.
    c.box(P(0, 0.945, -0.16), (0.175, 0.125, 0.017), "#d9482b", "cape", 0.03, 0.016, turn(4))
    c.box(P(0, 0.71, -0.183), (0.235, 0.135, 0.016), "#cf4128", "hem", 0.045, 0.015, turn(5))
    c.box(P(0, 0.45, -0.212), (0.305, 0.15, 0.015), "#bb3820", "tip", 0.045, 0.014, turn(6))
    c.box(P(0, 0.312, -0.227), (0.31, 0.019, 0.019), "#f2c14a", "tip", 0.012, 0.012, turn(6))
    # Folds run down the cloth and spread towards the seam.
    for k, light in ((-2, 0), (-1, 1), (0, 0), (1, 1), (2, 0)):
        col = "#ec6a45" if light else "#9c2a1a"
        for bone, y0, y1, z0, z1, w0, w1 in (("cape", 1.02, 0.83, -0.172, -0.19, 0.05, 0.075), ("hem", 0.82, 0.59, -0.19, -0.208, 0.075, 0.105), ("tip", 0.58, 0.335, -0.21, -0.236, 0.105, 0.135)):
            f.rod(P(w0 * k, y0, z0), P(w1 * k, y1, z1), 0.012, 0.017, col, bone, 0.002)
    f.rod(P(0, 0.93, -0.172), P(0, 0.93, -0.182), 0.052, 0.052, "#f2c14a", "cape", 0.002)
    f.rod(P(0, 0.93, -0.178), P(0, 0.93, -0.189), 0.032, 0.032, "#d9482b", "cape", 0.002)


def odila(o, c, f, P, H, R):
    hair(c, o, H, R, "bun")
    for s in (-1, 1):
        for i in range(8):
            a, b = i * pi / 4, (i + 1) * pi / 4
            f.rod(H((0.06 + 0.036 * cos(a)) * s, 0.015 + 0.036 * sin(a), 0.168), H((0.06 + 0.036 * cos(b)) * s, 0.015 + 0.036 * sin(b), 0.168), 0.006, 0.006, "#d9a441", "head", 0.001)
    coat(c, P, "#33557f", 0.3, "#f2c14a", 0.15)
    c.egg(P(0, 1.06, 0.01), (0.1, 0.045, 0.095), WHITE, "chest", 0.006)
    for y in (0.98, 0.9, 0.82):
        c.egg(P(0, y, 0.128), (0.014, 0.014, 0.01), "#f2c14a", "chest", 0.002)


def tobit(o, c, f, P, H, R):
    hair(c, o, H, R, "short")
    c.egg(H(0, 0.16, -0.02), R(0.19, 0.1, 0.18), WHITE, "head", 0.01)
    c.box(P(0, 0.8, 0.15), (0.12, 0.2, 0.03), WHITE, "spine", 0.02, 0.02)
    coat(c, P, WHITE, 0.42, None, 0.14)


def pim(o, c, f, P, H, R):
    hair(c, o, H, R, "short")
    for i in range(4):
        c.rod(H(-0.06 + 0.04 * i, 0.18, 0.02), H(-0.1 + 0.07 * i, 0.27, 0.0), 0.03, 0.008, o["hair"], "head", 0.02)
    c.egg(P(0, 1.06, 0.02), (0.11, 0.045, 0.1), "#4f9f86", "chest", 0.008)
    for s in (-1, 1):
        c.rod(P(0.07 * s, 1.05, 0.1), P(0.07 * s, 0.72, 0.12), 0.016, 0.016, "#6b4a35", "chest", 0.004)


def hanne(o, c, f, P, H, R):
    hair(c, o, H, R, "tail")
    c.egg(H(0, 0.075, 0.01), R(0.178, 0.028, 0.165), "#3f78a8", "head", 0.004)
    c.box(P(0, 0.87, 0.115), (0.105, 0.14, 0.02), "#6b3f2a", "chest", 0.012, 0.018)
    coat(c, P, "#6b3f2a", 0.4, "#4a2a1c", 0.135)


def runa(o, c, f, P, H, R):
    hair(c, o, H, R, "bob")
    c.egg(H(0, 0.09, -0.05), R(0.2, 0.15, 0.18), "#5f8f6a", "head", 0.01)
    c.egg(P(0, 1.04, -0.01), (0.2, 0.08, 0.15), "#5f8f6a", "chest", 0.02)
    coat(c, P, "#8a5a78", 0.24, "#5f8f6a", 0.16)
    c.rod(P(0.3, 0.0, 0.13), P(0.3, 1.35, 0.1), 0.02, 0.02, "#8a6240", "root", 0.002)
    c.rod(P(0.3, 1.35, 0.1), P(0.2, 1.45, 0.1), 0.02, 0.02, "#8a6240", "root", 0.01)


def ansgar(o, c, f, P, H, R):
    hair(c, o, H, R, "bald")
    c.egg(H(0, -0.2, 0.09), R(0.11, 0.17, 0.07), o["hair"], "head", 0.02)
    coat(c, P, "#7a7f5a", 0.2, "#55583c", 0.165)
    c.egg(P(0, 1.05, -0.01), (0.17, 0.06, 0.13), "#55583c", "chest", 0.02)
    c.rod(P(-0.14, 0.72, 0.05), P(0.14, 0.72, 0.05), 0.13, 0.13, "#c9a368", "hips", 0.01)


def maren(o, c, f, P, H, R):
    hair(c, o, H, R, "bob")
    c.egg(H(0, 0.1, -0.03), R(0.26, 0.026, 0.25), "#f2c14a", "head", 0.01)
    c.egg(H(0, 0.16, -0.02), R(0.185, 0.11, 0.18), "#f2c14a", "head", 0.012)
    coat(c, P, "#f2c14a", 0.36, "#d99a2a", 0.145)
    c.egg(P(0, 1.06, 0.0), (0.12, 0.05, 0.1), "#d99a2a", "chest", 0.01)


PALE, WARM, TAN, BROWN = "#f3c6a0", "#e8b088", "#c98a5c", "#8a5638"
CAPE = dict(cape=("chest", (0, 1.06, -0.13), (0, 0.835, -0.165)), hem=("cape", (0, 0.835, -0.165), (0, 0.585, -0.195)), tip=("hem", (0, 0.585, -0.195), (0, 0.3, -0.228)))
KINDS = dict(
    hero=dict(wear=courier, skin=WARM, hair="#7a3f22", shirt="#e8ab38", cuff="#b9761f", legs="#3c4a5e", boots="#6b3f26", boots2="#a5673c", bones=CAPE, head=1.36, hy=1.375, hand=1.6, faces=2700, skull=1200),
    odila=dict(wear=odila, skin=PALE, hair="#d8d4cc", shirt="#33557f", cuff=WHITE, legs="#2c3a50", boots="#3a2a28", tall=1.0, wide=0.95),
    tobit=dict(wear=tobit, skin=PALE, hair="#a5673c", beard="full", shirt="#6fa0c0", cuff="#8fbcd6", legs="#7a6038", boots="#4a3626", tall=1.12, wide=1.2, belly=1),
    pim=dict(wear=pim, skin=TAN, hair="#2a1c1e", shirt="#e8d8b0", cuff="#e8d8b0", legs="#8a5a34", boots="#4a3626", tall=0.74, wide=0.8, head=1.05),
    hanne=dict(wear=hanne, skin=BROWN, cheek="#a2543c", hair="#1f1618", shirt="#c9603c", cuff="#c9603c", legs="#4a4542", boots="#2a2226", glove="#d9a441", glove2="#a5762c", tall=1.08, wide=1.12),
    runa=dict(wear=runa, skin=TAN, hair="#c9c4ba", shirt="#8a5a78", cuff="#a5718f", legs="#5a4a50", boots="#4a3626", tall=0.88, wide=1.0),
    ansgar=dict(wear=ansgar, skin=PALE, hair="#ece8de", beard="full", shirt="#7a7f5a", cuff="#7a7f5a", legs="#55583c", boots="#4a3626", tall=1.1, wide=1.0),
    maren=dict(wear=maren, skin=WARM, hair="#4a2c1e", shirt="#f2c14a", cuff="#d99a2a", legs="#3f5a78", boots="#33485f", boots2="#5f86a8", tall=1.02, wide=1.0),
)


# ── motions ──
MOVED = ["root", "hips", "spine", "chest", "neck", "head"] + [b + s for b in ("arm", "fore", "hand", "leg", "shin", "foot") for s in "LR"]


def motion(arm, name, frames, loop=False):
    """Every motion moves every bone, so that nothing is left over from the one before."""
    more = [b for b in ("cape", "hem", "tip") if b in arm.data.bones]
    S.motion(arm, name, [(t, {**{b: {} for b in MOVED + more}, **p}) for t, p in frames], loop)


def arms(down=27, front=0, bend=0, side=None, spread=0):
    """Both arms from the pose they were made in: let down, then swung to the front, elbows bent."""
    p = {}
    for n, s in (('L', -1), ('R', 1)):
        if side and n != side:
            continue
        p['arm' + n] = dict(turn=[(0, 0, -down * s), (-front, 0, 0), (0, spread * s, 0)])
        p['fore' + n] = dict(turn=(-bend, 0, 0))
    return p


def join(*poses):
    r = {}
    for p in poses:
        r.update(p)
    return r


def T(**k):
    return {b: dict(turn=v) for b, v in k.items()}


def hips(y=0, z=0, x=0, turn=(0, 0, 0)):
    return {'hips': dict(move=(x, y, z), turn=turn)}


def stride(arm, name, pace, swing, lift, lean, arm_swing, elbow, bob, n=12):
    def at(k):
        a, b = math.sin(k), math.cos(k)
        up, other = max(0, b), max(0, -b)
        p = T(legL=(-swing * a - lift * 0.35 * up, 0, 0), legR=(swing * a - lift * 0.35 * other, 0, 0),
              shinL=(12 + lift * up + 0.35 * swing * max(0, -a) , 0, 0), shinR=(12 + lift * other + 0.35 * swing * max(0, a), 0, 0),
              footL=(-14 * a + 6, 0, 0), footR=(14 * a + 6, 0, 0),
              spine=(lean * 0.5, 7 * a, 0), chest=(lean * 0.5, 8 * a, 0), neck=(-lean * 0.35, -6 * a, 0), head=(-lean * 0.4, -8 * a, 0))
        p.update(arms(22, -arm_swing * a + 6, elbow, 'L', 4))
        p.update(arms(22, arm_swing * a + 6, elbow, 'R', 4))
        p.update(hips(-0.03 + bob * abs(b), 0, 0, (0, -6 * a, 2.5 * a)))
        return p
    motion(arm, name, [(pace * i / n, at(2 * math.pi * i / n)) for i in range(n + 1)], True)


def loop(arm, name, long, pose, n=8):
    motion(arm, name, [(long * i / n, pose(2 * math.pi * i / n)) for i in range(n + 1)], True)


# ── the courier's moves ──
def legs(a, b, ka, kb, fa=0, fb=0, wide=4):
    """Thighs forward by a and b degrees, knees bent by ka and kb. a is the side of the blade."""
    return T(legL=(-a, 0, -wide), legR=(-b, 0, wide), shinL=(ka, 0, 0), shinR=(kb, 0, 0), footL=(fa, 0, wide), footR=(fb, 0, -wide))


def blade(front, spread, bend=0, wrist=70, down=27, roll=0):
    """The arm with the blade: raised to the front, swung outward; `wrist` 0 is square to the arm, 90 in line with it."""
    return join(arms(down, front, bend, "L", spread), T(handL=[(wrist, 0, 0), (0, 0, roll)]))


def other(front=0, spread=0, bend=20, down=24):
    return arms(down, front, bend, "R", spread)


def body(lean=0, twist=0, side=0, head=None):
    """`twist` above 0 turns the shoulders to the side of the blade; the face stays ahead."""
    return T(spine=(lean * 0.5, -twist * 0.45, side * 0.5), chest=(lean * 0.5, -twist * 0.55, side * 0.5), neck=(-lean * 0.3, twist * 0.35, 0), head=(-lean * 0.4 if head is None else head, twist * 0.5, 0))


def cape(up=6, wave=0, k=None, way=0):
    """`up` lifts the cloth backwards, `wave` swings it sideways; with a time `k` a slow wave of `way` degrees runs down through it."""
    a, b = (0, 0) if k is None else (way * sin(k - 1.0), way * 1.4 * sin(k - 2.0))
    return T(cape=(up * 0.85, 0, wave), hem=(up * 0.45 + a, 0, -wave * 0.6), tip=(up * 0.3 + b, 0, -wave * 0.8))


def going(arm, name, pace, swing, lift, lean, arm_swing, elbow, bob, cloth, n=12):
    def at(k):
        a, b = sin(k), cos(k)
        up, down = max(0, b), max(0, -b)
        p = T(legL=(-swing * a - lift * 0.35 * up, 0, 0), legR=(swing * a - lift * 0.35 * down, 0, 0),
              shinL=(12 + lift * up + 0.35 * swing * max(0, -a), 0, 0), shinR=(12 + lift * down + 0.35 * swing * max(0, a), 0, 0),
              footL=(-14 * a + 6, 0, 0), footR=(14 * a + 6, 0, 0),
              spine=(lean * 0.5, 7 * a, 0), chest=(lean * 0.5, 8 * a, 0), neck=(-lean * 0.35, -6 * a, 0), head=(-lean * 0.4, -8 * a, 0))
        p.update(join(arms(20, -arm_swing * a * 0.8 - 4, elbow * 0.8, "L", 10), T(handL=(38, 0, 0))))
        p.update(arms(22, arm_swing * a + 6, elbow, "R", 4))
        p.update(hips(-0.03 + bob * abs(b), 0, 0, (0, -6 * a, 2.5 * a)))
        return join(p, cape(cloth, 9 * a, k, 8 + cloth * 0.22))
    motion(arm, name, [(pace * i / n, at(2 * pi * i / n)) for i in range(n + 1)], True)


def whole(**k):
    return dict(root=dict(**k))


def courier_moves(arm):
    def stand(k):
        a = sin(k)
        return join(body(3 + a, 0, 0, -3 - a), legs(6, 4, 12, 10, -6, -6), blade(8 + 2 * a, 8, 16, 42), other(6 + 2 * a, 6, 18), hips(-0.01 - 0.004 * a), cape(10 + 3 * a, 5 * a, k, 11))
    loop(arm, "idle", 2.8, stand)

    def ready(k):
        a = sin(k)
        return join(body(13 + a, -22), legs(-14, 34, 30, 40, -10, -8, 8), blade(38 + 2 * a, 14, 42, 34), other(34, 26, 52), hips(-0.075 - 0.008 * a, 0, 0, (0, -16, 0)), cape(14 + 2 * a, 4 * a, k, 10))
    loop(arm, "ready", 1.8, ready)
    going(arm, "walk", 0.86, 24, 32, 4, 20, 24, 0.014, 17)
    going(arm, "run", 0.58, 46, 74, 16, 46, 74, 0.048, 27)
    going(arm, "sprint", 0.46, 58, 96, 26, 62, 88, 0.06, 36)

    # ── in the air ──
    up = join(body(4, 0, 0, -10), legs(48, -14, 74, 34, 20, 30), blade(30, 34, 30, 40, 4), other(70, 30, 30, 4), cape(-6))
    motion(arm, "jump", [(0, join(body(16), legs(30, 34, 62, 66, -20, -20), blade(-20, 10, 20, 40), other(-24, 8, 20), hips(-0.13), cape(0))), (0.09, up), (0.34, up)])
    loop(arm, "fall", 0.7, lambda k: join(body(6, 0, 0, 6), legs(26 + 4 * sin(k), 6 - 4 * sin(k), 40, 30, 16, 16, 7), blade(20, 60 + 4 * sin(k), 24, 40, -30), other(24, 60 - 4 * sin(k), 24, -30), cape(74, 5 * cos(k), k, 10)))
    motion(arm, "land", [(0, join(body(22), legs(44, 40, 82, 78, -34, -34, 9), blade(-6, 30, 26, 44, 4), other(-10, 30, 26, 4), hips(-0.19), cape(30))), (0.1, join(body(20), legs(40, 36, 74, 70, -30, -30, 9), blade(0, 24, 26, 44, 8), other(-4, 24, 26, 8), hips(-0.16), cape(14))), (0.3, stand(0))])
    loop(arm, "glide", 1.6, lambda k: join(body(6, 0, 0, -14), hips(0, 0, 0, (26, 0, 0)), legs(-10 + 5 * sin(k), -18 - 5 * sin(k), 26, 34, 34, 34), arms(27, 158, 10, None, 8), T(handL=(20, 0, 0)), cape(38, 5 * sin(k), k, 12)))
    dive = join(body(26, 0, 0, 6), legs(34, 20, 74, 86, 20, 20), blade(120, 0, 10, 96), other(110, -14, 30), cape(88))
    motion(arm, "plunge", [(0, join(body(-10), legs(40, 30, 80, 80), blade(196, 0, 40, 70), other(180, -10, 40), cape(20))), (0.16, dive), (0.6, dive)])

    # ── on walls and in water ──
    def climb(k):
        a = sin(k)
        q = join(T(spine=(2, 0, 5 * a), chest=(0, 0, 5 * a), head=(-22, 0, 0)), arms(27, 134 + 34 * a, 46 - 40 * a, "L", 16), arms(27, 134 - 34 * a, 46 + 40 * a, "R", 16), T(handL=(-20, 0, 0)))
        return join(q, T(legL=(-52 + 26 * a, 0, -14), legR=(-52 - 26 * a, 0, 14), shinL=(80 - 26 * a, 0, 0), shinR=(80 + 26 * a, 0, 0), footL=(-20, 0, 0), footR=(-20, 0, 0)), hips(0, -0.06, 0, (0, 0, 4 * a)), cape(3, 2 * a))
    loop(arm, "climb", 0.9, climb, 10)

    def swim(k):
        a = sin(k)
        q = join(T(spine=(-4, 10 * a, 0), chest=(-6, 10 * a, 0), neck=(-26, 0, 0), head=(-34, -10 * a, 0)), arms(27, 100 + 78 * a, 34, "L", 24), arms(27, 100 - 78 * a, 34, "R", 24))
        return join(q, legs(-6 + 16 * sin(3 * k), -6 - 16 * sin(3 * k), 14, 14, 50, 50), hips(0.2, -0.1, 0, (72, 0, 0)), cape(4, 5 * a))
    loop(arm, "swim", 1.1, swim, 16)
    loop(arm, "float", 2.0, lambda k: join(body(6, 0, 0, -12), legs(24 + 16 * sin(k), 24 - 16 * sin(k), 50, 50, 30, 30, 9), arms(-30, 50 + 8 * sin(k), 20, None, 10 * cos(k)), hips(0.03 + 0.012 * sin(k)), cape(40, 0)))
    motion(arm, "vault", [(0, join(body(20), arms(27, 150, 20), legs(40, 0, 70, 20), hips(-0.1), cape(10))), (0.14, join(body(44), arms(27, 40, 10), legs(88, 60, 120, 110), hips(-0.05), cape(30))), (0.34, stand(0))])

    # ── fighting ──
    roll = join(body(48, 0, 0, 24), legs(104, 98, 128, 124, 20, 20), blade(60, 20, 70, 30), other(70, -10, 80), cape(6))
    motion(arm, "dodge", [(0, join(body(34), legs(50, 30, 80, 70), blade(50, 20, 40, 40), other(70, 0, 40), hips(-0.2), cape(20)))] + [(0.06 + 0.055 * i, join(roll, hips(-0.3, 0, 0, (72 * (i + 0.6), 0, 0)))) for i in range(5)] + [(0.42, join(body(24), legs(44, 20, 80, 60, -30, -10), blade(20, 24, 40, 40), other(10, 20, 40), hips(-0.17, 0, 0, (360, 0, 0)), cape(30)))])
    rest = ready(0)

    def cut(name, wind, through, after, times, end):
        motion(arm, name, [(0, wind), (times[0], wind), (times[1], through), (times[2], after), (end, rest)])
    step_l, step_r = legs(-26, 46, 22, 48, -8, -6, 7), legs(48, -28, 50, 24, -6, -8, 7)
    # From the side of the blade across, back again, then over the head.
    cut("cut1", join(body(8, 46), step_l, blade(84, 92, 30, 50), other(40, 30, 60), hips(-0.06), cape(16, 6)),
        join(body(16, -34), step_l, blade(80, -30, 4, 88), other(-20, 40, 40), hips(-0.09), cape(20, -10)),
        join(body(14, -48), step_l, blade(70, -64, 14, 84), other(-30, 44, 40), hips(-0.08), cape(14, -8)), (0.05, 0.16, 0.27), 0.46)
    cut("cut2", join(body(12, -50), step_l, blade(76, -72, 24, 66), other(-30, 40, 40), hips(-0.07), cape(12, -8)),
        join(body(14, 26), step_r, blade(86, 52, 4, 88), other(30, 30, 60), hips(-0.09), cape(20, 10)),
        join(body(8, 44), step_r, blade(92, 92, 10, 84), other(40, 26, 60), hips(-0.07), cape(14, 8)), (0.04, 0.15, 0.26), 0.46)
    cut("cut3", join(body(-14, 20), legs(20, 10, 40, 20), blade(205, 6, 50, 60), other(150, 20, 30), hips(0.02), cape(-4)),
        join(body(34, -10), step_l, blade(58, -4, 0, 92), other(-40, 30, 20), hips(-0.16), cape(44)),
        join(body(36, -14), step_l, blade(34, -10, 6, 92), other(-46, 30, 20), hips(-0.17), cape(26)), (0.1, 0.22, 0.42), 0.66)
    hold = join(body(-4, 40), legs(-20, 38, 34, 50, -8, -8, 9), blade(150, 60, 70, 50), other(80, 20, 70), hips(-0.1), cape(6, 3))
    motion(arm, "charge", [(0, rest), (0.16, hold), (0.7, join(hold, body(-8, 52), hips(-0.13)))])
    cut("cleave", join(body(-16, 26), legs(26, 0, 44, 20), blade(210, 10, 40, 60), other(170, -10, 40), hips(0.02), cape(0)),
        join(body(40, -8), step_l, blade(50, 0, 0, 92), other(56, -30, 10), hips(-0.18), cape(50)),
        join(body(42, -8), step_l, blade(30, 0, 0, 92), other(36, -30, 10), hips(-0.2), cape(24)), (0.07, 0.19, 0.44), 0.68)
    whirl = join(body(12, -10), legs(20, 26, 44, 46, -10, -10, 14), blade(86, 60, 0, 88), other(80, 70, 10), cape(50, 10))
    motion(arm, "whirl", [(0, hold)] + [(0.06 + 0.045 * i, join(whirl, whole(turn=(0, 80 * i + 20, 0)), hips(-0.12))) for i in range(9)] + [(0.52, join(whirl, whole(turn=(0, 720, 0)), hips(-0.14))), (0.8, join(rest, whole(turn=(0, 720, 0))))])
    cut("rush", join(body(20, 50), step_r, blade(40, 60, 90, 30), other(60, 10, 60), hips(-0.12), cape(50)),
        join(body(30, -34), step_l, blade(86, -4, 0, 90), other(-40, 40, 20), hips(-0.14, 0.05), cape(60)),
        join(body(28, -34), step_l, blade(82, -6, 0, 90), other(-40, 40, 20), hips(-0.13, 0.05), cape(30)), (0.06, 0.14, 0.32), 0.55)
    motion(arm, "slam", [(0, join(body(40), legs(60, 30, 100, 80, -30, 0, 10), blade(40, 0, 0, 92), other(-30, 50, 20), hips(-0.28), cape(70))), (0.26, join(body(38), legs(58, 30, 96, 80, -30, 0, 10), blade(38, 0, 0, 92), other(-26, 50, 20), hips(-0.26), cape(20))), (0.48, rest)])
    blow = join(body(-10, -14, 0, -8), legs(-14, 26, 18, 26, -4, -6, 7), blade(6, 20, 20, 42), arms(27, 104, 112, "R", -6), hips(-0.03), cape(8))
    motion(arm, "horn", [(0, rest), (0.12, join(blow, body(-16, -14, 0, -4))), (0.2, blow), (0.52, blow), (0.75, stand(0))])
    ouch = join(body(-18, 14, 8, 14), legs(24, -16, 30, 26, 0, 0, 10), blade(20, 60, 40, 40, 0), other(30, 60, 50, 0), hips(-0.06, -0.04), cape(-4))
    motion(arm, "hurt", [(0, ouch), (0.12, ouch), (0.36, rest)])
    knees = join(body(24, 0, 0, 20), legs(-2, -2, 92, 92, 50, 50, 8), blade(10, 10, 20, 70), other(8, 6, 16), hips(-0.32), cape(4))
    motion(arm, "down", [(0, ouch), (0.4, knees), (1.0, join(knees, body(38, 0, 0, 30), hips(-0.35)))])
    got = join(body(-8, 0, 0, -16), legs(8, 2, 14, 8, -6, -6), arms(27, 164, 14, "R", 6), blade(8, 10, 16, 42), hips(0), cape(4))
    motion(arm, "got", [(0, stand(0)), (0.25, got), (1.4, got)])


def resident_moves(arm):
    def stand(k):
        a = sin(k)
        return join(T(spine=(3 + a, 0, 0), chest=(2 + a, 0, 0), head=(-3 - a, 6 * a, 0)), legs(3, 1, 6, 4, -3, -3), arms(24, 8 + 2 * a, 20), hips(-0.005 - 0.003 * a))
    loop(arm, "idle", 3.2, stand)

    def talk(k):
        a, b = sin(k), sin(2 * k + 0.6)
        return join(T(spine=(4 + a, 4 * a, 0), chest=(3, 5 * a, 0), head=(-3 + 4 * b, 5 * a, 3 * a)), legs(3, 1, 6, 4, -3, -3), arms(20, 46 + 12 * b, 64 - 14 * a, "L", 14), arms(22, 24 + 10 * a, 44, "R", 8), hips(-0.006))
    loop(arm, "talk", 2.2, talk, 12)
    loop(arm, "wave", 1.0, lambda k: join(T(spine=(0, 0, -3), chest=(-3, 0, -3), head=(-6, 0, -4)), legs(3, 1, 6, 4, -3, -3), arms(-74, 0, 0, "L"), T(foreL=(-14, 0, -34 - 20 * sin(k))), arms(24, 10, 20, "R")))


def opener(f, x, y, z):
    """The blade: a letter opener as long as an arm. Held at (x, y, z), it points to +z."""
    f.plate((x, y, z + 0.66), [(-0.5, -0.045), (0.36, -0.062), (0.56, 0.0), (0.36, 0.062), (-0.5, 0.045)], 0.022, "#e6eef2", 0.008, (0, -90, 0))
    f.plate((x, y, z + 0.6), [(-0.42, -0.012), (0.36, -0.012), (0.42, 0), (0.36, 0.012), (-0.42, 0.012)], 0.032, "#9fb6c2", 0, (0, -90, 0))
    f.lathe((x, y, z + 0.12), [(0.045, -0.03), (0.1, -0.02), (0.1, 0.02), (0.045, 0.03)], "#d9a441", 10, (90, 0, 0), smooth=False)
    f.pipe([(x, y, z + 0.1), (x, y, z - 0.1)], 0.026, "#d9482b", 7)
    f.lathe((x, y, z - 0.13), [(0, -0.045), (0.045, 0), (0, 0.045)], "#f2c14a", 8, (90, 0, 0))


def make(name, look):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S.MATERIALS.clear()
    arm = person(dict(KINDS[name], name=name, faces=KINDS[name].get("faces", 1300)))
    if name == "hero":
        # A thing of its own, so that the game can put it away.
        b, f = arm.data.bones["handL"].head_local, Forge(3)
        opener(f, b.x - 0.03, b.z - 0.045, -b.y + 0.015)
        tool = f.bake("opener", reach=0.1)
        tool[0].vertex_groups.new(name="handL").add(list(range(len(tool[0].data.vertices))), 1, "REPLACE")
        dress(arm, tool)
    (courier_moves if name == "hero" else resident_moves)(arm)
    path = os.path.join(here, "..", "assets", name + ".glb")
    save(path)
    print("MADE", name, os.path.getsize(path) // 1024, "KB", {ob.name: len(ob.data.polygons) for ob in bpy.data.objects if ob.type == "MESH"}, len(arm.data.bones), "bones")
    if look:
        shots = [("idle", 0, 40), ("talk", 0.4, 20), ("wave", 0.25, 0)]
        if name == "hero":
            shots = [("idle", 0, 40), ("ready", 0, 40), ("walk", 0.2, 80), ("run", 0.14, 80), ("run", 0.0, 80), ("sprint", 0.11, 80), ("jump", 0.2, 60), ("fall", 0.2, 60), ("land", 0.02, 60), ("glide", 0.2, 70), ("plunge", 0.3, 70), ("climb", 0.2, 150), ("swim", 0.2, 70), ("float", 0.2, 40), ("vault", 0.14, 70),
                     ("dodge", 0.12, 80), ("dodge", 0.25, 80), ("dodge", 0.4, 80), ("cut1", 0.04, 40), ("cut1", 0.12, 40), ("cut1", 0.16, 40), ("cut1", 0.27, 40), ("cut2", 0.03, 40), ("cut2", 0.15, 40), ("cut2", 0.26, 40), ("cut3", 0.08, 60), ("cut3", 0.17, 60), ("cut3", 0.24, 60), ("charge", 0.5, 40), ("cleave", 0.06, 60), ("cleave", 0.19, 60), ("whirl", 0.15, 40), ("whirl", 0.3, 40), ("rush", 0.05, 60), ("rush", 0.15, 60), ("slam", 0.1, 60), ("horn", 0.3, 40), ("horn", 0.3, 310), ("hurt", 0.05, 40), ("down", 1, 40), ("got", 0.6, 30)]
        picture(os.path.join(look, name + ".png"), arm, shots, (0, 35, 180), 2.3, 0.8, 230, cols=11)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    look = args[args.index("--look") + 1] if "--look" in args else None
    for n in [a for a in args if a in KINDS] or list(KINDS):
        make(n, look)
