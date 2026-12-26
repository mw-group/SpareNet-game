"""The small pieces that hide where walls meet the ground and each other: python3 art/joints.py
Writes assets/parts/{band,shade,stone,arris,brow}-*.glb and prints the table of the joints painted in masonry.jpg (for joints.ts).
Stage directions here: X along the wall, Y up, Z out of it. The file keeps -X, as stage3d turns it round."""
import json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent.parent
OUT = HERE / 'assets/parts'; SHEETS = HERE / 'assets/sheets'

class Mesh:
    def __init__(self): self.p, self.n, self.c, self.u, self.i = [], [], [], [], []
    def poly(self, pts, look, light, uv=None, n=None):
        """A flat polygon that faces `look`; `n` is the way it takes the light, else its own."""
        q = [np.array([-a, b, c], float) for a, b, c in pts]; g = np.cross(q[1] - q[0], q[2] - q[0]); g /= np.linalg.norm(g) or 1
        l = np.array([-look[0], look[1], look[2]], float); order = list(range(len(q)))
        if g @ l < 0: g = -g; order.reverse()
        m = g if n is None else np.array([-n[0], n[1], n[2]], float); base = len(self.p); ls = light if isinstance(light, (list, tuple)) else [light] * len(q)
        for k in range(len(q)):
            self.p.append(q[k]); self.n.append(m / np.linalg.norm(m)); self.c.append([ls[k]] * 3 + [1]); self.u.append(uv[k] if uv else (0, 0))
        for k in range(1, len(q) - 1): self.i += [base + order[0], base + order[k], base + order[k + 1]]
    def save(self, name, uv=False):
        P, N, C, U = (np.array(v, '<f4') for v in (self.p, self.n, self.c, self.u)); I = np.array(self.i, '<u2')
        # Corners that are the same are kept once.
        rows, back = np.unique(np.round(np.hstack([P, N, C, U]), 5), axis=0, return_inverse=True); back = back.reshape(-1); P, N, C, U = (rows[:, a:b].astype('<f4') for a, b in ((0, 3), (3, 6), (6, 10), (10, 12))); I = back[I].astype('<u2')
        C = np.round(np.clip(C, 0, 1) * 65535).astype('<u2'); blobs = [P, N, C] + ([U] if uv else []) + [I]; data, views, acc = b'', [], []
        for k, b in enumerate(blobs):
            raw = b.tobytes(); views.append({'buffer': 0, 'byteOffset': len(data), 'byteLength': len(raw)}); data += raw + b'\0' * (-len(raw) % 4)
            a = {'bufferView': k, 'componentType': 5123 if b.dtype == '<u2' else 5126, 'count': int(b.size if b is I else len(b)), 'type': 'SCALAR' if b is I else ['', '', 'VEC2', 'VEC3', 'VEC4'][b.shape[1]]}
            if b is C: a['normalized'] = True
            if k == 0: a['min'], a['max'] = P.min(0).tolist(), P.max(0).tolist()
            acc.append(a)
        attr = {'POSITION': 0, 'NORMAL': 1, 'COLOR_0': 2, **({'TEXCOORD_0': 3} if uv else {})}
        j = json.dumps({'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': name}], 'materials': [{'name': 'set'}], 'meshes': [{'name': 'hard', 'primitives': [{'attributes': attr, 'indices': len(blobs) - 1, 'material': 0}]}], 'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': len(data)}]}).encode(); j += b' ' * (-len(j) % 4)
        (OUT / f'{name}.glb').write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(data)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(data), b'BIN\0') + data); NAMES.append(name)
# PLAIN lies inside one stone both in masonry.jpg and in oldstone.jpg.
PLAIN = (0.535, 0.505, 0.618, 0.562); NAMES = []; UP = (0, 1, 0); FRONT = (0, 0, 1)

def grid(m, xs, rows, look, n):
    """`rows`: for each x the points and their light, from the wall outwards or from the foot up."""
    for a in range(len(xs) - 1):
        for b in range(len(rows[0]) - 1):
            q = [rows[a][b], rows[a + 1][b], rows[a + 1][b + 1], rows[a][b + 1]]; m.poly([(xs[a if k in (0, 3) else a + 1],) + tuple(v[:2]) for k, v in enumerate(q)], look, [v[2] for v in q], n=n)

# The foot of a wall, 0.5 m: dark below, above exactly as light as the wall behind it is there (linear 0.559; 0.375 in a corner). TOP is in joints of dress.ts too.
TOP, DARK = 0.559, 0.375
for name, ends, mids in (('band-a', (1, 1), ()), ('band-b', (1, 1), ()), ('band-l', (0, 1), (0.6,)), ('band-r', (1, 0), (0.6,)), ('band-k', (0, 0), (0.5,))):
    m = Mesh(); xs = [-0.5, *([0.05] if mids else []), 0.5]
    tops = np.interp(xs, [-0.5, 0.5], [TOP if e else DARK for e in ends]); hs = [0.5, *mids, 0.5]
    grid(m, xs, [[(0, 0, t * (0.16 + 0.24 * abs(h - 0.36))), (1, 0, t)] for t, h in zip(tops, hs)], FRONT, FRONT); m.save(name)

# The ground along it, dark at the wall, its own colour at the outer edge.
def shade(name, mids, outs, xs):
    m = Mesh(); hs, os = [0.36, *mids, 0.36], [1, *outs, 1]; grid(m, xs, [[(0, 0, 0.13), (0, h, 0.42), (0, o, 1)] for h, o in zip(hs, os)], UP, UP); m.save(name)
for name, xs, mids, outs in (('shade-a', [-0.5, -0.12, 0.5], (0.6,), (1.5,)), ('shade-b', [-0.5, 0.1, 0.5], (0.26,), (0.5,)), ('shade-d', [-0.5, -0.2, 0.17, 0.5], (0.56, 0.24), (1.45, 0.55)), ('shade-e', [-0.5, -0.27, 0.08, 0.5], (0.25, 0.62), (0.48, 1.55))): shade(name, mids, outs, xs)
m = Mesh(); a = [(1, 0), (0.62, 0.62), (0, 1)]  # round an outer corner: X and Z are both outside
for p, q in zip(a, a[1:]): m.poly([(0, 0, 0), (p[0] * 0.36, 0, p[1] * 0.36), (q[0] * 0.36, 0, q[1] * 0.36)], UP, [0.13, 0.42, 0.42], n=UP); m.poly([(p[0] * 0.36, 0, p[1] * 0.36), (p[0], 0, p[1]), (q[0], 0, q[1]), (q[0] * 0.36, 0, q[1] * 0.36)], UP, [0.42, 1, 1, 0.42], n=UP)
m.save('shade-c')

# What lies at the foot and what sticks out of the ends of cliffs is made by falls.py.
NAMES += ['fall-a', 'fall-b', 'fall-c', 'fall-k']

# The stones of the painted wall, one long and one short of every course, to be set round corners as whole stones.
H = np.asarray(Image.open(SHEETS / 'masonry-h.png').convert('L')).astype(float); S = H.shape[0]
row = H.mean(1); cuts = [r for r in range(S) if row[r] < 100 and row[r] == row[max(0, r - 6):r + 7].min()]
courses = []
for a, b in zip(cuts, cuts[1:] + [cuts[0] + S]):
    band = np.take(H, range(a + 6, b - 5), 0, mode='wrap'); col = np.median(band, 0); wide = np.concatenate([col, col, col]); js = [c for c in range(S) if col[c] < 110 and wide[c + S] == wide[c + S - 7:c + S + 8].min()]; js = [c for k, c in enumerate(js) if not k or c - js[k - 1] > 6]; courses.append((a, b, js))
print('courses', [(a, b, js) for a, b, js in courses])
TABLE = []
for n, (a, b, js) in enumerate(sorted(courses, key=lambda c: -c[1])):  # from the lowest up
    y, own = [round(4 - b * 4 / S, 4), round(4 - a * 4 / S, 4)], js
    # The course that goes over the edge of the picture borrows the stones of the one below it.
    if b > S: a, b, js = next(c for c in courses if c[1] == a)
    spans = [(p, q) for p, q in zip(js, js[1:]) if p > 2 and q < S - 2]; w = lambda s: (s[1] - s[0]) * 4 / S; best = {'l': min(spans, key=lambda s: abs(w(s) - 1.0)), 's': min(spans, key=lambda s: abs(w(s) - 0.55))}
    v0, v1 = (a + 0.5) / S, (min(b, S - 1) + 0.5) / S
    TABLE.append({'y': y, 'cut': [round(j * 4 / S, 3) for j in own], 'l': round(w(best['l']), 2), 's': round(w(best['s']), 2)})
    for kind, (p, q) in best.items():
        for side in 'lrb':
            if side == 'b' and kind == 's': continue
            u0, u1 = (p + 0.5) / S, (q + 0.5) / S; rim = 4.5 / S; m = Mesh()
            if side == 'b': X0, X1, U0, U1 = -0.5, 0.5, u0 + rim, u1 - rim
            elif side == 'r': X0, X1, U0, U1 = 0, 1, u0 + rim, u1
            else: X0, X1, U0, U1 = -1, 0, u0, u1 - rim
            m.poly([(X0, 0, 0), (X1, 0, 0), (X1, 1, 0), (X0, 1, 0)], FRONT, 1, [(U0, v1), (U1, v1), (U1, v0), (U0, v0)], n=FRONT)
            c = ((PLAIN[0] + PLAIN[2]) / 2, (PLAIN[1] + PLAIN[3]) / 2)
            if side != 'b': x = X1 if side == 'r' else X0; '' and m.poly([(x, 0, 0), (x, 1, 0), (x, 1, -1), (x, 0, -1)], (1 if side == 'r' else -1, 0, 0), 0.3, [c] * 4, n=FRONT)
            m.save(f'stone-{n}{kind}-{side}', True)

# The worn edge between two such stones. The corner is 0,0; one stone looks to +Z and ends at X -2, the other to +X and ends at Z -2.
for name, ys, ms in (('arris-a', [0, 1], [0.8, 0.3]), ('arris-b', [0, 1], [0.35, 0.9]), ('arris-c', [0, 1], [0.95, 0.6])):
    m = Mesh(); u = lambda y, k: (PLAIN[0] + k * 0.02, PLAIN[3] - y * (PLAIN[3] - PLAIN[1]))
    for k in range(len(ys) - 1):
        (a, b), (p, q) = ys[k:k + 2], ms[k:k + 2]
        for flat in (0, 1):
            e = (lambda y: (-2, y, 0)) if not flat else (lambda y: (0, y, -2)); m.poly([e(a), (-p, a, -p), (-q, b, -q), e(b)], (1, 0, 1), [0.56, 0.42, 0.42, 0.56], [u(a, 0), u(a, 1), u(b, 1), u(b, 0)], n=(0.35, 0, 1) if not flat else (1, 0, 0.35))
    m.save(name, True)

# Rock that stands out where two cliffs meet at a blunt corner: Z out of the corner, Y 0..1; its sides run into the cliffs.
for name, rings in (('knag-a', [(0, -0.8, (-0.36, 0.02), (0.3, 0.05), 0.75), (0.34, -1, (-0.42, 0.3), (0.34, 0.2), 0.9), (0.8, -0.85, (-0.24, 0.2), (0.46, 0.36), 1), (1, -0.6, (-0.3, 0.02), (0.3, 0.01), 0.7)]), ('knag-b', [(0, -0.6, (-0.3, 0.06), (0.36, 0.02), 0.9), (0.5, -0.9, (-0.5, 0.2), (0.2, 0.38), 0.95), (0.74, -1, (-0.4, 0.34), (0.36, 0.22), 0.8), (1, -0.75, (-0.3, 0.01), (0.25, 0.03), 0.6)])):
    m = Mesh(); P = [[(a, y, -0.42), (p[0], y, p[1]), (q[0], y, q[1]), (b, y, -0.42)] for y, a, p, q, b in rings]
    for lo, hi, l0, l1 in zip(P, P[1:], (0.72, 0.92, 1), (0.92, 1, 0.9)):
        for k, look in enumerate(((-0.6, 0, 1), (0, 0, 1), (0.6, 0, 1))): m.poly([lo[k], lo[k + 1], hi[k + 1]], look, [l0, l0, l1], n=(look[0] * 0.3, 0, 1)); m.poly([lo[k], hi[k + 1], hi[k]], look, [l0, l1, l1], n=(look[0] * 0.3, 0, 1))
    m.save(name)
# A flat stone that stands out of a wall: X and Y -0.5..0.5, Z 0..1; `slab` has ends.
for name in ('bar', 'slab'):
    m = Mesh(); m.poly([(-0.5, -0.5, 1), (0.5, -0.5, 1), (0.5, 0.5, 1), (-0.5, 0.5, 1)], FRONT, 1, n=FRONT)
    for y, l in ((-0.5, 0.24), (0.5, 0.9)): m.poly([(-0.5, y, 0), (0.5, y, 0), (0.5, y, 1), (-0.5, y, 1)], (0, y, 0), l, n=FRONT)
    if name == 'slab':
        for x in (-0.5, 0.5): m.poly([(x, -0.5, 0), (x, 0.5, 0), (x, 0.5, 1), (x, -0.5, 1)], (x, 0, 0), 0.6, n=FRONT)
    m.save(name)
# The broken upper edge of rock: a half of it for each side, up to the middle of the wall (Z -1).
for name, xs, hs in (('brow-a', [-0.5, -0.24, 0.03, 0.27, 0.5], [0.3, 0.82, 0.42, 1, 0.3]), ('brow-b', [-0.5, -0.31, -0.02, 0.33, 0.5], [0.3, 0.55, 1, 0.38, 0.3])):
    m = Mesh(); mid = [0.42, 0.7, 0.6, 0.72, 0.42]
    for k in range(4):
        x0, x1 = xs[k:k + 2]; m.poly([(x0, 0, 0), (x1, 0, 0), (x1, hs[k + 1], 0), (x0, hs[k], 0)], FRONT, 1, n=FRONT); m.poly([(x0, hs[k], 0), (x1, hs[k + 1], 0), (x1, mid[k + 1], -1)], UP, 0.8, n=FRONT); m.poly([(x0, hs[k], 0), (x1, mid[k + 1], -1), (x0, mid[k], -1)], UP, 0.8, n=FRONT)
    for x in (-0.5, 0.5): m.poly([(x, 0, 0), (x, 0.3, 0), (x, 0.42, -1), (x, 0, -1)], (x, 0, 0), 0.7, n=FRONT)
    m.save(name)
(Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/dev/stdout')).write_text(json.dumps({'names': NAMES, 'courses': TABLE}) + '\n')
