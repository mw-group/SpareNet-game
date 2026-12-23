"""The people of the inn: the boy, the grandmother, the boiler man and the young woman, in short cotton jackets and shorts.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P people.py -- [name ...] [--look folder]

Writes assets/man0.glb … man3.glb. About 1.35 m tall, they look along +z. The bat hangs on the bone handL, which the stage
shows as the right hand. Clips that repeat: ready, run, idle, clap, cheer. Once: fore, back, smash, chop, serve, glad, sad.
In a stroke the bat meets the ball after MEET seconds, in the serve after TOSS.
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

forge.FRONT = sculpt.FRONT = -1
MEET, TOSS = 0.24, 0.55
INK, CREAM = '#2a2226', '#fff3dc'
SIDES = (('L', -1), ('R', 1))
BONES = {
    'hips': (None, (0, 0.46, 0), (0, 0.6, 0)), 'chest': ('hips', (0, 0.6, 0), (0, 0.94, 0)), 'head': ('chest', (0, 0.95, 0), (0, 1.3, 0)),
    'tail': ('head', (0, 1.3, -0.17), (0, 1.1, -0.3)),
}
for n, s in SIDES:
    BONES['arm' + n] = ('chest', (0.2 * s, 0.87, 0), (0.27 * s, 0.68, 0))
    BONES['fore' + n] = ('arm' + n, (0.27 * s, 0.68, 0), (0.31 * s, 0.5, 0))
    BONES['hand' + n] = ('fore' + n, (0.32 * s, 0.46, 0), (0.33 * s, 0.38, 0))
    BONES['leg' + n] = ('hips', (0.11 * s, 0.44, 0), (0.115 * s, 0.25, 0))
    BONES['shin' + n] = ('leg' + n, (0.115 * s, 0.25, 0), (0.12 * s, 0.05, 0))


def body(c, skin, cloth, band, trousers, belly=1.0, thin=1.0):
    b = belly
    c.egg((0, 0.77, 0), (0.205 * b, 0.21, 0.155 * b), cloth, 'chest', 0.05)
    c.egg((0, 0.6, 0.004), (0.215 * b, 0.12, 0.17 * b), cloth, 'chest', 0.04)
    # The short tails of the jacket, a sash, then the shorts.
    c.rod((-0.07, 0.505, 0), (0.07, 0.505, 0), 0.158 * b, 0.158 * b, cloth, 'hips', 0.02)
    c.egg((0, 0.585, 0.002), (0.232 * b, 0.042, 0.187 * b), band, 'chest', 0.004)
    c.egg((0, 0.43, 0), (0.19 * b, 0.09, 0.15 * b), trousers, 'hips', 0.03)
    # The collar crosses in front and lies round the neck.
    c.egg((0, 0.935, -0.015), (0.105, 0.035, 0.1), CREAM, 'chest', 0.008)
    c.rod((0, 0.9, 0), (0, 1.0, 0), 0.062, 0.06, skin, 'head', 0.02)
    for n, s in SIDES:
        c.rod((0.17 * s * min(1.15, b), 0.86, 0), (0.262 * s, 0.7, 0), 0.075, 0.098, cloth, 'arm' + n, 0.03)
        c.egg((0.272 * s, 0.685, 0), (0.1, 0.022, 0.1), band, 'arm' + n, 0.004, turn(0, 0, 20 * s))
        c.rod((0.265 * s, 0.69, 0), (0.285 * s, 0.63, 0), 0.05 * thin, 0.048 * thin, skin, 'arm' + n, 0.02)
        c.rod((0.28 * s, 0.65, 0), (0.315 * s, 0.51, 0), 0.048 * thin, 0.042 * thin, skin, 'fore' + n, 0.02)
        c.egg((0.325 * s, 0.45, 0.004), (0.052, 0.062, 0.05), skin, 'hand' + n, 0.02)
        c.egg((0.295 * s, 0.455, 0.036), (0.02, 0.034, 0.022), skin, 'hand' + n, 0.015)
        c.rod((0.105 * s, 0.42, 0), (0.115 * s, 0.29, 0), 0.108 * min(1.15, b), 0.108, trousers, 'leg' + n, 0.03)
        c.egg((0.116 * s, 0.25, 0), (0.112, 0.018, 0.112), band, 'leg' + n, 0.004)
        c.rod((0.113 * s, 0.28, 0), (0.12 * s, 0.1, 0), 0.056 * thin, 0.047 * thin, skin, 'shin' + n, 0.02)
        # Bare feet in wooden sandals.
        c.egg((0.123 * s, 0.062, 0.04), (0.055, 0.035, 0.095), skin, 'shin' + n, 0.02)
        c.box((0.123 * s, 0.026, 0.035), (0.066, 0.012, 0.118), '#c08a55', 'shin' + n, 0.002, 0.01)
        c.rod((0.123 * s, 0.09, 0.085), (0.165 * s, 0.05, 0.02), 0.013, 0.013, band, 'shin' + n, 0.003)
        c.rod((0.123 * s, 0.09, 0.085), (0.08 * s, 0.05, 0.02), 0.013, 0.013, band, 'shin' + n, 0.003)


def face(c, skin, cheek='#f2937a', eye=0.031, w=0.21, h=0.2, nose=None, y=1.17):
    c.egg((0, y, 0), (w, h, 0.2), skin, 'head', 0.03)
    c.egg((0, y - 0.07, 0.03), (w * 0.86, h * 0.62, 0.165), skin, 'head', 0.03)
    c.egg((0, y - 0.035, 0.2), (0.026, 0.02, 0.022), nose or skin, 'head', 0.014)
    for d in (-1, 1):
        c.egg((0.082 * d, y + 0.005, 0.184), (eye, eye * 1.35, eye * 0.6), INK, 'head', 0.002)
        c.egg((0.082 * d + eye * 0.3, y + 0.022, 0.184 + eye * 0.55), (eye * 0.3, eye * 0.34, eye * 0.22), '#ffffff', 'head', 0.001)
        c.egg((0.135 * d, y - 0.055, 0.155), (0.036, 0.024, 0.018), cheek, 'head', 0.012)
        c.egg((w * 0.99 * d, y - 0.02, 0.0), (0.028, 0.045, 0.034), skin, 'head', 0.012)


def smile(c, y=1.09, wide=0.05, open_=False):
    if open_:
        c.egg((0, y, 0.188), (wide, wide * 0.62, 0.016), '#8a2f2c', 'head', 0.003)
        c.box((0, y + wide * 0.36, 0.196), (wide * 0.7, wide * 0.18, 0.008), '#ffffff', 'head', 0.002, 0.004)
        return
    p = [(math.sin(a) * wide, y - math.cos(a) * wide * 0.5 + wide * 0.3, 0.194 - abs(math.sin(a)) * 0.012) for a in (math.radians(v) for v in (-75, -45, -15, 15, 45, 75))]
    for a, b in zip(p, p[1:]):
        c.rod(a, b, 0.0075, 0.0075, '#8a3a34', 'head', 0.001)


def boy(c):
    skin = '#f6c79e'
    body(c, skin, '#2f55a4', '#ffd257', '#27427f', 0.98)
    face(c, skin, eye=0.034)
    smile(c, 1.085, 0.05, True)
    c.egg((0, 1.265, -0.035), (0.218, 0.135, 0.2), '#2b2326', 'head', 0.012)
    c.egg((0, 1.17, -0.09), (0.21, 0.16, 0.15), '#2b2326', 'head', 0.012)
    for x in (-0.13, -0.05, 0.03, 0.11):
        c.rod((x, 1.33, 0.09), (x * 1.12 + 0.012, 1.255, 0.183), 0.05, 0.016, '#2b2326', 'head', 0.012)
    for d in (-1, 1):
        c.rod((0.055 * d, 1.243, 0.196), (0.112 * d, 1.25, 0.182), 0.01, 0.008, '#2b2326', 'head', 0.002)
    # The folded towel on his head.
    c.box((0, 1.41, 0.0), (0.13, 0.028, 0.095), '#ffffff', 'head', 0.004, 0.024)
    c.box((0, 1.452, 0.004), (0.118, 0.022, 0.086), '#f4f7fb', 'head', 0.003, 0.02)
    c.box((0, 1.43, 0.0), (0.134, 0.005, 0.098), '#7fb4e6', 'head', 0.001, 0.004)


def granny(c):
    skin = '#f1c3a2'
    body(c, skin, '#8c3f78', '#ffcf7a', '#6a2c5c', 1.02, 0.92)
    face(c, skin, w=0.2, h=0.185, eye=0.024)
    smile(c, 1.085, 0.052)
    grey = '#dfe0e6'
    c.egg((0, 1.255, -0.05), (0.212, 0.135, 0.195), grey, 'head', 0.012)
    c.egg((0, 1.16, -0.1), (0.2, 0.15, 0.135), grey, 'head', 0.012)
    for d in (-1, 1):
        c.rod((0.015 * d, 1.335, 0.12), (0.16 * d, 1.25, 0.115), 0.04, 0.03, grey, 'head', 0.014)
    c.egg((0, 1.42, -0.07), (0.092, 0.08, 0.088), grey, 'head', 0.012, None, '#c3c5d0')
    c.rod((-0.13, 1.45, -0.05), (0.13, 1.4, -0.09), 0.011, 0.011, '#c9412e', 'head', 0.001)
    c.egg((-0.14, 1.453, -0.048), (0.025, 0.025, 0.025), '#ffd257', 'head', 0.002)
    for d in (-1, 1):
        for i in range(12):
            p, q = 2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12
            c.rod((0.083 * d + 0.054 * math.cos(p), 1.172 + 0.05 * math.sin(p), 0.207), (0.083 * d + 0.054 * math.cos(q), 1.172 + 0.05 * math.sin(q), 0.207), 0.0075, 0.0075, '#c98b3a', 'head', 0.001)
    c.rod((-0.03, 1.178, 0.212), (0.03, 1.178, 0.212), 0.007, 0.007, '#c98b3a', 'head', 0.001)


def stoker(c):
    skin, hair = '#e0a27a', '#2e2320'
    body(c, skin, '#c9642f', '#fff3dc', '#7a3a22', 1.32, 1.4)
    face(c, skin, w=0.215, h=0.2, eye=0.026, nose='#d98a66', cheek='#d97a58')
    c.egg((0, 1.075, 0.07), (0.205, 0.105, 0.155), hair, 'head', 0.012)
    c.egg((0, 1.02, 0.12), (0.13, 0.085, 0.09), hair, 'head', 0.02)
    c.egg((0, 1.087, 0.205), (0.052, 0.022, 0.022), '#a04a3c', 'head', 0.004)
    for d in (-1, 1):
        c.rod((0.02 * d, 1.118, 0.217), (0.1 * d, 1.1, 0.19), 0.02, 0.013, hair, 'head', 0.006)
        c.rod((0.045 * d, 1.235, 0.196), (0.128 * d, 1.246, 0.168), 0.02, 0.014, hair, 'head', 0.004)
    c.egg((0, 1.3, -0.05), (0.2, 0.1, 0.18), hair, 'head', 0.012)
    c.egg((0, 1.2, -0.11), (0.2, 0.15, 0.12), hair, 'head', 0.012)
    c.egg((0, 1.29, 0.0), (0.224, 0.036, 0.212), '#d23a34', 'head', 0.004, turn(7, 0, 0))
    c.egg((0.17, 1.31, -0.14), (0.05, 0.035, 0.035), '#d23a34', 'head', 0.01)
    c.rod((0.18, 1.31, -0.15), (0.24, 1.24, -0.2), 0.026, 0.034, '#d23a34', 'head', 0.01)


def runner(c):
    skin, hair = '#f3c09a', '#5a3524'
    body(c, skin, '#2f8f63', '#ffe08a', '#1f6a4a', 0.88, 0.94)
    face(c, skin, w=0.195, h=0.195, eye=0.032)
    smile(c, 1.085, 0.045)
    c.egg((0, 1.265, -0.04), (0.206, 0.135, 0.195), hair, 'head', 0.012)
    c.egg((0, 1.17, -0.1), (0.195, 0.15, 0.13), hair, 'head', 0.012)
    c.rod((-0.02, 1.35, 0.1), (0.16, 1.23, 0.12), 0.05, 0.028, hair, 'head', 0.014)
    c.rod((-0.02, 1.35, 0.1), (-0.15, 1.25, 0.125), 0.045, 0.026, hair, 'head', 0.014)
    for d in (-1, 1):
        c.rod((0.18 * d, 1.21, 0.05), (0.19 * d, 1.08, 0.055), 0.026, 0.012, hair, 'head', 0.008)
        c.rod((0.05 * d, 1.237 + 0.008 * d, 0.194), (0.112 * d, 1.243 + 0.016 * d, 0.176), 0.009, 0.007, hair, 'head', 0.002)
    c.egg((0, 1.35, -0.16), (0.052, 0.052, 0.04), '#ffe08a', 'head', 0.004)
    c.rod((0, 1.36, -0.2), (0, 1.25, -0.31), 0.052, 0.07, hair, 'tail', 0.02)
    c.rod((0, 1.25, -0.31), (0, 1.02, -0.33), 0.07, 0.022, hair, 'tail', 0.02)


def crest(c, who, belly):
    """What is printed on the back of the jacket, baked by itself because it is small and flat."""
    z = -0.146 * belly - 0.004
    y = 0.78
    # The collar crosses in front.
    for a, b in (((0.09, 0.925, 0.075), (0.045, 0.83, 0.138 * belly)), ((0.045, 0.83, 0.138 * belly), (-0.05, 0.66, 0.158 * belly)), ((-0.09, 0.925, 0.075), (-0.045, 0.83, 0.138 * belly)), ((-0.045, 0.83, 0.138 * belly), (-0.004, 0.755, 0.15 * belly))):
        c.rod(a, b, 0.021, 0.021, CREAM, 'chest', 0.006)
    if who == 0:
        for x, h, r in ((0, 0, 0.062), (-0.1, -0.055, 0.032), (0.1, -0.055, 0.032), (-0.085, 0.07, 0.026), (0.085, 0.07, 0.026)):
            c.egg((x, y + h, z + (abs(x) * 0.42) ** 1.6 * 2.2), (r, r, 0.013), '#ffffff', 'chest', 0.001)
    elif who == 1:
        for i in range(5):
            a = 2 * math.pi * i / 5 + math.pi / 2
            c.egg((0.05 * math.cos(a), y + 0.05 * math.sin(a), z), (0.036, 0.036, 0.014), '#fff3f6', 'chest', 0.006)
        c.egg((0, y, z - 0.01), (0.021, 0.021, 0.012), '#ffd257', 'chest', 0.001)
    elif who == 2:
        c.egg((0, y, z), (0.105, 0.105, 0.016), CREAM, 'chest', 0.001)
        c.egg((0, y - 0.018, z - 0.011), (0.052, 0.052, 0.012), '#d23a34', 'chest', 0.004)
        c.rod((0.004, y, z - 0.011), (0.012, y + 0.068, z - 0.01), 0.032, 0.005, '#d23a34', 'chest', 0.01)
    else:
        for a in (-38, 0, 38):
            r = math.radians(a)
            c.rod((0, y - 0.05, z), (0.085 * math.sin(r), y - 0.03 + 0.1 * math.cos(r), z + 0.012 * abs(math.sin(r))), 0.012, 0.028, '#fff3dc', 'chest', 0.004, None, 0.45)


TAU = 2 * math.pi
sin, cos = math.sin, math.cos
T = lambda *v: dict(turn=v)  # noqa: E731


def ease(t, a, b):
    k = min(1.0, max(0.0, (t - a) / (b - a)))
    return k * k * (3 - 2 * k)


def track(t, keys):
    """A value, or a row of values, that goes softly from key to key: [(second, value), …]."""
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            k = ease(t, a, b)
            return tuple(p + (q - p) * k for p, q in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * k
    return keys[-1][1]


def other(pose):
    """The stage shows a file's +x on the left, so the motions, written for a right-handed player, change sides here."""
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
    def ready(k=0.0, deep=1.0):
        """Knees bent, weight forward, the bat in front of the belly."""
        return {
            'hips': dict(move=(0.008 * sin(k), -0.045 * deep + 0.007 * cos(2 * k), 0), turn=(0, 0, 0.8 * sin(k))), 'chest': T(15 * deep + cos(2 * k), 0, -1.2 * sin(k)), 'head': T(-13 * deep - cos(2 * k), 0, 0.6 * sin(k)),
            'armR': T(-32 + 2 * cos(2 * k), 0, 14), 'foreR': T(-62, -18, 0), 'handR': T(0, 0, 0), 'armL': T(-26 + 2 * cos(2 * k), 0, -16), 'foreL': T(-58, 26, 0), 'handL': T(0, 0, 0),
            'legL': T(-32 * deep, 0, -9), 'legR': T(-32 * deep, 0, 9), 'shinL': T(44 * deep, 0, 3), 'shinR': T(44 * deep, 0, -3), 'tail': T(5 * cos(2 * k), 0, 6 * sin(k)),
        }
    loop(arm, 'ready', 1.9, ready)

    def run(k):
        # Quick steps to the side: apart, together, apart.
        p, o = ready(0), 0.5 + 0.5 * cos(k)
        p.update({'hips': dict(move=(0, -0.05 + 0.03 * sin(k / 2) ** 2, 0), turn=(0, 0, 0)), 'legL': T(-30 + 8 * sin(k), 0, -22 * o + 2), 'legR': T(-30 - 8 * sin(k), 0, 22 * o - 2), 'shinL': T(42 + 12 * sin(k), 0, 10 * o), 'shinR': T(42 - 12 * sin(k), 0, -10 * o), 'tail': T(12 * sin(k), 0, 10 * cos(k))})
        return p
    loop(arm, 'run', 0.36, run)

    def stroke(name, arm_, fore, hand, chest, hips, length=0.7, left=None):
        def pose(t):
            p = ready(0)
            w = 1 - ease(t, length - 0.26, length)
            b = ready(0)
            put = lambda bone, keys: p.__setitem__(bone, T(*(b[bone]['turn'][i] + (track(t, keys)[i] - b[bone]['turn'][i]) * w for i in range(3))))  # noqa: E731
            put('armR', arm_); put('foreR', fore); put('handR', hand); put('chest', chest)
            turned = p['chest']['turn']
            p['head'] = T(-turned[0] * 0.85, -turned[1] * 0.85, -turned[2] * 0.5)
            x, y = track(t, hips)
            p['hips'] = dict(move=(x * w, -0.045 + (y + 0.045) * w, 0), turn=(0, turned[1] * 0.25, 0))
            if left:
                put('armL', left)
            lean = x * 160 * w
            p['legL'] = T(-32 + lean * 0.4, 0, -12 - lean * 0.6); p['legR'] = T(-32 - lean * 0.4, 0, 12 - lean * 0.6)
            p['tail'] = T(8, 0, -turned[1] * 0.7)
            return p
        n = round(length * 30)
        moves(arm, name, [(i / 30, pose(i / 30)) for i in range(n + 1)], False)
    M = MEET
    stroke('fore', [(0, (-28, 0, 22)), (M * 0.5, (22, 0, 52)), (M, (-42, 0, 44)), (M + 0.14, (-104, 0, 4)), (0.7, (-100, 0, 0))], [(0, (-62, -18, 0)), (M * 0.5, (-44, 0, 0)), (M, (-46, -8, 0)), (M + 0.14, (-84, -40, 0)), (0.7, (-80, -40, 0))],
           [(0, (0, 0, 0)), (M * 0.5, (30, 0, 0)), (M, (0, 0, 0)), (M + 0.14, (-26, 0, 0)), (0.7, (0, 0, 0))], [(0, (15, 0, 0)), (M * 0.5, (15, 38, 4)), (M, (15, -4, 0)), (M + 0.14, (10, -34, -4)), (0.7, (12, -26, 0))], [(0, (0, -0.045)), (M * 0.5, (0.05, -0.09)), (M, (0, -0.05)), (M + 0.14, (-0.04, -0.01)), (0.7, (0, -0.045))], 0.7)
    stroke('back', [(0, (-32, 0, 12)), (M * 0.5, (-40, 0, -18)), (M, (-58, 0, 14)), (M + 0.12, (-72, 0, 48)), (0.62, (-70, 0, 46))], [(0, (-62, -18, 0)), (M * 0.5, (-70, -78, 0)), (M, (-44, -22, 0)), (M + 0.12, (-18, 0, 0)), (0.62, (-20, 0, 0))],
           [(0, (0, 0, 0)), (M * 0.5, (24, 0, 0)), (M, (0, 0, 0)), (M + 0.12, (-20, 0, 0)), (0.62, (0, 0, 0))], [(0, (15, 0, 0)), (M * 0.5, (18, -26, 0)), (M, (15, -4, 0)), (M + 0.12, (11, 14, 0)), (0.62, (12, 10, 0))], [(0, (0, -0.045)), (M * 0.5, (-0.03, -0.085)), (M, (0, -0.05)), (M + 0.12, (0.02, -0.02)), (0.62, (0, -0.045))], 0.62)
    stroke('smash', [(0, (-40, 0, 26)), (M * 0.55, (-60, 0, 118)), (M, (-122, 0, 44)), (M + 0.14, (-40, 0, -6)), (0.84, (-34, 0, 0))], [(0, (-62, -18, 0)), (M * 0.55, (-96, 0, 0)), (M, (-26, 0, 0)), (M + 0.14, (-30, -30, 0)), (0.84, (-40, -20, 0))],
           [(0, (0, 0, 0)), (M * 0.55, (-30, 0, 0)), (M, (10, 0, 0)), (M + 0.14, (40, 0, 0)), (0.84, (10, 0, 0))], [(0, (15, 0, 0)), (M * 0.55, (-10, 32, 9)), (M, (12, -8, -4)), (M + 0.14, (38, -36, -6)), (0.84, (30, -24, 0))], [(0, (0, -0.045)), (M * 0.55, (0.04, 0.03)), (M, (0, 0.09)), (M + 0.14, (-0.05, -0.05)), (0.84, (0, -0.045))], 0.84, [(0, (-26, 0, -16)), (M * 0.55, (-110, 0, -34)), (M, (-60, 0, -40)), (M + 0.14, (10, 0, -46)), (0.84, (0, 0, -30))])
    stroke('chop', [(0, (-34, 0, 20)), (M * 0.5, (-70, 0, 50)), (M, (-54, 0, 30)), (M + 0.16, (-44, 0, 8)), (0.7, (-44, 0, 8))], [(0, (-62, -18, 0)), (M * 0.5, (-92, 0, 0)), (M, (-50, -8, 0)), (M + 0.16, (-14, -10, 0)), (0.7, (-20, -10, 0))],
           [(0, (0, 0, 0)), (M * 0.5, (-34, 0, 0)), (M, (-20, 0, 0)), (M + 0.16, (-46, 0, 0)), (0.7, (-30, 0, 0))], [(0, (15, 0, 0)), (M * 0.5, (8, 22, 0)), (M, (18, 2, 0)), (M + 0.16, (28, -14, 0)), (0.7, (24, -10, 0))], [(0, (0, -0.045)), (M * 0.5, (0.02, -0.03)), (M, (0, -0.07)), (M + 0.16, (-0.02, -0.12)), (0.7, (0, -0.06))], 0.7)

    def serve(t):
        p = ready(0, 0.6)
        up = track(t, [(0, 0), (0.16, 1), (TOSS + 0.1, 0.35), (1.0, 0)])
        p['armL'] = T(-42 - 42 * up, 0, -2); p['foreL'] = T(-66 + 40 * up, 10, 0); p['head'] = T(-13 - 14 * up, 6 * up, 0)
        p['armR'] = T(*track(t, [(0, (-30, 0, 16)), (0.34, (26, 0, 46)), (TOSS, (-44, 0, 30)), (TOSS + 0.16, (-86, 0, 2)), (1.0, (-34, 0, 14))]))
        p['foreR'] = T(*track(t, [(0, (-62, -18, 0)), (0.34, (-58, 0, 0)), (TOSS, (-44, -10, 0)), (TOSS + 0.16, (-66, -34, 0)), (1.0, (-62, -18, 0))]))
        p['chest'] = T(*track(t, [(0, (10, 0, 0)), (0.34, (10, 26, 0)), (TOSS, (16, -4, 0)), (TOSS + 0.16, (16, -22, 0)), (1.0, (14, 0, 0))]))
        return p
    moves(arm, 'serve', [(i / 30, serve(i / 30)) for i in range(31)], False)

    def idle(k):
        return {
            'hips': dict(move=(0.012 * sin(k), -0.006 + 0.006 * cos(2 * k), 0), turn=(0, 0, 1.5 * sin(k))), 'chest': T(2 + 1.5 * cos(2 * k), 0, -2.5 * sin(k)), 'head': T(-3 - 2 * cos(2 * k), 6 * sin(k), 1.5 * sin(k)),
            'armL': T(5 * cos(k), 0, -8 - 2 * cos(2 * k)), 'armR': T(-5 * cos(k), 0, 10 + 2 * cos(2 * k)), 'foreL': T(-14, 0, 0), 'foreR': T(-26, 0, 0), 'handR': T(0, 0, 0), 'handL': T(0, 0, 0),
            'legL': T(-1, 0, -1.5 * sin(k)), 'legR': T(-1, 0, -1.5 * sin(k)), 'shinL': T(2, 0, 0), 'shinR': T(2, 0, 0), 'tail': T(3 * cos(2 * k), 0, 5 * sin(k)),
        }
    loop(arm, 'idle', 2.6, idle)

    def cheer(k):
        up = sin(k / 2) ** 2
        return {
            'hips': dict(move=(0, 0.15 * up - 0.05 * (1 - up), 0), turn=(0, 0, 3 * sin(k))), 'chest': T(-7 * up + 7 * (1 - up), 0, 3 * sin(k)), 'head': T(-9, 0, -5 * sin(k)),
            'armL': T(-8, 0, -(146 + 9 * sin(k))), 'armR': T(-8, 0, 146 - 9 * sin(k)), 'foreL': T(0, 0, -12 - 16 * up), 'foreR': T(0, 0, 12 + 16 * up), 'handL': T(0, 0, 0), 'handR': T(0, 0, 0),
            'legL': T(-28 * (1 - up) - 6, 0, -8 * up), 'legR': T(-28 * (1 - up) + 6 * up, 0, 8 * up), 'shinL': T(54 * (1 - up) + 16 * up, 0, 0), 'shinR': T(54 * (1 - up) + 26 * up, 0, 0), 'tail': T(20 * cos(k), 0, 0),
        }
    loop(arm, 'cheer', 0.86, cheer)

    def clap(k):
        o, p = 0.5 + 0.5 * cos(2 * k), idle(k)
        p.update({'armL': T(-46, 0, 4), 'armR': T(-46, 0, -4), 'foreL': T(-44, 34 - 24 * o, 0), 'foreR': T(-44, -34 + 24 * o, 0), 'head': T(-6, 0, 4 * sin(k))})
        return p
    loop(arm, 'clap', 1.0, clap, 16)

    def glad(t):
        k, w, p = ease(t, 0.05, 0.25), 1 - ease(t, 0.9, 1.2), ready(0)
        pull = track(t, [(0, 0), (0.2, 1), (0.36, 0.4), (0.9, 0.4), (1.2, 0)])
        p.update({'armL': T(-26 - 110 * pull * w, 0, -12), 'foreL': T(-58 - 34 * k * w, 10, 0), 'chest': T(15 - 14 * k * w, -8 * k * w, 0), 'head': T(-13 - 4 * k * w, 8 * k * w, 0), 'hips': dict(move=(0, -0.045 + 0.05 * sin(math.pi * min(1, t / 0.4)) * w, 0), turn=(0, 0, 0))})
        return p
    moves(arm, 'glad', [(i / 12, glad(i / 12)) for i in range(16)], False)

    def sad(t):
        k, p = ease(t, 0, 0.35) * (1 - ease(t, 1.0, 1.3)), ready(0)
        p.update({'chest': T(15 + 14 * k, 0, 0), 'head': T(-13 + 30 * k, 15 * sin(t * 6) * k, 0), 'armL': T(-26 + 20 * k, 0, -12), 'armR': T(-32 + 24 * k, 0, 12), 'foreL': T(-58 + 44 * k, 26 - 20 * k, 0), 'foreR': T(-62 + 46 * k, -18 + 14 * k, 0), 'tail': T(-16 * k, 0, 0)})
        return p
    moves(arm, 'sad', [(i / 12, sad(i / 12)) for i in range(17)], False)


def smooth(ob, c):
    """Light falls as on the clay itself, not as on the few faces that are left of it."""
    p = sculpt.from_blender(np.array([v.co[:] for v in ob.data.vertices]))
    ob.data.normals_split_custom_set_from_vertices(sculpt.to_blender(c.slope(p)).tolist())
    return ob


ALL = {'man0': (boy, 0.98), 'man1': (granny, 1.02), 'man2': (stoker, 1.32), 'man3': (runner, 0.88)}
if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    look = args[args.index('--look') + 1] if '--look' in args else None
    for i, name in enumerate(ALL):
        if [a for a in args if a in ALL] and name not in args:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sculpt.MATERIALS.clear()
        clay, print_ = Clay(), Clay()
        make, belly = ALL[name]
        make(clay)
        crest(print_, i, belly)
        rig = skeleton(name, BONES)
        parts = [smooth(bake(clay, 'soft', 0.0115, 5200, noise=0.012, shade=0.7, crisp=True, fine=('head',), care=0.3), clay), smooth(bake(print_, 'crest', 0.005, 1300, noise=0, shade=0, crisp=True), print_)]
        with bpy.context.temp_override(active_object=parts[0], object=parts[0], selected_objects=parts, selected_editable_objects=parts):
            bpy.ops.object.join()
        dress(rig, parts[:1])
        motions(rig)
        path = os.path.join(here, '..', 'assets', name + '.glb')
        save(path)
        print('MADE', name, os.path.getsize(path) // 1024, 'KB', count(parts[:1]), 'faces')
        if look:
            poses = [('ready', 0, 180), ('fore', 0.12, 150), ('fore', 0.24, 150), ('fore', 0.38, 150), ('back', 0.12, 150), ('back', 0.24, 150), ('back', 0.36, 150), ('smash', 0.13, 150), ('smash', 0.24, 150), ('smash', 0.38, 150), ('chop', 0.12, 90), ('chop', 0.24, 90), ('serve', 0.3, 150), ('serve', 0.55, 150), ('cheer', 0.4, 20), ('run', 0, 20)]
            picture(os.path.join(look, name + '.png'), rig, poses, (0, 90, 180), 2.1, 0.8, 260, 0, 2.2)
