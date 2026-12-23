"""The four cooks of the ferry: otter, puffin, seal and turtle, with sailor's cap, scarf and apron in the colour of the crew.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P cooks.py -- [name ...] [--look folder]

Writes assets/cook0.glb … cook3.glb (then run ../../art-tool/blender/pack.py on them). About 1.15 units tall, a unit is one cell
of the galley; they look along +z. They are seen from high above, so cap and scarf carry the colour and the faces look up.
Clips, all repeating: idle, walk, hold and haul (the same with something in both hands), chop, scrub, glad.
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
from forge import count  # noqa: E402
from sculpt import Clay, bake, dress, motion, picture, save, skeleton, turn  # noqa: E402

forge.FRONT = sculpt.FRONT = 1
sin, cos, TAU = math.sin, math.cos, 2 * math.pi
CREW = ['#f0a63a', '#35b4cf', '#ee6f82', '#6fbf4a']
INK, WHITE = '#1d2630', '#fffaf0'
SIDES = (('L', -1), ('R', 1))
BONES = {
    'hips': (None, (0, 0.16, 0), (0, 0.28, 0)), 'chest': ('hips', (0, 0.28, 0), (0, 0.54, 0)), 'head': ('chest', (0, 0.55, 0), (0, 0.95, 0)),
    'tail': ('hips', (0, 0.2, -0.16), (0, 0.12, -0.36)),
}
for n, s in SIDES:
    BONES['arm' + n] = ('chest', (0.17 * s, 0.47, 0.02), (0.27 * s, 0.33, 0.03))
    BONES['fore' + n] = ('arm' + n, (0.27 * s, 0.33, 0.03), (0.31 * s, 0.2, 0.05))
    BONES['leg' + n] = ('hips', (0.1 * s, 0.17, 0), (0.1 * s, 0.03, 0.02))


def body(c, who, fur, foot, wide=1.0, arm=0.062, flat=1.0):
    crew = CREW[who]
    c.egg((0, 0.33, 0), (0.215 * wide, 0.245, 0.185 * wide), fur, 'chest', 0.04)
    c.egg((0, 0.21, 0), (0.205 * wide, 0.13, 0.18 * wide), fur, 'hips', 0.05)
    # Apron: a bib with a pocket, tied behind.
    c.egg((0, 0.295, 0.05), (0.188 * wide, 0.205, 0.186 * wide), crew, 'chest', 0.005)
    c.box((0, 0.285, 0.05 + 0.178 * wide), (0.08, 0.05, 0.022), WHITE, 'chest', 0.004, 0.016)
    for d in (-1, 1):
        c.egg((0.055 * d, 0.29, -0.19 * wide), (0.05, 0.03, 0.022), crew, 'chest', 0.01, turn(0, 0, 24 * d))
    c.egg((0, 0.285, -0.004), (0.224 * wide, 0.02, 0.196 * wide), crew, 'chest', 0.004)
    # Scarf.
    c.egg((0, 0.535, 0.0), (0.185, 0.045, 0.165), crew, 'chest', 0.01)
    c.egg((0.03, 0.5, 0.19), (0.04, 0.035, 0.03), crew, 'chest', 0.008)
    c.rod((0.03, 0.49, 0.205), (0.075, 0.41, 0.235), 0.022, 0.036, crew, 'chest', 0.01, None, 0.6)
    for n, s in SIDES:
        c.rod((0.165 * s, 0.46, 0.02), (0.27 * s, 0.33, 0.03), arm, arm, fur, 'arm' + n, 0.03, None, flat)
        c.rod((0.27 * s, 0.33, 0.03), (0.305 * s, 0.22, 0.05), arm, arm * 1.12, fur, 'fore' + n, 0.03, None, flat)
        c.rod((0.1 * s, 0.18, 0), (0.105 * s, 0.07, 0.01), 0.08, 0.07, fur, 'leg' + n, 0.03)
        c.egg((0.11 * s, 0.045, 0.05), (0.078, 0.045, 0.115), foot, 'leg' + n, 0.015)


def cap(c, who, y=0.975, z=-0.11, r=0.165, tip=-30):
    """A round sailor's cap: white top, band and pompom of the crew."""
    m = turn(tip, 0, 0)
    at = lambda *p: tuple(np.array([0, y, z]) + m @ np.array(p, float))  # noqa: E731
    c.egg(at(0, 0, 0), (r * 0.98, 0.05, r * 0.98), CREW[who], 'head', 0.004, m)
    c.egg(at(0, 0.055, 0), (r * 1.18, 0.062, r * 1.18), WHITE, 'head', 0.006, m)
    c.egg(at(0, 0.13, 0), (0.05, 0.045, 0.05), CREW[who], 'head', 0.006)


def eyes(c, y, x=0.108, z=0.225, r=0.047, tall=1.3):
    for d in (-1, 1):
        c.egg((x * d, y, z), (r, r * tall, r * 0.6), INK, 'head', 0.002)
        c.egg((x * d + r * 0.32, y + r * 0.5, z + r * 0.5), (r * 0.36, r * 0.4, r * 0.25), '#ffffff', 'head', 0.001)


def otter(c):
    fur, cream = '#8a5a3a', '#f3dcb8'
    body(c, 0, fur, '#5d3a26')
    c.egg((0, 0.78, 0), (0.265, 0.235, 0.24), fur, 'head', 0.03)
    c.egg((0, 0.71, 0.09), (0.215, 0.14, 0.18), cream, 'head', 0.012)
    for d in (-1, 1):
        c.egg((0.07 * d, 0.715, 0.235), (0.075, 0.058, 0.05), WHITE, 'head', 0.02)
        c.egg((0.245 * d, 0.87, -0.02), (0.06, 0.06, 0.04), fur, 'head', 0.012)
        c.egg((0.25 * d, 0.87, 0.012), (0.034, 0.034, 0.024), '#d79a7a', 'head', 0.004)
    c.egg((0, 0.775, 0.272), (0.05, 0.034, 0.032), INK, 'head', 0.004)
    c.egg((0, 0.665, 0.236), (0.035, 0.03, 0.02), '#c8544e', 'head', 0.004)
    eyes(c, 0.825)
    c.rod((0, 0.2, -0.14), (0, 0.1, -0.4), 0.085, 0.035, fur, 'tail', 0.04)
    cap(c, 0)


def puffin(c):
    black, white = '#2a3140', '#fbfbf6'
    body(c, 1, black, '#f0803a', 1.0, 0.058, 0.6)
    c.egg((0, 0.78, 0), (0.255, 0.245, 0.24), black, 'head', 0.03)
    for d in (-1, 1):
        c.egg((0.105 * d, 0.79, 0.085), (0.155, 0.17, 0.165), white, 'head', 0.012)
        c.rod((0.13 * d, 0.875, 0.2), (0.19 * d, 0.83, 0.16), 0.016, 0.008, '#e0663a', 'head', 0.002)
    # The beak: slate, a yellow line, orange.
    c.egg((0, 0.745, 0.23), (0.06, 0.095, 0.07), '#54718c', 'head', 0.006)
    c.egg((0, 0.742, 0.272), (0.052, 0.088, 0.045), '#ffd257', 'head', 0.004)
    c.egg((0, 0.735, 0.315), (0.046, 0.078, 0.062), '#f0602e', 'head', 0.004)
    c.egg((0, 0.7, 0.355), (0.024, 0.036, 0.034), '#f0602e', 'head', 0.012)
    eyes(c, 0.83, 0.125, 0.232, 0.044, 1.15)
    c.egg((0, 0.17, -0.2), (0.1, 0.045, 0.1), black, 'tail', 0.03)
    cap(c, 1)


def seal(c):
    fur, pale, spot = '#b9c7d2', '#eef3f5', '#8ea1b0'
    body(c, 2, fur, '#8497a6', 1.12, 0.066, 0.62)
    c.egg((0, 0.775, 0), (0.28, 0.235, 0.25), fur, 'head', 0.03)
    c.egg((0, 0.71, 0.09), (0.22, 0.135, 0.185), pale, 'head', 0.03)
    for d in (-1, 1):
        c.egg((0.066 * d, 0.712, 0.25), (0.074, 0.058, 0.05), WHITE, 'head', 0.02)
        c.egg((0.19 * d, 0.735, 0.19), (0.04, 0.026, 0.025), '#f2a3a0', 'head', 0.014)
    c.egg((0, 0.765, 0.285), (0.044, 0.03, 0.028), INK, 'head', 0.004)
    eyes(c, 0.82, 0.12, 0.226, 0.056, 1.2)
    for x, y, z, r in ((0.2, 0.89, -0.12, 0.04), (-0.22, 0.83, -0.1, 0.05), (-0.13, 0.76, -0.225, 0.045), (0.12, 0.8, -0.215, 0.035), (0.03, 0.68, -0.22, 0.03)):
        c.egg((x, y, z), (r, r, r * 0.7), spot, 'head', 0.004)
    for x, y in ((-0.12, 0.42), (0.13, 0.38), (0.02, 0.46)):
        c.egg((x, y, -0.175), (0.035, 0.035, 0.03), spot, 'chest', 0.004)
    for d in (-1, 1):
        c.rod((0, 0.15, -0.17), (0.09 * d, 0.07, -0.34), 0.05, 0.055, '#8497a6', 'tail', 0.03, None, 0.7)
    cap(c, 2)


def turtle(c):
    skin, pale, line = '#a8b84e', '#f2e4a6', '#5d6a2a'
    body(c, 3, skin, '#8a9a3c', 0.98, 0.066, 0.75)
    c.egg((0, 0.77, 0), (0.25, 0.23, 0.235), skin, 'head', 0.03)
    c.egg((0, 0.69, 0.09), (0.2, 0.11, 0.17), pale, 'head', 0.03)
    for d in (-1, 1):
        c.egg((0.03 * d, 0.77, 0.24), (0.011, 0.009, 0.012), line, 'head', 0.001)
        c.egg((0.185 * d, 0.73, 0.165), (0.04, 0.026, 0.026), '#ef9a78', 'head', 0.014)
    p = [(sin(a) * 0.085, 0.71 - cos(a) * 0.04, 0.262 - abs(sin(a)) * 0.018) for a in (math.radians(v) for v in (-60, -30, 0, 30, 60))]
    for a, b in zip(p, p[1:]):
        c.rod(a, b, 0.009, 0.009, line, 'head', 0.001)
    eyes(c, 0.825, 0.112, 0.2, 0.05, 1.25)
    # Shell with plates and a pale rim.
    c.egg((0, 0.33, -0.15), (0.265, 0.27, 0.13), '#7a4a2c', 'chest', 0.01)
    c.egg((0, 0.32, -0.115), (0.29, 0.29, 0.06), '#e4c27a', 'chest', 0.01)
    for x, y, r in ((0, 0.34, 0.085), (0, 0.5, 0.06), (0, 0.18, 0.06), (0.14, 0.42, 0.062), (-0.14, 0.42, 0.062), (0.14, 0.25, 0.062), (-0.14, 0.25, 0.062)):
        z = -0.15 - 0.13 * math.sqrt(max(0.05, 1 - (x / 0.265) ** 2 - ((y - 0.33) / 0.27) ** 2))
        c.egg((x, y, z + 0.012), (r, r, 0.028), '#a5683a', 'chest', 0.004)
    c.egg((0, 0.12, -0.24), (0.04, 0.035, 0.07), skin, 'tail', 0.02)
    cap(c, 3, 0.965, -0.1, 0.16)


T = lambda *v: dict(turn=v)  # noqa: E731


def loop(arm, name, length, fn, n=12):
    motion(arm, name, [(length * i / n, fn(TAU * i / n)) for i in range(n + 1)], True)


def motions(arm):
    def stand(k):
        return {
            'hips': dict(move=(0, 0.004 * cos(2 * k), 0), turn=(0, 0, 1.2 * sin(k))), 'chest': T(1.5 * cos(2 * k), 0, -2 * sin(k)), 'head': T(-10 - 2 * cos(2 * k), 5 * sin(k), 1.5 * sin(k)),
            'armL': T(-6 + 3 * cos(2 * k), 0, -4), 'armR': T(-6 + 3 * cos(2 * k), 0, 4), 'foreL': T(-22, 0, 0), 'foreR': T(-22, 0, 0), 'legL': T(0, 0, 0), 'legR': T(0, 0, 0), 'tail': T(0, 12 * sin(k), 0),
        }

    def go(k):
        # Two steps: legs far, a small hop, the body rolls over the foot that stands.
        return {
            'hips': dict(move=(0.012 * sin(k), 0.05 * abs(cos(k)), 0), turn=(6, -6 * sin(k), 5 * sin(k))), 'chest': T(4, 10 * sin(k), -4 * sin(k)), 'head': T(-16, -5 * sin(k), -2 * sin(k)),
            'armL': T(46 * sin(k), 0, -10), 'armR': T(-46 * sin(k), 0, 10), 'foreL': T(-38, 0, 0), 'foreR': T(-38, 0, 0), 'legL': T(-48 * sin(k), 0, 0), 'legR': T(48 * sin(k), 0, 0), 'tail': T(8 * cos(2 * k), -16 * sin(k), 0),
        }
    hands = {'armL': T(-66, 0, 8), 'armR': T(-66, 0, -8), 'foreL': T(-34, 0, 12), 'foreR': T(-34, 0, -12)}
    loop(arm, 'idle', 2.4, stand)
    loop(arm, 'walk', 0.46, go)
    loop(arm, 'hold', 2.4, lambda k: {**stand(k), **hands, 'chest': T(-4 + cos(2 * k), 0, -1.5 * sin(k))})
    loop(arm, 'haul', 0.46, lambda k: {**go(k), **hands, 'chest': T(-4, 6 * sin(k), -3 * sin(k))})

    def chop(k):
        # The knife hand falls fast and rises slowly; the other holds the food.
        u = (1 + cos(k + 0.7 * sin(k))) / 2
        return {**stand(0), 'chest': T(12 + 3 * u, -5, 0), 'head': T(4, 6, 0), 'armR': T(-52 - 62 * u, 0, -6), 'foreR': T(-46, 0, -8), 'armL': T(-60, 0, 16), 'foreL': T(-34, 0, 20), 'hips': dict(move=(0, -0.012 * (1 - u), 0), turn=(3, 0, 0))}
    loop(arm, 'chop', 0.34, chop)
    loop(arm, 'scrub', 0.5, lambda k: {**stand(0), 'chest': T(14, 6 * sin(k), 2 * cos(k)), 'head': T(2, -4 * sin(k), 0), 'armR': T(-64 + 16 * cos(k), 0, -4 + 12 * sin(k)), 'foreR': T(-30, 0, -10), 'armL': T(-64 - 16 * cos(k), 0, 4 + 12 * sin(k)), 'foreL': T(-30, 0, 10)})
    loop(arm, 'glad', 0.6, lambda k: {**stand(k), 'hips': dict(move=(0, 0.1 * sin(k / 2) ** 2, 0), turn=(0, 0, 3 * sin(k))), 'head': T(-16, 0, 4 * sin(k)), 'armL': T(-20, 0, -118 - 14 * sin(k)), 'armR': T(-20, 0, 118 - 14 * sin(k)), 'foreL': T(0, 0, -14), 'foreR': T(0, 0, 14), 'legL': T(0, 0, -6), 'legR': T(0, 0, 6)})


def smooth(ob, c):
    """Light falls as on the clay itself, not as on the few faces that are left of it."""
    p = sculpt.from_blender(np.array([v.co[:] for v in ob.data.vertices]))
    ob.data.normals_split_custom_set_from_vertices(sculpt.to_blender(c.slope(p)).tolist())
    return ob


ALL = {'cook0': otter, 'cook1': puffin, 'cook2': seal, 'cook3': turtle}
if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    look = args[args.index('--look') + 1] if '--look' in args else None
    for name, make in ALL.items():
        if [a for a in args if a in ALL] and name not in args:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sculpt.MATERIALS.clear()
        clay = Clay()
        make(clay)
        rig = skeleton(name, BONES)
        part = smooth(bake(clay, 'soft', 0.0115, 5200, noise=0.01, shade=0.6, crisp=True), clay)
        dress(rig, [part])
        motions(rig)
        path = os.path.join(here, '..', 'assets', name + '.glb')
        save(path)
        print('MADE', name, os.path.getsize(path) // 1024, 'KB', count([part]), 'faces')
        if look:
            poses = [('idle', 0, 0), ('walk', 0.115, 0), ('walk', 0.115, 90), ('hold', 0, 0), ('hold', 0, 90), ('chop', 0, 90), ('chop', 0.17, 90), ('scrub', 0.1, 0), ('glad', 0.3, 0)]
            picture(os.path.join(look, name + '.png'), rig, poses, (0, 90, 180), 1.5, 0.6, 260, 0, 4, 6)
