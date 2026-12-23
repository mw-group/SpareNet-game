"""The people of the island: one skeleton, one set of movements, nine sets of clothes.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P people.py -- [name ...] [--look folder]

Writes assets/<name>.glb, about 1.6 high, looking to +z. Clips that repeat: stand, walk, talk, sit, fish, work. Once: wave, cheer, pick.
"""

import math
import os
import sys

import bpy

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
from forge import count  # noqa: E402
from sculpt import Clay, bake, dress, motion, picture, save, skeleton, turn  # noqa: E402

WHITE, DARK, GOLD = '#fffaf0', '#2b2440', '#f2c04a'
SIDES = (('L', -1), ('R', 1))
BONES = {'hips': (None, (0, 0.36, 0), (0, 0.5, 0)), 'chest': ('hips', (0, 0.5, 0), (0, 0.86, 0)), 'head': ('chest', (0, 0.88, 0), (0, 1.55, 0))}
for n, s in SIDES:
    BONES['arm' + n] = ('chest', (0.22 * s, 0.8, 0), (0.42 * s, 0.48, 0.02))
    BONES['leg' + n] = ('hips', (0.12 * s, 0.36, 0), (0.13 * s, 0.04, 0))

SKIN, SKIN2, SKIN3 = '#ffd9b8', '#eeb98c', '#c98a5e'
# top: coat or shirt, low: its hem, legs, shoes, hair, skin; `wide`: girth; `size`: how tall the whole person is.
PEOPLE = {
    'hero': dict(top='#ffc93c', low='#f0a52a', legs='#3d6fa8', shoes='#e4614a', hair='#6b3f2a', skin=SKIN, hem=0.5, hat='band', collar='#ffffff', hairdo='bob'),
    'oto': dict(top='#7a5b8e', low='#5e4472', legs='#4a4058', shoes='#8a5a3c', hair='#e9e6ea', skin=SKIN, hem=0.2, hat='scarf', collar='#f3e3c0', hairdo='bun', apron='#f6ecd6', old=True, size=0.88),
    'maro': dict(top='#24507a', low='#183a5c', legs='#f3efe2', shoes='#33302f', hair='#8b8f96', skin=SKIN2, hem=0.34, hat='captain', collar='#ffffff', hairdo='short', beard=True, wide=1.18, size=1.06, buttons=True),
    'bibi': dict(top='#d8478a', low='#a92f6a', legs='#2f8a86', shoes='#f0b03e', hair='#2f2a36', skin=SKIN3, hem=0.24, hat='turban', collar='#f0b03e', hairdo='long', wide=1.05),
    'teo': dict(top='#58b36b', low='#3d9150', legs='#c98d4a', shoes='#ffffff', hair='#d98b3a', skin=SKIN, hem=0.42, hat='', collar='#ff6b4a', hairdo='tuft', size=0.76),
    'ines': dict(top='#e8e0cf', low='#d3c6ab', legs='#4c7a96', shoes='#7a4a30', hair='#a8442e', skin=SKIN2, hem=0.42, hat='', collar='#e4614a', hairdo='tail', apron='#a3713f', size=1.02),
    'rui': dict(top='#ffffff', low='#e4e6ea', legs='#3a3d4c', shoes='#2f2d36', hair='#2a2733', skin=SKIN, hem=0.36, hat='chef', collar='#e4614a', hairdo='short', apron='#e4614a', wide=1.14, size=1.03),
    'pell': dict(top='#3aa6a0', low='#2b8480', legs='#e0c88f', shoes='#f3b63a', hair='#57412f', skin=SKIN3, hem=0.4, hat='bucket', collar='#ffffff', hairdo='bob', glasses=True, size=0.98),
    'lune': dict(top='#8fa4d8', low='#6d82bd', legs='#5a5f86', shoes='#4b4668', hair='#cfc9dc', skin=SKIN, hem=0.18, hat='', collar='#ffffff', hairdo='long', wide=0.94, size=1.05),
}


def body(q):
    c, w = Clay(), q.get('wide', 1)
    top, low = q['top'], q['low']
    c.egg((0, 0.74, 0), (0.235 * w, 0.19, 0.2 * w), top, 'chest', 0.05)
    c.skirt(0.82, q['hem'], 0.18 * w, 0.265 * w, top, 'chest', 0.05, 0.0, 0.9, low)
    c.egg((0, q['hem'] + 0.01, 0), (0.28 * w, 0.032, 0.25 * w), low, 'chest', 0.006)
    c.rod((0, 0.87, 0), (0, 0.9, 0), 0.17, 0.16, q['collar'], 'chest', 0.03)
    if q['hem'] > 0.3:
        c.egg((0, 0.4, 0), (0.24 * w, 0.12, 0.2 * w), q['legs'], 'hips', 0.03)
    if q.get('apron'):
        c.box((0, 0.56, 0.21 * w), (0.15 * w, 0.17, 0.035), q['apron'], 'chest', 0.012, 0.03, turn(rx=-11))
    if q.get('buttons'):
        for x in (-0.07, 0.07):
            for y in (0.72, 0.6, 0.48):
                c.egg((x, y, 0.185 * w + (0.8 - y) * 0.17), (0.025, 0.025, 0.018), GOLD, 'chest', 0.003)
    for n, s in SIDES:
        c.rod((0.21 * s * w, 0.79, 0), (0.4 * s * w, 0.57, 0.02), 0.08, 0.082, top, 'arm' + n, 0.025)
        c.egg((0.412 * s * w, 0.557, 0.02), (0.09, 0.03, 0.09), low, 'arm' + n, 0.004, turn(rz=41 * s))
        c.egg((0.45 * s * w, 0.497, 0.025), (0.072, 0.075, 0.072), q['skin'], 'arm' + n, 0.015)
        c.rod((0.12 * s, 0.36, 0), (0.13 * s, 0.15, 0), 0.085, 0.08, q['legs'], 'leg' + n, 0.02)
        c.egg((0.13 * s, 0.075, 0.035), (0.1, 0.075, 0.145), q['shoes'], 'leg' + n, 0.02)
    return c


def head(q):
    c, y, skin, hair = Clay(), 1.2, q['skin'], q['hair']
    c.egg((0, y, 0), (0.335, 0.305, 0.32), skin, 'head', 0.03)
    for s in (-1, 1):
        if q['hairdo'] not in ('bob', 'long') and q['hat'] != 'scarf':
            c.egg((0.345 * s, y - 0.04, 0.03), (0.045, 0.065, 0.045), skin, 'head', 0.015)
        c.egg((0.13 * s, y - 0.015, 0.3), (0.042, 0.03 if q.get('old') else 0.062, 0.025), DARK, 'head', 0.003)
        if not q.get('old'):
            c.egg((0.118 * s, y + 0.014, 0.323), (0.015, 0.017, 0.009), WHITE, 'head', 0.0015)
        c.egg((0.21 * s, y - 0.105, 0.235), (0.06, 0.034, 0.04), '#ff9f8a' if skin == SKIN else '#e88a66', 'head', 0.008)
        if q.get('glasses'):
            for i in range(10):
                a, b = 2 * math.pi * i / 10, 2 * math.pi * (i + 1) / 10
                c.rod((0.13 * s + math.sin(a) * 0.088, y - 0.01 + math.cos(a) * 0.088, 0.325), (0.13 * s + math.sin(b) * 0.088, y - 0.01 + math.cos(b) * 0.088, 0.325), 0.014, 0.014, '#5a3b2c', 'head', 0.003)
    if q.get('glasses'):
        c.rod((-0.045, y, 0.335), (0.045, y, 0.335), 0.013, 0.013, '#5a3b2c', 'head', 0.003)
    c.egg((0, y - 0.055, 0.325), (0.034, 0.03, 0.03), '#f2ab86' if skin == SKIN else '#cf8a60' if skin == SKIN2 else '#a86a44', 'head', 0.012)
    if q.get('beard'):
        c.egg((0, y - 0.19, 0.14), (0.27, 0.15, 0.19), hair, 'head', 0.03)
        for s in (-1, 1):
            c.rod((0.02 * s, y - 0.1, 0.33), (0.13 * s, y - 0.12, 0.31), 0.036, 0.018, hair, 'head', 0.008)
    else:
        for s in (-1, 1):
            c.rod((0, y - 0.147, 0.292), (0.038 * s, y - 0.131, 0.291), 0.012, 0.01, '#b5504a', 'head', 0.003)
    # Hair: a cap set back from the face, then the shape of each.
    c.egg((0, y + 0.05, -0.12), (0.385, 0.315, 0.29), hair, 'head', 0.012)
    do = q['hairdo']
    if q['hat'] not in ('captain', 'chef', 'turban', 'scarf'):
        for s, x in ((-1, 0.17), (1, 0.14)):
            c.egg((x * s, y + 0.2, 0.2), (0.17, 0.075, 0.1), hair, 'head', 0.03, turn(rz=-24 * s, rx=20))
    if do == 'bob':
        for s in (-1, 1):
            c.egg((0.325 * s, y - 0.05, 0.0), (0.085, 0.2, 0.15), hair, 'head', 0.03)
        c.egg((0, y - 0.08, -0.2), (0.31, 0.19, 0.15), hair, 'head', 0.04)
    if do == 'long':
        for s in (-1, 1):
            c.rod((0.325 * s, y + 0.04, 0.0), (0.27 * s, y - 0.36, 0.06), 0.09, 0.05, hair, 'head', 0.04)
        c.rod((0, y, -0.2), (0, y - 0.42, -0.24), 0.21, 0.13, hair, 'head', 0.05)
    if do == 'bun':
        c.egg((0, y + 0.17, -0.34), (0.13, 0.12, 0.12), hair, 'head', 0.02)
    if do == 'tail':
        c.rod((0, y + 0.13, -0.33), (0.03, y - 0.26, -0.46), 0.1, 0.035, hair, 'head', 0.03)
        c.egg((0, y + 0.13, -0.32), (0.07, 0.07, 0.05), '#f0b03e', 'head', 0.006)
        c.rod((0.29, y + 0.07, 0.12), (0.37, y + 0.1, -0.12), 0.018, 0.018, '#f0b03e', 'head', 0.004)  # pencil behind the ear
    if do == 'tuft':
        for x, z, t in ((0, 0.02, 0), (-0.1, -0.03, 24), (0.1, -0.02, -24), (0.02, -0.13, 8)):
            c.rod((x, y + 0.28, z), (x - t * 0.005, y + 0.43, z - 0.03), 0.07, 0.015, hair, 'head', 0.03)
    hat = q['hat']
    if hat == 'band':  # a straw hat with a red ribbon, pushed back
        t = turn(rx=-9)
        c.egg((0, y + 0.235, -0.05), (0.47, 0.03, 0.45), '#f3d58c', 'head', 0.012, t)
        c.egg((0, y + 0.31, -0.07), (0.27, 0.15, 0.26), '#f7e0a2', 'head', 0.012, t)
        c.egg((0, y + 0.275, -0.06), (0.285, 0.035, 0.275), '#e4614a', 'head', 0.004, t)
    if hat == 'scarf':
        c.egg((0, y + 0.1, -0.06), (0.395, 0.29, 0.325), '#4f9a94', 'head', 0.01)
        c.egg((0, y - 0.285, 0.13), (0.075, 0.05, 0.06), '#4f9a94', 'head', 0.01)
        for s in (-1, 1):
            c.rod((0.335 * s, y - 0.02, 0.06), (0.06 * s, y - 0.28, 0.13), 0.04, 0.032, '#4f9a94', 'head', 0.01)
        for a in (-0.7, 0, 0.7):
            c.egg((math.sin(a) * 0.24, y + 0.31, 0.12), (0.03, 0.03, 0.03), WHITE, 'head', 0.003)
    if hat == 'captain':
        c.rod((0, y + 0.17, -0.02), (0, y + 0.23, -0.02), 0.345, 0.35, '#1c3148', 'head', 0.008)
        c.egg((0, y + 0.33, -0.03), (0.43, 0.115, 0.41), WHITE, 'head', 0.02)
        c.egg((0, y + 0.13, 0.3), (0.25, 0.028, 0.15), '#1c3148', 'head', 0.008, turn(rx=16))
        c.egg((0, y + 0.25, 0.355), (0.06, 0.06, 0.03), GOLD, 'head', 0.004)
    if hat == 'turban':
        for i, (dy, r, col) in enumerate(((0.15, 0.36, '#7a4fa0'), (0.25, 0.32, '#9464bd'), (0.34, 0.24, '#7a4fa0'))):
            c.egg((0, y + dy, -0.04), (r, 0.085, r * 0.94), col, 'head', 0.015, turn(rz=7 * (-1) ** i))
        c.egg((0, y + 0.23, 0.29), (0.05, 0.06, 0.03), '#5fe0c0', 'head', 0.004)
        for s in (-1, 1):
            c.egg((0.345 * s, y - 0.13, 0.03), (0.035, 0.035, 0.035), GOLD, 'head', 0.004)
    if hat == 'chef':
        c.rod((0, y + 0.18, -0.03), (0, y + 0.3, -0.03), 0.28, 0.27, '#eceef2', 'head', 0.01)
        for a in range(5):
            c.egg((math.sin(a * 1.257) * 0.14, y + 0.41, -0.03 + math.cos(a * 1.257) * 0.14), (0.17, 0.12, 0.17), WHITE, 'head', 0.03)
    if hat == 'bucket':
        c.egg((0, y + 0.2, -0.02), (0.44, 0.06, 0.42), '#f0e2b4', 'head', 0.03, turn(rx=-4))
        c.egg((0, y + 0.3, -0.03), (0.29, 0.15, 0.28), '#f8ecc6', 'head', 0.02)
    return c


T = lambda **k: {b: dict(turn=v) for b, v in k.items()}  # noqa: E731


def loop(arm, name, length, fn, n=8):
    motion(arm, name, [(length * i / n, fn(2 * math.pi * i / n)) for i in range(n + 1)], True)


def motions(arm):
    sin, cos = math.sin, math.cos

    def walk(k):
        a = sin(k)
        p = T(chest=(4, 5 * a, 0), head=(-3, -4 * a, 0), legL=(-38 * a, 0, 0), legR=(38 * a, 0, 0), armL=(32 * a, 0, 0), armR=(-32 * a, 0, 0))
        p['hips'] = dict(move=(0, 0.03 * cos(k) ** 2, 0))
        return p

    def seat(p, y=-0.13):
        p.update(T(legL=(-84, 0, -5), legR=(-84, 0, 5)))
        p['hips'] = dict(move=(0, y, 0))
        return p
    loop(arm, 'walk', 0.56, walk)
    loop(arm, 'stand', 3.0, lambda k: T(chest=(1.2 * sin(k), 0, 0), head=(-1.2 * sin(k), 4 * sin(k), 0), armL=(0, 0, 5 + 2 * sin(k)), armR=(0, 0, -5 - 2 * sin(k)), legL=(0, 0, 0), legR=(0, 0, 0)))
    loop(arm, 'talk', 2.0, lambda k: T(chest=(2, 3 * sin(k), 0), head=(4 * sin(2 * k), 3 * sin(k), 2 * sin(k)), armL=(-30 - 12 * sin(k), 0, 6), armR=(-42 + 12 * sin(2 * k), 0, 10), legL=(0, 0, 0), legR=(0, 0, 0)))
    loop(arm, 'sit', 3.2, lambda k: seat(T(chest=(3 + sin(k), 0, 0), head=(-2, 5 * sin(k), 0), armL=(-26, 0, 14), armR=(-26, 0, -14))))
    loop(arm, 'fish', 3.0, lambda k: T(chest=(2 + sin(k), 0, 0), head=(4, 0, 0), armL=(-58 + 2 * sin(k), 0, 24), armR=(-64 + 2 * sin(k), 0, -20), legL=(-6, 0, -4), legR=(6, 0, 4)))
    loop(arm, 'reel', 0.8, lambda k: T(chest=(-9 + 3 * sin(k), 0, 0), head=(6, 0, 0), armL=(-74 + 10 * sin(k), 0, 24), armR=(-80 + 6 * cos(k), 0, -20), legL=(-16, 0, -4), legR=(10, 0, 4)))
    loop(arm, 'work', 0.9, lambda k: T(chest=(14 + 5 * sin(k), 0, 0), head=(2, 0, 0), armL=(-34, 0, 14), armR=(-84 + 44 * sin(k), 0, -8), legL=(-8, 0, -4), legR=(8, 0, 4)))
    still = T(chest=(0, 0, 0), head=(0, 0, 0), legL=(0, 0, 0), legR=(0, 0, 0), armL=(0, 0, 5), armR=(0, 0, -5))
    up = lambda a: T(chest=(-2, 0, -5), head=(-5, 0, -7), legL=(0, 0, 0), legR=(0, 0, 0), armL=(0, 0, 8), armR=(-10, 0, 98 + a))  # noqa: E731
    motion(arm, 'wave', [(0, still), (0.3, up(0)), (0.6, up(20)), (0.95, up(-8)), (1.3, up(20)), (1.6, up(4)), (2.0, still)], False)
    joy = T(chest=(-4, 0, 0), head=(-9, 0, 0), legL=(-8, 0, -8), legR=(-8, 0, 8), armL=(0, 0, -108), armR=(0, 0, 108))
    joy['hips'] = dict(move=(0, 0.1, 0))
    low = dict(joy, hips=dict(move=(0, -0.02, 0)))
    motion(arm, 'cheer', [(0, still), (0.22, joy), (0.5, low), (0.75, joy), (1.05, low), (1.4, still)], False)
    down = T(chest=(52, 0, 0), head=(-20, 0, 0), legL=(-26, 0, -4), legR=(-12, 0, 4), armL=(-62, 0, 6), armR=(-62, 0, -6))
    down['hips'] = dict(move=(0, -0.05, 0))
    motion(arm, 'pick', [(0, still), (0.16, down), (0.32, down), (0.5, still)], False)


args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
look = args[args.index('--look') + 1] if '--look' in args else None
names = [a for a in args if a in PEOPLE] or list(PEOPLE)
for name in names:
    q = PEOPLE[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arm = skeleton('person', BONES)
    dress(arm, [bake(body(q), 'body', 0.017, 1150, noise=0.01, shade=0.6, crisp=True), bake(head(q), 'face', 0.0145, 1700, noise=0.008, shade=0.55, crisp=True)])
    motions(arm)
    path = os.path.join(here, '..', 'assets', name + '.glb')
    if name == 'oto':
        path = path.replace('oto.glb', 'p-oto.glb')  # her house is called oto
    save(path)
    print('MADE', name, os.path.getsize(path) // 1024, 'KB', count([o for o in bpy.data.objects if o.type == 'MESH']), 'faces', flush=True)
    if look:
        picture(os.path.join(look, 'p-' + name + '.png'), arm, [('walk', 0.14, 60), ('work', 0.2, 60), ('sit', 0.3, 40), ('fish', 0.3, 90), ('wave', 0.6, 0), ('cheer', 0.25, 0), ('talk', 0.5, 20), ('pick', 0.2, 70)] if name == 'hero' else [('talk', 0.5, 20)], (0, 35, 180), 2.0, 0.82, 260, 0, 2.2)
