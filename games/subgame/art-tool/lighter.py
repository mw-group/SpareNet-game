# Fewer triangles for one mesh of a file from Codex, without making it anew: takes out corners that hardly change the form, one after the other.
#   python3 -B lighter.py <in.glb> <out.glb> <mesh> <triangles> [--keep <hero.glb>:<mesh>] [--drop x0,x1,y0,y1,z0,z1 ...]
# Corners at a seam of the picture, at an open edge and those of --keep (his own face and hair) stay. --drop takes out whole patches of the picture that lie in the box.
import json, struct, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'soulwork/art'))
from wear import KIND, WIDE, islands, load, values

def lighten(P, W, tri, want, fixed):
    _, at = np.unique(np.round(P * 1e5).astype(int), axis=0, return_inverse=True); at = at.reshape(-1)
    where = np.zeros((at.max() + 1, 3)); where[at] = P; F = [tuple(int(i) for i in t) for t in tri]; live = set(range(len(F)))
    copies = {}
    for t in F:
        for i in t: copies.setdefault(int(at[i]), set()).add(i)
    ring = {}
    for k, t in enumerate(F):
        for i in t: ring.setdefault(int(at[i]), set()).add(k)
    normal = lambda t: np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])
    Q = {}
    for v, ks in ring.items():
        q = np.zeros((4, 4))
        for k in ks:
            n = normal(F[k]); l = np.linalg.norm(n)
            if l > 1e-12: n = n / l; e = np.r_[n, -n @ P[F[k][0]]]; q += np.outer(e, e) * l
        Q[v] = q
    def best(v):
        if fixed(where[v]) or len({i for k in ring[v] for i in F[k] if at[i] == v}) != 1: return None
        u = next(i for k in ring[v] for i in F[k] if at[i] == v); near = {}
        for k in ring[v]:
            for i in F[k]:
                if i != u: near.setdefault(int(at[i]), []).append(i)
        if any(len(q) != 2 for q in near.values()): return None  # an open edge
        out = None
        for n, q in near.items():
            if q[0] != q[1] or np.abs(W[u] - W[q[0]]).sum() > .3: continue
            # No other way round between the two than the two triangles they share.
            if len({int(at[i]) for k in ring[n] for i in F[k]} & set(near)) != 3: continue
            bad = 0
            for k in ring[v]:
                if q[0] in F[k]: continue
                a, b = normal(F[k]), normal(tuple(q[0] if i == u else i for i in F[k])); c = a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-15); bad = max(bad, 1 - c)
            if bad > .35: continue
            e = np.r_[where[n], 1]; cost = e @ (Q[v] + Q[n]) @ e * (1 + 4 * bad) + 1e-12 * np.linalg.norm(where[n] - where[v])
            if out is None or cost < out[0]: out = (cost, n, q[0], u)
        return out
    cost = {v: best(v) for v in ring}
    while len(live) > want:
        v = min((v for v in cost if cost[v]), key=lambda v: cost[v][0], default=None)
        if v is None: break
        _, n, to, u = cost[v]; near = {int(at[i]) for k in ring[v] for i in F[k]}
        for k in list(ring[v]):
            if to in F[k]:
                live.discard(k)
                for i in F[k]: ring[int(at[i])].discard(k)
            else: F[k] = tuple(to if i == u else i for i in F[k]); ring[n].add(k)
        Q[n] = Q[n] + Q[v]; del ring[v], cost[v]; near.discard(v)
        for a in near | {int(at[i]) for m in near for k in ring[m] for i in F[k]}: cost[a] = best(a)
    return np.array([F[k] for k in sorted(live)])

def main():
    a = sys.argv[1:]; src, out, name, want = a[0], a[1], a[2], int(a[3]); j, raw = load(src); node = next(n for n in j['nodes'] if n.get('name') == name); p = j['meshes'][node['mesh']]['primitives'][0]
    at = {k: values(j, raw, v) for k, v in p['attributes'].items()}; tri = values(j, raw, p['indices']).reshape(-1, 3).astype(int); P = at['POSITION'].astype(float); before = len(tri)
    for box in [a[i + 1] for i, k in enumerate(a) if k == '--drop']:
        b = np.array([float(x) for x in box.split(',')]).reshape(3, 2); land = islands(at['TEXCOORD_0'], tri); gone = [k for k in np.unique(land[tri]) if ((P[land == k] >= b[:, 0]) & (P[land == k] <= b[:, 1])).all()]
        n = len(tri); tri = tri[~np.isin(land[tri[:, 0]], gone)]; print(f'dropped {len(gone)} patches, {n - len(tri)} triangles')
    own = set()
    if '--keep' in a:
        f, m = a[a.index('--keep') + 1].split(':'); h, hr = load(f); own = {tuple(q) for q in np.round(values(h, hr, h['meshes'][next(n for n in h['nodes'] if n.get('name') == m)['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float) * 2e3).astype(int)}
    bones = np.zeros((len(P), 256)); w = at['WEIGHTS_0'].astype(float); w /= w.sum(1, keepdims=True)
    for c in range(4): np.add.at(bones, (np.arange(len(P)), at['JOINTS_0'][:, c].astype(int)), w[:, c])
    if len(tri) > want: tri = lighten(P, bones, tri, want, lambda q: tuple(np.round(q * 2e3).astype(int)) in own)
    used, new = np.unique(tri, return_inverse=True); tri = new.reshape(-1, 3); fresh = {p['attributes'][k]: v[used] for k, v in at.items()}; fresh[p['indices']] = tri.reshape(-1, 1).astype('u2')
    kinds = {v: k for k, v in KIND.items()}; body = bytearray(); views = []; moved = {}
    def add(data, like=None):
        while len(body) % 4: body.append(0)
        views.append({**{k: v for k, v in (like or {}).items() if k in ('target', 'byteStride')}, 'buffer': 0, 'byteOffset': len(body), 'byteLength': len(data)}); body.extend(data); return len(views) - 1
    for i, c in enumerate(j['accessors']):
        if i in fresh:
            v = fresh[i]; c.update(bufferView=add(v.tobytes()), byteOffset=0, count=len(v), componentType=kinds[v.dtype.str[1:]])
            if 'min' in c: c.update(min=[float(q) for q in v.min(0)], max=[float(q) for q in v.max(0)])
        else:
            k = c['bufferView']
            if k not in moved: v = j['bufferViews'][k]; moved[k] = add(raw[v.get('byteOffset', 0):][:v['byteLength']], v)
            c['bufferView'] = moved[k]
    for m in j.get('images', []): v = j['bufferViews'][m['bufferView']]; m['bufferView'] = add(raw[v.get('byteOffset', 0):][:v['byteLength']])
    j['bufferViews'] = views
    while len(body) % 4: body.append(0)
    j['buffers'] = [{'byteLength': len(body)}]; text = json.dumps(j, ensure_ascii=False).encode(); text += b' ' * (-len(text) % 4)
    Path(out).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(text) + len(body)) + struct.pack('<II', len(text), 0x4E4F534A) + text + struct.pack('<II', len(body), 0x004E4942) + body); print(f'{name}: {before} -> {len(tri)} triangles')

if __name__ == '__main__': main()
