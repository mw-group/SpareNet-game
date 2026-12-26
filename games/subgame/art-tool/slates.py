# slates.py <in.glb> <out.glb> [seed]: gives every slate of a roof part (sw-roof-*) a stone of its own in gate.jpg, pale limestone, no two neighbours alike.
# Only texture coordinates of the upper faces change: forms, picture and size of the file stay.
import json, struct, sys, random
# x0, y0, x1, y1 in gate.jpg (1024), from pale to dark; the dark ones come seldom.
PALE = [(436, 462, 560, 588), (584, 462, 708, 588), (734, 462, 858, 588), (884, 462, 1006, 588), (158, 116, 262, 194), (112, 226, 318, 306), (12, 96, 128, 194), (286, 118, 412, 194)]
MID = [(570, 222, 684, 272), (20, 690, 140, 770), (436, 146, 516, 188), (290, 690, 400, 760), (520, 298, 620, 344)]
ROWS = [(0, 2, 416, 204), (0, 210, 416, 412)]
def go(src, dst, seed=1):
    b = bytearray(open(src, 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); o = 28 + n; far = '-far' in src; rnd = random.Random(seed); done = 0
    for m in j['meshes']:
        for p in m['primitives']:
            def at(i):
                a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; f, s = {5126: ('f', 4), 5123: ('H', 2), 5125: ('I', 4)}[a['componentType']]
                step = v.get('byteStride') or k * s; base = o + v.get('byteOffset', 0) + a.get('byteOffset', 0); return [struct.unpack_from('<%d%s' % (k, f), b, base + q * step) for q in range(a['count'])], base, step
            P, _, _ = at(p['attributes']['POSITION']); U, ub, us = at(p['attributes']['TEXCOORD_0']); I = [q[0] for q in at(p['indices'])[0]]; T = [I[q:q + 3] for q in range(0, len(I), 3)]
            up = []
            for t in T:
                A, B, C = (P[q] for q in t); u = [B[q] - A[q] for q in range(3)]; v = [C[q] - A[q] for q in range(3)]; c = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; l = sum(q * q for q in c) ** 0.5 or 1
                V = [U[q][1] * 1024 for q in t]
                # Wood (laths, boards), rope and the dark under side keep their places.
                wood = 528 < sum(V) / 3 < 662 and max(U[q][0] for q in t) < 0.41
                if c[1] / l > 0.55 and not wood: up.append((t, l / 2))
            # One slate is several triangles that share an edge and go on there in the picture as well.
            own, key = {}, lambda q: tuple(round(c, 3) for c in P[q]) + (() if far else tuple(round(c * 1024) for c in U[q]))
            def root(q):
                while own.setdefault(q, q) != q: q = own[q]
                return q
            edge = {}
            for k, (t, a) in enumerate(up):
                if a < 0.03 and not far: continue
                for q in range(3):
                    e = frozenset((key(t[q]), key(t[(q + 1) % 3])))
                    if e in edge: own[root(k)] = root(edge[e])
                    else: edge[e] = k
            isle = {}
            for k, (t, a) in enumerate(up):
                if a < 0.03 and not far: continue
                e = isle.setdefault(root(k), [set(), 0]); e[0].update(t); e[1] += a
            other = {q for t in T if not any(t is x for x, _ in up) for q in t}
            last = None; cells = sorted((e for e in isle.values() if e[1] > 0.05), key=lambda e: (round(min(P[q][2] for q in e[0]) * 2), min(P[q][0] for q in e[0])))
            if far: cells = [(set().union(*(e[0] for e in cells)), 1)]
            for vs, a in cells:
                x0, x1 = min(P[q][0] for q in vs), max(P[q][0] for q in vs); z0, z1 = min(P[q][2] for q in vs), max(P[q][2] for q in vs)
                if far: r = ROWS[seed % 2]
                else:
                    r = last
                    while r == last: r = rnd.choice(MID if rnd.random() < 0.28 else PALE)
                    last = r
                flip = rnd.random() < 0.5
                for q in vs:
                    if q in other: continue
                    s = (P[q][0] - x0) / (x1 - x0 or 1); t = (z1 - P[q][2]) / (z1 - z0 or 1)
                    if flip and not far: s = 1 - s
                    struct.pack_into('<2f', b, ub + q * us, (r[0] + s * (r[2] - r[0])) / 1024, (r[1] + t * (r[3] - r[1])) / 1024)
                done += 1
    open(dst, 'wb').write(b); print(dst.split('/')[-1], done, 'slates')
if __name__ == '__main__': go(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)
