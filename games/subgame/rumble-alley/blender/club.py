"""The members of the club: badger, hare, bear and toad, one body with four heads, in bowling shirts and two-coloured shoes.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P club.py -- [name ...] [--look folder]

Writes assets/club0.glb … club3.glb. About 1.3 m tall, they look along +z, down the lane. Clips that repeat: idle, ready
(ball in the hand), clap, cheer; once: throw (the four steps; the ball leaves the hand after RELEASE seconds, the game
moves the figure forward), sad, glad. What is held hangs on the bone handL, which
the stage shows as the right hand.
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

forge.FRONT = sculpt.FRONT = -1  # mostly seen from behind
INK, CREAM, SHOE, SOLE, NOSE = '#2a2226', '#fff3dc', '#d6483c', '#f3e6cd', '#3a2a2c'
SIDES = (('L', -1), ('R', 1))
RELEASE = 0.95

BONES = {
    'hips': (None, (0, 0.46, 0), (0, 0.6, 0)), 'chest': ('hips', (0, 0.6, 0), (0, 0.94, 0)), 'head': ('chest', (0, 0.95, 0), (0, 1.3, 0)),
    'tail': ('hips', (0, 0.5, -0.2), (0, 0.5, -0.45)),
}
for n, s in SIDES:
    BONES['arm' + n] = ('chest', (0.22 * s, 0.89, 0), (0.29 * s, 0.68, 0))
    BONES['fore' + n] = ('arm' + n, (0.29 * s, 0.68, 0), (0.33 * s, 0.5, 0))
    BONES['hand' + n] = ('fore' + n, (0.34 * s, 0.46, 0), (0.35 * s, 0.38, 0))
    BONES['leg' + n] = ('hips', (0.12 * s, 0.44, 0), (0.125 * s, 0.25, 0))
    BONES['shin' + n] = ('leg' + n, (0.125 * s, 0.25, 0), (0.13 * s, 0.05, 0))
    BONES['ear' + n] = ('head', (0.12 * s, 1.36, 0), (0.15 * s, 1.55, 0))


def body(c, fur, shirt, shirt2, trousers, belly=1.0):
    b = belly
    c.egg((0, 0.76, 0), (0.235 * b, 0.23, 0.185 * b), shirt, 'chest', 0.05)
    c.egg((0, 0.6, 0.005), (0.25 * b, 0.13, 0.2 * b), shirt, 'chest', 0.04)
    c.egg((0, 0.5, 0), (0.235 * b, 0.11, 0.19 * b), trousers, 'hips', 0.03)
    # Collar, two cream wings.
    c.egg((0, 0.945, 0.0), (0.15, 0.035, 0.135), CREAM, 'chest', 0.012)
    for s in (-1, 1):
        c.egg((0.1 * s, 0.93, 0.09), (0.075, 0.03, 0.06), CREAM, 'chest', 0.01, turn(28, 0, 24 * s))
    for n, s in SIDES:
        c.rod((0.2 * s * min(1.1, b), 0.88, 0), (0.275 * s, 0.72, 0), 0.088, 0.098, shirt, 'arm' + n, 0.03)
        c.egg((0.283 * s, 0.7, 0), (0.1, 0.026, 0.1), CREAM, 'arm' + n, 0.004, turn(0, 0, 17 * s))
        c.rod((0.28 * s, 0.7, 0), (0.3 * s, 0.66, 0), 0.066, 0.064, fur, 'arm' + n, 0.02)
        c.rod((0.295 * s, 0.67, 0), (0.33 * s, 0.52, 0), 0.062, 0.058, fur, 'fore' + n, 0.02)
        c.egg((0.34 * s, 0.46, 0.005), (0.068, 0.075, 0.062), fur, 'hand' + n, 0.02)
        c.egg((0.3 * s, 0.465, 0.045), (0.026, 0.042, 0.028), fur, 'hand' + n, 0.02)
        c.rod((0.12 * s, 0.46, 0), (0.125 * s, 0.25, 0), 0.115, 0.095, trousers, 'leg' + n, 0.03)
        c.rod((0.125 * s, 0.26, 0), (0.13 * s, 0.13, 0), 0.093, 0.09, trousers, 'shin' + n, 0.02)
        c.egg((0.13 * s, 0.12, 0), (0.1, 0.022, 0.1), CREAM, 'shin' + n, 0.004)
        # Shoes: cream in the middle, red at toe and heel.
        c.egg((0.133 * s, 0.065, 0.045), (0.082, 0.062, 0.135), CREAM, 'shin' + n, 0.012)
        c.egg((0.135 * s, 0.062, 0.135), (0.076, 0.055, 0.07), SHOE, 'shin' + n, 0.004)
        c.egg((0.131 * s, 0.07, -0.05), (0.074, 0.058, 0.055), SHOE, 'shin' + n, 0.004)
        c.box((0.133 * s, 0.014, 0.04), (0.08, 0.014, 0.145), SOLE, 'shin' + n, 0.004, 0.02)


def badge(c, belly=1.0):
    """The sign of the club on the back: a cream disc with a pin on it. Small and flat, so it is baked by itself."""
    z = -0.18 * belly
    c.egg((0, 0.77, z), (0.112, 0.112, 0.02), CREAM, 'chest', 0.002)
    c.egg((0, 0.735, z - 0.013), (0.033, 0.047, 0.014), SHOE, 'chest', 0.008)
    c.rod((0, 0.76, z - 0.013), (0, 0.825, z - 0.012), 0.014, 0.019, SHOE, 'chest', 0.012)


def smooth(ob, c):
    """Light falls as on the clay itself, not as on the few faces that are left of it."""
    mesh = ob.data
    p = sculpt.from_blender(np.array([v.co[:] for v in mesh.vertices]))
    mesh.normals_split_custom_set_from_vertices(sculpt.to_blender(c.slope(p)).tolist())
    return ob


def eyes(c, x, y, z, s=0.034, white=False, color=INK):
    for d in (-1, 1):
        if white:
            c.egg((x * d, y, z - s * 0.4), (s * 1.5, s * 1.6, s), '#ffffff', 'head', 0.003)
            c.egg((x * d * 0.97, y, z + s * 0.35), (s * 0.85, s * 1.05, s * 0.6), color, 'head', 0.002)
        else:
            c.egg((x * d, y, z), (s, s * 1.25, s * 0.7), color, 'head', 0.002)
        c.egg((x * d + s * 0.3, y + s * 0.5, z + s * 0.62), (s * 0.3, s * 0.34, s * 0.24), '#ffffff', 'head', 0.001)


def badger(c):
    body(c, '#7b7d86', '#cf3d38', '#a82c2f', '#3b4358', 1.05)
    c.egg((0, 1.17, 0), (0.235, 0.215, 0.22), '#f7f2e8', 'head', 0.03)
    c.rod((0, 1.12, 0.14), (0, 1.09, 0.3), 0.115, 0.062, '#f7f2e8', 'head', 0.05)
    c.egg((0, 1.115, 0.355), (0.042, 0.034, 0.03), NOSE, 'head', 0.004)
    # Two broad black stripes from the nose over the eyes to the back, grey behind.
    for d in (-1, 1):
        for a, b, q in (((0.045, 1.15, 0.27), (0.1, 1.22, 0.17), 0.046), ((0.1, 1.22, 0.17), (0.135, 1.31, 0.03), 0.062), ((0.135, 1.31, 0.03), (0.125, 1.25, -0.15), 0.066), ((0.125, 1.25, -0.15), (0.1, 1.07, -0.18), 0.06)):
            c.rod((a[0] * d, a[1], a[2]), (b[0] * d, b[1], b[2]), q * 0.8, q, INK, 'head', 0.004)
        c.egg((0.19 * d, 1.34, -0.02), (0.06, 0.06, 0.04), INK, 'ear' + 'LR'[d > 0], 0.01)
        c.egg((0.192 * d, 1.355, 0.006), (0.036, 0.036, 0.022), '#f7f2e8', 'ear' + 'LR'[d > 0], 0.004)
        # Round spectacles.
        for i in range(12):
            p, q = 2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12
            c.rod((0.098 * d + 0.062 * math.cos(p), 1.19 + 0.062 * math.sin(p), 0.232), (0.098 * d + 0.062 * math.cos(q), 1.19 + 0.062 * math.sin(q), 0.232), 0.0095, 0.0095, '#e3b04f', 'head', 0.001)
        c.egg((0.098 * d, 1.19, 0.212), (0.044, 0.05, 0.02), '#ffffff', 'head', 0.002)
        c.egg((0.094 * d, 1.187, 0.226), (0.025, 0.032, 0.014), INK, 'head', 0.002)
    c.rod((-0.036, 1.2, 0.24), (0.036, 1.2, 0.24), 0.009, 0.009, '#e3b04f', 'head', 0.001)
    c.rod((0, 0.52, -0.16), (0, 0.5, -0.34), 0.075, 0.05, '#7b7d86', 'tail', 0.03)
    c.egg((0, 0.495, -0.36), (0.055, 0.055, 0.06), '#f7f2e8', 'tail', 0.02)


def hare(c):
    fur, light = '#d9a566', '#fbeed6'
    body(c, fur, '#1f8f93', '#17696f', '#6b4a35', 0.9)
    c.egg((0, 1.16, 0), (0.205, 0.205, 0.2), fur, 'head', 0.03)
    c.egg((0, 1.09, 0.14), (0.125, 0.092, 0.1), light, 'head', 0.03)
    c.egg((0, 1.125, 0.242), (0.032, 0.024, 0.022), '#d9706c', 'head', 0.003)
    c.box((0, 1.025, 0.215), (0.028, 0.026, 0.01), '#ffffff', 'head', 0.002, 0.006)
    eyes(c, 0.098, 1.2, 0.172, 0.036)
    for d in (-1, 1):
        c.egg((0.125 * d, 1.1, 0.165), (0.04, 0.026, 0.02), '#f2a183', 'head', 0.01)
        n = 'ear' + 'LR'[d > 0]
        # One ear stands, the other is bent in the middle.
        top = (0.13, 1.72, -0.05) if d < 0 else (0.15, 1.56, -0.02)
        c.rod((0.085 * d, 1.32, -0.01), (top[0] * d, top[1], top[2]), 0.05, 0.066, fur, n, 0.02)
        c.rod((0.087 * d, 1.36, 0.024), ((top[0] - 0.004) * d, top[1], top[2] + 0.042), 0.022, 0.034, '#f0b59a', n, 0.006)
        if d > 0:
            c.rod((0.15, 1.56, -0.02), (0.28, 1.45, 0.05), 0.066, 0.045, fur, n, 0.015)
            c.rod((0.17, 1.59, 0.015), (0.28, 1.485, 0.075), 0.03, 0.02, '#f0b59a', n, 0.006)
    c.egg((0, 0.53, -0.22), (0.08, 0.08, 0.075), light, 'tail', 0.02)


def bear(c):
    fur, light = '#8a5a3a', '#e2bd8d'
    body(c, fur, '#f2b632', '#d18f1f', '#34506b', 1.2)
    c.egg((0, 1.17, 0), (0.25, 0.22, 0.22), fur, 'head', 0.03)
    c.egg((0, 1.11, 0.175), (0.115, 0.088, 0.1), light, 'head', 0.03)
    c.egg((0, 1.155, 0.27), (0.046, 0.033, 0.028), NOSE, 'head', 0.004)
    eyes(c, 0.102, 1.21, 0.192, 0.033)
    for d in (-1, 1):
        n = 'ear' + 'LR'[d > 0]
        c.egg((0.185 * d, 1.36, -0.01), (0.078, 0.078, 0.045), fur, n, 0.02)
        c.egg((0.183 * d, 1.358, 0.026), (0.044, 0.044, 0.022), light, n, 0.006)
        c.egg((0.16 * d, 1.11, 0.165), (0.045, 0.03, 0.024), '#d98a63', 'head', 0.012)
    # A flower at the ear.
    for i in range(5):
        a = 2 * math.pi * i / 5
        c.egg((0.15 + 0.045 * math.cos(a), 1.35 + 0.045 * math.sin(a), 0.085), (0.032, 0.032, 0.016), '#ff8fa8', 'head', 0.004)
    c.egg((0.15, 1.35, 0.1), (0.024, 0.024, 0.016), '#ffe07a', 'head', 0.002)
    c.egg((0, 0.52, -0.24), (0.06, 0.06, 0.055), fur, 'tail', 0.02)


def toad(c):
    fur, light = '#6fae4a', '#dff0a8'
    body(c, fur, '#7e58b8', '#5d3f92', '#c9a06a', 1.1)
    c.egg((0, 1.12, 0.01), (0.265, 0.185, 0.225), fur, 'head', 0.03, None, '#4f8c3a')
    c.egg((0, 1.045, 0.08), (0.225, 0.095, 0.17), light, 'head', 0.03)
    for i in range(10):
        a, b = math.radians(-62 + 124 * i / 10), math.radians(-62 + 124 * (i + 1) / 10)
        c.rod((0.235 * math.sin(a), 1.085 - 0.03 * math.cos(a), 0.02 + 0.222 * math.cos(a)), (0.235 * math.sin(b), 1.085 - 0.03 * math.cos(b), 0.02 + 0.222 * math.cos(b)), 0.0085, 0.0085, '#3c5a2a', 'head', 0.001)
    for d in (-1, 1):
        n = 'ear' + 'LR'[d > 0]
        c.egg((0.135 * d, 1.295, 0.06), (0.085, 0.088, 0.08), fur, 'head', 0.03)
        c.egg((0.138 * d, 1.31, 0.112), (0.06, 0.062, 0.045), '#ffd23e', 'head', 0.004)
        c.egg((0.136 * d, 1.31, 0.152), (0.036, 0.02, 0.014), INK, 'head', 0.002)
        c.egg((0.15 * d, 1.335, 0.156), (0.011, 0.011, 0.008), '#ffffff', 'head', 0.001)
        c.egg((0.17 * d, 1.22, -0.13), (0.035, 0.03, 0.03), '#4f8c3a', 'head', 0.01)
        c.egg((0.07 * d, 1.25, -0.16), (0.028, 0.026, 0.026), '#4f8c3a', 'head', 0.01)
        c.egg((0.2 * d, 1.1, 0.13), (0.035, 0.024, 0.02), '#f08f6b', 'head', 0.012)
    c.egg((0.02, 1.13, -0.2), (0.04, 0.034, 0.028), '#4f8c3a', 'head', 0.01)


TAU = 2 * math.pi
sin, cos = math.sin, math.cos
T = lambda *v: dict(turn=v)  # noqa: E731


def ease(t, a, b):
    k = min(1.0, max(0.0, (t - a) / (b - a)))
    return k * k * (3 - 2 * k)


def track(t, keys):
    """A value that goes softly from key to key: [(second, value), …]."""
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            return x + (y - x) * ease(t, a, b)
    return keys[-1][1]


def other(pose):
    """The stage shows a file's +x on the left, so the motions, written for a right-handed bowler, change sides here."""
    out = {}
    for b, p in pose.items():
        q = dict(p)
        if 'turn' in q:
            q['turn'] = (q['turn'][0], -q['turn'][1], -q['turn'][2])
        if 'move' in q:
            q['move'] = (-q['move'][0], q['move'][1], q['move'][2])
        out[b[:-1] + {'L': 'R', 'R': 'L'}[b[-1]] if b[-1] in 'LR' else b] = q
    return out


def moves(arm, name, frames, again=False):
    motion(arm, name, [(t, other(p)) for t, p in frames], again)


def loop(arm, name, length, fn, n=12):
    moves(arm, name, [(length * i / n, fn(TAU * i / n)) for i in range(n + 1)], True)


def motions(arm):
    def idle(k, ball=False):
        p = {
            'hips': dict(move=(0.012 * sin(k), -0.006 + 0.006 * cos(2 * k), 0), turn=(0, 0, 1.5 * sin(k))), 'chest': T(2 + 1.5 * cos(2 * k), 0, -2.5 * sin(k)), 'head': T(-3 - 2 * cos(2 * k), 6 * sin(k), 1.5 * sin(k)),
            'armL': T(6 * cos(k), 0, -9 - 2 * cos(2 * k)), 'armR': T(-6 * cos(k), 0, 9 + 2 * cos(2 * k)), 'foreL': T(-14, 0, 0), 'foreR': T(-14, 0, 0), 'handR': T(0, 0, 0), 'handL': T(0, 0, 0),
            'legL': T(-1, 0, -1.5 * sin(k)), 'legR': T(-1, 0, -1.5 * sin(k)), 'shinL': T(2, 0, 0), 'shinR': T(2, 0, 0), 'tail': T(0, 14 * sin(k), 0), 'earL': T(3 * sin(2 * k), 0, 0), 'earR': T(3 * sin(2 * k + 1), 0, 0),
        }
        if ball:
            # The ball lies in the right hand beside the body, the left hand rests on it.
            p.update({'armR': T(4 + 2 * cos(2 * k), 0, 7), 'foreR': T(-82 + 3 * cos(2 * k), 0, 0), 'handR': T(80, 0, 0), 'armL': T(-24, 0, 14), 'foreL': T(-62, 52, 0), 'chest': T(6 + cos(2 * k), 6, 0), 'head': T(-5 - cos(2 * k), -5 + 2 * sin(k), 0)})
        return p
    loop(arm, 'idle', 2.6, idle)
    loop(arm, 'ready', 2.4, lambda k: idle(k, True))

    # Four steps, the arm swings like a pendulum, a long slide on the left foot, and the hand follows through.
    def throw(t):
        swing = track(t, [(0, 4), (0.22, -34), (0.44, 8), (0.72, 74), (RELEASE, -12), (1.18, -128), (1.8, -112)])
        elbow = track(t, [(0, -82), (0.24, -34), (0.44, 0), (1.0, 0), (1.2, -34), (1.8, -40)])
        lean = track(t, [(0, 6), (0.3, 12), (0.72, 36), (RELEASE, 46), (1.2, 34), (1.8, 26)])
        down = track(t, [(0, 0), (0.4, -0.02), (0.72, -0.05), (RELEASE, -0.145), (1.3, -0.13), (1.8, -0.1)])
        walk = min(t / 0.72, 1.0) * 1.5 * TAU  # one and a half double steps
        out = 1 - ease(t, 0.62, 0.8)
        left, right = -30 * sin(walk) * out, 30 * sin(walk) * out
        slide = ease(t, 0.66, 0.92)
        p = {
            'hips': dict(move=(0, down + 0.018 * abs(cos(walk)) * out, 0), turn=(0, 0, 0)), 'chest': T(lean, -8 * slide, -7 * slide), 'head': T(-lean * 0.86, 8 * slide, 5 * slide),
            'armR': T(swing - lean, 0, 5 * (1 - slide)), 'foreR': T(elbow, 0, 0), 'handR': T(-elbow, 0, 0),
            'armL': T(track(t, [(0, -24), (0.4, -10), (0.8, 20), (1.8, 24)]) - lean * 0.6, 0, track(t, [(0, 14), (0.3, -20), (0.75, -78), (1.8, -66)])), 'foreL': T(track(t, [(0, -62), (0.4, -30), (0.9, -14), (1.8, -18)]), track(t, [(0, 52), (0.3, 0)]), 0), 'handL': T(0, 0, 0),
            # The left leg bends deep in front, the right one glides back and across behind it.
            'legL': T(left - 62 * slide, 0, 0), 'shinL': T(max(0.0, 34 * sin(walk + 0.6)) * out + 66 * slide, 0, 0),
            'legR': T(right + 46 * slide, 0, -20 * slide), 'shinR': T(max(0.0, -34 * sin(walk + 0.6)) * out + 24 * slide, 0, 0),
            'tail': T(-24 * slide, 0, 0), 'earL': T(-14 * sin(min(1, t / 1.2) * math.pi), 0, 0), 'earR': T(-14 * sin(min(1, t / 1.2) * math.pi), 0, 0),
        }
        return p
    moves(arm, 'throw', [(i / 15, throw(i / 15)) for i in range(28)], False)

    def cheer(k):
        up = sin(k / 2) ** 2
        return {
            'hips': dict(move=(0, 0.15 * up - 0.05 * (1 - up), 0), turn=(0, 0, 3 * sin(k))), 'chest': T(-7 * up + 7 * (1 - up), 0, 3 * sin(k)), 'head': T(-9, 0, -5 * sin(k)),
            'armL': T(-8, 0, -(148 + 9 * sin(k))), 'armR': T(-8, 0, 148 - 9 * sin(k)), 'foreL': T(0, 0, -12 - 16 * up), 'foreR': T(0, 0, 12 + 16 * up), 'handL': T(0, 0, 0), 'handR': T(0, 0, 0),
            'legL': T(-28 * (1 - up) - 6, 0, -8 * up), 'legR': T(-28 * (1 - up) + 6 * up, 0, 8 * up), 'shinL': T(54 * (1 - up) + 16 * up, 0, 0), 'shinR': T(54 * (1 - up) + 26 * up, 0, 0),
            'tail': T(0, 24 * sin(k), 0), 'earL': T(16 * cos(k), 0, 0), 'earR': T(16 * cos(k), 0, 0),
        }
    loop(arm, 'cheer', 0.86, cheer)

    def clap(k):
        o = 0.5 + 0.5 * cos(2 * k)
        p = idle(k)
        p.update({'armL': T(-46, 0, 4), 'armR': T(-46, 0, -4), 'foreL': T(-44, 34 - 24 * o, 0), 'foreR': T(-44, -34 + 24 * o, 0), 'head': T(-6, 0, 4 * sin(k)), 'hips': dict(move=(0, -0.01 + 0.014 * cos(2 * k), 0), turn=(0, 0, 0))})
        return p
    loop(arm, 'clap', 1.0, clap, 16)

    def glad(t):
        # One fist pulled down, a nod.
        k, w = ease(t, 0.1, 0.34), 1 - ease(t, 0.95, 1.3)
        p = idle(0)
        pull = track(t, [(0, 0), (0.25, 1), (0.42, 0.35), (0.95, 0.35), (1.3, 0)])
        p.update({'armR': T(-130 * pull * w, 0, 9), 'foreR': T(-14 - 74 * min(1, pull * 2.4) * w, 0, 0), 'hips': dict(move=(0, -0.05 * k * w, 0), turn=(0, 0, 0)), 'legL': T(-24 * k * w, 0, 0), 'legR': T(-24 * k * w, 0, 0), 'shinL': T(46 * k * w, 0, 0), 'shinR': T(46 * k * w, 0, 0), 'chest': T(10 * k * w, 0, 0), 'head': T(12 * k * w - 4, 0, 0)})
        return p
    moves(arm, 'glad', [(i / 12, glad(i / 12)) for i in range(17)], False)

    def sad(t):
        k = ease(t, 0, 0.5) * (1 - ease(t, 1.7, 2.1))
        p = idle(0)
        p.update({'chest': T(2 + 20 * k, 0, 0), 'head': T(-5 + 26 * k, 17 * sin(t * 5.2) * k, 0), 'armL': T(-20 * k, 0, -9 + 8 * k), 'armR': T(-20 * k, 0, 9 - 8 * k), 'hips': dict(move=(0, -0.03 * k, 0), turn=(0, 0, 0)), 'legL': T(-15 * k, 0, 0), 'legR': T(-15 * k, 0, 0), 'shinL': T(28 * k, 0, 0), 'shinR': T(28 * k, 0, 0), 'earL': T(34 * k, 0, 0), 'earR': T(34 * k, 0, 0)})
        return p
    moves(arm, 'sad', [(i / 10, sad(i / 10)) for i in range(22)], False)


BELLY = {'club0': 1.05, 'club1': 0.9, 'club2': 1.2, 'club3': 1.1}
ALL = {'club0': badger, 'club1': hare, 'club2': bear, 'club3': toad}
if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    look = args[args.index('--look') + 1] if '--look' in args else None
    for name in [a for a in args if a in ALL] or ALL:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sculpt.MATERIALS.clear()
        clay = Clay()
        ALL[name](clay)
        rig = skeleton(name, BONES)
        sign = Clay()
        badge(sign, BELLY[name])
        parts = [smooth(bake(clay, 'soft', 0.0125, 4600, noise=0.012, shade=0.7, crisp=True, fine=('head',), care=0.3), clay), smooth(bake(sign, 'badge', 0.0055, 900, noise=0, shade=0, crisp=True), sign)]
        with bpy.context.temp_override(active_object=parts[0], object=parts[0], selected_objects=parts, selected_editable_objects=parts):
            bpy.ops.object.join()
        parts = parts[:1]
        dress(rig, parts)
        motions(rig)
        path = os.path.join(here, '..', 'assets', name + '.glb')
        save(path)
        print('MADE', name, os.path.getsize(path) // 1024, 'KB', count(parts), 'faces')
        if look:
            poses = [('ready', 0, 180), ('ready', 0, 90)] + [('throw', t, 90) for t in (0.2, 0.45, 0.7, 0.93, 1.2)] + [('throw', 0.93, 180), ('cheer', 0.4, 20), ('clap', 0.2, 20), ('glad', 0.3, 20), ('sad', 0.8, 20), ('idle', 0, 20)]
            picture(os.path.join(look, name + '.png'), rig, poses, (0, 90, 180), 2.1, 0.85, 260, 0, 2.2)
