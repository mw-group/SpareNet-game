"""The keeper's child with bones and motions: striped cap, sailor's coat, scarf in the wind, lamp frame on the back.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P kid.py -- [--look folder]

Writes assets/kid.glb. Clips: stand, run, cheer, jump, slide, fly, caught repeat; stumble runs once.
"""

import math
import os
import sys

import bpy
import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
import forge  # noqa: E402
import sculpt  # noqa: E402
from forge import Forge, count  # noqa: E402
from sculpt import Clay, bake, dress, motion, picture, save, skeleton, turn  # noqa: E402

forge.FRONT = sculpt.FRONT = -1  # seen from behind
TEAL, TEAL2, SLEEVE, CORAL, CORAL2, WHITE = '#2fa39b', '#1d7077', '#3bb0a6', '#ff7a66', '#d9503f', '#fbf4e6'
RED, SKIN, HAIR, NAVY, BOOT, BOOT2, WOOD, WOOD2, BRASS = '#e2574c', '#ffd0a8', '#5f3d30', '#3a4f7a', '#ffc94d', '#d9962e', '#b0713f', '#7a4a2c', '#e3b04f'
SIDES = (('L', -1), ('R', 1))

BONES = {
    'hips': (None, (0, 0.6, 0), (0, 0.78, 0)),
    'chest': ('hips', (0, 0.78, 0), (0, 1.28, 0)),
    'head': ('chest', (0, 1.3, 0), (0, 2.2, 0)),
    'bob': ('head', (0, 2.08, -0.04), (0, 2.34, -0.06)),
    'pack': ('chest', (0, 0.72, -0.42), (0, 1.3, -0.42)),
    'tail1': ('chest', (0.2, 1.2, -0.2), (0.4, 1.12, -0.52)),
    'tail2': ('tail1', (0.4, 1.12, -0.52), (0.52, 1.04, -0.85)),
}
for n, s in SIDES:
    BONES['arm' + n] = ('chest', (0.31 * s, 1.17, 0), (0.46 * s, 0.94, 0))
    BONES['fore' + n] = ('arm' + n, (0.46 * s, 0.94, 0), (0.6 * s, 0.68, 0.02))
    BONES['leg' + n] = ('hips', (0.16 * s, 0.6, 0), (0.165 * s, 0.34, 0.01))
    BONES['shin' + n] = ('leg' + n, (0.165 * s, 0.34, 0.01), (0.17 * s, 0.05, 0))


def body():
    c = Clay()
    # Coat: a bell that is wider below, two rows of buttons, a white hem.
    c.egg((0, 1.03, 0), (0.33, 0.3, 0.24), TEAL, 'chest', 0.08)
    c.skirt(1.1, 0.64, 0.24, 0.39, TEAL, 'chest', 0.05, 0.0, 0.82, TEAL2)
    c.egg((0, 0.66, 0), (0.4, 0.05, 0.33), WHITE, 'hips', 0.008)
    c.egg((0, 0.6, 0), (0.3, 0.12, 0.24), NAVY, 'hips', 0.02)
    for s in (-1, 1):
        for y in (1.06, 0.93, 0.8):
            c.egg((0.1 * s, y, 0.255 + (1.06 - y) * 0.14), (0.028, 0.028, 0.02), BRASS, 'chest', 0.006)
    # Scarf: a thick roll round the neck and two tails that the wind lifts.
    for i in range(12):
        a, b = 2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12
        c.rod((math.sin(a) * 0.2, 1.27 + 0.02 * math.cos(a), math.cos(a) * 0.18), (math.sin(b) * 0.2, 1.27 + 0.02 * math.cos(b), math.cos(b) * 0.18), 0.085, 0.085, CORAL if i % 4 else CORAL2, 'chest', 0.03)
    for x, k in ((0.17, 0), (0.26, 1)):
        c.rod((x, 1.23, -0.14), (x + 0.18, 1.14 - k * 0.05, -0.52), 0.065, 0.08, CORAL, 'tail1', 0.03, CORAL2, 0.9)
        c.rod((x + 0.18, 1.14 - k * 0.05, -0.52), (x + 0.28, 1.05 - k * 0.09, -0.84 + k * 0.12), 0.08, 0.085, CORAL, 'tail2', 0.03, WHITE, 0.9)
    for n, s in SIDES:
        c.rod((0.29 * s, 1.17, 0), (0.46 * s, 0.94, 0), 0.115, 0.105, SLEEVE, 'arm' + n, 0.05)
        c.rod((0.46 * s, 0.94, 0), (0.565 * s, 0.75, 0.015), 0.1, 0.115, SLEEVE, 'fore' + n, 0.03, TEAL2)
        c.egg((0.578 * s, 0.725, 0.017), (0.13, 0.05, 0.13), WHITE, 'fore' + n, 0.008, turn(rz=27 * s))
        c.egg((0.625 * s, 0.635, 0.025), (0.09, 0.105, 0.095), SKIN, 'fore' + n, 0.02)
        c.egg((0.56 * s, 0.645, 0.07), (0.035, 0.05, 0.04), SKIN, 'fore' + n, 0.03)
        c.rod((0.16 * s, 0.6, 0), (0.165 * s, 0.34, 0.01), 0.14, 0.115, NAVY, 'leg' + n, 0.04)
        c.rod((0.165 * s, 0.34, 0.01), (0.17 * s, 0.25, 0.005), 0.115, 0.115, NAVY, 'shin' + n, 0.02)
        # Rubber boots with a rolled rim and a dark sole.
        c.egg((0.168 * s, 0.27, 0.005), (0.15, 0.04, 0.15), WHITE, 'shin' + n, 0.008)
        c.rod((0.17 * s, 0.21, 0.005), (0.17 * s, 0.12, 0), 0.125, 0.12, BOOT, 'shin' + n, 0.03, BOOT2)
        c.egg((0.172 * s, 0.1, 0.09), (0.12, 0.1, 0.2), BOOT, 'shin' + n, 0.04)
        c.box((0.172 * s, 0.025, 0.07), (0.12, 0.028, 0.2), BOOT2, 'shin' + n, 0.012, 0.025)
    return c


def head():
    c = Clay()
    y = 1.62
    c.egg((0, y, 0.02), (0.345, 0.33, 0.33), SKIN, 'head', 0.03)
    c.egg((0, y + 0.02, -0.07), (0.372, 0.34, 0.33), HAIR, 'head', 0.02)
    for x, z, l in ((-0.3, 0.12, 0.2), (0.3, 0.12, 0.2), (-0.27, -0.2, 0.3), (0.27, -0.2, 0.3), (-0.1, -0.33, 0.33), (0.1, -0.33, 0.33)):
        c.rod((x, y + 0.05, z), (x * 1.05, y - l, z * 1.04), 0.1, 0.045, HAIR, 'head', 0.05)
    for s in (-1, 1):  # ears, cheeks
        c.egg((0.345 * s, y - 0.03, 0.04), (0.05, 0.075, 0.05), SKIN, 'head', 0.02)
        c.egg((0.19 * s, y - 0.1, 0.27), (0.065, 0.04, 0.04), '#ffa58c', 'head', 0.02)
        c.egg((0.125 * s, y - 0.02, 0.332), (0.04, 0.055, 0.024), '#33231f', 'head', 0.004)
        c.egg((0.112 * s, y + 0.005, 0.356), (0.013, 0.015, 0.008), WHITE, 'head', 0.002)
    c.egg((0, y - 0.075, 0.36), (0.035, 0.028, 0.03), '#ffb48c', 'head', 0.02)
    c.rod((-0.045, y - 0.155, 0.315), (0.045, y - 0.155, 0.315), 0.014, 0.014, '#b8564a', 'head', 0.004)
    # Knitted cap in the stripes of the lighthouse.
    c.egg((0, y + 0.13, -0.02), (0.415, 0.085, 0.405), WHITE, 'head', 0.01)
    for r, h, col in ((0.385, 0.235, RED), (0.35, 0.325, WHITE), (0.29, 0.405, RED), (0.205, 0.47, WHITE), (0.12, 0.52, RED)):
        c.egg((0, y + h, -0.03), (r, 0.075, r), col, 'head', 0.012)
    c.egg((0, y + 0.3, -0.03), (0.34, 0.2, 0.34), RED, 'head', 0.012)
    c.egg((0, y + 0.63, -0.05), (0.12, 0.115, 0.12), WHITE, 'bob', 0.012)
    return c


def pack():
    f = Forge(4)
    z = -0.42
    for y, h in ((0.66, 0.07), (1.22, 0.07)):
        f.block((0, y, z), (0.44, h, 0.36), WOOD, 0.018, color2=WOOD2)
    for x in (-1, 1):
        for d in (-1, 1):
            f.pipe([(x * 0.18, 0.68, z + d * 0.14), (x * 0.18, 1.22, z + d * 0.14)], 0.024, WOOD2, 6)
    f.lathe((0, 1.25, z), [(0.2, 0), (0.19, 0.05), (0.08, 0.14), (0.05, 0.17), (0, 0.18)], BRASS, 10, color2='#a87428')
    f.hoop((0, 1.47, z), 0.05, 0.014, BRASS, (90, 0, 0), 10, 5)
    for x in (-1, 1):  # straps
        f.pipe([(x * 0.17, 1.2, z + 0.17), (x * 0.2, 1.3, -0.08), (x * 0.2, 1.2, 0.22), (x * 0.24, 0.98, 0.27)], 0.026, WOOD2, 5)
    return f


def join(*poses):
    out = {}
    for p in poses:
        out.update(p)
    return out


T = lambda **k: {b: dict(turn=v) for b, v in k.items()}  # noqa: E731


def motions(arm):
    tau = 2 * math.pi

    def loop(name, length, fn, n=8):
        motion(arm, name, [(length * i / n, fn(tau * i / n)) for i in range(n + 1)], True)

    wind = lambda k, up, w: T(tail1=(-up + 7 * math.sin(k), 8 * math.sin(k + 1), 0), tail2=(-up * 0.4 + w * math.sin(k - 1.1), 12 * math.sin(k), 0), bob=(-10 + 9 * math.sin(k * 1 + 0.6), 0, 5 * math.sin(k)))  # noqa: E731

    def run(k):
        a, b = math.sin(k), math.cos(k)
        p = join(T(chest=(13, 9 * a, 0), head=(-9, -7 * a, 0),
                   legL=(-50 * a - 10, 0, 0), legR=(50 * a - 10, 0, 0), shinL=(18 + 62 * max(0, b), 0, 0), shinR=(18 + 62 * max(0, -b), 0, 0),
                   armL=(48 * a, 0, 8), armR=(-48 * a, 0, -8), foreL=(-72 - 12 * a, 0, 0), foreR=(-72 + 12 * a, 0, 0), pack=(3 * math.cos(2 * k), 0, 0)), wind(2 * k, 24, 16))
        p['hips'] = dict(move=(0, 0.045 * math.cos(2 * k) + 0.02, 0), turn=(0, -6 * a, 0))
        return p
    loop('run', 0.6, run, 12)
    # The same steps with one fist up: a lighthouse is lit, a gift is caught. Same length, so the legs keep their beat.
    loop('cheer', 0.6, lambda k: join(run(k), T(chest=(4, 6 * math.sin(k), -5), head=(-16, -5 * math.sin(k), 4), armR=(-24, 0, 142 + 9 * math.sin(2 * k)), foreR=(-10, 0, 16 + 12 * math.sin(2 * k)))), 12)

    # Hit: thrown forward, arms rowing, three short steps to find the balance again.
    def trip(t):
        k, bend = tau * 1.5 * t, math.sin(math.pi * min(1, t * 1.15)) ** 0.7 if t < 0.87 else 0.0
        a, b, row = math.sin(k), math.cos(k), tau * 1.6 * t
        p = join(T(chest=(13 + 34 * bend, 14 * a * bend, 12 * math.sin(row) * bend), head=(-9 - 22 * bend, 0, -9 * math.sin(row) * bend),
                   legL=(-46 * a - 12, 0, -7 * bend), legR=(46 * a - 12, 0, 7 * bend), shinL=(22 + 50 * max(0, b), 0, 0), shinR=(22 + 50 * max(0, -b), 0, 0),
                   armL=(-60 * bend + 60 * math.sin(row) * bend, 0, 8 - 80 * bend), armR=(-60 * bend - 60 * math.sin(row) * bend, 0, -8 + 80 * bend), foreL=(-40, 0, 0), foreR=(-40, 0, 0)), wind(k, 24 + 20 * bend, 16))
        p['hips'] = dict(move=(0, -0.1 * bend, 0.04 * bend), turn=(6 * bend, 0, 0))
        return p
    motion(arm, 'stumble', [(0.7 * i / 14, trip(i / 14)) for i in range(15)], False)
    loop('jump', 0.5, lambda k: join(T(chest=(8, 0, 0), head=(-12, 0, 0), legL=(-68, 0, 0), shinL=(74, 0, 0), legR=(18, 0, 0), shinR=(48, 0, 0), armL=(-148, 0, -22), armR=(-120, 0, 26), foreL=(-24, 0, 0), foreR=(-30, 0, 0)), wind(k, -18, 14)))

    def slide(k):
        p = join(T(chest=(-34, 0, 0), head=(30, 0, 0), legL=(-88, 0, -6), legR=(-74, 0, 6), shinL=(6, 0, 0), shinR=(26, 0, 0), armL=(38, 0, -20), armR=(30, 0, 24), foreL=(-20, 0, 0), foreR=(-24, 0, 0)), wind(k, 6, 12))
        p['hips'] = dict(move=(0, -0.4, 0.05), turn=(-6, 0, 0))
        return p
    loop('slide', 0.5, slide)
    loop('fly', 1.6, lambda k: join(T(chest=(12, 0, 3 * math.sin(k)), head=(-22, 0, 0), legL=(26 + 10 * math.sin(k), 0, -4), legR=(14 - 10 * math.sin(k), 0, 4), shinL=(28, 0, 0), shinR=(42, 0, 0), armL=(-166, 0, 30), armR=(-166, 0, -30), foreL=(-12, 0, 0), foreR=(-12, 0, 0)), wind(2 * k, 10, 14)))

    def stand(k):
        p = join(T(chest=(1.5 * math.sin(k), 0, 0), head=(-2 - 1.5 * math.sin(k - 0.5), 5 * math.sin(k), 0), armL=(4, 0, 12 - 1.5 * math.sin(k)), armR=(4, 0, -12 + 1.5 * math.sin(k)), foreL=(-14, 0, 0), foreR=(-14, 0, 0)), wind(k, -14, 8))
        p['hips'] = dict(move=(0, 0.008 * math.sin(k), 0))
        return p
    loop('stand', 2.6, stand)
    loop('caught', 0.9, lambda k: join(T(chest=(-8, 0, 4 * math.sin(k)), head=(-10, 0, -4 * math.sin(k)), legL=(-24 - 12 * math.sin(k), 0, -10), legR=(-24 + 12 * math.sin(k), 0, 10), shinL=(40, 0, 0), shinR=(40, 0, 0), armL=(-20, 0, -110 - 14 * math.sin(k)), armR=(-20, 0, 110 - 14 * math.sin(k)), foreL=(-10, 0, -20), foreR=(-10, 0, 20)), wind(k, -20, 12)))


args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
look = args[args.index('--look') + 1] if '--look' in args else None
bpy.ops.wm.read_factory_settings(use_empty=True)
arm = skeleton('kid', BONES)
soft = bake(body(), 'body', 0.018, 2500, noise=0.015, shade=0.7, crisp=True)
top = bake(head(), 'face', 0.018, 1900, noise=0.012, shade=0.6, crisp=True)
wood = pack().bake('frame', reach=0.2)
for ob in wood:
    g = ob.vertex_groups.new(name='pack')
    g.add(range(len(ob.data.vertices)), 1.0, 'REPLACE')
dress(arm, [soft, top, *wood])
motions(arm)
path = os.path.join(here, '..', 'assets', 'kid.glb')
save(path)
print('MADE kid', os.path.getsize(path) // 1024, 'KB', count([o for o in bpy.data.objects if o.type == 'MESH']), 'faces')
if look:
    picture(os.path.join(look, 'kid.png'), arm, [('run', 0, 180), ('run', 0.15, 180), ('run', 0.15, 90), ('run', 0.3, 90), ('run', 0.45, 90), ('jump', 0, 120), ('jump', 0, 180), ('slide', 0, 90), ('slide', 0, 180), ('fly', 0, 150), ('stand', 0.5, 20), ('cheer', 0.15, 160), ('stumble', 0.2, 90), ('stumble', 0.35, 160), ('caught', 0.2, 180)], (0, 35, 90, 180), 3.0, 1.2, 300, 0, 2.2)
