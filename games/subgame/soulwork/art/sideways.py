# Steps to the side, made out of a figure's own walk: python3 art/sideways.py <in.glb> <out.glb> <walk>[:share[:whose[:ahead[:wider]]]] ...
# Every foot goes its own way of the walk, turned by 90 degrees about the middle of it and as much shorter as keeps the feet from crossing, the foot on the side it goes to standing
# `ahead` metres before the middle and the other as far behind it, each `wider` metres further out; thigh and
# shin follow it, all other bones do what they do in the walk. Writes the clips <walk>-left and <walk>-right and prints the pace of each.
import json, struct, sys
import numpy as np

KIND = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}
WIDE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
PATH = {'translation': 0, 'rotation': 1, 'scale': 2}
RATE, GAP = 24, 0.13  # moments a second; metres that stay between the middles of two soles

def load(path): b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), bytearray(b[28 + n:])
def save(path, j, raw):
    while len(raw) % 4: raw.append(0)
    j['buffers'][0]['byteLength'] = len(raw); s = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); s += b' ' * (-len(s) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(s) + len(raw)) + struct.pack('<II', len(s), 0x4E4F534A) + s + struct.pack('<II', len(raw), 0x004E4942) + bytes(raw))
def values(j, raw, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; w = WIDE[a['type']]; t = np.dtype(KIND[a['componentType']]); step = v.get('byteStride') or w * t.itemsize; at = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    r = np.stack([np.frombuffer(raw, t, w, at + k * step) for k in range(a['count'])]).astype(float); return np.maximum(r / np.iinfo(t).max, -1) if a.get('normalized') else r
def turn(q):
    x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def quat(m):
    k = np.array([[m[0, 0] - m[1, 1] - m[2, 2], 0, 0, 0], [m[0, 1] + m[1, 0], m[1, 1] - m[0, 0] - m[2, 2], 0, 0], [m[0, 2] + m[2, 0], m[1, 2] + m[2, 1], m[2, 2] - m[0, 0] - m[1, 1], 0], [m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1], m[0, 0] + m[1, 1] + m[2, 2]]]) / 3
    v = np.linalg.eigh(k, 'L')[1][:, -1]; return v * (1 if v[3] >= 0 else -1)
def mix(a, b, t):
    if a @ b < 0: b = -b
    v = a + (b - a) * t; return v / np.linalg.norm(v)
unit = lambda v: v / (np.linalg.norm(v) + 1e-12)
def frame(along, side): a = unit(along); n = unit(np.cross(a, side)); return np.stack([a, n, np.cross(a, n)], 1)

class Figure:
    def __init__(s, path):
        s.j, s.raw = load(path); s.nodes = s.j['nodes']; s.up = {c: i for i, n in enumerate(s.nodes) for c in n.get('children', [])}; s.at = {n.get('name'): i for i, n in enumerate(s.nodes)}; s.soles = {}
        order = []; todo = [i for i in range(len(s.nodes)) if i not in s.up]
        while todo: i = todo.pop(); order.append(i); todo += s.nodes[i].get('children', [])
        s.order = order
    def clip(s, name):
        a = next(a for a in s.j['animations'] if a['name'] == name); return a, [(c['target']['node'], PATH[c['target']['path']], values(s.j, s.raw, a['samplers'][c['sampler']]['input'])[:, 0], values(s.j, s.raw, a['samplers'][c['sampler']]['output'])) for c in a['channels']]
    def pose(s, tracks, t):
        L = [[np.array(n.get('translation', [0, 0, 0]), float), np.array(n.get('rotation', [0, 0, 0, 1]), float), np.array(n.get('scale', [1, 1, 1]), float)] for n in s.nodes]
        for n, p, T, V in tracks:
            k = min(max(np.searchsorted(T, t, side='right') - 1, 0), len(T) - 1); q = min(k + 1, len(T) - 1); u = 0 if q == k else np.clip((t - T[k]) / (T[q] - T[k]), 0, 1); L[n][p] = mix(V[k], V[q], u) if p == 1 else V[k] + (V[q] - V[k]) * u
        return L
    def world(s, L):
        P = [None] * len(L); R = [None] * len(L)
        for i in s.order:
            u = s.up.get(i); t, q, k = L[i]; m = turn(q)
            if u is None: P[i], R[i] = t, m
            else: P[i], R[i] = P[u] + R[u] @ t, R[u] @ m
        return P, R
    def sole(s, foot):
        """The corners that hang on this foot (and its toes), as the foot sees them at rest."""
        own = {foot}; todo = [foot]
        while todo: todo += (c := s.nodes[todo.pop()].get('children', [])); own |= set(c)
        out = []
        for n in s.nodes:
            if 'mesh' not in n or 'skin' not in n or '~' in n.get('name', ''): continue
            k = s.j['skins'][n['skin']]; I = values(s.j, s.raw, k['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); f = k['joints'].index(foot) if foot in k['joints'] else -1
            if f < 0: continue
            for q in s.j['meshes'][n['mesh']]['primitives']:
                a = q['attributes']; p = values(s.j, s.raw, a['POSITION']); J = values(s.j, s.raw, a['JOINTS_0']).astype(int); w = values(s.j, s.raw, a['WEIGHTS_0']); on = sum(w[:, c] * np.isin(J[:, c], [i for i, x in enumerate(k['joints']) if x in own]) for c in range(4)) > 0.6
                out.append((np.c_[p, np.ones(len(p))] @ I[f].T)[on, :3])
        v = np.concatenate(out); return v

def sideways(f, walk, share=None, who='', ahead=0.0, wider=None):
    a, tracks = f.clip(walk); long = max(T[-1] for _, _, T, _ in tracks); n = max(12, round(long * RATE / 2) * 2); times = np.linspace(0, long, n + 1); L = [f.pose(tracks, t) for t in times]; W = [f.world(l) for l in L]
    legs = []
    for name, i in f.at.items():
        if name in (who + 'footL', who + 'footR'):
            up = f.up[i]; knee = up if 'shin' in f.nodes[up].get('name', '') else None; v = f.sole(i); legs.append({'foot': i, 'shin': knee, 'leg': f.up[knee] if knee is not None else None, 'v': v, 'out': 1 if name[-1] == 'L' else -1})
    for g in legs:
        i = g['foot']; S = [W[k][0][i] + g['v'] @ W[k][1][i].T for k in range(n + 1)]; g['low'] = np.array([s[:, 1].min() for s in S]); flat = int(np.argmin(g['low'] + 0.02 * np.array([np.ptp(np.sort(s[:, 1])[:max(4, len(s) // 4)]) for s in S]))); g['flat'] = f_q = quat(W[flat][1][i])
        s = S[flat]; g['mid'] = g['v'][s[:, 1] < s[:, 1].min() + 0.03].mean(0); g['way'] = np.array([(W[k][0][i] + W[k][1][i] @ g['mid'])[[0, 2]] for k in range(n + 1)]); g['c'] = (g['way'].max(0) + g['way'].min(0)) / 2
    A, B = legs; d = [g['way'] - g['c'] for g in legs]; apart = abs(A['c'][0] - B['c'][0]); most = 0.6
    # How near they come: the outer foot of either side must stay the outer one.
    near = lambda s, k: min(((A['c'][0] + k * s * d[0][:, 1]) - (B['c'][0] + k * s * d[1][:, 1])) * A['out']); spread = 0.0
    if share is None:
        share = most
        while share > 0.34 and min(near(1, share), near(-1, share)) + 0.05 < GAP * SCALE: share -= 0.02
    lack = GAP * SCALE - min(near(1, share), near(-1, share)); spread = float(np.clip(lack / 2, 0, 0.06 * SCALE)) if wider is None else wider; made = {}
    bent = {i for g in legs for i in (g['leg'], g['shin'], g['foot']) if i is not None}; short = 0
    for side, s in (('left', 1), ('right', -1)):
        out = {i: [] for i in bent}; moved = {g['foot']: [] for g in legs if g['shin'] is None}
        for k in range(n + 1):
            P, R = W[k]
            for g, dv in zip(legs, d):
                # Feet without legs under a gown: its hem swings to the side of the right clip, for the other they go half a round later.
                late = g['shin'] is None and s > 0; o = (k + n // 2) % n if late else k
                i = g['foot']; q = mix(quat(W[o][1][i]), g['flat'], 0.55); M = turn(q); to = np.array([g['c'][0] + g['out'] * spread + share * s * dv[o, 1], 0, g['c'][1] + ahead * SCALE * s * g['out'] - share * s * dv[o, 0]]); low = max(g['low'][o], 0) if g['low'][o] > -0.02 else g['low'][o]
                ankle = to - M @ g['mid']; ankle[1] = low - (g['v'] @ M.T)[:, 1].min()
                if g['shin'] is None:
                    u = f.up[i]; out[i].append(quat(R[u].T @ M)); moved[i].append(R[u].T @ (ankle - P[u])); continue
                h, c, u = P[g['leg']], P[g['shin']], f.up[g['leg']]; l1, l2 = np.linalg.norm(c - h), np.linalg.norm(P[i] - c); x = ankle - h; r = np.linalg.norm(x)
                if r > (l1 + l2) * 0.999: short = max(short, r - (l1 + l2)); x *= (l1 + l2) * 0.999 / r; r = np.linalg.norm(x)
                e = unit(x); old = unit(P[i] - h); pole = (c - h) - old * ((c - h) @ old)
                if np.linalg.norm(pole) < 0.01: pole = R[g['leg']] @ np.array([0, 0, 1.0])
                pole = pole - e * (pole @ e); pole = unit(pole); y = (l1 * l1 - l2 * l2 + r * r) / (2 * r); knee = h + e * y + pole * np.sqrt(max(l1 * l1 - y * y, 0)); bend = np.cross(old, unit((c - h) - old * ((c - h) @ old) + 1e-9 * R[g['leg']][:, 2])); now = np.cross(e, pole)
                T1 = frame(knee - h, now) @ frame(c - h, bend).T @ R[g['leg']]; T2 = frame(h + x - knee, now) @ frame(P[i] - c, bend).T @ R[g['shin']]
                out[g['leg']].append(quat(R[u].T @ T1)); out[g['shin']].append(quat(T1.T @ T2)); out[i].append(quat(T2.T @ M))
        made[side] = (out, moved)
    # The pace: how fast the sole that bears goes back.
    pace = []
    for g, dv in zip(legs, d):
        v = np.diff(dv[:, 1]) / (long / n); on = (g['low'][:-1] < g['low'].min() + 0.025) & (g['low'][1:] < g['low'].min() + 0.025); pace += list(-v[on])
    pace = float(np.median(pace)) * share
    j, raw = f.j, f.raw
    def put(x, kind, **more):
        while len(raw) % 4: raw.append(0)
        x = np.asarray(x, '<f4'); j['bufferViews'].append({'buffer': 0, 'byteOffset': len(raw), 'byteLength': x.nbytes}); raw.extend(x.tobytes()); j['accessors'].append({'bufferView': len(j['bufferViews']) - 1, 'componentType': 5126, 'count': len(x), 'type': kind, **more}); return len(j['accessors']) - 1
    clock = put(times, 'SCALAR', min=[0.0], max=[float(np.float32(long))])
    for side, (out, moved) in made.items():
        name = walk + '-' + side; j['animations'] = [x for x in j['animations'] if x['name'] != name]; new = {'name': name, 'samplers': [], 'channels': []}
        def add(node, path, sampler): new['samplers'].append(sampler); new['channels'].append({'sampler': len(new['samplers']) - 1, 'target': {'node': node, 'path': path}})
        for c in a['channels']:
            t = c['target']
            if (t['node'] in out and t['path'] == 'rotation') or (t['node'] in moved and t['path'] == 'translation'): continue
            add(t['node'], t['path'], dict(a['samplers'][c['sampler']]))
        for i, q in out.items():
            q = np.array(q); q[-1] = q[0]
            for k in range(1, len(q)):
                if q[k] @ q[k - 1] < 0: q[k] = -q[k]
            add(i, 'rotation', {'input': clock, 'interpolation': 'LINEAR', 'output': put(q, 'VEC4')})
        for i, v in moved.items(): v[-1] = v[0]; add(i, 'translation', {'input': clock, 'interpolation': 'LINEAR', 'output': put(v, 'VEC3')})
        j['animations'].append(new)
    print(f"{walk}-left/-right pace {pace:.2f} share {share:.2f} spread {spread * 100:.0f} cm apart {apart:.2f} leg too short by {short * 100:.1f} cm"); return pace

SCALE = 1.0
if __name__ == '__main__':
    f = Figure(sys.argv[1])
    hip = f.at.get('hips', f.at.get('a-hips')); rest = f.world([[np.array(n.get('translation', [0, 0, 0]), float), np.array(n.get('rotation', [0, 0, 0, 1]), float), np.ones(3)] for n in f.nodes])[0][hip][1]; SCALE = max(0.7, rest / 0.95)
    for w in sys.argv[3:]: n, k, who, z, m = (w.split(':') + ['', '', '', ''])[:5]; sideways(f, n, float(k) if k else None, who, float(z or 0), float(m) if m else None)
    save(sys.argv[2], f.j, f.raw)
