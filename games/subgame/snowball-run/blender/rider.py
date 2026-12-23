"""The snowman's head on his sledge: he follows the ball that is to become his body.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P rider.py -- [--look folder]

Writes assets/rider.glb. Meshes: sledge, and man (head, hat, scarf, arms). Clips: ride and cheer repeat, shock runs once.
"""

import math
import os
import sys

import bpy

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
import forge  # noqa: E402
import sculpt  # noqa: E402
from forge import Forge, count  # noqa: E402
from sculpt import Clay, bake, dress, motion, picture, save, skeleton  # noqa: E402

forge.FRONT = sculpt.FRONT = -1  # seen from behind
WHITE, CARROT, COAL, RED, RED2, CREAM = '#ffffff', '#ff8a2a', '#2b2f48', '#e4593f', '#b23c2e', '#fbe3c4'
WOOD, WOOD2, TWIG, GOLD = '#c98a4b', '#8f5a2e', '#7a4f30', '#ffd257'
SIDES = (('L', -1), ('R', 1))

BONES = {
    'sled': (None, (0, 0, 0), (0, 0.4, 0)),
    'head': ('sled', (0, 0.42, 0), (0, 1.2, 0)),
    'hat': ('head', (0, 1.24, -0.03), (0, 1.95, -0.03)),
    'tail1': ('head', (0.2, 0.55, -0.42), (0.34, 0.5, -0.85)),
    'tail2': ('tail1', (0.34, 0.5, -0.85), (0.42, 0.46, -1.25)),
}
for n, s in SIDES:
    BONES['arm' + n] = ('head', (0.44 * s, 0.66, 0), (0.86 * s, 0.84, 0.04))
    BONES['fore' + n] = ('arm' + n, (0.86 * s, 0.84, 0.04), (1.12 * s, 1.12, 0.1))


def man():
    c = Clay()
    c.egg((0, 0.84, 0), (0.55, 0.5, 0.53), WHITE, 'head', 0.02, None, '#d9e7fd')
    c.rod((0, 0.84, 0.46), (0.02, 0.8, 0.95), 0.1, 0.025, CARROT, 'head', 0.01, '#e0641e')
    for s in (-1, 1):
        c.egg((0.19 * s, 1.0, 0.46), (0.07, 0.09, 0.045), COAL, 'head', 0.004)
        c.egg((0.17 * s, 1.035, 0.5), (0.02, 0.024, 0.014), WHITE, 'head', 0.002)
        c.egg((0.31 * s, 0.81, 0.42), (0.09, 0.06, 0.035), '#ffb3b8', 'head', 0.01)
    for i in range(-2, 3):
        c.egg((i * 0.095, 0.63 + abs(i) * 0.038, 0.49 - abs(i) * 0.015), (0.04, 0.04, 0.034), COAL, 'head', 0.004)
    for i in range(12):
        a, b = i / 12 * 2 * math.pi, (i + 1) / 12 * 2 * math.pi
        c.rod((math.sin(a) * 0.42, 0.46, math.cos(a) * 0.42), (math.sin(b) * 0.42, 0.46, math.cos(b) * 0.42), 0.11, 0.11, RED if i % 2 else CREAM, 'head', 0.02)
    c.rod((0.16, 0.54, -0.38), (0.34, 0.5, -0.85), 0.085, 0.105, RED, 'tail1', 0.03, RED2)
    c.rod((0.34, 0.5, -0.85), (0.42, 0.46, -1.2), 0.105, 0.115, RED, 'tail2', 0.03, CREAM, 0.85)
    for n, s in SIDES:
        c.rod((0.42 * s, 0.66, 0), (0.86 * s, 0.84, 0.04), 0.055, 0.045, TWIG, 'arm' + n, 0.02)
        c.rod((0.86 * s, 0.84, 0.04), (1.08 * s, 1.08, 0.1), 0.045, 0.04, TWIG, 'fore' + n, 0.02)
        c.egg((1.12 * s, 1.14, 0.1), (0.13, 0.15, 0.11), RED, 'fore' + n, 0.02)
        c.egg((1.0 * s, 1.15, 0.14), (0.05, 0.08, 0.055), RED, 'fore' + n, 0.03)
    # Top hat with a band and a little snow.
    c.egg((0, 1.24, -0.03), (0.62, 0.055, 0.6), COAL, 'hat', 0.012)
    c.rod((0, 1.26, -0.03), (0.03, 1.4, -0.03), 0.41, 0.405, RED, 'hat', 0.01)
    c.rod((0.03, 1.4, -0.03), (0.05, 1.56, -0.03), 0.4, 0.42, COAL, 'hat', 0.012)
    c.egg((0.05, 1.94, -0.03), (0.3, 0.08, 0.3), WHITE, 'hat', 0.03)
    return c


def sledge():
    f = Forge(3)
    for s in (-1, 1):
        f.pipe([(0.44 * s, 0.05, -0.92), (0.44 * s, 0.05, 0.62), (0.44 * s, 0.14, 0.9), (0.44 * s, 0.36, 1.06), (0.44 * s, 0.52, 0.98)], 0.045, RED2, 6)
        for z in (-0.6, 0.0, 0.55):
            f.pipe([(0.44 * s, 0.05, z), (0.36 * s, 0.3, z)], 0.035, WOOD2, 5)
    for k in (-0.34, 0, 0.34):
        f.block((k, 0.34, -0.03), (0.3, 0.07, 1.6), WOOD, 0.02, color2=WOOD2)
    f.block((0, 0.52, 0.98), (0.96, 0.07, 0.07), WOOD2, 0.02)
    for s in (-1, 1):
        f.lathe((0.52 * s, 0.52, 0.98), [(0, -0.05), (0.07, 0), (0, 0.05)], GOLD, 8, turn=(0, 0, 90))
    return f


def join(*poses):
    out = {}
    for p in poses:
        out.update(p)
    return out


T = lambda **k: {b: dict(turn=v) for b, v in k.items()}  # noqa: E731


def motions(arm):
    tau = 2 * math.pi

    def loop(name, length, fn, n=10):
        motion(arm, name, [(length * i / n, fn(tau * i / n)) for i in range(n + 1)], True)
    wind = lambda k, w: T(tail1=(9 + w * 0.6 * math.sin(k), 10 * math.sin(k + 1), 0), tail2=(w * math.sin(k - 1.1), 14 * math.sin(k), 0))  # noqa: E731

    def ride(k):
        a = math.sin(k)
        p = join(T(hat=(3 * math.sin(k - 0.8), 0, 4 * math.sin(k)), armL=(0, 0, 9 * a), armR=(0, 0, 9 * math.sin(k + 0.7)), foreL=(0, 0, 12 * math.sin(k - 0.7)), foreR=(0, 0, 12 * math.sin(k))), wind(2 * k, 13))
        p['head'] = dict(move=(0, 0.02 + 0.025 * math.cos(2 * k), 0), turn=(5 + 2 * math.sin(2 * k), 6 * a, 3 * a))
        return p
    loop('ride', 1.4, ride, 14)

    def cheer(k):
        up = math.sin(k / 2) ** 2
        p = join(T(hat=(-6 * up, 0, 5 * math.sin(k)), armL=(0, 0, -46 - 16 * math.sin(k)), armR=(0, 0, 46 - 16 * math.sin(k)), foreL=(0, 0, -22 - 18 * math.cos(k)), foreR=(0, 0, 22 + 18 * math.cos(k))), wind(k, 18))
        p['head'] = dict(move=(0, 0.2 * up, 0), turn=(-10, 0, 5 * math.sin(k)))
        p['hat']['move'] = (0, 0.09 * up, 0)
        return p
    loop('cheer', 0.7, cheer, 12)

    def shock(t):
        w = math.sin(math.pi * min(1, t * 1.05)) if t < 0.95 else 0.0
        k = tau * 2 * t
        p = join(T(armL=(-40 * w, 0, -34 * w + 12 * math.sin(k) * w), armR=(-40 * w, 0, 34 * w + 12 * math.sin(k) * w), foreL=(0, 0, -30 * w), foreR=(0, 0, 30 * w)), wind(k, 20))
        p['head'] = dict(move=(0, 0.1 * w, -0.14 * w), turn=(-20 * w, 0, 7 * math.sin(k) * w))
        p['hat'] = dict(move=(0, 0.36 * w, -0.05 * w), turn=(-12 * w, 0, 14 * math.sin(k * 0.5) * w))
        return p
    motion(arm, 'shock', [(0.9 * i / 14, shock(i / 14)) for i in range(15)], False)


args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
look = args[args.index('--look') + 1] if '--look' in args else None
bpy.ops.wm.read_factory_settings(use_empty=True)
arm = skeleton('rider', BONES)
soft = bake(man(), 'man', 0.02, 2400, noise=0.01, shade=0.55, crisp=True)
wood = sledge().bake('sledge', reach=0.2)
for ob in wood:
    ob.vertex_groups.new(name='sled').add(range(len(ob.data.vertices)), 1.0, 'REPLACE')
dress(arm, [soft, *wood])
motions(arm)
path = os.path.join(here, '..', 'assets', 'rider.glb')
save(path)
print('MADE rider', os.path.getsize(path) // 1024, 'KB', count([o for o in bpy.data.objects if o.type == 'MESH']), 'faces', [o.name for o in bpy.data.objects if o.type == 'MESH'])
if look:
    picture(os.path.join(look, 'rider.png'), arm, [('ride', 0, 180), ('ride', 0.4, 150), ('cheer', 0.35, 180), ('cheer', 0.2, 30), ('shock', 0.3, 180), ('shock', 0.45, 90)], (0, 40, 90, 180), 3.0, 1.0, 300, 0, 2.6)
