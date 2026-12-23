"""The friend in the game for two: a traveller in a long red coat with a lantern in the right hand. The gun is a thing of
its own that hangs on the left hand (figures.ts). Left is where x is below 0; the game shows it on the other side.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P friend.py -- [--look folder]

Writes assets/friend.glb; with --look also a picture from all sides and in the poses.
"""

import math
import os
import sys

import bpy
import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import sculpt as S  # noqa: E402
from sculpt import Clay, bake, dress, motion, picture, save, skeleton, turn, weld  # noqa: E402

SKIN, SKIN2, HAIR = '#c08c69', '#93603f', '#4a2c20'
COAT, COAT2, CUFF = '#a1473a', '#6b2b2b', '#e2cf9f'
TROUSERS, BOOT, BELT = '#3d4253', '#33241f', '#2c2024'
SCARF, SCARF2, CAP, BRASS, IRON = '#4f8a86', '#33605f', '#5a3a2c', '#d19a42', '#4b4a55'
REACH = 35
SX, CX = math.sin(math.radians(REACH)), math.cos(math.radians(REACH))
SKULL = 1.6
LAMP = (0.56, 0.62, 0.05)  # the middle of the lantern while the arms are out as they were made


def places(s):
    sh = (0.205 * s, 1.37, 0.0)
    el = (sh[0] + SX * 0.3 * s, sh[1] - CX * 0.3, 0.0)
    ha = (el[0] + SX * 0.27 * s, el[1] - CX * 0.27, 0.02)
    return sh, el, ha


def build():
    c = Clay()
    # Trunk and shoulders.
    c.egg((0, 1.24, 0), (0.185, 0.23, 0.13), COAT, 'chest', 0.05)
    c.egg((0, 1.04, 0), (0.158, 0.17, 0.118), COAT, 'spine', 0.06)
    c.egg((0, 0.92, 0), (0.125, 0.13, 0.1), COAT, 'hips', 0.05)
    c.rod((-0.165, 1.4, 0), (0.165, 1.4, 0), 0.068, 0.068, COAT, 'chest', 0.05)
    c.rod((0, 1.38, 0), (0, 1.53, 0.015), 0.052, 0.05, SKIN, 'neck', 0.02)
    c.egg((0, 1.0, 0), (0.168, 0.026, 0.13), BELT, 'spine', 0.006)
    c.box((0, 1.0, 0.13), (0.03, 0.026, 0.01), BRASS, 'spine', 0.003, 0.006)
    c.rod((0.0, 1.38, 0.118), (0.0, 1.06, 0.13), 0.012, 0.012, COAT2, 'chest', 0.01)
    for i in range(3):
        c.egg((0.045, 1.33 - i * 0.1, 0.132 - i * 0.002), (0.014, 0.014, 0.01), BRASS, 'chest', 0.003)
    # A strap over the shoulder with a bag at the back.
    c.rod((0.13, 1.44, 0.05), (-0.13, 1.06, 0.12), 0.018, 0.018, BELT, 'chest', 0.004, None, 0.6)
    c.rod((0.13, 1.44, -0.05), (-0.1, 1.1, -0.12), 0.018, 0.018, BELT, 'chest', 0.004, None, 0.6)
    c.box((-0.05, 1.12, -0.155), (0.12, 0.1, 0.05), '#7a5636', 'chest', 0.01, 0.025, None, '#54391f')
    c.box((-0.05, 1.17, -0.2), (0.1, 0.045, 0.012), '#8d6742', 'chest', 0.006, 0.01)
    # The scarf, one end over the back.
    c.rod((-0.075, 1.475, 0.045), (0.075, 1.465, 0.05), 0.046, 0.046, SCARF, 'neck', 0.02)
    c.rod((-0.08, 1.475, -0.035), (0.08, 1.475, -0.035), 0.046, 0.046, SCARF, 'neck', 0.02)
    c.rod((0.06, 1.45, 0.085), (0.085, 1.22, 0.14), 0.034, 0.03, SCARF, 'chest', 0.014, SCARF2)
    c.rod((-0.06, 1.46, -0.075), (-0.1, 1.24, -0.13), 0.034, 0.03, SCARF, 'chest', 0.014, SCARF2)
    for side, s in (('L', -1), ('R', 1)):
        sh, el, ha = places(s)
        at = lambda k: tuple(el[i] + (ha[i] - el[i]) * k for i in range(3))  # noqa: E731
        c.rod(sh, el, 0.064, 0.053, COAT, 'arm' + side, 0.03)
        c.rod(el, at(0.74), 0.053, 0.05, COAT, 'fore' + side, 0.016)
        c.rod(at(0.72), at(0.86), 0.055, 0.055, CUFF, 'fore' + side, 0.006)
        c.rod(at(0.84), ha, 0.032, 0.029, SKIN, 'fore' + side, 0.008)
        d = (SX * s, -CX)
        c.egg((ha[0] + d[0] * 0.045, ha[1] + d[1] * 0.045, 0.022), (0.036, 0.05, 0.028), SKIN, 'hand' + side, 0.02, turn(rz=REACH * s))
        # Fingers closed round what the hand carries.
        for f in range(4):
            q = 0.05 + f * 0.018
            c.rod((ha[0] + d[0] * q - 0.02 * s, ha[1] + d[1] * q, 0.044), (ha[0] + d[0] * q + 0.024 * s, ha[1] + d[1] * q, 0.05), 0.011, 0.011, SKIN, 'hand' + side, 0.006, SKIN2)
        x = 0.095 * s
        c.rod((x * 0.95, 0.93, 0), (x * 1.05, 0.5, 0.012), 0.078, 0.058, TROUSERS, 'leg' + side, 0.03)
        c.rod((x * 1.05, 0.5, 0.012), (x * 1.05, 0.3, 0), 0.058, 0.05, TROUSERS, 'shin' + side, 0.02)
        c.rod((x * 1.05, 0.34, 0), (x * 1.05, 0.11, 0), 0.062, 0.054, BOOT, 'shin' + side, 0.008)
        c.rod((x * 1.05, 0.35, 0), (x * 1.05, 0.32, 0), 0.066, 0.066, '#54391f', 'shin' + side, 0.006)
        c.egg((x * 1.08, 0.055, 0.052), (0.054, 0.058, 0.125), BOOT, 'foot' + side, 0.02)
    c.skirt(1.04, 0.5, 0.158, 0.25, COAT, 'hips', 0.02, 0.05, 0.84, COAT2, 2, 0.08)

    # Head, bare face under a cap with a peak.
    H = lambda x, y, z=0.0: (x, SKULL + y, 0.02 + z)  # noqa: E731
    c.egg(H(0, 0.035, -0.005), (0.092, 0.112, 0.105), SKIN, 'head', 0.02)
    c.egg(H(0, -0.045, 0.03), (0.066, 0.062, 0.07), SKIN, 'head', 0.04)
    c.egg(H(0, 0.03, -0.035), (0.1, 0.112, 0.098), HAIR, 'head', 0.012)
    c.rod(H(-0.088, 0.03, 0.015), H(-0.084, -0.04, 0.01), 0.018, 0.014, HAIR, 'head', 0.012)
    c.rod(H(0.088, 0.03, 0.015), H(0.084, -0.04, 0.01), 0.018, 0.014, HAIR, 'head', 0.012)
    c.rod(H(0, -0.03, -0.1), H(0, -0.13, -0.12), 0.036, 0.022, HAIR, 'head', 0.02)
    c.egg(H(0, 0.012, 0.106), (0.013, 0.024, 0.018), SKIN, 'head', 0.012)
    # Eyes and brows are pieces of their own: in one skin with the face their colour would run over the cheeks.
    e = Clay()
    for s in (-1, 1):
        e.egg(H(0.034 * s, 0.018, 0.093), (0.01, 0.013, 0.01), '#1d1518', 'head', 0.001)
        e.rod(H(0.049 * s, 0.046, 0.088), H(0.02 * s, 0.049, 0.097), 0.005, 0.005, HAIR, 'head', 0.001)
        c.egg(H(0.098 * s, 0.01, 0.0), (0.012, 0.024, 0.016), SKIN, 'head', 0.006)
    c.rod(H(-0.022, -0.052, 0.09), H(0.022, -0.052, 0.09), 0.006, 0.006, '#7d4236', 'head', 0.004)
    c.egg(H(0, 0.105, -0.012), (0.122, 0.052, 0.124), CAP, 'head', 0.012)
    c.rod(H(-0.05, 0.082, 0.1), H(0.05, 0.082, 0.1), 0.02, 0.02, CAP, 'head', 0.03)
    c.box(H(0, 0.074, 0.135), (0.066, 0.007, 0.034), BELT, 'head', 0.01, 0.007, turn(14))
    c.egg(H(0, 0.092, 0.112), (0.016, 0.016, 0.01), BRASS, 'head', 0.003)

    # The lantern hangs on a ring in the right hand.
    x, y, z = LAMP
    l = Clay()
    l.rod((x, y + 0.2, z), (x, y + 0.13, z), 0.006, 0.006, IRON, 'lamp', 0.004)
    l.rod((x, y + 0.13, z), (x, y + 0.1, z), 0.018, 0.05, IRON, 'lamp', 0.006)
    l.rod((x, y - 0.09, z), (x, y - 0.075, z), 0.056, 0.05, IRON, 'lamp', 0.006)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        px, pz = x + math.cos(a) * 0.05, z + math.sin(a) * 0.05
        l.rod((px, y - 0.08, pz), (px, y + 0.09, pz), 0.006, 0.006, IRON, 'lamp', 0.003)
    g = Clay()
    g.rod((x, y - 0.06, z), (x, y + 0.05, z), 0.034, 0.03, '#ffe6a4', 'lamp', 0.004, '#ffb24a')

    light = ((x, y, z), '#ffb45a', 0.9, 0.9)
    body = [bake(c, 'body', 0.0105, 3400, light=light, fine=('head', 'handL', 'handR'), care=0.5), bake(l, 'lantern', 0.0055, 260, light=None), bake(e, 'eyes', 0.003, 160, light=None)]

    def follow(p):
        down = np.clip((0.98 - p[:, 1]) / 0.48, 0, 1) ** 0.8 * 0.8
        right = np.clip(p[:, 0] / 0.16 + 0.5, 0, 1)
        shin = np.clip((0.54 - p[:, 1]) / 0.3, 0, 1) * 0.6
        return {'hips': 1 - down, 'legL': down * (1 - right) * (1 - shin), 'legR': down * right * (1 - shin), 'shinL': down * (1 - right) * shin, 'shinR': down * right * shin}
    body += [S.drape(k, 'hem', follow, light) for k in c.cloths]
    parts = [weld(body), bake(g, 'glow', 0.006, 90, True)]

    bones = {
        'root': (None, (0, 0, 0), (0, 0.2, 0)), 'hips': ('root', (0, 0.93, 0), (0, 1.02, 0)), 'spine': ('hips', (0, 1.02, 0), (0, 1.18, 0)),
        'chest': ('spine', (0, 1.18, 0), (0, 1.45, 0)), 'neck': ('chest', (0, 1.45, 0.01), (0, 1.53, 0.02)), 'head': ('neck', (0, 1.53, 0.02), (0, 1.76, 0.02)),
    }
    for side, s in (('L', -1), ('R', 1)):
        sh, el, ha = places(s)
        x = 0.095 * s
        bones['arm' + side], bones['fore' + side] = ('chest', sh, el), ('arm' + side, el, ha)
        bones['hand' + side] = ('fore' + side, ha, (ha[0] + SX * 0.12 * s, ha[1] - CX * 0.12, 0.03))
        bones['leg' + side], bones['shin' + side] = ('hips', (x * 0.95, 0.93, 0), (x * 1.05, 0.5, 0.012)), ('leg' + side, (x * 1.05, 0.5, 0.012), (x * 1.05, 0.09, 0))
        bones['foot' + side] = ('shin' + side, (x * 1.05, 0.09, 0), (x * 1.05, 0.04, 0.12))
    # It turns about the hand, so that it hangs straight whatever the arm does.
    _, _, ha = places(1)
    grip = (ha[0] + SX * 0.075, ha[1] - CX * 0.075, 0.045)
    bones['lamp'] = ('handR', grip, (grip[0], grip[1] - 0.1, grip[2]))
    arm = skeleton('friend', bones)
    dress(arm, parts)
    return arm


def arms(down, front, bend, n):
    s = -1 if n == 'L' else 1
    return {'arm' + n: dict(turn=[(0, 0, -down * s), (-front, 0, 0)]), 'fore' + n: dict(turn=(-bend, 0, 0))}


def hold(front, bend, down=24, lean=0):
    """The right arm with the lantern, which is turned back by as much as the arm is turned."""
    p = arms(down, front, bend, 'R')
    p['lamp'] = dict(turn=[(front + bend - lean, 0, 0), (0, 0, down)])
    return p


def T(**k):
    return {b: dict(turn=v) for b, v in k.items()}


def join(*poses):
    r = {}
    for p in poses:
        r.update(p)
    return r


def stand(a=0):
    p = join(T(spine=(2, 6, 0), chest=(3 + 0.8 * a, 4, 0), neck=(0, -4, 0), head=(-3 - 0.8 * a, -6, 0), legL=(-9, 0, 3), legR=(8, 0, -3), shinL=(11, 0, 0), shinR=(7, 0, 0), footL=(-2, 0, 0), footR=(-14, 0, 0)), arms(38, 70 + 0.8 * a, 14, 'L'), hold(34 + a, 58, 20, 5))
    p['hips'] = dict(move=(0, -0.012 + 0.003 * a, 0))
    return p


def step(k):
    a, up, other = math.sin(k), max(0, math.cos(k)), max(0, -math.cos(k))
    p = join(T(spine=(5, 5 * a, 0), chest=(5, -4 * a, 0), neck=(-2, 0, 0), head=(-6, 0, 0), legL=(-30 * a - 12 * up, 0, 0), legR=(30 * a - 12 * other, 0, 0), shinL=(10 + 48 * up, 0, 0), shinR=(10 + 48 * other, 0, 0), footL=(-8 * a, 0, 0), footR=(8 * a, 0, 0)), arms(38, 68 + 2 * a, 16, 'L'), hold(32 - 4 * a, 58 + 3 * a, 20, 9))
    p['hips'] = dict(move=(0, -0.028 + 0.022 * abs(math.cos(k)), 0), turn=(0, -4 * a, 0))
    return p


def main(look):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S.MATERIALS.clear()
    arm = build()
    circle = [2 * math.pi * i / 8 for i in range(9)]
    motion(arm, 'idle', [(3 * i / 8, stand(math.sin(k))) for i, k in enumerate(circle)], True)
    motion(arm, 'walk', [(0.8 * i / 8, step(k)) for i, k in enumerate(circle)], True)
    # Fallen: on the ground, leaning forward, the lantern beside him.
    knees = join(T(spine=(14, 0, 0), chest=(14, 0, 0), head=(16, 0, 0), legL=(-52, 0, 4), legR=(-34, 0, -4), shinL=(106, 0, 0), shinR=(100, 0, 0), footL=(20, 0, 0), footR=(24, 0, 0)), arms(20, 40, 24, 'L'), hold(20, 30, 14, 28), {'hips': dict(move=(0, -0.42, 0.02))})

    def low(a):
        return join(T(spine=(18, 0, 4), chest=(16 + a, 0, 4), neck=(8, 0, 0), head=(18 + 1.5 * a, 0, 4), legL=(-84, 0, 14), legR=(-74, 0, -16), shinL=(34, 0, 0), shinR=(52, 0, 0)), arms(12, 24, 34, 'L'), hold(46, 44, 10, 34), {'hips': dict(move=(0, -0.76, -0.05))})
    motion(arm, 'fall', [(0, stand()), (0.4, knees), (0.95, low(1)), (1.2, low(0))])
    motion(arm, 'down', [(3 * i / 8, low(math.sin(k))) for i, k in enumerate(circle)], True)
    motion(arm, 'up', [(0, low(0)), (0.5, knees), (1.0, stand())])

    def care(a):
        return join(T(spine=(16, 0, 0), chest=(16 + a, 0, 0), neck=(4, 0, 0), head=(10, 0, 0), legL=(-88, 0, 4), legR=(-6, 0, -4), shinL=(92, 0, 0), shinR=(96, 0, 0), footR=(30, 0, 0)), arms(30, 52 + 5 * a, 10, 'L'), hold(30, 40, 20, 32), {'hips': dict(move=(0, -0.42, 0))})
    motion(arm, 'help', [(1.6 * i / 8, care(math.sin(k))) for i, k in enumerate(circle)], True)
    path = os.path.join(here, '..', 'assets', 'friend.glb')
    save(path)
    print('MADE friend', os.path.getsize(path) // 1024, 'KB', {ob.name: len(ob.data.polygons) for ob in bpy.data.objects if ob.type == 'MESH'}, len(arm.data.bones), 'bones')
    if look:
        picture(os.path.join(look, 'friend.png'), arm, [('idle', 0, 0), ('idle', 0, 90), ('walk', 0.2, 60), ('walk', 0.2, 180), ('fall', 0.4, 60), ('down', 0, 0), ('down', 0, 90), ('help', 0, 60)], (0, 40, 180, 270), 2.2, 0.95, 360, cols=4)


args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
main(args[args.index('--look') + 1] if '--look' in args else None)
