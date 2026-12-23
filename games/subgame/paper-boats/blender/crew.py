"""Who sits in the boats, each with two leaves for oars, and the duck: all with bones.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P crew.py -- [name ...] [--look folder]

Writes assets/crew0.glb … crew3.glb (ladybird, snail, bee, caterpillar) and duck.glb. Same unit as garden.py, all look
along +z and are mostly seen from behind. Clips of the crew, repeating: wait, row, left, right, cold, cheer; once: hit,
glanceL, glanceR (one stroke with the head turned). Clips of the duck: swim repeats, flap runs once.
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
INK, FOAM = '#2b2b3a', '#d8f3fc'
SIDES = (('L', -1), ('R', 1))


def eyes(c, x, y, z, s=0.05, bone='head'):
    for d in (-1, 1):
        c.egg((x * d, y, z), (s, s * 1.2, s * 0.7), '#ffffff', bone, 0.002)
        c.egg((x * d * 0.95, y, z + s * 0.55), (s * 0.55, s * 0.75, s * 0.4), INK, bone, 0.002)


def ladybird(c):
    c.egg((0, 0.4, 0.4), (0.27, 0.24, 0.3), '#ee4035', 'body', 0.004, None, '#b52a26')
    c.egg((0, 0.46, 0.66), (0.17, 0.16, 0.14), INK, 'head', 0.004)
    c.rod((0, 0.652, 0.24), (0, 0.6, 0.62), 0.016, 0.016, INK, 'body', 0.002)
    c.rod((0, 0.4, 0.1), (0, 0.655, 0.26), 0.016, 0.016, INK, 'body', 0.002)
    for x, y, z in ((-0.13, 0.6, 0.33), (0.13, 0.6, 0.33), (-0.2, 0.52, 0.5), (0.2, 0.52, 0.5), (-0.13, 0.5, 0.16), (0.13, 0.5, 0.16), (-0.245, 0.4, 0.3), (0.245, 0.4, 0.3)):
        c.egg((x, y, z), (0.05, 0.05, 0.05), INK, 'body', 0.002)
    for d in (-1, 1):
        c.rod((0.05 * d, 0.6, 0.68), (0.13 * d, 0.76, 0.72), 0.014, 0.012, INK, 'head', 0.002)
        c.egg((0.135 * d, 0.77, 0.725), (0.032, 0.032, 0.032), INK, 'head', 0.002)
    eyes(c, 0.08, 0.5, 0.78, 0.045)


def snail(c):
    c.rod((0, 0.2, 0.1), (0, 0.24, 0.62), 0.09, 0.12, '#f3dcb8', 'body', 0.06, '#dcb98c')
    c.egg((0, 0.4, 0.7), (0.12, 0.15, 0.12), '#f3dcb8', 'head', 0.05)
    # The shell is a coil that leans back, so its spiral shows from behind and above.
    n, m = 34, turn(-38, 0, 0)
    for i in range(n):
        def p(k):
            q, a = 0.215 * (1 - k / n) ** 0.85 + 0.004, k / n * 5.2 * math.pi + 0.8
            v = m @ np.array([math.cos(a) * q * 1.05, 0.12 * (k / n) ** 1.3, math.sin(a) * q * 1.05])
            return (v[0], 0.45 + v[1], 0.32 + v[2])
        thick = lambda k: 0.03 + 0.055 * (1 - k / n)  # noqa: E731
        c.rod(p(i), p(i + 1), thick(i), thick(i + 1), ('#c9743a', '#dd9354')[i // 3 % 2], 'shell', 0.003)
    c.egg((0, 0.43, 0.32), (0.2, 0.13, 0.2), '#6f3f22', 'shell', 0.004)
    for d in (-1, 1):
        c.rod((0.05 * d, 0.5, 0.74), (0.1 * d, 0.7, 0.78), 0.022, 0.018, '#f3dcb8', 'head', 0.01)
        c.egg((0.1 * d, 0.73, 0.785), (0.045, 0.045, 0.045), INK, 'head', 0.004)


def bee(c):
    for i in range(5):
        z = 0.16 + i * 0.11
        q = [0.13, 0.2, 0.225, 0.21, 0.17][i]
        c.egg((0, 0.44, z), (q, q, 0.09), '#ffc21a' if i % 2 else INK, 'body', 0.006)
    c.egg((0, 0.44, 0.36), (0.2, 0.2, 0.28), '#ffc21a', 'body', 0.004)
    c.egg((0, 0.5, 0.7), (0.155, 0.15, 0.14), '#ffd24a', 'head', 0.01)
    for d in (-1, 1):
        c.egg((0.23 * d, 0.7, 0.36), (0.22, 0.03, 0.13), '#eaf7ff', 'wing' + 'LR'[d > 0], 0.01, turn(0, 24 * d, 24 * d))
        c.rod((0.05 * d, 0.62, 0.74), (0.12 * d, 0.78, 0.8), 0.014, 0.012, INK, 'head', 0.002)
        c.egg((0.125 * d, 0.79, 0.805), (0.03, 0.03, 0.03), INK, 'head', 0.002)
    c.rod((0, 0.44, 0.12), (0, 0.44, 0.0), 0.04, 0.008, INK, 'body', 0.004)
    eyes(c, 0.075, 0.53, 0.815, 0.042)


def caterpillar(c):
    for i, (y, z, q) in enumerate(((0.28, 0.1, 0.13), (0.38, 0.24, 0.16), (0.47, 0.4, 0.17), (0.42, 0.56, 0.17))):
        c.egg((0, y, z), (q, q, q * 0.82), '#5fbf45' if i % 2 else '#8ad65a', ('low', 'low', 'body', 'body')[i], 0.01, None, '#3f9a35')
        c.egg((0, y + q * 0.95, z), (0.04, 0.03, 0.04), '#ffd257', ('low', 'low', 'body', 'body')[i], 0.004)
    c.egg((0, 0.52, 0.74), (0.19, 0.18, 0.16), '#9be36a', 'head', 0.006)
    for d in (-1, 1):
        c.rod((0.07 * d, 0.66, 0.74), (0.12 * d, 0.8, 0.76), 0.015, 0.012, '#3f9a35', 'head', 0.002)
        c.egg((0.125 * d, 0.81, 0.765), (0.036, 0.036, 0.036), '#ee4035', 'head', 0.002)
        c.egg((0.13 * d, 0.47, 0.86), (0.04, 0.028, 0.02), '#ff9aa2', 'head', 0.003)
    eyes(c, 0.085, 0.55, 0.88, 0.046)


def oars(c, arm):
    """A twig with a leaf at its end on either side, and the small arms that hold them."""
    for n, s in SIDES:
        c.rod((0.14 * s, 0.54, 0.46), (0.98 * s, 0.1, 0.44), 0.024, 0.02, '#8a5a34', 'oar' + n, 0.002)
        c.egg((1.12 * s, 0.03, 0.44), (0.22, 0.026, 0.12), '#5fb548', 'oar' + n, 0.01, turn(0, 0, -27 * s), '#3d8a34')
        c.rod((0.12 * s, 0.4, 0.5), (0.3 * s, 0.46, 0.46), 0.036, 0.04, arm, 'oar' + n, 0.01)


def duck(c):
    c.egg((0, 0.36, 0), (0.66, 0.52, 0.86), '#ffd84a', 'body', 0.08, None, '#eeb325')
    c.rod((0, 0.5, -0.6), (0, 0.86, -1.0), 0.3, 0.08, '#ffd84a', 'tail', 0.1)
    c.rod((0, 0.6, 0.42), (0, 0.95, 0.5), 0.34, 0.34, '#ffd84a', 'head', 0.1)
    c.egg((0, 1.12, 0.52), (0.44, 0.42, 0.44), '#ffdf5c', 'head', 0.05)
    c.rod((0, 1.5, 0.46), (0.03, 1.68, 0.3), 0.09, 0.03, '#ffdf5c', 'head', 0.05)
    c.egg((0, 1.04, 0.98), (0.2, 0.07, 0.2), '#ff8a2b', 'head', 0.01)
    c.egg((0, 0.96, 0.94), (0.15, 0.05, 0.15), '#e06a1c', 'head', 0.01)
    for d in (-1, 1):
        c.egg((0.62 * d, 0.46, -0.1), (0.15, 0.27, 0.5), '#f6c431', 'wing' + 'LR'[d > 0], 0.03, turn(-14, 0, 0), '#dfa21c')
        c.rod((0.68 * d, 0.5, -0.45), (0.66 * d, 0.62, -0.72), 0.1, 0.03, '#f6c431', 'wing' + 'LR'[d > 0], 0.05)
        c.egg((0.23 * d, 1.22, 0.87), (0.09, 0.11, 0.06), '#ffffff', 'head', 0.004)
        c.egg((0.225 * d, 1.22, 0.915), (0.055, 0.075, 0.04), '#22222e', 'head', 0.003)
        c.egg((0.33 * d, 1.04, 0.83), (0.09, 0.055, 0.05), '#ffab6b', 'head', 0.01)


CREW = {
    'low': (None, (0, 0.16, 0.2), (0, 0.3, 0.22)), 'body': ('low', (0, 0.3, 0.26), (0, 0.46, 0.4)), 'head': ('body', (0, 0.44, 0.6), (0, 0.62, 0.74)),
    'shell': ('low', (0, 0.26, 0.3), (0, 0.6, 0.3)),
    **{'oar' + n: ('low', (0.3 * s, 0.46, 0.46), (0.9 * s, 0.14, 0.44)) for n, s in SIDES}, **{'wing' + n: ('body', (0.05 * s, 0.62, 0.36), (0.4 * s, 0.76, 0.36)) for n, s in SIDES},
}
DUCK = {
    'low': (None, (0, 0, 0), (0, 0.2, 0)), 'body': ('low', (0, 0.24, 0), (0, 0.6, 0)), 'head': ('body', (0, 0.72, 0.44), (0, 1.3, 0.5)), 'tail': ('body', (0, 0.52, -0.6), (0, 0.86, -1.0)),
    **{'wing' + n: ('body', (0.56 * s, 0.62, 0.12), (0.7 * s, 0.4, -0.4)) for n, s in SIDES},
}
TAU = 2 * math.pi


def loop(arm, name, length, fn, n=12):
    motion(arm, name, [(length * i / n, fn(TAU * i / n)) for i in range(n + 1)], True)


def stroke(k, s, wide=26, lift=17):
    """One oar: through the water from front to back, then back through the air."""
    air = max(0.0, -math.sin(k)) ** 1.5
    return dict(turn=(0, -s * wide * math.cos(k), s * (lift * air - 3 * max(0.0, math.sin(k)))))


def crew_motions(arm):
    sin, cos = math.sin, math.cos
    T = lambda *v: dict(turn=v)  # noqa: E731

    def base(k, lean=10.0, slow=1.0):
        """What goes on in every clip: the body goes with the stroke, wings and shell follow."""
        return {
            'low': T(0, 0, 0), 'body': T(lean * cos(k) * slow, 0, 0), 'head': T(-lean * 0.7 * cos(k) * slow, 0, 3 * sin(k)), 'shell': T(-5 * cos(k - 0.6) * slow, 0, 4 * sin(k)),
            'wingL': T(0, 0, -16 * sin(3 * k)), 'wingR': T(0, 0, 16 * sin(3 * k)), 'oarL': stroke(k, -1), 'oarR': stroke(k, 1),
        }
    loop(arm, 'row', 0.95, base)

    def wait(k):
        p = base(k, 2.0)
        p.update({'head': T(-3, 26 * sin(k), 3 * sin(2 * k)), 'oarL': T(0, 0, -(16 + 3 * sin(2 * k))), 'oarR': T(0, 0, 16 + 3 * sin(2 * k + 0.6))})
        return p
    loop(arm, 'wait', 3.0, wait)

    # Steering: one leaf brakes in the water, the other pulls hard, everybody leans over.
    def steer(side):
        def fn(k):
            p = base(k, 7.0)
            p['low'] = T(0, 0, -11 * side)
            p['head'] = T(-4 * cos(k), 18 * side, -8 * side)
            p['oarR' if side > 0 else 'oarL'] = T(0, side * (34 + 3 * sin(k)), side * -3)
            p['oarL' if side > 0 else 'oarR'] = stroke(k, -side, 36, 20)
            return p
        return fn
    loop(arm, 'left', 0.8, steer(-1))
    loop(arm, 'right', 0.8, steer(1))

    def cold(k):
        p = base(k, 4.0)
        p.update({'head': T(17 + 3 * sin(k), 7 * sin(k), 0), 'oarL': stroke(k, -1, 13, 8), 'oarR': stroke(k, 1, 13, 8), 'wingL': T(0, 0, 24 + 3 * sin(k)), 'wingR': T(0, 0, -24 - 3 * sin(k))})
        p['low'] = dict(move=(0, -0.03, 0), turn=(5, 0, 2 * sin(k)))
        return p
    loop(arm, 'cold', 1.6, cold)

    def cheer(k):
        up = sin(k / 2) ** 2
        p = base(k, 0.0)
        p.update({'body': T(-9, 0, 5 * sin(k)), 'head': T(-12, 0, -7 * sin(k)), 'oarL': T(0, 0, -(72 + 15 * sin(k))), 'oarR': T(0, 0, 72 - 15 * sin(k))})
        p['low'] = dict(move=(0, 0.13 * up, 0), turn=(0, 0, 4 * sin(k)))
        return p
    loop(arm, 'cheer', 0.8, cheer)

    def hit(t):
        w = sin(math.pi * min(1, t) ** 0.6) if t < 1 else 0.0
        k = TAU * t
        p = base(0, 10.0 * t)
        p.update({'body': T(-24 * w, 0, 6 * sin(k) * w), 'head': T(-16 * w, 0, 11 * sin(k) * w), 'oarL': T(-18 * w, 24 * t, -58 * w), 'oarR': T(-18 * w, -26 * t, 58 * w), 'wingL': T(0, 0, -34 * w), 'wingR': T(0, 0, 34 * w)})
        p['low'] = dict(move=(0, 0.08 * w, -0.05 * w), turn=(-6 * w, 0, 0))
        return p
    motion(arm, 'hit', [(0.8 * i / 12, hit(i / 12)) for i in range(13)], False)

    for name, side in (('glanceL', -1), ('glanceR', 1)):
        frames = []
        for i in range(13):
            k, w = TAU * i / 12, sin(math.pi * i / 12) ** 0.7 if 0 < i < 12 else 0.0
            p = base(k)
            p['head'] = T(-7 * cos(k) * (1 - w) - 6 * w, 62 * side * w, -6 * side * w)
            p['body'] = T(10 * cos(k), 14 * side * w, 0)
            frames.append((0.95 * i / 12, p))
        motion(arm, name, frames, False)


def duck_motions(arm):
    sin = math.sin
    T = lambda *v: dict(turn=v)  # noqa: E731
    loop(arm, 'swim', 1.7, lambda k: {'low': T(0, 0, 0), 'body': T(2.5 * sin(2 * k), 0, 4 * sin(k)), 'head': T(6 * sin(2 * k + 0.6), 9 * sin(k), -3 * sin(k)), 'tail': T(0, 20 * sin(2 * k), 0), 'wingL': T(0, 0, -5 - 5 * sin(k)), 'wingR': T(0, 0, 5 - 5 * sin(k))})

    def flap(t):
        w, beat = sin(math.pi * t) ** 0.6 if 0 < t < 1 else 0.0, 0.5 - 0.5 * math.cos(TAU * 3 * t)
        p = {'body': dict(move=(0, 0.16 * w, 0), turn=(-15 * w, 0, 0)), 'head': dict(move=(0, 0.1 * w, 0), turn=(-10 * w, 12 * sin(TAU * t) * w, 0)), 'tail': T(-14 * w, 24 * sin(TAU * 2 * t) * w, 0), 'low': T(0, 0, 0)}
        for n, s in SIDES:
            p['wing' + n] = T(0, 0, s * (22 + 66 * beat) * w + s * 5 * (1 - w))
        return p
    motion(arm, 'flap', [(1.2 * i / 24, flap(i / 24)) for i in range(25)], False)


ALL = {'crew0': (ladybird, INK), 'crew1': (snail, '#f3dcb8'), 'crew2': (bee, INK), 'crew3': (caterpillar, '#5fbf45'), 'duck': (duck, None)}
if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    look = args[args.index('--look') + 1] if '--look' in args else None
    for name in [a for a in args if a in ALL] or ALL:
        fn, hand = ALL[name]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sculpt.MATERIALS.clear()
        clay = Clay()
        fn(clay)
        if hand:
            oars(clay, hand)
        rig = skeleton(name, CREW if hand else DUCK)
        parts = [bake(clay, 'soft', 0.0125 if hand else 0.024, 1200, noise=0.01, shade=0.7, crisp=True)]
        if not hand:
            f = Forge(3)
            f.lathe((0, 0.012, 0), [(0.98, 0), (0.84, 0.02), (0.82, 0)], FOAM, 20, shine=True, vary=0)
            for ob in f.bake('ring'):
                ob.vertex_groups.new(name='low').add(range(len(ob.data.vertices)), 1.0, 'REPLACE')
                parts.append(ob)
        dress(rig, parts)
        (crew_motions if hand else duck_motions)(rig)
        path = os.path.join(here, '..', 'assets', name + '.glb')
        save(path)
        print('MADE', name, os.path.getsize(path) // 1024, 'KB', count(parts), 'faces')
        if look:
            poses = [('row', 0, 205), ('row', 0.24, 205), ('row', 0.7, 205), ('left', 0.2, 180), ('right', 0.2, 180), ('hit', 0.2, 230), ('cold', 0.4, 205), ('cheer', 0.3, 180), ('glanceR', 0.45, 205)] if hand else [('swim', 0.4, 205), ('flap', 0.2, 205), ('flap', 0.4, 205), ('flap', 0.6, 160), ('flap', 0.8, 30)]
            picture(os.path.join(look, name + '.png'), rig, poses, (0, 90, 205), 2.7 if hand else 3.4, 0.5 if hand else 0.9, 260, 0, 2.6)
