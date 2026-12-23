"""The postman, with bones: big head, blue coat, cap with a badge, bag on a strap.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P man.py -- [--look folder]

Writes assets/man.glb, 2.1 high; the game shows him at 0.4. Clips that repeat: stand, walk, push, cheer.
Once: over (across an edge), bump (stopped short, a hand to the cap), wave, look (round himself).
"""

import math
import os
import sys

import bpy

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
from forge import count  # noqa: E402
from sculpt import Clay, bake, dress, motion, picture, save, skeleton, turn  # noqa: E402

BLUE, BLUE2, GOLD, RED, SKIN, HAIR, BROWN, BROWN2, DARK, WHITE = '#3478dc', '#1f4f9c', '#ffd257', '#ee4540', '#ffd9b8', '#7a4a34', '#b06a3e', '#7d4829', '#3a2f55', '#fffaf0'
SIDES = (('L', -1), ('R', 1))
BONES = {'hips': (None, (0, 0.42, 0), (0, 0.6, 0)), 'chest': ('hips', (0, 0.6, 0), (0, 1.08, 0)), 'head': ('chest', (0, 1.1, 0), (0, 2.0, 0)), 'bag': ('chest', (0.1, 0.85, -0.36), (0.12, 0.5, -0.46))}
for n, s in SIDES:
    BONES['arm' + n] = ('chest', (0.3 * s, 1.0, 0), (0.56 * s, 0.62, 0.02))
    BONES['leg' + n] = ('hips', (0.17 * s, 0.42, 0), (0.18 * s, 0.05, 0))


def body():
    c = Clay()
    c.egg((0, 0.93, 0), (0.33, 0.26, 0.28), BLUE, 'chest', 0.06)
    c.skirt(1.05, 0.42, 0.26, 0.45, BLUE, 'chest', 0.06, 0.0, 0.9, BLUE2)
    c.egg((0, 0.43, 0), (0.47, 0.05, 0.42), GOLD, 'chest', 0.006)
    for y in (0.98, 0.8, 0.62):
        c.egg((0, y, 0.27 + (1 - y) * 0.27), (0.035, 0.035, 0.025), GOLD, 'chest', 0.004)
    c.rod((0, 1.12, 0), (0, 1.16, 0), 0.26, 0.24, RED, 'chest', 0.04)
    c.egg((0.02, 1.02, 0.27), (0.1, 0.09, 0.05), RED, 'chest', 0.03)
    # Strap across the coat, bag at the hip.
    c.rod((-0.2, 1.1, 0.16), (0.12, 0.8, 0.36), 0.035, 0.035, BROWN2, 'chest', 0.01)
    c.rod((0.12, 0.8, 0.36), (0.4, 0.62, 0.12), 0.035, 0.035, BROWN2, 'chest', 0.01)
    c.rod((-0.2, 1.1, -0.14), (0.06, 0.8, -0.36), 0.035, 0.035, BROWN2, 'chest', 0.01)
    c.box((0.12, 0.6, -0.46), (0.25, 0.18, 0.08), BROWN, 'bag', 0.02, 0.05)
    c.box((0.12, 0.7, -0.5), (0.26, 0.1, 0.07), BROWN2, 'bag', 0.01, 0.03)
    c.egg((0.12, 0.62, -0.58), (0.04, 0.04, 0.02), GOLD, 'bag', 0.004)
    c.box((0.04, 0.82, -0.44), (0.12, 0.09, 0.02), WHITE, 'bag', 0.004, 0.01)
    for n, s in SIDES:
        c.rod((0.3 * s, 1.0, 0), (0.5 * s, 0.7, 0.02), 0.115, 0.115, BLUE, 'arm' + n, 0.05)
        c.egg((0.512 * s, 0.685, 0.02), (0.125, 0.04, 0.125), GOLD, 'arm' + n, 0.005, turn(rz=33 * s))
        c.egg((0.555 * s, 0.6, 0.025), (0.1, 0.105, 0.1), WHITE, 'arm' + n, 0.02)
        c.rod((0.17 * s, 0.42, 0), (0.18 * s, 0.2, 0), 0.115, 0.11, DARK, 'leg' + n, 0.03)
        c.egg((0.18 * s, 0.1, 0.05), (0.14, 0.1, 0.2), '#5a3b2c', 'leg' + n, 0.03)
    return c


def head():
    c = Clay()
    y = 1.52
    c.egg((0, y, 0), (0.44, 0.4, 0.42), SKIN, 'head', 0.03)
    c.egg((0, y + 0.02, -0.08), (0.455, 0.37, 0.4), HAIR, 'head', 0.02)
    for s in (-1, 1):
        c.egg((0.43 * s, y - 0.04, 0.02), (0.06, 0.09, 0.06), SKIN, 'head', 0.02)
        c.egg((0.165 * s, y - 0.01, 0.4), (0.052, 0.075, 0.03), '#2a2350', 'head', 0.004)
        c.egg((0.15 * s, y + 0.025, 0.428), (0.018, 0.02, 0.01), WHITE, 'head', 0.002)
        c.egg((0.27 * s, y - 0.13, 0.31), (0.08, 0.045, 0.05), '#ffab94', 'head', 0.01)
        c.rod((0.03 * s, y - 0.135, 0.42), (0.17 * s, y - 0.12, 0.4), 0.045, 0.02, HAIR, 'head', 0.01)  # moustache
    c.egg((0, y - 0.07, 0.43), (0.055, 0.05, 0.05), '#f6b08e', 'head', 0.02)
    # Cap: band, broad top, peak, badge.
    c.rod((0, y + 0.22, -0.02), (0, y + 0.3, -0.02), 0.445, 0.45, BLUE2, 'head', 0.01)
    c.egg((0, y + 0.42, -0.03), (0.56, 0.16, 0.54), BLUE, 'head', 0.03)
    c.egg((0, y + 0.255, -0.02), (0.475, 0.025, 0.465), GOLD, 'head', 0.004)
    c.egg((0, y + 0.18, 0.4), (0.34, 0.04, 0.22), DARK, 'head', 0.01, turn(rx=16))
    c.egg((0, y + 0.36, 0.475), (0.1, 0.1, 0.045), GOLD, 'head', 0.006)
    return c


T = lambda **k: {b: dict(turn=v) for b, v in k.items()}  # noqa: E731


def loop(arm, name, length, fn, n=8):
    motion(arm, name, [(length * i / n, fn(2 * math.pi * i / n)) for i in range(n + 1)], True)


def motions(arm):
    sin, cos = math.sin, math.cos

    def walk(k):
        a = sin(k)
        p = T(chest=(5, 6 * a, 0), head=(-3, -5 * a, 0), legL=(-40 * a, 0, 0), legR=(40 * a, 0, 0), armL=(36 * a, 0, 0), armR=(-36 * a, 0, 0), bag=(4 + 3 * a, 0, 4 * a))
        p['hips'] = dict(move=(0, 0.05 * cos(k) ** 2, 0))
        return p

    def push(k):
        a = sin(k)
        p = T(chest=(16, 0, 0), head=(-12, 0, 0), legL=(-34 * a, 0, 0), legR=(34 * a, 0, 0), armL=(-96, 0, 16), armR=(-96, 0, -16), bag=(-6, 0, 4 * a))
        p['hips'] = dict(move=(0, 0.03 * cos(k) ** 2, 0))
        return p
    loop(arm, 'walk', 0.4, walk)
    loop(arm, 'push', 0.4, push)
    loop(arm, 'stand', 2.4, lambda k: T(chest=(1.5 * sin(k), 0, 0), head=(-1.5 * sin(k), 5 * sin(k), 0), armL=(0, 0, 4 + 2 * sin(k)), armR=(0, 0, -4 - 2 * sin(k))))
    loop(arm, 'cheer', 1.2, lambda k: T(chest=(-4, 0, 3 * sin(k)), head=(-8, 0, -4 * sin(k)), legL=(-8, 0, -8), legR=(-8, 0, 8), armL=(0, 0, -104 - 12 * sin(k)), armR=(0, 0, 104 - 12 * sin(k)), bag=(6, 0, 3 * sin(k))))
    still = T(chest=(0, 0, 0), head=(0, 0, 0), legL=(0, 0, 0), legR=(0, 0, 0), armL=(0, 0, 4), armR=(0, 0, -4), bag=(0, 0, 0))
    leap = T(chest=(14, 0, 0), head=(-10, 0, 0), legL=(-52, 0, 0), legR=(38, 0, 0), armL=(-20, 0, -78), armR=(-20, 0, 78), bag=(-26, 0, 0))
    land = T(chest=(18, 0, 0), head=(-8, 0, 0), legL=(-24, 0, -5), legR=(-24, 0, 5), armL=(20, 0, -34), armR=(20, 0, 34), bag=(14, 0, 0))
    land['hips'] = dict(move=(0, -0.07, 0))
    motion(arm, 'over', [(0, still), (0.12, leap), (0.26, leap), (0.36, land), (0.5, still)], False)
    # Stopped short: he sways back, then sets his cap straight.
    back = T(chest=(-20, 0, 0), head=(-14, 0, 0), legL=(-18, 0, 0), legR=(14, 0, 0), armL=(-62, 0, -40), armR=(-62, 0, 40), bag=(-14, 0, 0))
    cap = T(chest=(3, -6, 0), head=(12, 8, -6), legL=(0, 0, 0), legR=(0, 0, 0), armL=(0, 0, 6), armR=(-34, 0, 122), bag=(4, 0, 0))
    motion(arm, 'bump', [(0, T(chest=(12, 0, 0), head=(8, 0, 0), legL=(-20, 0, 0), legR=(20, 0, 0), armL=(-50, 0, 0), armR=(-50, 0, 0), bag=(0, 0, 0))), (0.1, back), (0.24, back), (0.44, cap), (0.8, cap), (1.05, still)], False)
    up = lambda a: T(chest=(-2, 0, -6), head=(-5, 0, -8), legL=(0, 0, 0), legR=(0, 0, 0), armL=(0, 0, 8), armR=(-10, 0, 98 + a), bag=(0, 0, 2))  # noqa: E731
    motion(arm, 'wave', [(0, still), (0.3, up(0)), (0.55, up(22)), (0.85, up(-8)), (1.15, up(22)), (1.45, up(-8)), (1.7, up(6)), (2.05, still)], False)
    see = lambda y: T(chest=(2, y * 0.35, 0), head=(-4, y, 0), legL=(0, 0, 0), legR=(0, 0, 0), armL=(0, 0, 6), armR=(0, 0, -6), bag=(0, 0, 0))  # noqa: E731
    motion(arm, 'look', [(0, still), (0.4, see(44)), (1.1, see(44)), (1.6, see(-44)), (2.3, see(-44)), (2.7, still)], False)


args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
look = args[args.index('--look') + 1] if '--look' in args else None
bpy.ops.wm.read_factory_settings(use_empty=True)
arm = skeleton('postman', BONES)
dress(arm, [bake(body(), 'body', 0.02, 1700, noise=0.012, shade=0.7, crisp=True), bake(head(), 'face', 0.018, 1900, noise=0.01, shade=0.6, crisp=True)])
motions(arm)
path = os.path.join(here, '..', 'assets', 'man.glb')
save(path)
print('MADE man', os.path.getsize(path) // 1024, 'KB', count([o for o in bpy.data.objects if o.type == 'MESH']), 'faces')
if look:
    picture(os.path.join(look, 'man.png'), arm, [('walk', 0.1, 20), ('walk', 0.1, 90), ('push', 0.1, 90), ('cheer', 0.3, 0), ('over', 0.2, 90), ('bump', 0.15, 60), ('bump', 0.6, 20), ('wave', 0.55, 0), ('look', 0.8, 0)], (0, 35, 90, 180, 205, 325), 2.6, 1.05, 300, 0, 3.0)
