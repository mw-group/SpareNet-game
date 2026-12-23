"""The eight riders on their motorbikes, and the wheels.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P bikes.py -- [names] [--look folder]

Writes ../assets/rider-<name>.glb, wheel.glb and spin.glb (the same wheel when it turns too fast to see its spokes).
The bike and its rider hang on bones: frame and fork for the bike, hips to hands for the rider. Hands and feet are put where
they belong by inverse(), so they stay on the grips and pegs however the body moves. The clip `lean` is not a movement but a
row of poses from far left (0 s) over upright (0.5 s) to far right (1 s): the game chooses the time by the lean of the bike.
"""

import math
import os
import sys

import bpy
import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
import forge  # noqa: E402
import sculpt as S  # noqa: E402
from forge import Forge, count  # noqa: E402
from sculpt import Clay, bake, dress, motion, picture, save, skeleton  # noqa: E402

forge.FRONT = S.FRONT = -1  # mostly seen from behind
OUT = os.path.join(here, '..', 'assets')
SIDES = (('L', -1), ('R', 1))
V = lambda *a: np.array(a, float)  # noqa: E731

# name: kind of bike, colours of the bike (main, second, stripe), of the suit (main, second), of the helmet, build
RIDERS = {
    'nagi': ('swift', '#1fa7a0', '#f4f1e6', '#ffd25a', '#f4f1e6', '#1fa7a0', '#f4f1e6', 0.94),
    'pepa': ('swift', '#ff7358', '#fff0dc', '#3a4a6b', '#3a4a6b', '#ff7358', '#ff7358', 0.94),
    'haru': ('heron', '#2f6fd0', '#ffd23f', '#ffffff', '#26406e', '#ffd23f', '#ffd23f', 1.0),
    'olle': ('heron', '#3d9a55', '#f2ead2', '#e8583f', '#f2ead2', '#3d9a55', '#3d9a55', 1.0),
    'goro': ('boar', '#c9362f', '#2a2d38', '#f0c24a', '#2a2d38', '#c9362f', '#c9362f', 1.12),
    'marta': ('boar', '#7550b8', '#f0e6ff', '#ff9d3c', '#4a3a78', '#ff9d3c', '#f0e6ff', 1.08),
    'kit': ('marten', '#f58a1f', '#2c3a4a', '#ffffff', '#f7efe0', '#f58a1f', '#2c3a4a', 0.97),
    'suzu': ('marten', '#f27aa8', '#ffffff', '#4a4f78', '#ffffff', '#f27aa8', '#4a4f78', 0.93),
}
BLACK, GREY, STEEL, TYRE = '#23262e', '#5b616d', '#b9c0ca', '#2b2d34'
WHEEL, FRONT, REAR = 0.33, V(0, 0.33, 0.74), V(0, 0.33, -0.70)

# Where everything is at rest: the rider lies over the tank.
J = {'hips': V(0, 0.98, -0.38), 'chest': V(0, 1.30, -0.02), 'neck': V(0, 1.40, 0.10), 'crown': V(0, 1.72, 0.26)}
for n, s in SIDES:
    J.update({'arm' + n: V(0.2 * s, 1.31, 0.02), 'elbow' + n: V(0.37 * s, 1.09, 0.17), 'hand' + n: V(0.33 * s, 0.98, 0.42), 'thigh' + n: V(0.11 * s, 0.95, -0.36), 'knee' + n: V(0.25 * s, 0.86, 0.07), 'foot' + n: V(0.2 * s, 0.44, -0.24)})
BONES = {
    'frame': (None, V(0, 0.5, -0.3), V(0, 0.8, -0.3)), 'fork': ('frame', V(0, 1.0, 0.45), V(0, 0.33, 0.74)), 'hubR': ('frame', REAR, REAR + V(0, 0.1, 0)), 'hubF': ('fork', FRONT, FRONT + V(0, 0.1, 0)),
    'hips': (None, J['hips'], J['chest']), 'spine': ('hips', V(0, 1.1, -0.26), J['neck']), 'head': ('spine', J['neck'], J['crown']),
}
for n, s in SIDES:
    BONES.update({'arm' + n: ('spine', J['arm' + n], J['elbow' + n]), 'fore' + n: ('arm' + n, J['elbow' + n], J['hand' + n]), 'thigh' + n: ('hips', J['thigh' + n], J['knee' + n]), 'shin' + n: ('thigh' + n, J['knee' + n], J['foot' + n])})


# ───────── the bike ─────────

def bike(kind, main, second, stripe):
    """Two lots of hard pieces: what belongs to the frame and what turns with the handlebars."""
    f, k = Forge(4), Forge(5)
    low = {'swift': 0, 'heron': 0.02, 'boar': 0.02, 'marten': 0.06}[kind]
    # engine, exhaust, swing arm
    f.block((0, 0.5, 0.05), (0.32, 0.34, 0.42), GREY, 0.04, color2=BLACK)
    for y in (0.52, 0.6, 0.68):
        f.block((0, y, 0.12), (0.37, 0.035, 0.34), STEEL, 0.008)
    for s in (-1, 1):
        f.pipe([(0.12 * s, 0.5, -0.2), (0.14 * s, 0.4, -0.45), (0.13 * s, 0.34, -0.7)], [0.045, 0.04, 0.035], STEEL, 6)
        f.block((0.2 * s, 0.43, -0.24), (0.12, 0.03, 0.06), BLACK, 0)
    big = kind == 'boar'
    for s in ((-1, 1) if big else (1,)):
        f.pipe([(0.12 * s, 0.36, 0.2), (0.19 * s, 0.33, -0.1), (0.21 * s, 0.4, -0.45), (0.22 * s, 0.52, -0.95)], [0.035, 0.04, 0.06, 0.07 if big else 0.06], STEEL, 7)
        f.lathe((0.22 * s, 0.525, -0.96), [(0.045, -0.01), (0.045, 0.015)], BLACK, 7, turn=(-78, 0, 0))
    # tank, seat, tail
    wide = 0.36 if big else 0.31
    f.plate((0, 0.86 + low, 0.14), [(-0.34, -0.12), (0.3, -0.14), (0.36, 0.02), (0.22, 0.13), (-0.12, 0.14), (-0.34, 0.02)], wide, main, 0.07, turn=(0, -90, 0))
    f.block((0, 1.005 + low, 0.13), (0.09, 0.02, 0.34), stripe, 0)
    f.block((0, 0.87 + low, -0.36), (0.25, 0.09, 0.46), BLACK, 0.03, turn=(-4, 0, 0))
    up = {'swift': 0.2, 'heron': 0.13, 'boar': 0.09, 'marten': 0.26}[kind]
    f.plate((0, 0.88 + low, -0.68), [(-0.3, up), (-0.26, up - 0.08), (0.2, -0.12), (0.24, 0.02), (0, up * 0.75)], 0.19, main, 0.03, turn=(0, -90, 0))
    f.block((0, 0.9 + low + up * 0.72, -0.95), (0.14, 0.05, 0.04), '#ff3b30', 0, shine=True)
    f.block((0, 0.66, -1.0), (0.16, 0.2, 0.015), '#f4f1e6', 0, turn=(-28, 0, 0))
    f.pipe([(0, 0.85, -0.85), (0, 0.7, -0.96)], 0.018, BLACK, 4)
    # fairing at the sides
    if kind != 'marten':
        deep = 0.5 if kind == 'swift' else 0.4
        for s in (-1, 1):
            f.plate((0.18 * s, 0.68, 0.24), [(-0.26, 0.16), (-0.2, -0.12), (0.02, -0.12 - deep * 0.4), (0.22, -0.08), (0.36, 0.2), (0.1, 0.24)], 0.05, second if big else main, 0.02, turn=(0, -90 - 6 * s, 0))
            f.plate((0.21 * s, 0.7, 0.24), [(-0.2, 0.02), (0.08, -0.1), (0.28, 0.14), (0.02, 0.06)], 0.03, stripe if big else second, 0, turn=(0, -90 - 6 * s, 0))
    # ── front ──
    for s in (-1, 1):
        k.pipe([(0.1 * s, 0.98, 0.47), (0.1 * s, 0.33, 0.74)], [0.035, 0.028], GREY if kind != 'swift' else '#d8b04a', 6)
        k.pipe([(0.05 * s, 1.0, 0.45), (0.2 * s, 1.0, 0.46), (0.4 * s, 0.965, 0.40)], 0.018, BLACK, 5)
        k.pipe([(0.29 * s, 0.975, 0.425), (0.41 * s, 0.962, 0.40)], 0.027, GREY, 6)
        k.pipe([(0.26 * s, 1.0, 0.46), (0.37 * s, 1.12, 0.46)], 0.009, BLACK, 4)
        k.block((0.41 * s, 1.16, 0.46), (0.13, 0.075, 0.03), main, 0.012)
        k.block((0.41 * s, 1.16, 0.443), (0.11, 0.055, 0.006), '#bfe0f2', 0, vary=0)
    k.plate((0, 0.66, 0.77), [(-0.24, 0.0), (-0.1, 0.075), (0.12, 0.075), (0.27, -0.05), (0.1, 0.03), (-0.1, 0.03)], 0.13, second, 0.012, turn=(0, -90, 0))
    if kind == 'marten':
        k.plate((0, 1.0, 0.66), [(-0.1, -0.16), (0.1, -0.13), (0.2, 0.02), (0.02, 0.18), (-0.08, 0.12)], 0.24, main, 0.03, turn=(0, -90, 0))
        k.plate((0, 0.83, 0.92), [(-0.26, 0.05), (0.2, 0.02), (0.24, -0.02), (-0.2, 0.0)], 0.16, main, 0.01, turn=(0, -90, 0))
        glass = (0, 1.2, 0.6)
    elif kind == 'boar':
        k.lathe((0, 0.95, 0.72), [(0.0, -0.14), (0.13, -0.1), (0.155, 0.04), (0.14, 0.06)], main, 12, turn=(90, 0, 0))
        glass = (0, 1.13, 0.62)
    else:
        k.plate((0, 0.95, 0.66), [(-0.2, -0.2), (0.12, -0.17), (0.34, -0.02), (0.1, 0.16), (-0.12, 0.17)], 0.3, main, 0.06, turn=(0, -90, 0))
        glass = (0, 1.18, 0.6)
    k.block(glass, (0.24, 0.02, 0.24), '#7fb4d6', 0.005, turn=(-52, 0, 0), vary=0)
    k.block((0, 0.95, 0.80 if kind == 'boar' else 0.92 if kind != 'marten' else 0.82), (0.15, 0.08, 0.05), '#fff6cf', 0.01, shine=True)
    return f, k


def wheel(fast):
    f = Forge(3)
    r = WHEEL
    side = (0, 0, 90)
    f.lathe((0, 0, 0), [(r - 0.1, -0.055), (r - 0.02, -0.065), (r, -0.02), (r, 0.02), (r - 0.02, 0.065), (r - 0.1, 0.055)], TYRE, 20, turn=side, vary=0)
    f.lathe((0, 0, 0), [(r - 0.115, -0.05), (r - 0.09, -0.056), (r - 0.09, 0.056), (r - 0.115, 0.05)], STEEL, 20, turn=side, vary=0)
    f.lathe((0, 0, 0), [(0.05, -0.08), (0.05, 0.08)], GREY, 8, turn=side)
    for s in (-1, 1):
        f.lathe((0.07 * s, 0, 0), [(0.08, -0.004), (0.13, -0.004), (0.13, 0.004), (0.08, 0.004)], '#8f98a6', 14, turn=side, vary=0)
    if fast:
        f.lathe((0, 0, 0), [(0.03, -0.012), (r - 0.1, -0.02), (r - 0.1, 0.02), (0.03, 0.012)], '#7d8490', 20, turn=side, vary=0)
    else:
        for i in range(5):
            a = i * 72
            f.block((0, 0.12 * math.cos(math.radians(a)), 0.12 * math.sin(math.radians(a))), (0.035, 0.22, 0.045), STEEL, 0.008, turn=(a, 0, 0), vary=0)
    return f


# ───────── the rider ─────────

def body(suit, second, helmet, stripe, big):
    c = Clay()
    b = big
    c.rod(J['hips'], V(0, 1.12, -0.24), 0.135 * b, 0.13 * b, suit, 'hips', 0.05)
    c.rod(V(0, 1.12, -0.24), J['chest'], 0.13 * b, 0.155 * b, suit, 'spine', 0.05)
    c.rod(J['chest'] + V(-0.1, 0, 0), J['chest'] + V(0.1, 0, 0), 0.13 * b, 0.13 * b, suit, 'spine', 0.05)
    c.box(J['chest'] + V(0, 0.1, -0.1), (0.1 * b, 0.05, 0.13), second, 'spine', 0.02, 0.03, S.turn(-38, 0, 0))
    c.egg(V(0, 1.6, 0.2), (0.132, 0.145, 0.165), helmet, 'head', 0.01)
    c.egg(V(0, 1.535, 0.27), (0.105, 0.075, 0.11), helmet, 'head', 0.02)
    c.egg(V(0, 1.615, 0.285), (0.112, 0.055, 0.09), '#2b3b55', 'head', 0.004)
    c.box(V(0, 1.735, 0.17), (0.022, 0.018, 0.12), stripe, 'head', 0.004, 0.008)
    c.box(V(0, 1.66, 0.045), (0.022, 0.08, 0.014), stripe, 'head', 0.004, 0.006, S.turn(14, 0, 0))
    for n, s in SIDES:
        c.rod(J['arm' + n], J['elbow' + n], 0.072 * b, 0.058 * b, suit, 'arm' + n, 0.03)
        c.egg(J['arm' + n] + V(0.01 * s, 0.03, 0), (0.08 * b, 0.07 * b, 0.08 * b), second, 'arm' + n, 0.015)
        c.rod(J['elbow' + n], J['hand' + n] + (J['elbow' + n] - J['hand' + n]) * 0.3, 0.057 * b, 0.045 * b, second, 'fore' + n, 0.015)
        c.egg(J['hand' + n], (0.052, 0.045, 0.06), '#2a2d38', 'fore' + n, 0.02)
        c.rod(J['thigh' + n], J['knee' + n], 0.1 * b, 0.075 * b, suit, 'thigh' + n, 0.04)
        c.egg(J['knee' + n] + V(0.02 * s, 0.01, 0.02), (0.07, 0.075, 0.07), second, 'shin' + n, 0.012)
        c.rod(J['knee' + n], J['foot' + n], 0.068 * b, 0.05 * b, suit, 'shin' + n, 0.03)
        c.rod(J['foot' + n] + V(0, 0.02, -0.03), J['foot' + n] + V(0, -0.005, 0.12), 0.055, 0.045, '#2a2d38', 'shin' + n, 0.015)
    return c


# ───────── poses ─────────

def angles(m):
    """The turns of sculpt.turn() that make this matrix."""
    z = math.asin(max(-1, min(1, m[1, 0])))
    return tuple(math.degrees(a) for a in (math.atan2(-m[1, 2], m[1, 1]), math.atan2(-m[2, 0], m[0, 0]), z))


def swing(a, b):
    """The shortest turn that brings direction a to direction b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v, c = np.cross(a, b), a @ b
    x = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + x + x @ x / (1 + max(c, -0.999))


def limb(root, goal, pole, l1, l2):
    """Where the elbow or knee is when a limb reaches for its goal."""
    d = goal - root
    far = min(np.linalg.norm(d), (l1 + l2) * 0.998)
    d = d / np.linalg.norm(d)
    a = (l1 * l1 - l2 * l2 + far * far) / (2 * far)
    h = math.sqrt(max(0, l1 * l1 - a * a))
    p = pole - d * (pole @ d)
    return root + d * a + p / np.linalg.norm(p) * h, root + d * far


def pose(hip=(0, 0, 0), hips=(0, 0, 0), spine=(0, 0, 0), head=(0, 0, 0), steer=0, hands=None, feet=None, elbow=None, knee=None, frame=None):
    """hip: how far the seat is left; hips, spine, head: turns; steer: degrees of the handlebars; hands and feet: other places
    than the grips and pegs; elbow and knee: where these point."""
    out = {}
    if frame:
        out['frame'] = frame
    fork = S.turn(0, steer, 0)
    out['fork'] = dict(turn=(0, steer, 0))
    rh = S.turn(*hips)
    out['hips'] = dict(turn=hips, move=hip)
    at = lambda p: J['hips'] + V(*hip) + rh @ (p - J['hips'])  # noqa: E731
    out['spine'] = dict(turn=spine)
    rs, root = rh @ S.turn(*spine), BONES['spine'][1]
    ats = lambda p: at(root) + rs @ (p - root)  # noqa: E731
    out['head'] = dict(turn=angles(rs.T @ S.turn(*head)))
    for n, s in SIDES:
        for up, low, mid, end, parent, place, pole, goals in (('arm', 'fore', 'elbow', 'hand', rs, ats, elbow, hands), ('thigh', 'shin', 'knee', 'foot', rh, at, knee, feet)):
            a, m, e = J[up + n], J[mid + n], J[end + n]
            goal = goals.get(n) if goals else None
            if goal is None:
                goal = BONES['fork'][1] + fork @ (e - BONES['fork'][1]) if end == 'hand' else e
            q = (pole or {}).get(n)
            p = V(*q) if q is not None else (V(0.8 * s, -0.5, -0.3) if end == 'hand' else V(0.16 * s, 0.4, 1))
            r = place(a)
            k, g = limb(r, V(*goal), p, np.linalg.norm(m - a), np.linalg.norm(e - m))
            w1 = swing(m - a, k - r)
            w2 = swing(e - m, g - k)
            out[up + n] = dict(turn=angles(parent.T @ w1))
            out[low + n] = dict(turn=angles(w1.T @ w2))
    return out


def lean(k):
    """k from -1 (far left) to 1 (far right). The game leans the whole bike; the rider hangs further in and keeps the head level."""
    a = abs(k)
    s = 1 if k > 0 else -1
    inner = 'R' if k > 0 else 'L'
    return pose(hip=(0.17 * k, -0.04 - 0.02 * a, -0.06), hips=(9 - 4 * a, 10 * k, -9 * k), spine=(13 - 5 * a, 6 * k, -11 * k), head=(-26 + 4 * a, 14 * k, 30 * k), steer=5 * k, knee={inner: (0.16 * s + 1.2 * k, 0.1 + 0.3 * (1 - a), 1.1 - 0.5 * a)} if a > 0.05 else None)


def ease(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def motions(arm):
    tau = 2 * math.pi
    motion(arm, 'lean', [(i / 12, lean(i / 6 - 1)) for i in range(13)])

    def wait(k):
        w = math.sin(k)
        return pose(hip=(0, 0.01 * w, -0.04), hips=(-22, 0, 0), spine=(-26 + 1.5 * w, 0, 0), head=(-4, 9 * math.sin(k / 1), 0), feet={'L': (-0.36, 0.09, -0.16)}, knee={'L': (-0.8, 0.3, 1)})
    motion(arm, 'wait', [(2.4 * i / 12, wait(tau * i / 12)) for i in range(13)], True)

    air = pose(hip=(0, 0.13, -0.06), hips=(6, 0, 0), spine=(4, 0, 0), head=(-24, 0, 0))
    motion(arm, 'air', [(0, air), (0.3, air)])

    def stunt(t):
        # Feet fly back and out, one hand lets go; at 0.75 s everything is on the bike again.
        w = ease(t / 0.24) * ease((0.75 - t) / 0.24)
        up = w * 0.26
        mix = lambda a, b: tuple(np.array(a) * (1 - w) + np.array(b) * w)  # noqa: E731
        return pose(hip=(0, 0.1 + up, -0.05 - 0.2 * w), hips=(6 + 26 * w, 0, 0), spine=(4 - 14 * w, 0, 0), head=(-24, 0, 0),
                    feet={'L': mix(J['footL'], (-0.34, 1.34, -1.2)), 'R': mix(J['footR'], (0.34, 1.34, -1.2))},
                    hands={'R': mix(J['handR'], (0.62, 1.72, -0.05))}, elbow={'R': (0.8, -0.5, -0.3)})
    motion(arm, 'stunt', [(0.75 * i / 15, stunt(0.75 * i / 15)) for i in range(16)])

    def cheer(k):
        w = math.sin(k)
        return pose(hip=(0, 0.02, -0.06), hips=(-26, 0, 0), spine=(-28, 6, 0), head=(-6, 10 * w, 0), hands={'R': (0.36, 1.98 + 0.12 * w, 0.02 + 0.06 * w)}, elbow={'R': (1, 0.1, -0.2)})
    motion(arm, 'cheer', [(0.8 * i / 10, cheer(tau * i / 10)) for i in range(11)], True)

    def fall(t):
        # The bike slides on its side, the rider rolls out beside it and sits up.
        k, g = ease(t / 0.35), t / 1.7
        fr = dict(turn=(0, 70 * ease(t / 1.2), 78 * k), move=(0, -0.28 * k, 0.6 * ease(t / 1.1)))
        roll = 540 * (1 - (1 - min(1, t / 1.1)) ** 2)
        side, high = -1.5 * ease(t / 0.8), 0.25 * math.sin(min(1, t / 0.5) * math.pi)
        curl = 1 - ease((t - 0.95) / 0.4)
        hip = (side, -0.72 * ease(t / 0.4) + high, 0.4 * ease(t / 1.0))
        c = J['hips'] + V(*hip)
        turn = (roll * curl if t < 1.05 else 0, 40 * g, 0) if t < 1.05 else (-30, 40, 0)
        r = S.turn(*turn)
        hold = lambda x, y, z: tuple(c + r @ V(x, y, z))  # noqa: E731
        tuck = 0.55 + 0.45 * (1 - curl)
        return pose(hip=hip, hips=turn, spine=(18 * curl, 0, 0), head=tuple(np.array(turn) + (12, 0, 0)), frame=fr, steer=24 * k,
                    hands={'L': hold(-0.34, 0.1, 0.42 * tuck), 'R': hold(0.34, 0.1, 0.42 * tuck)}, feet={'L': hold(-0.16, -0.16, 0.62 * tuck), 'R': hold(0.16, -0.16, 0.62 * tuck)},
                    elbow={'L': tuple(r @ V(-1, 0, 0)), 'R': tuple(r @ V(1, 0, 0))}, knee={'L': tuple(r @ V(-0.2, 1, 0.3)), 'R': tuple(r @ V(0.2, 1, 0.3))})
    motion(arm, 'fall', [(1.7 * i / 34, fall(1.7 * i / 34)) for i in range(35)])


# ───────── making ─────────

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
look = args[args.index('--look') + 1] if '--look' in args else None
wanted = [a for a in args if a in RIDERS or a in ('wheel', 'spin')] or [*RIDERS, 'wheel', 'spin']
for name in wanted:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S.MATERIALS.clear()
    if name in ('wheel', 'spin'):
        wheel(name == 'spin').bake('wheel', reach=0.05, shade=0.5)
        path = os.path.join(OUT, name + '.glb')
    else:
        kind, main, second, stripe, suit, suit2, helmet, big = RIDERS[name]
        arm = skeleton('rider', BONES)
        f, k = bike(kind, main, second, stripe)
        hard = f.bake('frame', reach=0.16, shade=0.7)
        front = k.bake('front', reach=0.12, shade=0.6)
        for obs, bone in ((hard, 'frame'), (front, 'fork')):
            for ob in obs:
                ob.vertex_groups.new(name=bone).add(range(len(ob.data.vertices)), 1.0, 'REPLACE')
        man = bake(body(suit, suit2, helmet, stripe, big), 'man', 0.014, 1500, noise=0.01, shade=0.5, crisp=True)
        dress(arm, [man, *hard, *front])
        motions(arm)
        path = os.path.join(OUT, f'rider-{name}.glb')
    save(path)
    print('MADE', name, os.path.getsize(path) // 1024, 'KB', count([o for o in bpy.data.objects if o.type == 'MESH']), 'faces')
    if look and name in RIDERS:
        picture(os.path.join(look, name + '.png'), arm, [('lean', 0, 180), ('lean', 1, 180), ('lean', 1, 0), ('wait', 0, 200), ('air', 0, 200), ('stunt', 0.35, 230), ('cheer', 0.2, 200), ('fall', 0.3, 200), ('fall', 0.7, 200), ('fall', 1.6, 200)], (180, 215, 90, 20), 2.5, 0.9, 300, 0, 2.6)
