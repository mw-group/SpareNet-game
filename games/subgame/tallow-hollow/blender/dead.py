"""The wax dead: five kinds, each with its bones and motions.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P dead.py -- [name ...] [--look folder]

Writes assets/<name>.glb; with --look also a picture of every figure from three sides and in its poses.
"""

import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import sculpt as S  # noqa: E402
from sculpt import Clay, bake, dress, motion, picture, save, skeleton, turn, weld  # noqa: E402

WAX, WAX2 = '#d2ba86', '#9c7743'
CREAM, IRON, BRASS, DARK = '#ead7ac', '#4b4a55', '#c8923c', '#120c14'


def person(o):
    """Builds one of them. o: height, breadth, colours and what is worn."""
    t, w = o.get('tall', 1.0), o.get('wide', 1.0)
    thin = o.get('thin', 1.0)
    wax, wax2, cloth, cloth2 = o.get('wax', WAX), o.get('wax2', WAX2), o['cloth'], o['cloth2']
    big = o.get('head', 1.12)
    P = lambda x, y, z=0.0: (x * w, y * t, z * w)  # noqa: E731
    hip, knee, ankle, chest, neck, skull = 0.93, 0.5, 0.09, 1.27, 1.45, 1.6
    reach = 35
    sx, cx = math.sin(math.radians(reach)), math.cos(math.radians(reach))
    c = Clay()

    # ── trunk ──
    c.egg(P(0, 1.24), (0.19 * w * thin, 0.24 * t, 0.135 * w * thin), cloth, 'chest', 0.06)
    c.egg(P(0, 1.03), (0.165 * w * thin, 0.17 * t, 0.12 * w * thin), cloth, 'spine', 0.08)
    slim = 0.74 if o.get('coat') or o.get('apron') else 1
    c.egg(P(0, 0.92), (0.17 * w * thin * slim, 0.13 * t, 0.13 * w * thin * slim), cloth if slim < 1 else cloth2, 'hips', 0.06)
    # Hunched shoulders under a run of wax.
    c.rod(P(-0.17 * thin, 1.4), P(0.17 * thin, 1.4), 0.075 * w * thin, 0.075 * w * thin, cloth, 'chest', 0.07)
    c.rod(P(0, 1.36, 0.0), P(0, 1.52, 0.03), 0.075 * w * thin, 0.06 * w, wax2, 'neck', 0.05)
    for i, (x, z, l) in enumerate([(-0.15, 0.06, 0.2), (-0.07, 0.115, 0.3), (0.03, 0.125, 0.17), (0.11, 0.1, 0.26), (0.17, 0.02, 0.17), (-0.12, -0.09, 0.24), (0.02, -0.12, 0.33), (0.12, -0.08, 0.2)]):
        x *= thin
        c.rod(P(x * 0.7, 1.45, z * 0.62), P(x, 1.38, z), 0.036 * w, 0.034 * w, wax, 'chest', 0.05)
        c.rod(P(x, 1.38, z), P(x * 1.04, 1.38 - l, z * 1.13), 0.026 * w, 0.03 * w, wax, 'chest', 0.022, wax2)

    # ── arms ──
    for side, s in (('L', -1), ('R', 1)):
        sh = (0.215 * thin * s, 1.37, 0.0)
        el = (sh[0] + sx * 0.3 * s, sh[1] - cx * 0.3, 0.0)
        ha = (el[0] + sx * 0.27 * s, el[1] - cx * 0.27, 0.03)
        bare = o.get('bare', ()) and side in o['bare']
        c.rod(P(*sh), P(*el), 0.068 * w * thin, 0.055 * w * thin, wax if bare else cloth, 'arm' + side, 0.04)
        mid = tuple(el[i] + (ha[i] - el[i]) * 0.45 for i in range(3))
        c.rod(P(*el), P(*mid), 0.054 * w * thin, 0.062 * w * thin, wax if bare else cloth, 'fore' + side, 0.02)
        c.rod(P(*mid), P(*ha), 0.04 * w * thin, 0.031 * w * thin, wax, 'fore' + side, 0.016)
        # Wax hangs from the forearm like a torn sleeve.
        for k, l in ((0.35, 0.14), (0.62, 0.19), (0.88, 0.11)):
            q = tuple(el[i] + (ha[i] - el[i]) * k for i in range(3))
            c.rod(P(q[0], q[1] - 0.02, q[2]), P(q[0] + 0.012 * s, q[1] - l, q[2]), 0.02 * w, 0.017 * w, wax, 'fore' + side, 0.03, wax2)
        d = (sx * s, -cx)
        c.egg(P(ha[0] + d[0] * 0.05, ha[1] + d[1] * 0.05, 0.03), (0.036 * w, 0.056 * t, 0.024 * w), wax, 'hand' + side, 0.03, turn(rz=reach * s))
        claw = o.get('claw', 1.0)
        for f, (a, l) in enumerate([(-22, 0.085), (-7, 0.105), (8, 0.1), (24, 0.08)]):
            r = math.radians(reach * s + a)
            b = (ha[0] + d[0] * 0.085 + math.sin(math.radians(a)) * 0.05, ha[1] + d[1] * 0.085)
            m = (b[0] + math.sin(r) * l * 0.55 * claw, b[1] - math.cos(r) * l * 0.55 * claw)
            e = (m[0] + math.sin(r) * l * 0.5 * claw, m[1] - math.cos(r) * l * 0.5 * claw)
            c.rod(P(*b, 0.032), P(*m, 0.046), 0.0125 * w, 0.0115 * w, wax, 'hand' + side, 0.012)
            c.rod(P(*m, 0.046), P(*e, 0.075), 0.0115 * w, 0.006 * w, wax2, 'hand' + side, 0.008)

    # ── legs ──
    for side, s in (('L', -1), ('R', 1)):
        x = 0.1 * thin * s
        c.rod(P(x * 0.95 * (slim + 0.1 if slim < 1 else 1), hip), P(x * 1.1, knee, 0.015), (0.062 if slim < 1 else 0.09) * w * thin, 0.062 * w * thin, cloth2, 'leg' + side, 0.05)
        c.rod(P(x * 1.1, knee, 0.015), P(x * 1.1, ankle + 0.05), 0.063 * w * thin, 0.05 * w * thin, cloth2, 'shin' + side, 0.03)
        shoe = o.get('shoe', '#3a2a26')
        c.rod(P(x * 1.1, 0.26, 0), P(x * 1.1, 0.13, 0), 0.062 * w * thin, 0.058 * w * thin, shoe, 'shin' + side, 0.012)
        c.egg(P(x * 1.12, 0.055, 0.055), (0.058 * w, 0.06 * t, 0.125 * w), shoe, 'foot' + side, 0.03)
        # A crust of wax round the soles.
        c.egg(P(x * 1.15, 0.015, 0.05), (0.08 * w * thin, 0.022 * t, 0.145 * w), wax2, 'foot' + side, 0.025)

    if o.get('coat'):
        c.skirt(1.03 * t, o['coat'] * t, 0.19 * w * thin, o.get('flare', 0.25) * w * thin, cloth, 'hips', 0.03, 0.09 * t, 0.8, cloth, o.get('seed', 0), o.get('open', 0.07) * w)

    # ── head ──
    H = lambda x, y, z=0.0: (x * w * big, skull * t + y * big * w, 0.035 * w + z * w * big)  # noqa: E731
    R = lambda a, b, d: (a * w * big, b * w * big, d * w * big)  # noqa: E731
    c.egg(H(0, 0.035, -0.005), R(0.108, 0.125, 0.125), wax, 'head', 0.03)
    c.egg(H(0, -0.045, 0.045), R(0.078, 0.075, 0.082), wax, 'head', 0.05)
    c.egg(H(0, -0.1, 0.05), R(0.06, 0.042, 0.062), wax2, 'jaw', 0.03)
    c.rod(H(-0.068, 0.058, 0.09), H(0.068, 0.058, 0.09), 0.026 * w * big, 0.026 * w * big, wax, 'head', 0.03)  # brow
    c.egg(H(-0.066, -0.022, 0.082), R(0.03, 0.022, 0.03), wax, 'head', 0.03)
    c.egg(H(0.066, -0.022, 0.082), R(0.03, 0.022, 0.03), wax, 'head', 0.03)
    c.rod(H(0, 0.035, 0.115), H(0, -0.018, 0.135), 0.013 * w * big, 0.017 * w * big, wax, 'head', 0.022)  # nose
    c.hole(H(-0.046, 0.022, 0.125), R(0.036, 0.034, 0.055), DARK)
    c.hole(H(0.046, 0.022, 0.125), R(0.036, 0.034, 0.055), DARK)
    c.hole(H(0, -0.075, 0.125), R(0.043, 0.016 * o.get('mouth', 1), 0.05), '#2a1418')
    # Wax has run down over the brow and one cheek, and at the back like hair.
    for x, z, y0, y1, r in [(-0.09, 0.055, 0.09, -0.1, 0.021), (-0.105, 0.0, 0.08, -0.16, 0.024), (0.1, 0.045, 0.08, -0.03, 0.02), (0.108, -0.03, 0.07, -0.13, 0.024), (-0.075, -0.09, 0.06, -0.17, 0.027), (0.0, -0.125, 0.06, -0.2, 0.03), (0.075, -0.09, 0.06, -0.15, 0.027), (0.026, 0.118, 0.1, 0.05, 0.015)]:
        c.rod(H(x * 0.8, y0 + 0.03, z * 0.8), H(x, y1, z), r * w * big * 0.8, r * w * big, CREAM if y1 > -0.12 else wax, 'head', 0.02, wax2)
    # The candle grows out of the crown.
    top, long = 0.165, 0.15 * o.get('candle', 1)
    c.egg(H(0, top - 0.02, -0.01), R(0.075, 0.024, 0.075), CREAM, 'head', 0.03)
    c.rod(H(0, top - 0.02, -0.01), H(0.006, top + long, -0.012), 0.041 * w * big, 0.034 * w * big, CREAM, 'head', 0.03)
    c.rod(H(0.03, top + long * 0.8, 0.01), H(0.045, top + 0.02, 0.014), 0.013 * w * big, 0.016 * w * big, CREAM, 'head', 0.012)
    c.rod(H(-0.03, top + long * 0.83, 0.0), H(-0.05, top - 0.01, 0.002), 0.012 * w * big, 0.017 * w * big, CREAM, 'head', 0.012)
    c.hole(H(0.006, top + long + 0.042, -0.012), R(0.033, 0.022, 0.033), WAX2)
    flame = H(0.006, top + long + 0.05, -0.012)
    c.rod(H(0.006, top + long - 0.01, -0.012), H(0.006, top + long + 0.035, -0.012), 0.006 * w * big, 0.005 * w * big, DARK, 'head', 0.002)

    g = Clay()
    eye = o.get('eye', '#ffb347')
    for s in (-1, 1):
        g.egg(H(0.046 * s, 0.02, 0.092), R(0.0115, 0.0115, 0.011), eye, 'head', 0.001)
    if o.get('more'):
        if o.get('crowned'):
            crown = Clay()
            o['more'](c, g, P, H, R, crown)
        else:
            o['more'](c, g, P, H, R)

    bones = {
        'root': (None, (0, 0, 0), (0, 0.2 * t, 0)),
        'hips': ('root', P(0, hip), P(0, 1.02)),
        'spine': ('hips', P(0, 1.02), P(0, 1.18)),
        'chest': ('spine', P(0, 1.18), P(0, neck)),
        'neck': ('chest', P(0, neck, 0.01), P(0, 1.52, 0.03)),
        'head': ('neck', P(0, 1.52, 0.03), H(0, 0.16)),
        'jaw': ('head', H(0, -0.05, 0.0), H(0, -0.1, 0.1)),
    }
    for side, s in (('L', -1), ('R', 1)):
        sh = (0.215 * thin * s, 1.37, 0.0)
        el = (sh[0] + sx * 0.3 * s, sh[1] - cx * 0.3, 0.0)
        ha = (el[0] + sx * 0.27 * s, el[1] - cx * 0.27, 0.03)
        x = 0.1 * thin * s
        bones['arm' + side] = ('chest', P(*sh), P(*el))
        bones['fore' + side] = ('arm' + side, P(*el), P(*ha))
        bones['hand' + side] = ('fore' + side, P(*ha), P(ha[0] + sx * 0.12 * s, ha[1] - cx * 0.12, 0.04))
        bones['leg' + side] = ('hips', P(x * 0.95, hip), P(x * 1.1, knee, 0.015))
        bones['shin' + side] = ('leg' + side, P(x * 1.1, knee, 0.015), P(x * 1.1, ankle))
        bones['foot' + side] = ('shin' + side, P(x * 1.1, ankle), P(x * 1.1, 0.04, 0.12))
    bones['flame'] = ('head', flame, (flame[0], flame[1] + 0.08, flame[2]))
    lamp = (flame[0], flame[1] + 0.1 * w, flame[2] + 0.16 * w)
    flamelight = (lamp, o.get('glowing', '#ffb45a'), 0.85 * t, 0.9)
    step = o.get('step', 0.0125) * w ** 0.7
    body = [bake(c, 'body', step, o.get('faces', 1900), light=flamelight, fine=('head', 'jaw', 'handL', 'handR'), care=o.get('care', 0.45))]
    if o.get('crowned'):
        body.append(bake(crown, 'crown', step * 0.5, 560, light=flamelight))
    if c.cloths:
        low = min(s['low'] for s in c.cloths)

        def follow(p):
            # Cloth goes with the hips above and more and more with the nearer leg below.
            down = np.clip((0.98 * t - p[:, 1]) / (0.98 * t - low), 0, 1) ** 0.8 * 0.8
            right = np.clip(p[:, 0] / (0.16 * w) + 0.5, 0, 1)
            shin = np.clip((0.54 * t - p[:, 1]) / (0.3 * t), 0, 1) * 0.6
            return {'hips': 1 - down, 'legL': down * (1 - right) * (1 - shin), 'legR': down * right * (1 - shin), 'shinL': down * (1 - right) * shin, 'shinR': down * right * shin}
        body += [S.drape(k, 'hem', follow, flamelight) for k in c.cloths]
    parts = [weld(body), bake(g, 'glow', 0.004 * w * big, 56 if len(g.shapes) < 3 else 260, True)]
    if o.get('shell'):
        h = Clay()
        o['shell'](h, P)
        parts.append(bake(h, 'shell', 0.016 * w ** 0.7, 500, light=(lamp, '#ffb45a', 0.9 * t, 0.8)))
    # Giants are made man-sized and enlarged at the end.
    k = o.get('scale', 1)
    if k != 1:
        for ob in parts:
            ob.data.transform(Matrix.Scale(k, 4))
        bones = {n: (up, [v * k for v in a], [v * k for v in b]) for n, (up, a, b) in bones.items()}
    arm = skeleton(o['name'], bones)
    dress(arm, parts)
    return arm


# ── motions ──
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


def lower(y, z=0.0):
    return {'hips': dict(move=(0, y, z))}


def melt(t, w):
    """Knees give way, the trunk sinks into itself, and everything runs out flat."""
    fold = join(T(legL=(-62, 0, 10), legR=(-50, 0, -12), shinL=(112, 0, 0), shinR=(105, 0, 0), spine=(16, 0, 4), chest=(18, 0, 0), head=(30, 0, -8), jaw=(24, 0, 0)), arms(20, 12, 20), {'hips': dict(move=(0, -0.42 * t, 0.02), turn=(6, 0, 0))})
    soft = join(T(legL=(-74, 0, 26), legR=(-66, 0, -28), shinL=(120, 0, 0), shinR=(116, 0, 0), spine=(38, 0, 6), chest=(34, 0, 0), head=(46, 0, -14), jaw=(30, 0, 0)), arms(-10, 20, 30), {'hips': dict(move=(0, -0.62 * t, 0.04), turn=(16, 0, 0)), 'root': dict(size=(1.18, 0.72, 1.18))})
    flat = join(soft, {'root': dict(size=(1.5, 0.05, 1.5))})
    return fold, soft, flat


def shuffle(arm, t, w, lean=8, stride=22, reach=(62, 48), sway=5, bend=(14, 26), pace=1.2):
    """A heavy walk: one foot drags, the arms are held out."""
    def step(k, up):
        a = math.sin(k)
        lift = max(0, math.cos(k))
        other = max(0, -math.cos(k))
        p = T(legL=(-stride * a - 8 * lift, 0, 0), legR=(stride * a - 8 * other, 0, 0), shinL=(10 + 34 * lift, 0, 0), shinR=(10 + 22 * other, 0, 0), footL=(-6 * a, 0, 0), footR=(6 * a, 0, 0),
              spine=(lean * 0.5, 5 * a, sway * a), chest=(lean, -7 * a, -sway * 0.6 * a), neck=(-lean * 0.4, 0, 0), head=(-lean * 0.6, 3 * a, 7 + 3 * a), jaw=(7, 0, 0))
        p.update(arms(24, reach[0] + 5 * a, bend[0], 'L', 6))
        p.update(arms(24, reach[1] - 5 * a, bend[1], 'R', 6))
        p['handL'], p['handR'] = dict(turn=(12 + 6 * a, 0, 0)), dict(turn=(20 - 6 * a, 0, 0))
        p['hips'] = dict(move=(0.018 * w * a, (-0.03 + 0.016 * abs(math.cos(k))) * t, 0), turn=(2, -5 * a, 0))
        return p
    n = 8
    motion(arm, 'walk', [(pace * i / n, step(2 * math.pi * i / n, 0)) for i in range(n + 1)], True)


def common(arm, t, w, front=8, lean=7, slow=2.6):
    def stand(a):
        p = join(T(spine=(lean * 0.6, 0, 1.6 * a), chest=(lean + 1.2 * a, 0, -1.5 * a), neck=(4, 0, 0), head=(9 + 1.5 * a, 0, 6 + 2.5 * a), jaw=(5 + 2 * a, 0, 0), legL=(-3, 0, 0), legR=(3, 0, 0), shinL=(5, 0, 0), shinR=(4, 0, 0)), arms(24, front + 2 * a, 12, 'L'), arms(25, front * 0.4 - 2 * a, 18, 'R'))
        p['hips'] = dict(move=(0.008 * a * w, -0.008 * t, 0))
        return p
    motion(arm, 'idle', [(slow * i / 8, stand(math.sin(2 * math.pi * i / 8))) for i in range(9)], True)
    struck = join(T(spine=(-12, 8, 0), chest=(-16, 10, 0), neck=(-8, 0, 0), head=(-22, 6, 5), jaw=(20, 0, 0), legL=(-10, 0, 0), legR=(12, 0, 0), shinL=(16, 0, 0), shinR=(6, 0, 0)), arms(4, 30, 30, 'L'), arms(-2, 14, 34, 'R'), {'hips': dict(move=(0, -0.03 * t, -0.03 * w))})
    motion(arm, 'hit', [(0, stand(0)), (0.09, struck), (0.4, stand(0))])
    fold, soft, flat = melt(t, w)
    motion(arm, 'melt', [(0, stand(0)), (0.1, struck), (0.42, fold), (0.72, soft), (1.15, flat)])
    motion(arm, 'rise', [(0, flat), (0.45, soft), (0.85, fold), (1.3, stand(0))])
    return stand, struck


def claw(arm, t, w, wind=0.5, hit=0.14, back=0.55, stand=None):
    """Arms go up slowly, so that one can see it coming, and come down fast."""
    up = join(T(spine=(-8, 0, 0), chest=(-14, 0, 0), neck=(6, 0, 0), head=(2, 0, 4), jaw=(24, 0, 0), legL=(-14, 0, 0), legR=(12, 0, 0), shinL=(14, 0, 0), shinR=(10, 0, 0)), arms(20, 152, 34, 'L', 4), arms(20, 140, 44, 'R', 4), T(handL=(-20, 0, 0), handR=(-20, 0, 0)), {'hips': dict(move=(0, 0.0, -0.05 * w))})
    down = join(T(spine=(20, 0, 0), chest=(26, 0, 0), neck=(-14, 0, 0), head=(-16, 0, 0), jaw=(12, 0, 0), legL=(-26, 0, 0), legR=(20, 0, 0), shinL=(28, 0, 0), shinR=(16, 0, 0)), arms(24, 58, 8, 'L', -8), arms(24, 50, 12, 'R', -8), T(handL=(22, 0, 0), handR=(22, 0, 0)), {'hips': dict(move=(0, -0.06 * t, 0.1 * w))})
    motion(arm, 'attack', [(0, stand), (wind * 0.75, up), (wind, up), (wind + hit, down), (wind + hit + 0.12, down), (wind + hit + back, stand)])


POSES = [('idle', 0.6, 25), ('walk', 0.0, 35), ('walk', 0.3, 90), ('walk', 0.6, 35), ('attack', 0.5, 40), ('attack', 0.64, 40), ('hit', 0.09, 40), ('melt', 0.42, 30), ('melt', 0.72, 30)]


# ── the five kinds ──
def buttons(c, P, color=BRASS, n=4, x=0.0):
    for i in range(n):
        y = 1.36 - i * 0.1
        c.egg(P(x, y, 0.135 - abs(y - 1.24) * 0.12), (0.014, 0.014, 0.012), color, 'chest' if y > 1.14 else 'spine', 0.004)


def master(c, g, P, H, R):
    """The station master: long coat, belt, a scarf."""
    buttons(c, P)
    c.egg(P(0, 1.0), (0.18, 0.026, 0.142), '#2c2024', 'spine', 0.008)
    c.box(P(0, 1.0, 0.142), (0.03, 0.024, 0.01), BRASS, 'spine', 0.004, 0.006)
    c.rod(P(-0.09, 1.47, 0.05), P(0.09, 1.45, 0.06), 0.042, 0.042, '#8c3b38', 'neck', 0.02)
    c.rod(P(0.08, 1.44, 0.09), P(0.1, 1.17, 0.145), 0.036, 0.03, '#8c3b38', 'chest', 0.02, '#5a2529')


def baker(c, g, P, H, R):
    """The baker: an apron and rolled sleeves."""
    c.box(P(0, 1.2, 0.1), (0.115, 0.15, 0.045), '#b9ab8d', 'chest', 0.02, 0.03)
    c.skirt(1.04, 0.52, 0.2, 0.235, '#b9ab8d', 'hips', 0.012, 0.05, 0.88, '#7d6c50', 2, 0)
    c.rod(P(-0.1, 1.33, 0.1), P(-0.07, 1.46, 0.03), 0.014, 0.014, '#93835f', 'chest', 0.01)
    c.rod(P(0.1, 1.33, 0.1), P(0.07, 1.46, 0.03), 0.014, 0.014, '#93835f', 'chest', 0.01)


def widow(c, g, P, H, R):
    """A long dress with a shawl."""
    c.skirt(1.46, 1.16, 0.12, 0.245, '#74556b', 'chest', 0.03, 0.06, 0.78, '#4d3a50', 1, 0)
    c.egg(P(0, 1.37, 0.12), (0.024, 0.024, 0.014), BRASS, 'chest', 0.004)


def watchman(c, g, P, H, R):
    """The night watch: a short cape, straps, a dead lantern at the belt."""
    c.skirt(1.47, 1.2, 0.11, 0.25, '#4c5a43', 'chest', 0.03, 0.07, 0.8, '#333d30', 4, 0)
    c.egg(P(0, 0.99), (0.182, 0.026, 0.145), '#2c2024', 'spine', 0.008)
    c.box(P(0.19, 0.86, 0.06), (0.045, 0.07, 0.045), IRON, 'hips', 0.006, 0.012)
    c.box(P(0.19, 0.94, 0.06), (0.03, 0.014, 0.03), BRASS, 'hips', 0.006, 0.008)


def burning(c, g, P, H, R):
    """Cracks with fire in them, all over a charred body."""
    lines = [((-0.1, 1.36, 0.12), (-0.05, 1.24, 0.142), (-0.11, 1.12, 0.125)), ((0.06, 1.33, 0.13), (0.1, 1.22, 0.125), (0.05, 1.08, 0.13)), ((-0.05, 1.24, 0.142), (0.03, 1.19, 0.143), (0.1, 1.22, 0.125)), ((0.03, 1.36, -0.12), (-0.04, 1.2, -0.135), (0.05, 1.05, -0.12))]
    for line in lines:
        for a, b in zip(line, line[1:]):
            g.rod(P(*a), P(*b), 0.009, 0.006, '#ff9a3c', 'chest' if a[1] > 1.2 else 'spine', 0.004, '#ff5a24')
    g.egg(H(0, -0.075, 0.075), R(0.034, 0.012, 0.03), '#ff7a2a', 'head', 0.002)


def hump(c, g, P, H, R):
    """Thick set, with a hump of old wax and an apron of leather."""
    c.egg(P(0.02, 1.36, -0.13), (0.2, 0.2, 0.15), WAX, 'chest', 0.08)
    for x, y, l in ((-0.12, 1.36, 0.36), (0.0, 1.3, 0.42), (0.13, 1.36, 0.3)):
        c.rod(P(x, y, -0.2), P(x * 1.1, y - l, -0.19), 0.04, 0.045, WAX, 'chest', 0.03, WAX2)
    c.skirt(1.06, 0.5, 0.205, 0.235, '#7a5636', 'hips', 0.02, 0.07, 0.88, '#4a3322', 3, 0)


def plates(h, P):
    """The hard wax a crust wears in front."""
    A, B = '#dcc48c', '#a07c48'
    # Breast: layers that ran over each other, none of them straight.
    for x, y, z, a, b, d in ((-0.08, 1.33, 0.15, 0.17, 0.13, 0.07), (0.1, 1.29, 0.16, 0.16, 0.17, 0.07), (-0.06, 1.17, 0.175, 0.18, 0.13, 0.065), (0.09, 1.08, 0.18, 0.13, 0.12, 0.06), (-0.08, 1.0, 0.18, 0.12, 0.1, 0.055)):
        h.egg(P(x, y, z), (a, b, d), A, 'chest' if y > 1.12 else 'spine', 0.03, turn(rz=x * 160), B)
    for s in (-1, 1):
        h.egg(P(0.25 * s, 1.41, 0.02), (0.125, 0.105, 0.14), A, 'chest', 0.02, None, B)
        for x, l in ((0.19, 0.2), (0.27, 0.27), (0.33, 0.16)):
            h.rod(P(x * s, 1.36, 0.1), P(x * 1.02 * s, 1.36 - l, 0.12), 0.036, 0.034, A, 'chest', 0.03, B)
    for x, y, l in ((-0.15, 1.12, 0.26), (-0.04, 0.98, 0.24), (0.08, 0.98, 0.3), (0.17, 1.1, 0.2)):
        h.rod(P(x, y, 0.2), P(x, y - l, 0.205), 0.034, 0.036, A, 'spine', 0.03, B)


def master_of_candles(c, g, P, H, R, crown):
    """The Chandler: robe, leather apron, a chain of moulds, and a crown of six candles."""
    c.box(P(0, 1.16, 0.115), (0.135, 0.2, 0.04), '#8a6a48', 'chest', 0.02, 0.03, None, '#5f452e')
    c.rod(P(0, 1.04, 0.13), P(0, 0.62, 0.2), 0.1, 0.13, '#8a6a48', 'hips', 0.02, '#5a4029', 0.3)
    c.rod(P(-0.2, 1.42, 0.06), P(0.0, 1.3, 0.16), 0.014, 0.014, BRASS, 'chest', 0.006)
    c.rod(P(0.2, 1.42, 0.06), P(0.0, 1.3, 0.16), 0.014, 0.014, BRASS, 'chest', 0.006)
    c.egg(P(0, 1.28, 0.17), (0.09, 0.11, 0.03), BRASS, 'chest', 0.006)
    c.egg(P(0, 1.0), (0.19, 0.03, 0.155), '#3a2620', 'spine', 0.008)
    # A beard of wax.
    for x, l in ((-0.05, 0.16), (-0.02, 0.24), (0.018, 0.21), (0.05, 0.14)):
        crown.rod(H(x, -0.1, 0.085), H(x * 1.1, -0.1 - l, 0.11), 0.028, 0.018, CREAM, 'jaw', 0.03, WAX2)
    for i in range(6):
        a = (i + 0.5) / 6 * 2 * math.pi
        x, z = math.cos(a) * 0.112, math.sin(a) * 0.112 - 0.01
        crown.rod(H(x * 0.9, 0.1, z * 0.9), H(x * 1.08, 0.17, z * 1.08), 0.021, 0.026, BRASS, 'head', 0.02)
        h = 0.27 if i % 2 else 0.24
        crown.rod(H(x * 1.08, 0.17, z * 1.08), H(x * 1.16, h, z * 1.16), 0.017, 0.015, CREAM, 'head', 0.012)
        g.egg(H(x * 1.16, h + 0.045, z * 1.16), (0.011, 0.028, 0.011), '#ffc45a', 'head', 0.002)


def armour(h, P):
    plates(h, P)


KINDS = {
    'walker0': dict(cloth='#4f5f73', cloth2='#3b3a46', coat=0.42, more=master, seed=1),
    'walker1': dict(cloth='#8a6a55', cloth2='#5a4a44', more=baker, wax='#c79f72', wax2='#8f6440', candle=0.6, apron=True, bare=('L', 'R'), tall=0.97, wide=1.06),
    'walker2': dict(cloth='#5d4459', cloth2='#453446', coat=0.14, flare=0.31, open=0, more=widow, wax='#c9b7a4', wax2='#8d7466', candle=1.25, tall=0.96, wide=0.93, shoe='#2c2228', seed=2),
    'walker3': dict(cloth='#57644c', cloth2='#4a4238', coat=0.6, more=watchman, wax='#b9ab76', wax2='#7d6c3e', candle=0.8, seed=5, tall=1.02),
    'drip': dict(cloth='#86a39e', cloth2='#64807d', wax='#b4cdc5', wax2='#75958f', tall=0.9, wide=0.92, thin=0.72, eye='#9ff0ff', claw=1.7, bare=('L', 'R'), mouth=1.7, shoe='#64807d', head=1.04, glowing='#d8f0d0'),
    'wick': dict(cloth='#3d2f2e', cloth2='#2c2324', wax='#6e4a36', wax2='#41302b', eye='#ff6a2e', more=burning, bare=('L',), shoe='#241c1e', glowing='#ff8a3a', mouth=1.5),
    'crust': dict(cloth='#8c7a58', cloth2='#5b4e3e', wide=1.36, tall=1.06, more=hump, apron=True, shell=plates, head=0.86, seed=3),
    'chandler': dict(cloth='#6b2f31', cloth2='#41232a', tall=0.94, wide=1.12, scale=2.08, coat=0.16, flare=0.27, open=0, more=master_of_candles, shell=armour, eye='#ff6a2e', head=1.0, seed=6, faces=2100, crowned=True, shoe='#2c1c1e'),
}


def make(name, look):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S.MATERIALS.clear()
    o = dict(KINDS[name], name=name)
    t, w = (o.get(n, 1) * o.get('scale', 1) for n in ('tall', 'wide'))
    arm = person(o)
    if name == 'drip':
        # Thin and quick: bent far forward, long steps, arms trailing.
        stand, _ = common(arm, t, w, 16, 12, 1.8)
        shuffle(arm, t, w, 15, 38, (34, 26), 4, (40, 46), 0.62)
        claw(arm, t, w, 0.32, 0.1, 0.45, stand(0))
    elif name == 'crust':
        stand, _ = common(arm, t, w, 14, 9, 3)
        shuffle(arm, t, w, 11, 17, (40, 34), 7, (30, 34), 1.5)
        claw(arm, t, w, 0.65, 0.16, 0.7, stand(0))
    elif name == 'chandler':
        stand, _ = common(arm, t, w, 10, 5, 3.2)
        shuffle(arm, t, w, 6, 18, (26, 18), 4, (34, 40), 1.7)
        claw(arm, t, w, 0.8, 0.18, 0.8, stand(0))
        # Throwing: one arm far back, then over the head.
        back = join(T(spine=(-6, 24, 0), chest=(-10, 30, 0), neck=(0, -20, 0), head=(4, -20, 0), jaw=(16, 0, 0), legL=(-16, 0, 0), legR=(14, 0, 0), shinL=(16, 0, 0), shinR=(12, 0, 0)), arms(24, 60, 20, 'L'), arms(-30, 60, 88, 'R'))
        out = join(T(spine=(14, -18, 0), chest=(16, -24, 0), neck=(0, 14, 0), head=(-6, 14, 0), jaw=(10, 0, 0), legL=(-24, 0, 0), legR=(20, 0, 0), shinL=(26, 0, 0), shinR=(14, 0, 0)), arms(24, 20, 30, 'L'), arms(20, 84, 4, 'R'), {'hips': dict(move=(0, -0.08 * t, 0.06 * w))})
        motion(arm, 'throw', [(0, stand(0)), (0.5, back), (0.7, back), (0.84, out), (1.0, out), (1.6, stand(0))])
        # Charging: head down, both arms in front.
        def run(k):
            a = math.sin(k)
            p = join(T(spine=(22, 3 * a, 0), chest=(24, -4 * a, 0), neck=(-14, 0, 0), head=(-18, 0, 0), jaw=(22, 0, 0), legL=(-38 * a - 14, 0, 0), legR=(38 * a - 14, 0, 0), shinL=(26 + 34 * max(0, math.cos(k)), 0, 0), shinR=(26 + 34 * max(0, -math.cos(k)), 0, 0)), arms(24, 78 + 6 * a, 20, 'L', 8), arms(24, 78 - 6 * a, 20, 'R', 8))
            p['hips'] = dict(move=(0, (-0.09 + 0.03 * abs(math.cos(k))) * t, 0.05 * w))
            return p
        motion(arm, 'charge', [(0.6 * i / 8, run(2 * math.pi * i / 8)) for i in range(9)], True)
        dazed = lambda a: join(T(spine=(20 + 2 * a, 0, 5 * a), chest=(22, 0, 3 * a), neck=(10, 0, 0), head=(26, 0, 9 * a), jaw=(14, 0, 0), legL=(-16, 0, 6), legR=(4, 0, -6), shinL=(26, 0, 0), shinR=(16, 0, 0)), arms(18, 14 + 3 * a, 14), {'hips': dict(move=(0.02 * a * w, -0.07 * t, 0))})  # noqa: E731
        motion(arm, 'dazed', [(2.4 * i / 8, dazed(math.sin(2 * math.pi * i / 8))) for i in range(9)], True)
    else:
        stand, _ = common(arm, t, w, 10 + 4 * (ord(name[-1]) % 3))
        n = ord(name[-1]) % 4
        shuffle(arm, t, w, 8, 20, [(66, 50), (74, 70), (52, 20), (34, 72)][n], 5, [(14, 26), (10, 12), (24, 40), (30, 10)][n], 1.25)
        claw(arm, t, w, 0.5, 0.14, 0.6, stand(0))
        if name == 'wick':
            swell = lambda k: join(T(spine=(-6 * k, 0, 0), chest=(-14 * k, 0, 0), neck=(-6, 0, 0), head=(-16 * k, 0, 0), jaw=(28 * k, 0, 0)), arms(27 - 50 * k, 20 * k, 40 * k), {'head': dict(turn=(-16 * k, 0, 0), size=(1 + 0.3 * k,) * 3), 'chest': dict(turn=(-14 * k, 0, 0), size=(1 + 0.12 * k,) * 3)})  # noqa: E731
            motion(arm, 'burst', [(0, stand(0)), (0.35, swell(0.5)), (0.95, swell(1.15))])
    path = os.path.join(here, '..', 'assets', name + '.glb')
    save(path)
    print('MADE', name, os.path.getsize(path) // 1024, 'KB', {ob.name: len(ob.data.polygons) for ob in bpy.data.objects if ob.type == 'MESH'}, len(arm.data.bones), 'bones')
    if look:
        more = {'chandler': [('throw', 0.6, 40), ('throw', 0.86, 40), ('charge', 0.1, 60)], 'wick': [('burst', 0.95, 25)]}.get(name, [])
        wind = {'drip': 0.32, 'crust': 0.65, 'chandler': 0.8}.get(name, 0.5)
        shots = [(n, wind if k == 0.5 else wind + 0.14 if k == 0.64 else k, a) for n, k, a in POSES]
        picture(os.path.join(look, name + '.png'), arm, shots + more, (0, 35, 90, 180), 2.35 * t, 0.98 * t)
        picture(os.path.join(look, name + '-face.png'), arm, (), (0, 40), 0.75 * w ** 0.6 * t ** 0.4, 1.62 * t, 495)


args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
look = args[args.index('--look') + 1] if '--look' in args else None
names = [a for a in args if a in KINDS] or ([] if 'none' in args else list(KINDS))
for n in names:
    make(n, look)
