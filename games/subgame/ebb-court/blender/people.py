"""The six players: running shorts, sleeveless shirts, bare feet.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P people.py -- [name ...] [--look folder]

Writes assets/man0.glb … man5.glb, about 1.75 m tall, looking along +z. Clips that repeat: ready, run, idle, cheer, clap.
Once: pass, set (hands meet the ball after 0.2 s), spike (0.31 s), serve (0.62 s), block, dive (0.2 s), glad, sad.
The leap itself, up and down, is added by the game.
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
INK = '#2a2226'
SIDES = (('L', -1), ('R', 1))
BONES = {
    'hips': (None, (0, 0.78, 0), (0, 0.92, 0)), 'chest': ('hips', (0, 0.92, 0), (0, 1.3, 0)), 'head': ('chest', (0, 1.33, 0), (0, 1.7, 0)),
    'tail': ('head', (0, 1.62, -0.17), (0, 1.4, -0.3)),
}
for n, s in SIDES:
    BONES['arm' + n] = ('chest', (0.2 * s, 1.24, 0), (0.25 * s, 0.98, 0))
    BONES['fore' + n] = ('arm' + n, (0.25 * s, 0.98, 0), (0.28 * s, 0.73, 0))
    BONES['hand' + n] = ('fore' + n, (0.285 * s, 0.71, 0), (0.295 * s, 0.6, 0))
    BONES['leg' + n] = ('hips', (0.105 * s, 0.76, 0), (0.112 * s, 0.42, 0))
    BONES['shin' + n] = ('leg' + n, (0.112 * s, 0.42, 0), (0.115 * s, 0.07, 0))


def body(c, skin, shirt, trim, shorts, belly=1.0, limb=1.0, sleeves=False):
    b = belly
    c.egg((0, 1.13, 0), (0.19 * b, 0.2, 0.135 * b), shirt, 'chest', 0.05)
    c.egg((0, 0.95, 0.004), (0.17 * b, 0.13, 0.13 * b), shirt, 'chest', 0.05)
    c.egg((0, 1.275, -0.005), (0.1, 0.03, 0.085), trim, 'chest', 0.006)
    c.egg((0, 0.875, 0), (0.176 * b, 0.028, 0.137 * b), trim, 'chest', 0.004)
    c.egg((0, 0.79, 0), (0.175 * b, 0.1, 0.14 * b), shorts, 'hips', 0.03)
    c.rod((0, 1.26, 0), (0, 1.38, 0), 0.058, 0.056, skin, 'head', 0.02)
    # A broad stripe across the chest and back, so that friend and foe differ also from behind.
    c.egg((0, 1.07, 0.0), (0.203 * b, 0.035, 0.148 * b), trim, 'chest', 0.004)
    for n, s in SIDES:
        c.egg((0.195 * s * min(1.12, b), 1.225, 0), (0.068 * limb, 0.066, 0.066 * limb), shirt if sleeves else skin, 'arm' + n, 0.03)
        c.rod((0.2 * s * min(1.1, b), 1.22, 0), (0.25 * s, 0.98, 0), 0.053 * limb, 0.047 * limb, skin, 'arm' + n, 0.02)
        if sleeves:
            c.rod((0.2 * s, 1.21, 0), (0.228 * s, 1.09, 0), 0.066 * limb, 0.076 * limb, shirt, 'arm' + n, 0.02)
        c.rod((0.25 * s, 0.98, 0), (0.28 * s, 0.75, 0), 0.049 * limb, 0.038 * limb, skin, 'fore' + n, 0.02)
        c.egg((0.279 * s, 0.775, 0), (0.05, 0.026, 0.05), trim, 'fore' + n, 0.003)
        c.egg((0.288 * s, 0.665, 0.004), (0.046, 0.072, 0.03), skin, 'hand' + n, 0.02)
        c.egg((0.262 * s, 0.69, 0.034), (0.019, 0.036, 0.02), skin, 'hand' + n, 0.014)
        c.rod((0.1 * s, 0.74, 0), (0.111 * s, 0.56, 0), 0.094 * min(1.15, b), 0.094, shorts, 'leg' + n, 0.03)
        c.egg((0.112 * s, 0.525, 0), (0.1, 0.016, 0.1), trim, 'leg' + n, 0.004)
        c.rod((0.109 * s, 0.6, 0), (0.112 * s, 0.42, 0), 0.066 * limb, 0.055 * limb, skin, 'leg' + n, 0.02)
        c.rod((0.112 * s, 0.42, 0), (0.115 * s, 0.1, 0), 0.056 * limb, 0.04 * limb, skin, 'shin' + n, 0.02)
        c.egg((0.112 * s, 0.31, -0.012), (0.056 * limb, 0.09, 0.056 * limb), skin, 'shin' + n, 0.03)
        c.egg((0.118 * s, 0.045, 0.05), (0.052, 0.042, 0.112), skin, 'shin' + n, 0.02)


def face(c, skin, y=1.53, w=0.185, h=0.19, eye=0.028, cheek='#ee8a72'):
    c.egg((0, y, 0), (w, h, 0.18), skin, 'head', 0.03)
    c.egg((0, y - 0.075, 0.03), (w * 0.82, h * 0.6, 0.142), skin, 'head', 0.03)
    c.egg((0, y - 0.035, 0.18), (0.024, 0.022, 0.024), skin, 'head', 0.014)
    for d in (-1, 1):
        c.egg((0.073 * d, y + 0.005, 0.166), (eye, eye * 1.4, eye * 0.6), INK, 'head', 0.002)
        c.egg((0.073 * d + eye * 0.3, y + 0.02, 0.166 + eye * 0.55), (eye * 0.32, eye * 0.36, eye * 0.22), '#ffffff', 'head', 0.001)
        c.egg((0.117 * d, y - 0.058, 0.137), (0.03, 0.02, 0.016), cheek, 'head', 0.012)
        c.egg((w * 0.99 * d, y - 0.02, 0.0), (0.026, 0.042, 0.032), skin, 'head', 0.012)


def smile(c, y=1.44, wide=0.045, open_=False):
    if open_:
        c.egg((0, y, 0.166), (wide, wide * 0.6, 0.016), '#8a2f2c', 'head', 0.003)
        c.box((0, y + wide * 0.34, 0.175), (wide * 0.7, wide * 0.18, 0.008), '#ffffff', 'head', 0.002, 0.004)
        return
    p = [(math.sin(a) * wide, y - math.cos(a) * wide * 0.5 + wide * 0.3, 0.173 - abs(math.sin(a)) * 0.012) for a in (math.radians(v) for v in (-75, -45, -15, 15, 45, 75))]
    for a, b in zip(p, p[1:]):
        c.rod(a, b, 0.0075, 0.0075, '#8a3a34', 'head', 0.001)


def cap(c, hair, low=0.0):
    c.egg((0, 1.615, -0.035), (0.193, 0.125, 0.182), hair, 'head', 0.012)
    c.egg((0, 1.52 - low, -0.085), (0.186, 0.15 + low, 0.135), hair, 'head', 0.012)


def brows(c, hair, lift=0.0):
    for d in (-1, 1):
        c.rod((0.045 * d, 1.592 + lift, 0.176), (0.1 * d, 1.598 + lift, 0.16), 0.009, 0.007, hair, 'head', 0.002)


def moa(c):
    skin, hair = '#a86a45', '#33201c'
    body(c, skin, '#ffffff', '#ff6b4a', '#24606e')
    face(c, skin, cheek='#c4614a'); smile(c, open_=True); cap(c, hair); brows(c, hair)
    for i in range(7):
        a = math.radians(-66 + 22 * i)
        c.egg((0.15 * math.sin(a), 1.67 + 0.045 * math.cos(a), 0.075 * math.cos(a)), (0.058, 0.055, 0.06), hair, 'head', 0.008)
    c.egg((0, 1.7, -0.13), (0.09, 0.085, 0.09), hair, 'head', 0.012)
    c.egg((0.15, 1.655, 0.09), (0.045, 0.045, 0.02), '#ffd24a', 'head', 0.003, turn(0, 40, 0))
    c.egg((0.156, 1.657, 0.106), (0.017, 0.017, 0.012), '#ff6b4a', 'head', 0.002, turn(0, 40, 0))


def tamsin(c):
    skin, hair = '#f3c4a0', '#d9622b'
    body(c, skin, '#ffffff', '#ff6b4a', '#24606e', 0.93, 0.93)
    face(c, skin, eye=0.03); smile(c); cap(c, hair); brows(c, hair)
    c.rod((0.02, 1.715, 0.08), (0.14, 1.6, 0.12), 0.045, 0.026, hair, 'head', 0.014)
    c.rod((0.02, 1.715, 0.08), (-0.13, 1.615, 0.125), 0.045, 0.026, hair, 'head', 0.014)
    c.egg((0, 1.69, -0.17), (0.045, 0.045, 0.035), '#ffffff', 'head', 0.004)
    c.rod((0, 1.69, -0.2), (0, 1.56, -0.3), 0.047, 0.062, hair, 'tail', 0.02)
    c.rod((0, 1.56, -0.3), (0, 1.33, -0.32), 0.062, 0.02, hair, 'tail', 0.02)
    for x, y in ((-0.05, 1.487), (0.05, 1.487), (-0.075, 1.475), (0.075, 1.475), (0.0, 1.507)):
        c.egg((x, y, 0.172 - abs(x) * 0.2), (0.0065, 0.0065, 0.006), '#c97a52', 'head', 0.001)


def bruno(c):
    skin, hair = '#e2a781', '#3b2a24'
    body(c, skin, '#ffffff', '#ff6b4a', '#24606e', 1.09, 1.22)
    face(c, skin, w=0.19, eye=0.024, cheek='#d97a58')
    c.egg((0, 1.445, 0.06), (0.175, 0.09, 0.13), hair, 'head', 0.012)
    c.egg((0, 1.462, 0.187), (0.045, 0.018, 0.018), '#a04a3c', 'head', 0.004)
    for d in (-1, 1):
        c.rod((0.016 * d, 1.488, 0.196), (0.085 * d, 1.474, 0.172), 0.016, 0.011, hair, 'head', 0.005)
    brows(c, hair)
    c.egg((0, 1.63, -0.045), (0.19, 0.105, 0.175), hair, 'head', 0.012); c.egg((0, 1.54, -0.1), (0.185, 0.13, 0.115), hair, 'head', 0.012)
    c.egg((0, 1.632, 0.0), (0.2, 0.03, 0.193), '#ff6b4a', 'head', 0.004, turn(7, 0, 0))


def sora(c):
    skin, hair = '#f0c098', '#25262e'
    body(c, skin, '#ffffff', '#ff6b4a', '#24606e', 0.96, 0.98)
    face(c, skin, eye=0.029); smile(c, open_=True); cap(c, hair); brows(c, hair)
    for x, z, h in ((-0.12, 0.09, 0.0), (-0.055, 0.115, 0.02), (0.02, 0.12, 0.03), (0.09, 0.1, 0.01)):
        c.rod((x, 1.69 + h, z - 0.03), (x * 1.2 + 0.03, 1.735 + h, z + 0.05), 0.05, 0.014, hair, 'head', 0.012)
    for x, z in ((-0.08, -0.08), (0.05, -0.1), (0.0, 0.0)):
        c.rod((x, 1.7, z), (x * 1.3, 1.79, z - 0.06), 0.05, 0.012, hair, 'head', 0.012)


def ines(c):
    skin, hair = '#7b4a33', '#1f1a1c'
    body(c, skin, '#ffffff', '#ff6b4a', '#24606e', 0.98, 1.0)
    face(c, skin, cheek='#9a4c3a', eye=0.028); smile(c); cap(c, hair); brows(c, hair)
    # Many small plaits, bound behind.
    for i in range(6):
        x = -0.125 + 0.05 * i
        c.rod((x, 1.68 - abs(x) * 0.35, 0.12 - abs(x) * 0.3), (x * 0.7, 1.72, -0.06), 0.024, 0.026, hair, 'head', 0.006)
    c.egg((0, 1.66, -0.18), (0.055, 0.045, 0.035), '#5ad0c0', 'head', 0.004)
    for x in (-0.05, 0.0, 0.05):
        c.rod((x * 0.5, 1.64, -0.21), (x * 1.6, 1.3, -0.27), 0.026, 0.02, hair, 'tail', 0.004)
        c.egg((x * 1.6, 1.29, -0.27), (0.024, 0.028, 0.024), '#ffd24a', 'tail', 0.002)


def okke(c):
    skin, hair = '#f0bd9c', '#e9ddb8'
    body(c, skin, '#ffffff', '#ff6b4a', '#24606e', 1.05, 1.08)
    face(c, skin, w=0.18, eye=0.024, cheek='#e58168'); smile(c, 1.445, 0.05)
    cap(c, hair)
    c.egg((0, 1.462, 0.182), (0.062, 0.014, 0.014), hair, 'head', 0.006)
    brows(c, '#c9b98c')
    # A sun visor.
    c.egg((0, 1.625, 0.0), (0.2, 0.032, 0.193), '#2f8fc4', 'head', 0.004)
    c.egg((0, 1.615, 0.17), (0.145, 0.014, 0.13), '#2f8fc4', 'head', 0.004, turn(10, 0, 0), '#1f6f9e')


TAU = 2 * math.pi
sin, cos = math.sin, math.cos
T = lambda *v: dict(turn=v)  # noqa: E731


def ease(t, a, b):
    k = min(1.0, max(0.0, (t - a) / (b - a)))
    return k * k * (3 - 2 * k)


def track(t, keys):
    """A row of values that goes softly from key to key: [(second, value), …]."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            k = ease(t, a, b)
            return tuple(p + (q - p) * k for p, q in zip(x, y))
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
    def ready(k=0.0):
        """Low, weight forward, forearms open before the knees."""
        return {
            'hips': dict(move=(0, -0.13 + 0.008 * cos(2 * k), -0.04), turn=(14, 0, 0)), 'chest': T(20 + cos(2 * k), 0, -sin(k)), 'head': T(-32 - cos(2 * k), 0, 0),
            'armL': T(-52, 0, -14), 'armR': T(-52, 0, 14), 'foreL': T(-28, 14, 0), 'foreR': T(-28, -14, 0), 'handL': T(0, 0, 0), 'handR': T(0, 0, 0),
            'legL': T(-62, 0, -13), 'legR': T(-62, 0, 13), 'shinL': T(76, 0, 4), 'shinR': T(76, 0, -4), 'tail': T(6 * cos(2 * k), 0, 4 * sin(k)),
        }
    loop(arm, 'ready', 1.6, ready)

    def run(k):
        a = sin(k)
        return {
            'hips': dict(move=(0, -0.05 + 0.05 * cos(k) ** 2, 0), turn=(8, 8 * a, 0)), 'chest': T(12, -16 * a, 0), 'head': T(-16, 8 * a, 0),
            'armL': T(50 * a - 8, 0, -12), 'armR': T(-50 * a - 8, 0, 12), 'foreL': T(-74 - 14 * a, 0, 0), 'foreR': T(-74 + 14 * a, 0, 0), 'handL': T(0, 0, 0), 'handR': T(0, 0, 0),
            'legL': T(-50 * a - 14, 0, 0), 'legR': T(50 * a - 14, 0, 0), 'shinL': T(38 + 44 * cos(k) * -1 if cos(k) < 0 else 38 - 26 * cos(k), 0, 0), 'shinR': T(38 + 44 * cos(k) if cos(k) > 0 else 38 + 26 * cos(k), 0, 0),
            'tail': T(18 + 8 * cos(2 * k), 0, 8 * a),
        }
    loop(arm, 'run', 0.52, run, 16)

    def idle(k):
        return {
            'hips': dict(move=(0.012 * sin(k), -0.004, 0), turn=(0, 0, 1.2 * sin(k))), 'chest': T(3 + 1.5 * cos(2 * k), 0, -2 * sin(k)), 'head': T(-4 - 1.5 * cos(2 * k), 7 * sin(k), 0),
            'armL': T(4 * cos(k), 0, -9), 'armR': T(-4 * cos(k), 0, 9), 'foreL': T(-16, 0, 0), 'foreR': T(-16, 0, 0), 'handL': T(0, 0, 0), 'handR': T(0, 0, 0),
            'legL': T(-3, 0, -3), 'legR': T(-3, 0, 3), 'shinL': T(5, 0, 0), 'shinR': T(5, 0, 0), 'tail': T(3 * cos(2 * k), 0, 5 * sin(k)),
        }
    loop(arm, 'idle', 2.6, idle)

    def act(name, length, keys, rest=ready, back=0.22):
        """keys: bone -> [(second, turn)], 'move' for the hips. Begins and ends in `rest`."""
        def pose(t):
            p, w = rest(0), 1 - ease(t, length - back, length)
            for bone, ks in keys.items():
                if bone == 'move':
                    b = p['hips']['move']; v = track(t, [(0, b)] + ks); p['hips'] = dict(p['hips'], move=tuple(b[i] + (v[i] - b[i]) * w for i in range(3)))
                    continue
                b = p[bone]['turn']; v = track(t, [(0, b)] + ks); q = tuple(b[i] + (v[i] - b[i]) * w for i in range(3))
                p[bone] = dict(p[bone], turn=q)
            return p
        n = round(length * 30)
        moves(arm, name, [(i / 30, pose(i / 30)) for i in range(n + 1)], False)

    def both(rx, out=0.0, turn_=0.0):
        return lambda t: {'L': (t, (rx, turn_, -out)), 'R': (t, (rx, -turn_, out))}

    def pair(bone, *ks):
        """The same movement for left and right: (second, rx, inwards)."""
        return {bone + 'L': [(t, (rx, 0, z)) for t, rx, z in ks], bone + 'R': [(t, (rx, 0, -z)) for t, rx, z in ks]}

    # Straight arms, wrists together, and a push out of the knees.
    act('pass', 0.62, {**pair('arm', (0.1, -44, 15), (0.2, -66, 16), (0.34, -84, 16)), **pair('fore', (0.1, -4, 9), (0.2, 0, 9), (0.34, -2, 9)), **pair('leg', (0.1, -74, -12), (0.2, -44, -12), (0.34, -30, -12)), **pair('shin', (0.1, 92, 4), (0.2, 56, 4), (0.34, 38, 4)),
                       'chest': [(0.1, (24, 0, 0)), (0.2, (14, 0, 0)), (0.34, (6, 0, 0))], 'head': [(0.1, (-30, 0, 0)), (0.2, (-32, 0, 0)), (0.34, (-34, 0, 0))], 'move': [(0.1, (0, -0.19, -0.04)), (0.2, (0, -0.07, 0)), (0.34, (0, -0.02, 0.02))]})
    act('set', 0.62, {**pair('arm', (0.1, -138, -10), (0.2, -158, -4), (0.34, -172, -2)), **pair('fore', (0.1, -72, 6), (0.2, -36, 4), (0.34, -4, 0)), **pair('hand', (0.1, 38, 0), (0.2, 30, 0), (0.34, -14, 0)), **pair('leg', (0.1, -50, -8), (0.2, -24, -8), (0.34, -4, -6)), **pair('shin', (0.1, 66, 3), (0.2, 32, 3), (0.34, 6, 2)),
                      'chest': [(0.1, (2, 0, 0)), (0.34, (-4, 0, 0))], 'hips': [(0.1, (4, 0, 0)), (0.34, (0, 0, 0))], 'head': [(0.1, (-34, 0, 0)), (0.34, (-34, 0, 0))], 'move': [(0.1, (0, -0.1, 0)), (0.2, (0, -0.03, 0)), (0.34, (0, 0.03, 0))]})
    act('spike', 0.85, {
        'armR': [(0.09, (40, 0, 14)), (0.2, (-140, 0, 40)), (0.31, (-168, 0, 8)), (0.42, (-60, 0, -14)), (0.6, (-24, 0, -8))], 'foreR': [(0.09, (-10, 0, 0)), (0.2, (-104, 0, 0)), (0.31, (-14, 0, 0)), (0.42, (-18, 0, 0)), (0.6, (-24, 0, 0))], 'handR': [(0.2, (-14, 0, 0)), (0.31, (4, 0, 0)), (0.42, (40, 0, 0)), (0.6, (0, 0, 0))],
        'armL': [(0.09, (40, 0, -14)), (0.2, (-150, 0, -12)), (0.31, (-86, 0, -18)), (0.42, (-30, 0, -26)), (0.6, (-20, 0, -26))], 'foreL': [(0.09, (-10, 0, 0)), (0.2, (-10, 0, 0)), (0.31, (-46, 0, 0)), (0.42, (-60, 0, 0)), (0.6, (-40, 0, 0))],
        'chest': [(0.09, (28, 0, 0)), (0.2, (-18, 26, 0)), (0.31, (2, -8, 0)), (0.42, (34, -24, 0)), (0.6, (24, -12, 0))], 'head': [(0.09, (-34, 0, 0)), (0.2, (-20, -18, 0)), (0.31, (-16, 4, 0)), (0.42, (-30, 14, 0)), (0.6, (-24, 6, 0))], 'hips': [(0.09, (16, 0, 0)), (0.2, (-4, 10, 0)), (0.31, (4, 0, 0)), (0.42, (12, -6, 0)), (0.6, (10, 0, 0))],
        **{'leg' + n: [(0.09, (-60, 0, 4 * s)), (0.2, (22 - 6 * s, 0, 4 * s)), (0.31, (4, 0, 4 * s)), (0.42, (-34, 0, 4 * s)), (0.6, (-50, 0, 6 * s))] for n, s in SIDES}, **{'shin' + n: [(0.09, (74, 0, 0)), (0.2, (72 + 10 * s, 0, 0)), (0.31, (38, 0, 0)), (0.42, (26, 0, 0)), (0.6, (66, 0, 0))] for n, s in SIDES},
        'move': [(0.09, (0, -0.14, -0.03)), (0.2, (0, 0.0, 0)), (0.42, (0, 0, 0)), (0.6, (0, -0.1, 0))], 'tail': [(0.2, (34, 0, 0)), (0.42, (-20, 0, 0)), (0.6, (12, 0, 0))]}, back=0.22)
    act('block', 0.7, {**pair('arm', (0.1, -120, -2), (0.2, -168, 2), (0.42, -164, 2), (0.56, -90, -6)), **pair('fore', (0.1, -50, 0), (0.2, -4, 0), (0.42, -4, 0), (0.56, -50, 0)), **pair('hand', (0.2, 14, 0), (0.42, 18, 0), (0.56, 0, 0)), **pair('leg', (0.1, -30, -4), (0.2, 6, -4), (0.42, -10, -4), (0.56, -50, -8)), **pair('shin', (0.1, 40, 0), (0.2, 14, 0), (0.42, 20, 0), (0.56, 66, 0)),
                       'chest': [(0.1, (6, 0, 0)), (0.2, (4, 0, 0)), (0.42, (8, 0, 0))], 'hips': [(0.1, (4, 0, 0)), (0.2, (0, 0, 0)), (0.42, (0, 0, 0))], 'head': [(0.2, (-12, 0, 0)), (0.42, (-12, 0, 0))], 'move': [(0.1, (0, -0.05, 0)), (0.2, (0, 0, 0)), (0.42, (0, 0, 0)), (0.56, (0, -0.1, 0))]}, back=0.14)
    # Flat over the sand, one long reach, and up again.
    act('dive', 1.0, {**pair('arm', (0.12, -120, 6), (0.2, -146, 10), (0.4, -150, 4), (0.7, -80, -8)), **pair('fore', (0.12, -8, 4), (0.4, -6, 0), (0.7, -60, 0)), 'hips': [(0.12, (62, 0, 0)), (0.2, (78, 0, 0)), (0.42, (84, 0, 0)), (0.72, (34, 0, 0))], 'chest': [(0.12, (0, 0, 0)), (0.42, (-10, 0, 0)), (0.72, (20, 0, 0))], 'head': [(0.12, (-46, 0, 0)), (0.42, (-50, 0, 0)), (0.72, (-34, 0, 0))],
                      'move': [(0.12, (0, -0.36, 0.1)), (0.2, (0, -0.52, 0.2)), (0.42, (0, -0.62, 0.25)), (0.72, (0, -0.32, 0.05))], 'legL': [(0.12, (-20, 0, -4)), (0.2, (8, 0, -8)), (0.42, (4, 0, -8)), (0.72, (-96, 0, -8))], 'legR': [(0.12, (10, 0, 4)), (0.2, (14, 0, 8)), (0.42, (6, 0, 8)), (0.72, (-40, 0, 8))],
                      'shinL': [(0.12, (30, 0, 0)), (0.2, (16, 0, 0)), (0.42, (10, 0, 0)), (0.72, (96, 0, 0))], 'shinR': [(0.12, (40, 0, 0)), (0.2, (30, 0, 0)), (0.42, (14, 0, 0)), (0.72, (100, 0, 0))]}, back=0.28)

    stand = lambda k: idle(0)  # noqa: E731
    act('serve', 1.15, {
        'armL': [(0.0, (-62, 0, 8)), (0.18, (-150, 0, 2)), (0.42, (-140, 0, -4)), (0.62, (-70, 0, -14)), (0.8, (-14, 0, -14))], 'foreL': [(0.0, (-24, 0, 0)), (0.18, (-6, 0, 0)), (0.62, (-46, 0, 0)), (0.8, (-30, 0, 0))],
        'armR': [(0.2, (-60, 0, 30)), (0.44, (-134, 0, 40)), (0.62, (-168, 0, 6)), (0.76, (-54, 0, -12)), (0.9, (-16, 0, 0))], 'foreR': [(0.2, (-90, 0, 0)), (0.44, (-104, 0, 0)), (0.62, (-10, 0, 0)), (0.76, (-20, 0, 0)), (0.9, (-20, 0, 0))],
        'chest': [(0.2, (-4, 14, 0)), (0.44, (-14, 24, 0)), (0.62, (4, -6, 0)), (0.76, (26, -22, 0)), (0.9, (12, -6, 0))], 'head': [(0.2, (-24, -10, 0)), (0.44, (-26, -18, 0)), (0.62, (-14, 4, 0)), (0.76, (-24, 12, 0)), (0.9, (-14, 4, 0))], 'move': [(0.3, (0, -0.02, -0.06)), (0.62, (0, 0.02, 0.05)), (0.8, (0, -0.03, 0.08))],
        'legL': [(0.3, (-16, 0, -3)), (0.62, (-16, 0, -3)), (0.8, (-24, 0, -3))], 'legR': [(0.3, (8, 0, 3)), (0.62, (16, 0, 3)), (0.8, (4, 0, 3))], 'shinL': [(0.3, (20, 0, 0)), (0.62, (10, 0, 0)), (0.8, (26, 0, 0))], 'shinR': [(0.3, (10, 0, 0)), (0.62, (18, 0, 0)), (0.8, (30, 0, 0))]}, stand, 0.25)

    def cheer(k):
        up = sin(k / 2) ** 2
        return {
            'hips': dict(move=(0, 0.2 * up - 0.08 * (1 - up), 0), turn=(0, 0, 2 * sin(k))), 'chest': T(-7 * up + 7 * (1 - up), 0, 0), 'head': T(-10, 0, -4 * sin(k)),
            'armL': T(-8, 0, -(150 + 8 * sin(k))), 'armR': T(-8, 0, 150 - 8 * sin(k)), 'foreL': T(0, 0, -12 * up), 'foreR': T(0, 0, 12 * up), 'handL': T(0, 0, 0), 'handR': T(0, 0, 0),
            'legL': T(-34 * (1 - up) - 6, 0, -8 * up), 'legR': T(-34 * (1 - up) + 6 * up, 0, 8 * up), 'shinL': T(62 * (1 - up) + 16 * up, 0, 0), 'shinR': T(62 * (1 - up) + 26 * up, 0, 0), 'tail': T(20 * cos(k), 0, 0),
        }
    loop(arm, 'cheer', 0.9, cheer)

    def clap(k):
        o, p = 0.5 + 0.5 * cos(2 * k), idle(k)
        p.update({'armL': T(-46, 0, 6), 'armR': T(-46, 0, -6), 'foreL': T(-44, 30 - 22 * o, 0), 'foreR': T(-44, -30 + 22 * o, 0), 'head': T(-6, 0, 3 * sin(k))})
        return p
    loop(arm, 'clap', 1.0, clap, 16)
    act('glad', 1.3, {'armR': [(0.18, (-166, 0, 10)), (0.34, (-110, 0, 16)), (0.8, (-110, 0, 16))], 'foreR': [(0.18, (-10, 0, 0)), (0.34, (-112, 0, 0)), (0.8, (-112, 0, 0))], 'chest': [(0.2, (-10, 0, 0)), (0.8, (0, 0, 0))], 'head': [(0.2, (-18, 0, 0)), (0.8, (-8, 8, 0))], 'move': [(0.18, (0, 0.14, 0)), (0.34, (0, -0.04, 0)), (0.8, (0, 0, 0))]}, stand, 0.3)
    act('sad', 1.5, {'chest': [(0.35, (26, 0, 0)), (1.0, (26, 0, 0))], 'head': [(0.35, (22, 0, 0)), (0.6, (22, 12, 0)), (0.85, (22, -12, 0)), (1.0, (18, 0, 0))], **pair('arm', (0.35, -26, 0), (1.0, -26, 0)), **pair('fore', (0.35, -8, 0), (1.0, -8, 0)), 'move': [(0.35, (0, -0.05, 0)), (1.0, (0, -0.05, 0))], **pair('leg', (0.35, -20, -4), (1.0, -20, -4)), **pair('shin', (0.35, 32, 0), (1.0, 32, 0))}, stand, 0.35)


def smooth(ob, c):
    """Light falls as on the clay itself, not as on the few faces that are left of it."""
    p = sculpt.from_blender(np.array([v.co[:] for v in ob.data.vertices]))
    ob.data.normals_split_custom_set_from_vertices(sculpt.to_blender(c.slope(p)).tolist())
    return ob


ALL = {'man0': moa, 'man1': tamsin, 'man2': bruno, 'man3': sora, 'man4': ines, 'man5': okke}
# Each player exists in the colours of both teams: coral, or blue with yellow.
TEAMS = {'a': {'#ffffff': '#ff6340', '#ff6b4a': '#fff3dc', '#24606e': '#8c2c3c'}, 'b': {'#ffffff': '#2b4fc7', '#ff6b4a': '#ffe04a', '#24606e': '#1c2f78'}}


class Dyed(Clay):
    """Clay that takes the colours of a team in place of the three plain ones."""

    def __init__(self, dye):
        super().__init__()
        self.dye = dye

    def _add(self, fn, color, *rest, **more):
        return super()._add(fn, self.dye.get(color, color), *rest, **more)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    look = args[args.index('--look') + 1] if '--look' in args else None
    for name, make in ALL.items():
        for team, dye in TEAMS.items():
            file = name + team
            if [a for a in args if a[:3] == 'man'] and file not in args and name not in args:
                continue
            bpy.ops.wm.read_factory_settings(use_empty=True)
            sculpt.MATERIALS.clear()
            clay = Dyed(dye)
            make(clay)
            rig = skeleton(file, BONES)
            parts = [smooth(bake(clay, 'soft', 0.0125, 5600, noise=0.012, shade=0.6, crisp=True, fine=('head',), care=0.3), clay)]
            dress(rig, parts)
            motions(rig)
            path = os.path.join(here, '..', 'assets', file + '.glb')
            save(path)
            print('MADE', file, os.path.getsize(path) // 1024, 'KB', count(parts), 'faces')
            if look:
                poses = [('ready', 0, 140), ('run', 0.13, 100), ('run', 0.26, 100), ('pass', 0.1, 120), ('pass', 0.2, 120), ('pass', 0.34, 120), ('set', 0.1, 120), ('set', 0.2, 120), ('set', 0.34, 120), ('spike', 0.09, 120), ('spike', 0.2, 120), ('spike', 0.31, 120), ('spike', 0.42, 120), ('block', 0.2, 120), ('dive', 0.2, 100), ('dive', 0.42, 100), ('dive', 0.72, 100), ('serve', 0.2, 120), ('serve', 0.44, 120), ('serve', 0.62, 120), ('cheer', 0.45, 160), ('glad', 0.2, 160), ('sad', 0.5, 160)]
                picture(os.path.join(look, file + '.png'), rig, poses, (0, 90, 180), 2.6, 1.0, 240, 0, 1.6)
