"""Measures the change from every move into every other as the game blends them: python3 dance/joins.py assets/rin.glb [fade seconds ...]
'still' is the old way (from the frozen pose, evenly), 'flow' the way of the game (the old move runs on, eased at both ends)."""
import json, struct, sys
import numpy as np
from bake import load
from moves import M

T = {5122: '<i2', 5126: '<f4'}; K = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}; RATE = 60
j, data = load(sys.argv[1]); nodes = j['nodes']; parent = {c: i for i, n in enumerate(nodes) for c in n.get('children', [])}; at = {n.get('name'): i for i, n in enumerate(nodes)}
def read(i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = K[a['type']]
    x = np.frombuffer(bytes(data), T[a['componentType']], a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k).astype(float)
    return x / 32767 if a.get('normalized') else x
clips = {}
for c in j['animations']:
    tr = {}
    for ch in c['channels']: s = c['samplers'][ch['sampler']]; tr[ch['target']['node'], ch['target']['path']] = read(s['output'])
    clips[c['name']] = tr
def mix(a, b, k, turn):
    if turn: b = np.where((a * b).sum(-1, keepdims=True) < 0, -b, b)
    v = a + (b - a) * k; return v / np.linalg.norm(v, axis=-1, keepdims=True) if turn else v
def sample(name, sec):
    out = {}
    for key, v in clips[name].items():
        f = (sec * 30) % (len(v) - 1); i = np.floor(f).astype(int); out[key] = mix(v[i], v[i + 1], (f - i)[:, None], key[1] == 'rotation')
    return out
def rot(q, v):
    u = q[:, :3]; return v + 2 * np.cross(u, np.cross(u, v) + q[:, 3:] * v)
def mul(a, b):
    return np.c_[a[:, 3:] * b[:, :3] + b[:, 3:] * a[:, :3] + np.cross(a[:, :3], b[:, :3]), a[:, 3:] * b[:, 3:] - (a[:, :3] * b[:, :3]).sum(1, keepdims=True)]
def world(p, n):
    G = {}
    def go(i):
        if i not in G:
            q = p.get((i, 'rotation'), np.tile(np.array(nodes[i].get('rotation', [0, 0, 0, 1]), float), (n, 1))); t = p.get((i, 'translation'), np.tile(np.array(nodes[i].get('translation', [0, 0, 0]), float), (n, 1)))
            if i in parent: Q, P = go(parent[i]); G[i] = mul(Q, q), P + rot(Q, t)
            else: G[i] = q, t
        return G[i]
    return {b: go(at[b])[1] for b in ('footL', 'footR', 'toesL', 'toesR', 'handL', 'handR', 'hips', 'head')}
def join(a, end, b, fade, flow):
    """Pictures from 0.25 s before the change to 0.25 s after the fade."""
    t = np.arange(-.25, fade + .25, 1 / RATE); n = len(t); k = np.clip(t / fade, 0, 1); k = (k * k * (3 - 2 * k) if flow else k)[:, None]
    A = sample(a, end + (t if flow else np.minimum(t, 0))); B = sample(b, np.maximum(t, 0)); return t, world({x: mix(A[x], B[x], k, x[1] == 'rotation') for x in A}, n)
rest = world({}, 1); floor = {b: rest[b][0, 1] for b in rest}
if __name__ == '__main__':
    fades = [float(v) for v in sys.argv[2:]] or [.34]
    for flow, fade in [(False, .34)] + [(True, f) for f in fades]:
        rows = []
        for a in M:
            for b in M:
                if a == b or a == 'pose' or (b == 'wait' and a == 'slip'): continue
                for end in {2.0, M[a]['beats'] / 2}:
                    t, X = join(a, end, b, fade, flow); slide = low = 0
                    for s in 'LR':
                        x = X['toes' + s]; v = np.linalg.norm(np.diff(x[:, [0, 2]], axis=0), axis=1) * RATE; on = x[1:, 1] < floor['toes' + s] + .025; slide = max(slide, np.where(on, v, 0).sum() / RATE); low = min(low, (X['foot' + s][:, 1] - floor['foot' + s]).min(), (x[:, 1] - floor['toes' + s]).min())
                    jerk = max(np.abs(np.linalg.norm(np.diff(X[h], 2, axis=0), axis=1)).max() * RATE ** 2 for h in ('handL', 'handR', 'head'))
                    rows.append((slide * 100, low * 100, jerk, f'{a}>{b}@{end:g}'))
        v = np.array([r[:3] for r in rows]); print(f"{'flow ' if flow else 'still'} {fade:.2f}s  foot slid {np.median(v[:, 0]):.1f} cm, worst {v[:, 0].max():.0f}; sunk worst {v[:, 1].min():.1f} cm; jolt {np.median(v[:, 2]):.0f}, worst {v[:, 2].max():.0f} m/s2")
        for r in sorted(rows, reverse=True)[:6]: print('    %4.0f cm %5.1f cm %4.0f  %s' % r)
        for r in sorted(rows, key=lambda r: r[1])[:3]: print('  low %3.0f cm %5.1f cm %4.0f  %s' % r)
