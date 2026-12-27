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

# Iron rubbed bright at the height of the shoulders, on the lowest 1.7 m of a wall: at its edges, which waver, as light as the wall is there, between them up to 1.33 times its colour (irons in dress.ts). On whitewash (wipe) up to 1.14 times (limed).
for name, (l, r), SAME in (('rub', (1, 1), 1.33 ** -2.2), ('rub-l', (0, 1), 1.33 ** -2.2), ('rub-r', (1, 0), 1.33 ** -2.2), ('wipe', (1, 1), 1.14 ** -2.2), ('wipe-l', (0, 1), 1.14 ** -2.2), ('wipe-r', (1, 0), 1.14 ** -2.2)):
    m = Mesh(); xs = [-0.5, -0.22, 0.12, 0.5]; there = lambda x, y: SAME * (DARK + ((l + (r - l) * (x + 0.5)) * (1 - DARK)) * y / 1.7); rows = []
    for x, low, high, most in zip(xs, (0.84, 0.72, 0.95, 0.84), (1.6, 1.66, 1.5, 1.6), (0.86, 0.95, 0.72, 0.86)):
        k = min(1, (l + (r - l) * (x + 0.5)) * 1.6); mids = [low + (high - low) * q for q in (0.4, 0.68)]; rows.append([(low, 0, there(x, low)), *([(low + 0.13, 0, there(x, low + 0.13) * (1 - 0.16 * k))] if name[0] == 'w' else []), *[(y, 0, there(x, y) + max(0, 1 - there(x, y)) * k) for y in mids[1:] if name[0] == 'w'], *[(y, 0, there(x, y) + max(0, most - there(x, y)) * k) for y in mids if name[0] == 'r'], (high, 0, there(x, high))])
    if name[0] == 'w': del xs[2], rows[2]
    grid(m, xs, rows, FRONT, FRONT); m.save(name)

# The ground along it, dark at the wall, its own colour at the outer edge.
def shade(name, mids, outs, xs):
    m = Mesh(); hs, os = [0.36, *mids, 0.36], [1, *outs, 1]; grid(m, xs, [[(0, 0, 0.13), (0, h, 0.42), (0, o, 1)] for h, o in zip(hs, os)], UP, UP); m.save(name)
for name, xs, mids, outs in (('shade-a', [-0.5, -0.12, 0.5], (0.6,), (1.5,)), ('shade-b', [-0.5, 0.1, 0.5], (0.26,), (0.5,)), ('shade-d', [-0.5, -0.2, 0.17, 0.5], (0.56, 0.24), (1.45, 0.55)), ('shade-e', [-0.5, -0.27, 0.08, 0.5], (0.25, 0.62), (0.48, 1.55))): shade(name, mids, outs, xs)
m = Mesh(); a = [(1, 0), (0.62, 0.62), (0, 1)]  # round an outer corner: X and Z are both outside
for p, q in zip(a, a[1:]): m.poly([(0, 0, 0), (p[0] * 0.36, 0, p[1] * 0.36), (q[0] * 0.36, 0, q[1] * 0.36)], UP, [0.13, 0.42, 0.42], n=UP); m.poly([(p[0] * 0.36, 0, p[1] * 0.36), (p[0], 0, p[1]), (q[0], 0, q[1]), (q[0] * 0.36, 0, q[1] * 0.36)], UP, [0.42, 1, 1, 0.42], n=UP)
m.save('shade-c')
m = Mesh(); q, L = [0, 0.36, 1], [0.13, 0.42, 1]  # in the corner of a room: as dark as the darker of the two walls makes it
for i in range(2):
    for k in range(2):
        a, b, c, d = [(q[i + u], 0, q[k + v], L[min(i + u, k + v)]) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
        for t in ((a, b, c), (a, c, d)): m.poly([w[:3] for w in t], UP, [w[3] for w in t], n=UP)
m.save('shade-i')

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
# The bare stones at the foot of a whitewashed wall, no two alike: X -0.5..0.5 to be drawn about 4.4 m long, in metres up and outwards. No backs: there are hundreds of them.
for name, stones in (('plinth-a', ((-0.5, -0.24, 0.42, 0.06), (-0.24, 0.12, 0.33, 0.05), (0.12, 0.5, 0.5, 0.07))), ('plinth-b', ((-0.5, -0.08, 0.36, 0.05), (-0.08, 0.17, 0.52, 0.07), (0.17, 0.5, 0.4, 0.06)))):
    m = Mesh()
    for a, b, h, z in stones: a += 0.003; b -= 0.003; m.poly([(a, 0, z), (b, 0, z), (b - 0.004, h - 0.02, z), (a + 0.005, h, z)], FRONT, [0.3, 0.3, 0.86, 0.86], n=FRONT); m.poly([(a + 0.005, h, z), (b - 0.004, h - 0.02, z), (b, h + 0.01, 0), (a, h + 0.02, 0)], (0, 1, 0.2), [1, 1, 0.3, 0.3], n=FRONT); [m.poly([(x, 0, 0), (x, 0, z), (x, t, z), (x, t + 0.02, 0)], (x - (a + b) / 2, 0, 0), [0.24, 0.24, 0.6, 0.5], n=FRONT) for x, t in ((a, h), (b, h - 0.01))]  # one looks along the wall, and in behind the taller one
    m.save(name)
# The broken upper edge of rock: a half of it for each side, up to the middle of the wall (Z -1).
for name, xs, hs in (('brow-a', [-0.5, -0.24, 0.03, 0.27, 0.5], [0.3, 0.82, 0.42, 1, 0.3]), ('brow-b', [-0.5, -0.31, -0.02, 0.33, 0.5], [0.3, 0.55, 1, 0.38, 0.3])):
    m = Mesh(); mid = [0.42, 0.7, 0.6, 0.72, 0.42]
    for k in range(4):
        x0, x1 = xs[k:k + 2]; m.poly([(x0, 0, 0), (x1, 0, 0), (x1, hs[k + 1], 0), (x0, hs[k], 0)], FRONT, 1, n=FRONT); m.poly([(x0, hs[k], 0), (x1, hs[k + 1], 0), (x1, mid[k + 1], -1)], UP, 0.8, n=FRONT); m.poly([(x0, hs[k], 0), (x1, mid[k + 1], -1), (x0, mid[k], -1)], UP, 0.8, n=FRONT)
    for x in (-0.5, 0.5): m.poly([(x, 0, 0), (x, 0.3, 0), (x, 0.42, -1), (x, 0, -1)], (x, 0, 0), 0.7, n=FRONT)
    m.save(name)
# ───── Small things, each on a piece of the picture its area has anyway: x0, y0, x1, y1 in points of 1024 ─────
def spot(x0, y0, x1, y1): return lambda u, v: ((x0 + (x1 - x0) * u) / 1024, (y1 + (y0 - y1) * v) / 1024)
LEAD, SMALL, CLOTH, BRONZE = spot(518, 863, 740, 1018), spot(904, 939, 1018, 1018), spot(532, 822, 756, 1020), spot(770, 890, 1012, 956)
def round_(m, ring, uv, sides=14):
    """Rings round the Y axis: radius, height, light. The picture runs up it, and to and fro round it."""
    a = [2 * np.pi * k / sides for k in range(sides + 1)]; to = lambda k: abs((k * 4 / sides) % 2 - 1); top = max(r[1] for r in ring); low = min(r[1] for r in ring)
    for (r0, y0, l0), (r1, y1, l1) in zip(ring, ring[1:]):
        for k in range(sides):
            c = (np.cos((a[k] + a[k + 1]) / 2), 0.25, np.sin((a[k] + a[k + 1]) / 2)); v0, v1 = (y0 - low) / (top - low), (y1 - low) / (top - low)
            m.poly([(r0 * np.cos(a[k]), y0, r0 * np.sin(a[k])), (r0 * np.cos(a[k + 1]), y0, r0 * np.sin(a[k + 1])), (r1 * np.cos(a[k + 1]), y1, r1 * np.sin(a[k + 1])), (r1 * np.cos(a[k]), y1, r1 * np.sin(a[k]))], c, [l0, l0, l1, l1], [uv(v0, to(k)), uv(v0, to(k + 1)), uv(v1, to(k + 1)), uv(v1, to(k))])
# An ingot, 1 x 1 x 1 on the ground: narrower above, its edges knocked blunt.
m = Mesh(); a, b = 0.5, 0.42; q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
m.poly([(x * b, 1, z * 0.36) for x, z in q], UP, 0.72, [LEAD((x + 1) / 2, (z + 1) / 2) for x, z in q])
for k in range(4):
    (x0, z0), (x1, z1) = q[k], q[(k + 1) % 4]; uv = LEAD if z0 == z1 else SMALL; m.poly([(x0 * a, 0, z0 * a), (x1 * a, 0, z1 * a), (x1 * b, 1, z1 * 0.36), (x0 * b, 1, z0 * 0.36)], (x0 + x1, 0, z0 + z1), [0.3, 0.3, 0.52, 0.52], [uv(0, 0), uv(1, 0), uv(1, 1), uv(0, 1)])
m.save('ingot', True)
# A cloth hung by its corners: 1 x 1, it sags between the pegs and its lower edge is uneven. Z in metres.
m = Mesh(); xs = [-0.5, -0.3, -0.08, 0.14, 0.33, 0.5]; tops = [1, 0.965, 0.94, 0.945, 0.97, 1]; ends = [0.05, 0, 0.035, 0.01, 0.045, 0.015]; out = [(0, 0.03), (0.03, 0.1), (-0.02, -0.06), (0.02, 0.08), (-0.03, -0.05), (0, 0.04)]
for k in range(5):
    p = [(xs[k], ends[k], out[k][1]), (xs[k + 1], ends[k + 1], out[k + 1][1]), (xs[k + 1], tops[k + 1], out[k + 1][0]), (xs[k], tops[k], out[k][0])]; uv = [CLOTH(x + 0.5, y) for x, y, _ in p]; l = [0.76 if out[i][1] > 0 else 0.62 for i in (k, k + 1, k + 1, k)]
    m.poly(p, FRONT, l, uv, n=FRONT); m.poly(p, (0, 0, -1), [v * 0.82 for v in l], uv, n=(0, 0, -1))
m.save('cloth', True)
# The bell, from its rim up, and the horn: it lies, its mouth towards +X. It hangs beside the great pan, of the same dark iron as its rim (beamset.jpg).
HORN = lambda u, v: (0.03 + 0.58 * u, 0.5 + 0.21 * v)
m = Mesh(); round_(m, [(0.98, 0, 0.75), (0.86, 0.3, 0.95), (0.62, 1.1, 0.85), (0.42, 1.7, 0.7), (0.14, 1.94, 1), (0.1, 2.66, 0.6)], BRONZE); m.save('bell', True)
m = Mesh(); round_(m, [(1.42, 0, 1), (0.98, 0.32, 0.6), (0.52, 0.94, 0.8), (0.26, 1.84, 0.7), (0.2, 2.54, 0.5)], HORN, 20)
# It is cast, not folded: the light goes round it without a step. Its flare opens towards the mouth.
m.n = [np.array([p[0], np.interp(p[1], [0, 0.32, 0.94, 1.84, 2.54], [1.3, 1, 0.5, 0.15, 0.08]) * np.hypot(p[0], p[2]), p[2]]) for p in m.p]; m.n = [n / np.linalg.norm(n) for n in m.n]
m.p = [np.array([p[1], p[0], p[2]]) for p in m.p]; m.n = [np.array([n[1], n[0], n[2]]) for n in m.n]; m.i = [m.i[k + j] for k in range(0, len(m.i), 3) for j in (0, 2, 1)]
# Its inside, darker and darker to where it ends.
IN = [(1.4, 0.0, 0.75), (0.96, 0.33, 0.42), (0.5, 0.95, 0.2), (0.24, 1.7, 0.07)]; A = [2 * np.pi * k / 20 for k in range(21)]
for (r0, y0, l0), (r1, y1, l1) in zip(IN, IN[1:]):
    for k in range(20): c = (np.cos((A[k] + A[k + 1]) / 2), np.sin((A[k] + A[k + 1]) / 2)); m.poly([(-y0, r0 * np.cos(A[k]), r0 * np.sin(A[k])), (-y0, r0 * np.cos(A[k + 1]), r0 * np.sin(A[k + 1])), (-y1, r1 * np.cos(A[k + 1]), r1 * np.sin(A[k + 1])), (-y1, r1 * np.cos(A[k]), r1 * np.sin(A[k]))], (0.3, -c[0], -c[1]), [l0, l0, l1, l1], [HORN(0.5, 0.2)] * 4)
m.poly([(-1.7, 0.24 * np.cos(q), 0.24 * np.sin(q)) for q in A[:20]], (1, 0, 0), 0.07, [HORN(0.5, 0.2)] * 20); m.save('horn', True)
# ───── The crest of a cliff seen from afar, 4 m along X, 1 high, as thick as Z -1 to 1: peaks and gaps, no level line ─────
def ridge(name, line):
    m = Mesh()
    for (x0, y0, z0), (x1, y1, z1) in zip(line, line[1:]):
        for d in (1, -1): m.poly([(x0, -0.1, d), (x1, -0.1, d), (x1, y1, z1), (x0, y0, z0)], (0, 0.4, d), [0.82, 0.82, 1, 0.9])
    m.save(name)
ridge('ridge-a', [(-2.05, 0.12, 0), (-1.5, 0.62, 0.3), (-0.9, 0.5, -0.2), (-0.35, 1, 0.1), (0.5, 0.34, 0.35), (1.1, 0.56, -0.3), (2.05, 0.1, 0)])
ridge('ridge-b', [(-2.05, 0.1, 0), (-1.2, 0.3, -0.3), (-0.5, 0.24, 0.2), (0.3, 0.7, -0.1), (0.9, 0.88, 0.25), (1.45, 0.36, 0.1), (2.05, 0.12, 0)])
# ───── Lead that ran to the foot of a wall and stopped: 4 m along X, the wall at Z 0. EVEN is the light at which it is as grey as the pool; where the pool is white (names in -w) that is 1 ─────
EVEN = 0.6
# The ceiling of a room, 4 m of it, 1 m deep: boards, dark where the three beams lie that ceilings() in dress.ts puts under them.
m = Mesh(); xs = [-2, -1.75, -1.33, -0.91, -0.42, 0, 0.42, 0.91, 1.33, 1.75, 2]; ls = [0.24, 0.2, 0.07, 0.2, 0.2, 0.07, 0.2, 0.2, 0.07, 0.2, 0.24]
for (a, p), (b, q) in zip(zip(xs, ls), zip(xs[1:], ls[1:])): m.poly([(a, 0, -0.5), (b, 0, -0.5), (b, 0, 0.5), (a, 0, 0.5)], (0, -1, 0), [p, q, q, p], n=UP)
m.save('ceiling')

# What a lit window in the ground throws round it and into the air above, painted with lit.png: a pool, and two low faint ones upright that cross: light in dust, no flame.
m = Mesh(); w, d, h = 2.1, 1.8, 0.8; full = [(0, 0), (1, 0), (1, 1), (0, 1)]; half = [(0.1, 0.3), (0.9, 0.3), (0.9, 0.04), (0.1, 0.04)]
m.poly([(-w, 0.045, -d), (w, 0.045, -d), (w, 0.045, d), (-w, 0.045, d)], UP, 1, uv=full, n=UP)
for a, b in ((1.5, 0.5), (1.5, -0.5)): m.poly([(-a, 0.02, -b), (a, 0.02, b), (a, h, b), (-a, h, -b)], (b, 0, -a), 0.98, uv=half, n=UP)
m.save('underglow', uv=True)

# The edge of an old felt, a metre long, that has curled up and over: it lies along x and curls towards +z, onto the felt.
m = Mesh(); ROLL = [(-0.07, 0.0), (-0.085, 0.06), (-0.03, 0.105), (0.05, 0.08), (0.07, 0.03)]
for (z0, y0), (z1, y1), k in zip(ROLL, ROLL[1:], (0.7, 0.95, 1, 0.55)): m.poly([(-0.5, y0, z0), (0.5, y0, z0), (0.5, y1, z1), (-0.5, y1, z1)], (0, z1 - z0, y0 - y1), k)
for side in (-0.5, 0.5): m.poly([(side, y, z) for z, y in ROLL], (side, 0, 0), 0.45)
m.save('roll')

def white(m, name): m.c = [[{0.14: 0.16, 0.36: 0.3, 0.44: 0.52}.get(c[0], min(1, 1 - (EVEN - c[0]) * 2.4))] * 3 + [1] for c in m.c]; m.save(name + '-w')
def shore(name, gaps, highs, wides):
    """`gaps`: how far from the wall it stopped; `highs`: how thick its edge is; `wides`: where it is level again. Both ends are alike in all of them."""
    m = Mesh(); xs = np.linspace(-2, 2, len(gaps) + 2); g, h, w = [0.16, *gaps, 0.16], [0.045, *highs, 0.045], [1.3, *wides, 1.3]
    grid(m, xs, [[(0, 0, 0.14), (b * 0.9, a + 0.04 + b * 0.5, 0.36), (b * 0.8, a + 0.5 + b, 0.44), (-0.012, c + 0.3, EVEN)] for a, b, c in zip(g, h, w)], UP, UP); m.save(name); white(m, name)
shore('shore-a', (0.06, 0.02, 0.2, 0.34, 0.1), (0.07, 0.09, 0.05, 0.03, 0.06), (1.05, 1.5, 1.9, 1.35, 0.9))
shore('shore-b', (0.3, 0.42, 0.24, 0.03, 0.05), (0.03, 0.035, 0.05, 0.085, 0.07), (1.7, 1.45, 0.95, 1.1, 1.6))
shore('shore-c', (0.05, 0.22, 0.1, 0.3, 0.02), (0.06, 0.04, 0.075, 0.035, 0.08), (1.6, 1.1, 1.4, 2.0, 1.55))
# The same for a pool seen from high above.
m = Mesh(); grid(m, [-2, -1.1, 0.2, 1, 2], [[(0, 0, 0.16), (b, a, 0.44), (-0.012, c, EVEN)] for a, b, c in ((0.2, 0.05, 1.3), (0.08, 0.08, 1.8), (0.4, 0.04, 1.1), (0.12, 0.07, 1.6), (0.2, 0.05, 1.3))], UP, UP); m.save('shore-big')
# Where it ran over a kerb it hangs down in front of it.
m = Mesh(); grid(m, [-2, -1.2, -0.3, 0.8, 2], [[(0.262, 0, EVEN), (0.2, a, 0.9), (0.05, a + 0.08 + b * 0.3, 0.5), (-0.012, b, EVEN)] for a, b in ((0.1, 0.5), (0.2, 0.85), (0.07, 0.4), (0.24, 1), (0.1, 0.5))], UP, UP); m.save('shore-k')
# At the foot of a slope 6 m wide it ran on over the ground (towards +Z) in tongues, thickest at its edge.
m = Mesh(); grid(m, [-3.05, -2.4, -1.5, -0.6, 0.2, 1.1, 2, 2.7, 3.05], [[(0.02, -0.15, EVEN), (0.03, a * 0.55, EVEN), (b, a - 0.16, 0.93), (b * 0.8, a - 0.05, 0.72), (-0.03, a, 0.2)] for a, b in ((0.35, 0.05), (0.9, 0.07), (1.5, 0.08), (1.05, 0.06), (1.25, 0.07), (2.1, 0.09), (1.6, 0.08), (0.8, 0.06), (0.3, 0.05))], UP, UP); m.save('spill'); white(m, 'spill')
# Shallow folds in its skin, bent the way it ran (towards +Z): each a line of points, how wide it is there.
def folds(name, *lines):
    m = Mesh()
    for line in lines:
        P = np.array(line, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); mid = (-P[:-3] + 9 * P[1:-2] + 9 * P[2:-1] - P[3:]) / 16; line = [q for k in range(len(P) - 2) for q in ([P[k + 1], mid[k]] if k < len(mid) else [P[k + 1]])]
        rows = [[(-0.012, z - w * 0.6, EVEN), (0.022 * min(1, w * 3), z, EVEN + 0.3 * min(1, w * 3)), (0.006, z + w * 0.24, EVEN - 0.15 * min(1, w * 3)), (-0.012, z + w * 0.8, EVEN)] for x, z, w in line]; grid(m, [p[0] for p in line], rows, UP, UP)
    m.save(name); white(m, name)
folds('fold-a', [(-2.7, -1, 0.02), (-1.4, -0.1, 0.36), (0.3, 0.3, 0.46), (1.7, -0.15, 0.4), (2.7, -1.1, 0.02)])
folds('fold-b', [(-2.4, -0.5, 0.02), (-1.1, 0.15, 0.42), (0.6, 0.2, 0.3), (2.2, -0.8, 0.02)], [(-0.2, 1.05, 0.02), (1.2, 1.05, 0.38), (2.6, 0.1, 0.02)])
(Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/dev/stdout')).write_text(json.dumps({'names': NAMES, 'courses': TABLE}) + '\n')
