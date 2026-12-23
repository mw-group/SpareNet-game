"""The dancer's body: turns a dance written as a few poses on the beat (moves.py) into the turning of every bone.

What makes it look like a person and not like a puppet is done here, for every move alike:
- feet stand still on the floor while they carry (legs are solved from the feet up), heels lift and roll over the ball
- the hips go over the foot that carries when the other one is in the air
- every beat sinks into the knees; the chest answers a little later, then the head, then arms and hands
- arms and hands follow like something with weight (a damped spring), hair and jacket too

Figure space: metres, Y up, she looks along +Z, her left is +X. In a move everything is written for the side it belongs to:
x is outward, so left and right are the same numbers.
"""
import numpy as np

FPS = 30
BEAT = 0.5  # seconds: every move is written for 120 beats a minute, the game plays it faster or slower

# ---------- small tools (arrays over all frames) ----------

def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

def turn(axis, deg):
    """Rotation matrices about X, Y or Z."""
    a = np.radians(np.asarray(deg, float)); c, s = np.cos(a), np.sin(a); m = np.zeros(a.shape + (3, 3))
    i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[axis]
    k = 3 - i - j
    m[..., k, k] = 1; m[..., i, i] = c; m[..., j, j] = c; m[..., j, i] = s; m[..., i, j] = -s
    return m

def ypr(v):
    """yaw (to her left), pitch (forward), roll (top to her left), in degrees."""
    return turn('y', v[..., 0]) @ turn('x', v[..., 1]) @ turn('z', -v[..., 2])

def at(m, v):
    return np.einsum('...ij,...j->...i', m, v)

def frame(a, b):
    """Axes: along a, and b as near as possible."""
    a = unit(a); b = unit(b - a * np.sum(a * b, -1, keepdims=True))
    return np.stack([a, b, np.cross(a, b)], -1)

def curve(keys, beats, n):
    """A smooth line through poses on beats, closed over the whole move. It never swings beyond a pose and rests in a pose that is written twice."""
    t = np.array([k[0] for k in keys], float); v = np.array([k[1] for k in keys], float)
    if v.ndim == 1: v = v[:, None]
    o = np.argsort(t, kind='stable'); t, v = t[o], v[o]
    if len(t) == 1: return np.repeat(v, n, 0)
    t = np.concatenate([[t[-1] - beats], t, [t[0] + beats]]); v = np.concatenate([v[-1:], v, v[:1]])
    h = np.diff(t); d = np.diff(v, axis=0) / np.maximum(h, 1e-6)[:, None]
    # slopes at the poses: harmonic mean of both sides, zero at every turning point (Fritsch and Carlson)
    dd = np.concatenate([d[-2:-1] if len(d) > 2 else d[:1], d, d[1:2]]); hh = np.concatenate([h[-2:-1] if len(h) > 2 else h[:1], h, h[1:2]])
    p, q, hp, hq = dd[:-1], dd[1:], hh[:-1, None], hh[1:, None]; w1, w2 = 2 * hq + hp, hq + 2 * hp
    with np.errstate(divide='ignore', invalid='ignore'): m = np.where(p * q > 0, (w1 + w2) / (w1 / p + w2 / q), 0)
    x = np.arange(n) / n * beats; x = np.where(x < t[0], x + beats, x); x = np.where(x > t[-1], x - beats, x)
    i = np.clip(np.searchsorted(t, x, side='right') - 1, 0, len(h) - 1); u = ((x - t[i]) / h[i])[:, None]; H = h[i][:, None]
    return (2*u**3 - 3*u**2 + 1) * v[i] + (u**3 - 2*u**2 + u) * H * m[i] + (-2*u**3 + 3*u**2) * v[i + 1] + (u**3 - u**2) * H * m[i + 1]

def later(v, beats, seconds):
    """The same course, some time later (or earlier), round the closed move."""
    n = len(v); x = np.arange(n) - seconds * FPS; i = np.floor(x).astype(int); u = (x - i).reshape((n,) + (1,) * (v.ndim - 1))
    return v[i % n] * (1 - u) + v[(i + 1) % n] * u

def soft(v, seconds):
    """Rounds off a course (closed)."""
    r = int(np.ceil(seconds * FPS * 2.5))
    if r < 1: return v
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / (seconds * FPS)) ** 2); k /= k.sum()
    return sum(w * np.roll(v, j, 0) for j, w in zip(range(-r, r + 1), k))

def spring(v, hertz, damping):
    """Follows v like a weight on a spring; goes round until it repeats itself."""
    w = 2 * np.pi * hertz; x = v[0].copy(); s = np.zeros_like(x); out = np.empty_like(v); sub = 4; dt = 1 / FPS / sub; n = len(v)
    for lap in range(3):
        for i in range(n):
            for k in range(sub):
                goal = v[i - 1] + (v[i] - v[i - 1]) * (k + 1) / sub
                s = s + (w * w * (goal - x) - 2 * damping * w * s) * dt; x = x + s * dt
            out[i] = x
    return out

# ---------- the skeleton ----------

PARENT = {'root': None, 'hips': 'root', 'spine': 'hips', 'chest': 'spine', 'neck': 'chest', 'head': 'neck'}
for s in 'LR':
    PARENT |= {'collar' + s: 'chest', 'arm' + s: 'collar' + s, 'fore' + s: 'arm' + s, 'hand' + s: 'fore' + s, 'fingers' + s: 'hand' + s,
               'thigh' + s: 'hips', 'shin' + s: 'thigh' + s, 'foot' + s: 'shin' + s, 'toes' + s: 'foot' + s, 'hair' + s: 'head', 'coat' + s: 'chest'}
ORDER = list(PARENT)

def standin():
    """Joint places for trying things out before the real figure is there."""
    p = {'root': (0, 0, 0), 'hips': (0, .96, 0), 'spine': (0, 1.06, 0), 'chest': (0, 1.2, 0), 'neck': (0, 1.44, 0), 'head': (0, 1.53, .01)}
    l = {'collar': (.03, 1.40, 0), 'arm': (.165, 1.40, 0), 'fore': (.42, 1.40, 0), 'hand': (.66, 1.40, 0), 'fingers': (.74, 1.40, 0), 'thigh': (.09, .92, 0),
         'shin': (.095, .50, .012), 'foot': (.10, .10, -.02), 'toes': (.10, .03, .11), 'hair': (.07, 1.62, .03), 'coat': (.1, 1.2, .1)}
    for k, (x, y, z) in l.items(): p[k + 'L'] = (x, y, z); p[k + 'R'] = (-x, y, z)
    return {k: np.array(v, float) for k, v in p.items()}

# ---------- from poses to bones ----------

HOME = {
    'hip': (0, -.035, 0), 'hipr': (0, 0, 0), 'chest': (0, 0, 0), 'head': (0, 0, 0),
    'footL': (.15, 0, 12, 0, -1), 'footR': (.15, 0, 12, 0, -1), 'airL': (0,), 'airR': (0,), 'kneeL': (-.03,), 'kneeR': (-.03,),
    'handL': (.30, -.82, .20), 'handR': (.30, -.82, .20), 'elbowL': (.42, -.8, -.75), 'elbowR': (.42, -.8, -.75),
    'wristL': (0, 0), 'wristR': (0, 0), 'fistL': (.35,), 'fistR': (.35,), 'shL': (0,), 'shR': (0,),
}

def other(name):
    return name[:-1] + {'L': 'R', 'R': 'L'}[name[-1]] if name[-1] in 'LR' else name

def flip(name, v):
    """The same pose seen in a mirror."""
    v = tuple(v)
    if name in ('hip',): return (-v[0],) + v[1:]
    if name in ('hipr', 'chest', 'head'): return (-v[0], v[1], -v[2])
    return v

def dance(move, joints):
    """Returns {bone: rotation of figure space away from the rest pose} over all frames, and the place of the hips."""
    beats = move['beats']; n = int(round(beats * BEAT * FPS)); b = np.arange(n) / n * beats
    keys = {k: [(0, v)] for k, v in HOME.items()}
    for k, v in move['keys'].items(): keys[k] = [(t, tuple(p) + tuple(HOME[k])[len(tuple(p)):]) for t, p in v]
    if move.get('mirror'):
        half = beats / 2; own = keys; keys = {}
        for k in own: keys[k] = [(t, v) for t, v in own[k] if t < half] + [(t + half, flip(k, v)) for t, v in own[other(k)] if t < half]
    c = {k: curve(v, beats, n) for k, v in keys.items()}

    # the beat in the knees: down on the beat, a little quicker down than up
    deep, late = move.get('bounce', .03), move.get('sit', 0)
    ph = (b - late) % 1; dip = np.where(ph < .62, .5 + .5 * np.cos(np.pi * ph / .62), .5 - .5 * np.cos(np.pi * (ph - .62) / .38))
    hip = c['hip'].copy(); hip[:, 1] -= deep * dip
    chest = soft(later(c['chest'], beats, .03), .02); chest[:, 1] += later(dip, beats, .06) * move.get('nod', 1) * 3.2
    head = soft(later(c['head'], beats, .06), .03); head[:, 1] += later(dip, beats, .09) * move.get('nod', 1) * 4.5
    hipr = soft(c['hipr'], .02)

    # feet: where they stand, how they travel
    P = joints; foot = {}
    for s, sign in (('L', 1), ('R', -1)):
        f = c['foot' + s]; ankle, ball = P['foot' + s], P['toes' + s]
        up = np.zeros(n)
        ks = sorted(keys['foot' + s], key=lambda k: k[0]); ks = ks + [(ks[0][0] + beats, ks[0][1])]
        for (t0, p0), (t1, p1) in zip(ks, ks[1:]):
            far = np.hypot(p1[0] - p0[0], p1[1] - p0[1])
            if far < .02 or t1 <= t0: continue
            high = p1[4] if p1[4] >= 0 else .035 + .10 * min(far, .6)
            u = ((b - t0) % beats) / (t1 - t0); up += np.where(u < 1, high * np.sin(np.pi * np.clip(u, 0, 1) ** .85), 0)
        yaw = turn('y', sign * f[:, 2]); heel = f[:, 3] + up * 180
        air = c['air' + s][:, 0]
        place = np.stack([sign * f[:, 0], np.full(n, ball[1]) + up + air, f[:, 1] + ball[2] - ankle[2]], -1)
        R = yaw @ turn('x', heel)
        foot[s] = {'R': R, 'yaw': yaw, 'ankle': place + at(R, np.broadcast_to(ankle - ball, (n, 3))), 'up': up + air, 'heel': heel, 'ball': place}
    # the body goes over the foot that carries
    carry = {s: np.clip(1 - foot[s]['up'] / .05, 0, 1) for s in 'LR'}; both = carry['L'] + carry['R']
    want = (foot['L']['ankle'] * carry['L'][:, None] + foot['R']['ankle'] * carry['R'][:, None]) / np.maximum(both, 1e-3)[:, None]
    one = soft(np.clip(np.abs(carry['L'] - carry['R']), 0, 1), .07) * move.get('balance', .62)
    want = soft(want, .07)
    hip[:, 0] += one * (want[:, 0] - hip[:, 0]); hip[:, 2] += one * .6 * (want[:, 2] - hip[:, 2])

    whole = pirouette(move, b, beats)  # how far she has turned on the spot
    D = {}
    D['root'] = np.broadcast_to(np.eye(3), (n, 3, 3)).copy(); D['hips'] = ypr(hipr)
    D['spine'] = D['hips'] @ ypr(chest * [.42, .45, .45]); D['chest'] = D['hips'] @ ypr(chest)
    look = ypr(head + np.stack([-np.clip(np.gradient(np.unwrap(whole, period=360)) * 3.2, -55, 55), 0 * whole, 0 * whole], -1) + np.stack([(hipr + chest)[:, 0] * move.get('gaze', .25), (hipr + chest)[:, 1] * .25, (hipr + chest)[:, 2] * .25], -1))
    # the neck goes half of the way between chest and head
    D['head'] = look; D['neck'] = half_way(D['chest'], look)
    hips = P['hips'] + hip
    # nobody can stretch a leg beyond its length: the hips come down
    for s in 'LR':
        L = np.linalg.norm(P['shin' + s] - P['thigh' + s]) + np.linalg.norm(P['foot' + s] - P['shin' + s]); hj = at(D['hips'], np.broadcast_to(P['thigh' + s] - P['hips'], (n, 3)))
        top = hips + hj; flat = np.hypot(top[:, 0] - foot[s]['ankle'][:, 0], top[:, 2] - foot[s]['ankle'][:, 2])
        reach = foot[s]['ankle'][:, 1] + np.sqrt(np.maximum((L * .992) ** 2 - flat ** 2, .01)); over = np.maximum(top[:, 1] - reach, 0)
        hips[:, 1] -= np.maximum(over, soft(over, .05))
    for s, sign in (('L', 1), ('R', -1)):
        top = hips + at(D['hips'], np.broadcast_to(P['thigh' + s] - P['hips'], (n, 3)))
        ahead = unit(at(foot[s]['yaw'] , np.broadcast_to([0, 0, 1.], (n, 3))) * .75 + at(D['hips'], np.broadcast_to([0, 0, 1.], (n, 3))) * .25); side = np.stack([sign * np.ones(n), np.zeros(n), np.zeros(n)], -1)
        limb(D, P, top, foot[s]['ankle'], ahead + side * c['knee' + s], 'thigh' + s, 'shin' + s, 'foot' + s, np.array([0, 0, 1.]))
        D['foot' + s] = foot[s]['R']; D['toes' + s] = foot[s]['yaw'] @ turn('x', np.where(foot[s]['up'] > .02, foot[s]['heel'] * .4, 0) * np.clip(foot[s]['up'] / .05, 0, 1))

    # arms: the hand is told where to be, seen from the shoulder, in arm lengths
    heavy = move.get('snap', 4.2), move.get('damp', .72)
    for s, sign in (('L', 1), ('R', -1)):
        flipx = np.array([sign, 1, 1.]); hand = spring(later(c['hand' + s], beats, -1 / (2 * np.pi * heavy[0]) * 1.15), *heavy); pole = later(c['elbow' + s], beats, .02)
        lift = np.clip(np.degrees(np.arctan2(hand[:, 1], np.hypot(hand[:, 0], hand[:, 2]) + .15)) + 20, 0, 110) * .26 + c['sh' + s][:, 0]
        D['collar' + s] = D['chest'] @ turn('z', sign * lift) @ turn('y', -sign * np.clip(hand[:, 2], -.6, .9) * 12)
        body = D['chest']; base = shoulder(P, D, hips, s)
        L = np.linalg.norm(P['fore' + s] - P['arm' + s]) + np.linalg.norm(P['hand' + s] - P['fore' + s])
        goal = base + at(body, hand * flipx) * L
        limb(D, P, base, goal, at(body, pole * flipx), 'arm' + s, 'fore' + s, 'hand' + s, np.array([0, 0, -1.]))
        w = spring(c['wrist' + s], 5, .6); tw = turn('x', w[:, 1])  # about the arm itself
        F = D['fore' + s]; D['fore' + s] = F @ turn('x', w[:, 1] * .5); D['hand' + s] = F @ tw @ turn('z', sign * w[:, 0])
        D['fingers' + s] = D['hand' + s] @ turn('z', -sign * soft(c['fist' + s], .03)[:, 0] * 95)

    # what hangs: hair and jacket stay behind when she moves, and swing out
    for name, top, hz, swing in (('hair', 'head', 2.3, 1.0), ('coat', 'chest', 1.9, .8)):
        R = D[top]; pos = hips + at(D['spine'], np.broadcast_to(P['chest'] - P['spine'], (n, 3))) + at(R, np.broadcast_to([0, .15, .05], (n, 3)))
        ghost = spring(pos, hz, .32); lag = np.clip((ghost - pos) * 5.0 * swing, -.55, .55); down = np.broadcast_to([0, -1., 0], (n, 3))
        lean = unit(down * 1.0 + lag * [1, 0, 1]); local = np.einsum('nji,nj->ni', R, lean)
        ax = np.clip(local[:, 2], -.5, .5); side = np.clip(local[:, 0], -.5, .5); yawing = spring(np.degrees(np.unwrap(np.arctan2(R[:, 0, 2], R[:, 2, 2]))), hz, .32) - np.degrees(np.unwrap(np.arctan2(R[:, 0, 2], R[:, 2, 2])))
        for s, sign in (('L', 1), ('R', -1)):
            D[name + s] = R @ turn('x', -np.degrees(ax) * .8 - sign * np.clip(yawing, -40, 40) * .5) @ turn('z', np.degrees(side) * .8)
    if move.get('turn'):
        # she turns as a whole over the ball of the foot that carries, the other foot is taken along
        sign = np.where((b < beats / 2) | (not move.get('mirror')), 1, -1); post = np.where(sign[:, None] > 0, foot['L']['ball'], foot['R']['ball']) * [1, 0, 1]
        Y = turn('y', whole); hips = post + at(Y, hips - post)
        for k in D:
            if k != 'root': D[k] = Y @ D[k]
    return D, hips

def pirouette(move, b, beats):
    if not move.get('turn'): return np.zeros(len(b))
    t0, t1 = move['turn']; half = beats / 2 if move.get('mirror') else beats
    u = np.clip((b % half - t0) / (t1 - t0), 0, 1); return np.where(b < half, 1, -1) * 360 * u * u * (3 - 2 * u)

def half_way(a, b):
    """Rotation in the middle between two."""
    m = a + b; u, _, v = np.linalg.svd(m); return u @ v

def shoulder(P, D, hips, s):
    n = len(hips); go = lambda bone, a, b: at(D[bone], np.broadcast_to(P[b] - P[a], (n, 3)))
    return hips + go('hips', 'hips', 'spine') + go('spine', 'spine', 'chest') + go('chest', 'chest', 'collar' + s) + go('collar' + s, 'collar' + s, 'arm' + s)

def limb(D, P, top, end, pole, one, two, tip, rest_pole):
    """Two bones from top to end; the middle joint goes towards pole. rest_pole: where that joint points in the rest pose."""
    a0, b0 = P[two] - P[one], P[tip] - P[two]; la, lb = np.linalg.norm(a0), np.linalg.norm(b0)
    d = end - top; far = np.linalg.norm(d, axis=-1); f = np.clip(far, abs(la - lb) + .06, (la + lb) * .996); axis = unit(d)
    side = unit(pole - axis * np.sum(pole * axis, -1, keepdims=True))
    ca = (la * la + f * f - lb * lb) / (2 * la * f); sa = np.sqrt(np.maximum(1 - ca * ca, 0))
    mid = top + axis * (la * ca)[:, None] + side * (la * sa)[:, None]; tipp = top + axis * f[:, None]
    p = np.broadcast_to(rest_pole, axis.shape)
    D[one] = frame(mid - top, side) @ np.swapaxes(frame(np.broadcast_to(a0, axis.shape), p), -1, -2)
    D[two] = frame(tipp - mid, side) @ np.swapaxes(frame(np.broadcast_to(b0, axis.shape), p), -1, -2)

def places(D, hips, P):
    """Where every joint is, for looking and for checks."""
    n = len(hips); X = {'root': np.zeros((n, 3)), 'hips': hips}
    for b in ORDER[2:]: X[b] = X[PARENT[b]] + at(D[PARENT[b]], np.broadcast_to(P[b] - P[PARENT[b]], (n, 3)))
    for s in 'LR': X['tip' + s] = X['fingers' + s] + at(D['fingers' + s], np.broadcast_to([.07 if s == 'L' else -.07, 0, 0], (n, 3)))
    X['crown'] = X['head'] + at(D['head'], np.broadcast_to([0, .19, 0], (n, 3))); X['nose'] = X['head'] + at(D['head'], np.broadcast_to([0, .08, .13], (n, 3)))
    return X
