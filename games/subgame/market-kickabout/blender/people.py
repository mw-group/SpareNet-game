"""The people of the market: four stalls, three players and a keeper each, with bones and motions.

    Blender -b --factory-startup -P people.py -- [name ...] [--look folder]

Names are <stall><post>: fish0 is the keeper of the fish stall, fish1 to fish3 play in front of him.
"""

import math
import os
import sys

import bpy
import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
import sculpt as S  # noqa: E402
from sculpt import Clay, bake, dress, picture, save, skeleton, turn, weld  # noqa: E402

INK, WHITE = '#2a1d22', '#f6efe0'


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
    """One figure: big head, big hands and boots, so that one can read it from the far side of the yard."""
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
        big = 1.55 if glove else 1.12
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
    hy = 1.33 * t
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
    skull = bake(top, 'skull', 0.012, 1150, crisp=True, shade=0.5, noise=0.03)
    marks = bake(fine, 'marks', 0.0045, 480, crisp=True, shade=0.1, noise=0)
    for ob in (body, skull, marks):
        calm(ob)
    arm = skeleton(o['name'], bones)
    dress(arm, [weld([body, skull, marks])])
    return arm


# ── what they wear ──
def apron(c, P, color, low=0.44, bib=True, color2=None, half=0.12, z=0.0):
    """A bib before the chest and a skirt in two halves, each going with its thigh."""
    if bib:
        c.box(P(0, 0.88, 0.105 + z), (0.1 * P(1, 0)[0], 0.12, 0.022), color, 'chest', 0.012, 0.018)
        for s in (-1, 1):
            c.rod(P(0.08 * s, 0.97, 0.112 + z), P(0.06 * s, 1.08, 0.045), 0.012, 0.012, color2 or color, 'chest', 0.005)
    c.box(P(0, 0.72, 0.105 + z), (half * P(1, 0)[0], 0.07, 0.03), color, 'spine', 0.02, 0.025)
    for side, s in (('L', -1), ('R', 1)):
        mid = (0.64 + low) / 2
        c.box(P(0.065 * s, mid, 0.09 + z * 0.6), (0.075 * P(1, 0)[0], (0.66 - low) / 2 + 0.03, 0.03), color, 'leg' + side, 0.02, 0.025)
    c.egg(P(0, 0.745), (0.163 * P(1, 0)[0], 0.018, 0.125 * P(1, 0)[0] + z), color2 or color, 'spine', 0.004)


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


def fish(o, c, f, P, H, R):
    """The fish stall: rubber apron, white boots, a twisted cloth round the head."""
    hair(c, o, H, R, o['cut'])
    n = 10
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        q = [H(math.sin(v) * 0.172, 0.088 + 0.012 * math.cos(v), math.cos(v) * 0.158 - 0.012) for v in (a, b)]
        c.rod(q[0], q[1], 0.021, 0.021, WHITE if i % 2 else '#3f8fd0', 'head', 0.004)
    for s in (-1, 1):
        c.rod(H(0.165, 0.1, 0.03), H(0.215, 0.13 if s > 0 else 0.07, 0.03), 0.018, 0.024, WHITE, 'head', 0.006)
    apron(c, P, o['apron'], 0.38, True, WHITE, z=0.05 * o.get('belly', 0))


def greens(o, c, f, P, H, R):
    """The greengrocer: straw hat, short apron with a carrot in its pocket."""
    hair(c, o, H, R, o['cut'])
    c.egg(H(0, 0.12, -0.01), R(0.275, 0.026, 0.26), '#e6bd62', 'head', 0.01)
    c.egg(H(0, 0.17, -0.01), R(0.15, 0.1, 0.145), '#edc970', 'head', 0.012)
    c.egg(H(0, 0.152, -0.01), R(0.158, 0.024, 0.152), o['band'], 'head', 0.004)
    apron(c, P, o['apron'], 0.44, o.get('bib', True), '#5a3a24', z=0.05 * o.get('belly', 0))
    c.rod(P(0.07, 0.7, 0.15 + 0.05 * o.get('belly', 0)), P(0.085, 0.8, 0.158 + 0.05 * o.get('belly', 0)), 0.014, 0.025, '#ef7d26', 'spine', 0.003)
    c.egg(P(0.09, 0.84, 0.155 + 0.05 * o.get('belly', 0)), (0.028, 0.035, 0.016), '#4f9a3a', 'spine', 0.004)


def bakery(o, c, f, P, H, R):
    """The bakery: soft cap, neckerchief, white apron with flour on it."""
    hair(c, o, H, R, o['cut'])
    c.egg(H(0, 0.115, -0.01), R(0.176, 0.045, 0.17), WHITE, 'head', 0.008)
    if o.get('high'):
        c.rod(H(0, 0.14, -0.01), H(0, 0.24, -0.02), 0.135, 0.15, WHITE, 'head', 0.02)
        for i in range(5):
            a = i * 1.257
            c.egg(H(math.sin(a) * 0.1, 0.33, math.cos(a) * 0.1 - 0.02), R(0.085, 0.07, 0.085), WHITE, 'head', 0.02)
    else:
        c.egg(H(0.03, 0.2, -0.03), R(0.2, 0.085, 0.185), WHITE, 'head', 0.02, turn(rz=-10))
    c.egg(P(0, 1.075, 0.02), (0.085, 0.032, 0.08), '#c8382e', 'chest', 0.008)
    c.rod(P(0.01, 1.05, 0.1), P(0.045, 0.98, 0.128), 0.02, 0.012, '#c8382e', 'chest', 0.008)
    c.rod(P(-0.01, 1.05, 0.1), P(-0.03, 0.985, 0.128), 0.02, 0.012, '#c8382e', 'chest', 0.008)
    apron(c, P, o['apron'], 0.42, o.get('bib', False), '#d9c7a4', z=0.05 * o.get('belly', 0))


def flowers(o, c, f, P, H, R):
    """The flower stall: scarf round the hair with a blossom, dungarees."""
    hair(c, o, H, R, o['cut'])
    c.egg(H(0, 0.105, -0.035), R(0.18, 0.118, 0.165), o['scarf'], 'head', 0.008)
    c.rod(H(-0.02, 0.02, -0.2), H(-0.07, -0.08, -0.215), 0.03, 0.016, o['scarf'], 'head', 0.015)
    c.rod(H(0.02, 0.02, -0.2), H(0.06, -0.06, -0.22), 0.03, 0.016, o['scarf'], 'head', 0.015)
    x, y, z = 0.115, 0.15, 0.09
    for i in range(5):
        a = i * 1.257
        c.egg(H(x + math.cos(a) * 0.036, y + math.sin(a) * 0.036, z + 0.02), R(0.028, 0.028, 0.018), o['petal'], 'head', 0.004)
    c.egg(H(x, y, z + 0.034), R(0.021, 0.021, 0.018), '#f6c945', 'head', 0.003)
    apron(c, P, o['apron'], 0.47, True, None, 0.13, z=0.05 * o.get('belly', 0))
    for s in (-1, 1):
        c.egg(P(0.078 * s, 0.965, 0.135), (0.014, 0.014, 0.01), '#f6c945', 'chest', 0.003)


PALE, WARM, TAN, BROWN = '#f3c6a0', '#e8b088', '#c98a5c', '#8a5638'
FISH = dict(wear=fish, shirt='#8cc8f4', cuff='#ffffff', legs='#1d3560', apron='#1f62ae', boots='#f4f2ea', boots2='#3f8fd0')
GREENS = dict(wear=greens, shirt='#4c9c3f', cuff='#a9d46a', legs='#7a6038', apron='#8a5a34', boots='#4a3626', boots2='#a9d46a', band='#c23b2c')
BAKERY = dict(wear=bakery, shirt='#ec8a2c', cuff='#f7b765', legs='#6b4a3a', apron='#fbf3df', boots='#7c2f24', boots2='#f7b765')
FLOWERS = dict(wear=flowers, shirt='#f787bd', cuff='#ffffff', legs='#8a2468', apron='#c22f86', boots='#f2b632', boots2='#fff0c0', scarf='#7a4fb0', petal='#ffffff')
KINDS = {
    'fish0': dict(FISH, skin=WARM, hair='#3a2a28', cut='short', beard='full', tall=1.08, wide=1.14, belly=0.8, shirt='#ffcf4a', cuff='#ffe28c', glove='#ff7a30', glove2='#ffb070'),
    'fish1': dict(FISH, skin=TAN, hair='#2a1c1e', cut='tail', tall=1.02, wide=0.98),
    'fish2': dict(FISH, skin=PALE, hair='#8b8d92', cut='bald', beard='tash', tall=0.93, wide=1.12, belly=1),
    'fish3': dict(FISH, skin=WARM, hair='#4a2c1e', cut='short', tall=0.96, wide=0.96),
    'greens0': dict(GREENS, skin=BROWN, cheek='#a2543c', hair='#1f1618', cut='bob', tall=1.07, wide=1.1, shirt='#f0c63c', cuff='#ffe28c', glove='#3f8a5a', glove2='#a9d46a', bib=True, band='#4c9c3f'),
    'greens1': dict(GREENS, skin=PALE, hair='#c0602c', cut='bob', tall=0.95, wide=0.98),
    'greens2': dict(GREENS, skin=TAN, hair='#3a2a28', cut='short', beard='full', tall=1.04, wide=1.1, belly=0.5),
    'greens3': dict(GREENS, skin=BROWN, cheek='#a2543c', hair='#1f1618', cut='short', tall=0.98, wide=0.94, bib=False),
    'bakery0': dict(BAKERY, skin=PALE, hair='#6b3f24', cut='short', beard='tash', tall=1.05, wide=1.18, belly=1, high=True, shirt='#8d4fb0', cuff='#c79ae0', glove='#d8433a', glove2='#fbf3df', bib=True),
    'bakery1': dict(BAKERY, skin=BROWN, cheek='#a2543c', hair='#1f1618', cut='bun', tall=1.0, wide=0.98),
    'bakery2': dict(BAKERY, skin=WARM, hair='#e0b25a', cut='bob', tall=0.93, wide=1.04, belly=0.4),
    'bakery3': dict(BAKERY, skin=TAN, hair='#3a2a28', cut='short', tall=1.04, wide=0.96, bib=True),
    'flowers0': dict(FLOWERS, skin=TAN, hair='#2a1c1e', cut='tail', tall=1.08, wide=1.08, shirt='#48b7a5', cuff='#a8e6d8', glove='#f7d23c', glove2='#ffffff'),
    'flowers1': dict(FLOWERS, skin=PALE, hair='#f0cf7c', cut='tail', tall=0.98, wide=0.96),
    'flowers2': dict(FLOWERS, skin=BROWN, cheek='#a2543c', hair='#1f1618', cut='bob', tall=0.94, wide=1.06, scarf='#f2b632', petal='#e8558e'),
    'flowers3': dict(FLOWERS, skin=WARM, hair='#5a3a2a', cut='short', beard='tash', tall=1.04, wide=1.02, belly=0.5),
}


# ── motions ──
MOVED = ['root', 'hips', 'spine', 'chest', 'neck', 'head'] + [b + s for b in ('arm', 'fore', 'leg', 'shin', 'foot') for s in 'LR']


def motion(arm, name, frames, loop=False):
    """Every motion moves every bone, so that nothing is left over from the one before."""
    S.motion(arm, name, [(t, {**{b: {} for b in MOVED}, **p}) for t, p in frames], loop)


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


def motions(arm, keeper):
    sin, cos = math.sin, math.cos

    def stand(k):
        a = sin(k)
        return join(T(spine=(4 + a, 0, 0), chest=(4 + 1.5 * a, 0, 0), head=(-5 - a, 5 * sin(k), 0), legL=(-9, 0, -4), legR=(-7, 0, 5), shinL=(16, 0, 0), shinR=(14, 0, 0), footL=(-7, 0, 4), footR=(-7, 0, -5)), arms(20, 12 + 3 * a, 38), hips(-0.012 - 0.004 * a))
    loop(arm, 'idle', 2.4, stand)
    stride(arm, 'run', 0.56, 36, 62, 12, 42, 74, 0.03)
    stride(arm, 'sprint', 0.44, 50, 88, 22, 62, 88, 0.045)
    # The strike comes at 0.06 s: the ball leaves at once when the button is let go.
    back = join(T(legR=(38, 0, 6), shinR=(70, 0, 0), legL=(-12, 0, 0), shinL=(18, 0, 0), spine=(4, -12, 0), chest=(6, -14, 0), head=(6, 14, 0)), arms(-14, 44, 30, 'L'), arms(6, -30, 34, 'R'), hips(-0.02))
    through = join(T(legR=(-66, 0, -8), shinR=(10, 0, 0), footR=(20, 0, 0), legL=(12, 0, 0), shinL=(10, 0, 0), spine=(-6, 16, 0), chest=(2, 18, 0), head=(10, -14, 0)), arms(-6, -34, 26, 'L'), arms(-20, 44, 26, 'R'), hips(0.02, 0.03))
    motion(arm, 'kick', [(0, back), (0.07, through), (0.17, join(through, T(legR=(-84, 0, -14)))), (0.42, stand(0))])
    motion(arm, 'draw', [(0, stand(0)), (0.22, back)])
    tap = join(T(legR=(-34, 24, 10), shinR=(12, 0, 0), legL=(4, 0, 0), shinL=(18, 0, 0), spine=(8, 8, 0), chest=(6, 8, 0), head=(4, -8, 0)), arms(6, 14, 34), hips(-0.015, 0.02))
    motion(arm, 'pass', [(0, join(T(legR=(22, 20, 8), shinR=(40, 0, 0), shinL=(16, 0, 0), legL=(-8, 0, 0), spine=(6, -6, 0)), arms(8, 14, 34))), (0.06, tap), (0.16, tap), (0.36, stand(0))])
    # Sliding on one hip, the other leg out in front.
    low = join(T(legR=(-88, 0, 6), shinR=(8, 0, 0), legL=(-62, 0, -26), shinL=(104, 0, 0), spine=(-6, 0, 0), chest=(8, 0, 0), neck=(14, 0, 0), head=(16, 0, 0)), arms(-26, -38, 14, 'L'), arms(-16, 30, 40, 'R'), hips(-0.5, 0, 0, (-32, 0, 0)))
    motion(arm, 'slide', [(0, stand(0)), (0.1, low), (0.52, low), (0.75, stand(0))])
    # Tripped: down on the seat, a look round, up again.
    fall = join(T(legL=(-70, 0, -12), legR=(-82, 0, 14), shinL=(38, 0, 0), shinR=(26, 0, 0), spine=(10, 0, 0), chest=(6, 0, 0), head=(12, 0, 0)), arms(-8, -34, 6), hips(-0.51, -0.05, 0, (-22, 0, 0)))
    motion(arm, 'fall', [(0, stand(0)), (0.13, join(T(legL=(-40, 0, 0), legR=(-48, 0, 0), shinL=(20, 0, 0), spine=(-14, 0, 0), chest=(-10, 0, 0), head=(18, 0, 0)), arms(-40, 50, 10), hips(-0.2, 0, 0, (-18, 0, 0)))), (0.26, fall), (0.52, fall), (0.72, join(T(legL=(-84, 0, -8), legR=(-60, 0, 8), shinL=(110, 0, 0), shinR=(96, 0, 0), spine=(24, 0, 0), chest=(12, 0, 0)), arms(10, 24, 20), hips(-0.28))), (0.9, stand(0))])

    def joy(k):
        # One calm hop a second, both arms up.
        a = max(0, sin(k))
        return join(T(spine=(-4, 0, 0), chest=(-8, 0, 0), head=(-10, 0, 6 * cos(k)), legL=(-10 - 24 * a, 0, -5), legR=(-10 - 14 * a, 0, 5), shinL=(20 + 44 * a, 0, 0), shinR=(20 + 28 * a, 0, 0), footL=(20 * a, 0, 0), footR=(20 * a, 0, 0)), arms(-28, 150, 18, None, 4 * cos(k)), hips(-0.03 + 0.17 * a))
    loop(arm, 'cheer', 1.0, joy, 12)
    loop(arm, 'sad', 3.0, lambda k: join(T(spine=(12 + sin(k), 0, 0), chest=(14, 0, 0), neck=(10, 0, 0), head=(22, 7 * sin(k), 0), legL=(-4, 0, -2), legR=(-2, 0, 2), shinL=(8, 0, 0), shinR=(6, 0, 0)), arms(27, 6, 8), hips(-0.01)))
    if not keeper:
        return

    def ready(k):
        a = sin(k)
        return join(T(spine=(14, 0, 0), chest=(8, 0, 0), head=(-16, 0, 0), legL=(-34, 0, -13), legR=(-34, 0, 13), shinL=(52, 0, 0), shinR=(52, 0, 0), footL=(-18, 0, 12), footR=(-18, 0, -12)), arms(-14, 40 + 3 * a, 46), hips(-0.085 - 0.012 * a, 0, 0.012 * a))
    loop(arm, 'ready', 1.8, ready)

    def shuffle(k):
        a, b = sin(k), cos(k)
        return join(T(spine=(14, 0, 0), chest=(8, 0, 0), head=(-16, 0, 0), legL=(-34 - 10 * max(0, a), 0, -13 - 9 * b), legR=(-34 - 10 * max(0, -a), 0, 13 + 9 * b), shinL=(52 + 16 * max(0, a), 0, 0), shinR=(52 + 16 * max(0, -a), 0, 0), footL=(-18, 0, 12), footR=(-18, 0, -12)), arms(-14, 42, 46), hips(-0.08 + 0.02 * abs(a)))
    loop(arm, 'step', 0.5, shuffle)
    for name, s in (('diveL', -1), ('diveR', 1)):
        near, far = ('L', 'R') if s < 0 else ('R', 'L')
        reach = join(arms(-70, 165, 8), {'leg' + near: dict(turn=(-10, 0, 0)), 'leg' + far: dict(turn=(-30, 0, 0)), 'shin' + near: dict(turn=(20, 0, 0)), 'shin' + far: dict(turn=(48, 0, 0))}, T(chest=(-6, 0, 0), head=(-6, 0, -8 * s)))
        # root lies down sideways; it turns round the ground below the hips.
        fly = join(reach, {'root': dict(turn=(0, 0, -72 * s), move=(-0.2 * s, 0.24, 0))})
        lie = join(reach, {'root': dict(turn=(0, 0, -86 * s), move=(-0.2 * s, 0.13, 0))})
        up = join(ready(0), {'root': dict(turn=(0, 0, -24 * s), move=(0, 0.02, 0))}, hips(-0.26))
        motion(arm, name, [(0, ready(0)), (0.13, fly), (0.36, fly), (0.46, lie), (0.72, lie), (0.92, up), (1.1, ready(0))])
    held = join(T(spine=(6, 0, 0), chest=(4, 0, 0), head=(4, 0, 0), legL=(-8, 0, -5), legR=(-8, 0, 5), shinL=(14, 0, 0), shinR=(14, 0, 0)), arms(30, 44, 74, None, -22), hips(-0.01))
    motion(arm, 'catch', [(0, join(ready(0), arms(16, 80, 20, None, -20))), (0.16, held)])
    loop(arm, 'hold', 2.2, lambda k: join(held, T(chest=(4 + 1.5 * sin(k), 5 * sin(k), 0), head=(2, 12 * sin(k), 0))))
    wind = join(T(spine=(-6, 22, 0), chest=(-8, 24, 0), head=(0, -30, 0), legL=(-26, 0, 0), legR=(16, 0, 0), shinL=(14, 0, 0), shinR=(18, 0, 0)), arms(-10, 60, 10, 'L'), arms(-50, 20, 60, 'R'), hips(-0.03))
    out = join(T(spine=(14, -18, 0), chest=(14, -22, 0), head=(-6, 26, 0), legL=(-34, 0, 0), legR=(26, 0, 0), shinL=(30, 0, 0), shinR=(20, 0, 0)), arms(16, -20, 30, 'L'), arms(-10, 96, 4, 'R'), hips(-0.06, 0.06))
    motion(arm, 'throw', [(0, wind), (0.09, out), (0.24, out), (0.5, stand(0))])


def make(name, look):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S.MATERIALS.clear()
    arm = person(dict(KINDS[name], name=name))
    motions(arm, name.endswith('0'))
    path = os.path.join(here, '..', 'assets', name + '.glb')
    save(path)
    print('MADE', name, os.path.getsize(path) // 1024, 'KB', {ob.name: len(ob.data.polygons) for ob in bpy.data.objects if ob.type == 'MESH'})
    if look:
        shots = [('idle', 0, 40), ('run', 0.0, 80), ('run', 0.14, 80), ('sprint', 0.11, 80), ('kick', 0.0, 70), ('kick', 0.12, 70), ('pass', 0.1, 50), ('slide', 0.3, 70), ('fall', 0.4, 60), ('cheer', 0.25, 30), ('sad', 0, 40)]
        if name.endswith('0'):
            shots += [('ready', 0, 20), ('diveL', 0.3, 0), ('diveR', 0.6, 20), ('hold', 0, 40), ('throw', 0.0, 50), ('throw', 0.12, 50)]
        picture(os.path.join(look, name + '.png'), arm, shots, (0, 35, 90, 180), 1.95, 0.8, 260)


args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
look = args[args.index('--look') + 1] if '--look' in args else None
for n in [a for a in args if a in KINDS] or list(KINDS):
    make(n, look)
