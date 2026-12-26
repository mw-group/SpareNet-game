"""Stones fallen from the walls, earth under them, and rocks that break the upright edge where a cliff ends: python3 art/falls.py
Writes assets/parts/fall-{a,b,c,k}.glb and spur-{a,b}.glb. The stones have the shapes of the five loose stones of roof-weight.glb.
Metres; X along the wall, Y up, Z out of it; the origin is where the wall meets the ground. The file keeps -X, as stage3d turns it round.
fall-k lies in an inner corner, walls along +X and +Z. spur-*: the edge is at 0,0, the rock lies towards -X and -Z, its height 1 is stretched."""
import json, struct, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent.parent
PARTS = HERE / 'assets/parts'; OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else PARTS
# This lies inside one stone both in masonry.jpg and in oldstone.jpg.
PLAIN = np.array([[0.535, 0.505], [0.618, 0.562]])
rnd = np.random.default_rng(11)

def loose():
    """The five loose stones of roof-weight.glb: corners and triangles, each about its middle, standing on 0, one metre at its widest."""
    b = (PARTS / 'roof-weight.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); body = b[28 + n:]; V, T, off = [], [], 0
    def read(i):
        a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; c = {'SCALAR': 1, 'VEC3': 3}[a['type']]
        return np.frombuffer(body, {5126: '<f4', 5123: '<u2', 5125: '<u4'}[a['componentType']], a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
    for m in d['meshes']:
        for p in m['primitives']: q = read(p['attributes']['POSITION']); V.append(q); T.append(read(p['indices']).reshape(-1, 3).astype(int) + off); off += len(q)
    V, back = np.unique(np.round(np.vstack(V), 3), axis=0, return_inverse=True); T = back.reshape(-1)[np.vstack(T)]; group = np.arange(len(V))
    while True:
        new = group.copy()
        for t in T: new[t] = new[t].min()
        if (new == group).all(): break
        group = new
    out = []
    for g in np.unique(group):
        t = T[group[T[:, 0]] == g]; ids = np.unique(t); p = V[ids]; size = np.ptp(p, axis=0)
        if len(t) > 10 or size.max() > 0.6: continue  # beams and ropes
        mid = (p.max(0) + p.min(0)) / 2; out.append(((p - [mid[0], p[:, 1].min(), mid[2]]) / max(size[0], size[2]), np.searchsorted(ids, t)))
    assert len(out) == 5, len(out); return out

class Mesh:
    def __init__(self): self.p, self.n, self.c, self.u, self.i = [], [], [], [], []
    def tri(self, pts, light, look, uv=None, n=None):
        """`look`: a way this side faces, so that it is never seen from behind."""
        q = np.array(pts, float); g = np.cross(q[1] - q[0], q[2] - q[0]); l = np.linalg.norm(g)
        if l < 1e-7: return
        g /= l; order = [0, 1, 2]
        if g @ np.array(look, float) < 0: g = -g; order = [0, 2, 1]
        m = g if n is None else np.array(n, float) / np.linalg.norm(n); flip = np.array([-1, 1, 1]); base = len(self.p)
        for k in range(3): self.p.append(q[k] * flip); self.n.append(m * flip); self.c.append([light[k]] * 3 + [1]); self.u.append(uv[k] if uv is not None else (0, 0))
        self.i += [base + order[0], base + order[2], base + order[1]]  # turned round with X
    def save(self, name, most, uv=True):
        assert len(self.i) // 3 <= most, (name, len(self.i) // 3)
        rows, back = np.unique(np.round(np.hstack([self.p, self.n, self.c, self.u]), 5), axis=0, return_inverse=True); P, N, C, U = (rows[:, a:b].astype('<f4') for a, b in ((0, 3), (3, 6), (6, 10), (10, 12))); I = back.reshape(-1)[self.i].astype('<u2')
        C = np.round(np.clip(C, 0, 1) * 65535).astype('<u2'); data, views, acc = b'', [], []
        for k, b in enumerate([P, N, C] + ([U] if uv else []) + [I]):
            raw = b.tobytes(); views.append({'buffer': 0, 'byteOffset': len(data), 'byteLength': len(raw)}); data += raw + b'\0' * (-len(raw) % 4)
            a = {'bufferView': k, 'componentType': 5123 if b.dtype == '<u2' else 5126, 'count': int(b.size if b is I else len(b)), 'type': 'SCALAR' if b is I else ['', '', 'VEC2', 'VEC3', 'VEC4'][b.shape[1]]}
            if b is C: a['normalized'] = True
            if k == 0: a['min'], a['max'] = P.min(0).tolist(), P.max(0).tolist()
            acc.append(a)
        attr = {'POSITION': 0, 'NORMAL': 1, 'COLOR_0': 2, **({'TEXCOORD_0': 3} if uv else {})}
        j = json.dumps({'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': name}], 'materials': [{'name': 'set'}], 'meshes': [{'name': 'hard', 'primitives': [{'attributes': attr, 'indices': len(acc) - 1, 'material': 0}]}], 'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': len(data)}]}).encode(); j += b' ' * (-len(j) % 4)
        (OUT / f'{name}.glb').write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(data)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(data), b'BIN\0') + data); print(name, len(self.i) // 3, 'triangles', np.round(P.min(0), 2), np.round(P.max(0), 2))

STONES = loose()
def plain(q):
    """Places inside PLAIN, the picture as large as on the walls (4 m), pushed back where it would leave it."""
    span = PLAIN[1] - PLAIN[0]; w = np.array(q, float) / 4; w = w - w.min(0); w = w * min(1, *(span / np.maximum(np.ptp(w, axis=0), 1e-6))); return PLAIN[0] + w + rnd.uniform(0, 1, 2) * (span - np.ptp(w, axis=0))
def stone(m, kind, x, z, size, high, turn, tip=0.0, sunk=0.02, corner=False):
    """One loose stone: how wide, how high, turned and tipped (degrees). What nobody sees is left out: its underside and what looks at the wall."""
    V, T = STONES[kind]; p = V * [size, high / np.ptp(V[:, 1]), size]; a, b = np.radians(turn), np.radians(tip)
    p = p @ np.array([[np.cos(b), np.sin(b), 0], [-np.sin(b), np.cos(b), 0], [0, 0, 1]]); p = p @ np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); p[:, 1] -= p[:, 1].min() + sunk; p += [x, 0, z]
    p[:, 2] = np.maximum(p[:, 2], 0.0); 
    if corner: p[:, 0] = np.maximum(p[:, 0], 0.0)
    mid = p.mean(0); top = p[:, 1].max(); shade = rnd.uniform(0.88, 1)
    for t in T:
        q = p[t]; g = np.cross(q[1] - q[0], q[2] - q[0]); l = np.linalg.norm(g)
        if l < 1e-6: continue
        g /= l; out = q.mean(0) - mid
        if g @ out < 0: g = -g
        if g[1] < -0.6 or (g[2] < -0.8 and mid[2] < 0.3) or (corner and g[0] < -0.8 and mid[0] < 0.3): continue
        lit = 0.55 + 0.35 * max(0, g[1]) ; h = np.clip(q[:, 1] / top, 0, 1); side = [0, 2] if g[1] > 0.6 else ([0, 1] if abs(g[2]) > abs(g[0]) else [2, 1])
        m.tri(q, shade * (0.15 + (lit - 0.15) * h ** 0.8), g, plain(q[:, side]))
def earth(m, inner, outer):
    """Earth under them: a line where it leans on the wall and one, uneven, where it runs out 4 cm under the ground."""
    at = lambda p: 0.3 if p[1] > 0 else 0.7; uv = lambda q: plain(np.array(q)[:, [0, 2]])
    for k in range(len(inner) - 1):
        a, b, c, d = inner[k], inner[k + 1], outer[k + 1], outer[k]
        for q in ((a, b, c), (a, c, d)): m.tri(q, [at(v) for v in q], (0, 1, 0), uv(q), n=(0, 1, 0))
D = -0.04
def bank(xs, highs, outs): return [(x, max(h, D) if h else D, 0) for x, h in zip(xs, highs)], [(x * 1.0, D, max(o, 0.03)) for x, o in zip(xs, outs)]

m = Mesh(); earth(m, *bank([-0.92, -0.5, -0.12, 0.3, 0.62, 0.9], [0, 0.1, 0.14, 0.08, 0.05, 0], [0.05, 0.56, 0.8, 0.5, 0.6, 0.06]))
stone(m, 2, -0.2, 0.24, 0.48, 0.25, 25, 7); stone(m, 0, 0.27, 0.2, 0.27, 0.15, -40, -6); stone(m, 1, -0.02, 0.62, 0.17, 0.09, 70); stone(m, 3, 0.62, 0.36, 0.12, 0.08, 15); m.save('fall-a', 48)
m = Mesh(); earth(m, *bank([-0.9, -0.55, -0.2, 0.22, 0.6, 0.92], [0, 0.05, 0.08, 0.15, 0.09, 0], [0.06, 0.5, 0.36, 0.74, 0.6, 0.04]))
stone(m, 4, 0.3, 0.22, 0.45, 0.2, -18, -9); stone(m, 3, -0.16, 0.17, 0.24, 0.17, 50, 8); stone(m, 2, 0.12, 0.55, 0.16, 0.1, 110); stone(m, 1, -0.58, 0.34, 0.14, 0.07, 20); m.save('fall-b', 48)
m = Mesh(); earth(m, *bank([-0.6, -0.22, 0.2, 0.6], [0, 0.07, 0.05, 0], [0.04, 0.46, 0.34, 0.05]))
stone(m, 0, -0.1, 0.16, 0.28, 0.16, 35, 6); stone(m, 3, 0.22, 0.24, 0.13, 0.08, -20); m.save('fall-c', 32)
m = Mesh()  # in the corner: the earth goes round from one wall to the other, highest where they meet
rim = [(0.97, D, 0.02), (0.72, D, 0.34), (0.62, D, 0.62), (0.3, D, 0.66), (0.02, D, 0.95)]; wall = [(0.95, D, 0), (0.5, 0.09, 0), (0, 0.2, 0), (0, 0.11, 0.46), (0, D, 0.94)]; earth(m, wall, rim)
stone(m, 2, 0.27, 0.24, 0.46, 0.25, 40, 6, corner=True); stone(m, 4, 0.58, 0.18, 0.24, 0.13, -12, -8, corner=True); stone(m, 1, 0.17, 0.62, 0.21, 0.12, 80, corner=True); stone(m, 3, 0.55, 0.5, 0.12, 0.07, 30, corner=True); m.save('fall-k', 44)

def spur(name, blocks):
    """Rocks that stand out of the edge one above the other. Each hangs over the one below it, has a broken ledge on top and runs out along both faces of the rock."""
    m = Mesh()
    for y0, y1, x, z, lean, ex, ez in blocks:
        lo, hi = (x * lean, y0, z * lean), (x, y1 - 0.07, z); a0, a1, b0, b1 = (-ex, y0 + 0.05, 0), (-ex * 0.6, y1, 0), (0, y0 + 0.03, -ez), (0, y1 - 0.03, -ez * 0.55)
        L = lambda p: 0.5 + 0.45 * (p[1] - y0) / (y1 - y0)
        for q, look in (((a0, lo, hi), (0, 0, 1)), ((a0, hi, a1), (0, 0, 1)), ((lo, b0, b1), (1, 0, 0)), ((lo, b1, hi), (1, 0, 0))): m.tri(q, [L(p) for p in q], look)
        m.tri((a1, hi, b1), [1, 1, 1], (0, 1, 0))
    m.save(name, 16, False)
spur('spur-a', [(0, 0.3, 0.35, 0.28, 0.85, 0.75, 0.5), (0.24, 0.66, 0.2, 0.35, 0.5, 0.45, 0.8), (0.6, 1, 0.24, 0.12, 0.3, 0.6, 0.35)]); spur('spur-b', [(0, 0.44, 0.27, 0.35, 0.8, 0.5, 0.75), (0.37, 0.62, 0.35, 0.16, 0.6, 0.8, 0.4), (0.57, 1, 0.13, 0.25, 0.3, 0.35, 0.6)])
