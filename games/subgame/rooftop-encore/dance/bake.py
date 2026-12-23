"""Puts all dances into the figure: reads the glb the modeller delivered (one skeleton, no dances) and writes the file of the
game with one clip per move. The figure's own clip 'idle' is left out.

  python3 dance/bake.py <figure.glb> <out.glb>        needs numpy; also writes ../dances.ts
"""
import json, os, struct, sys
import numpy as np
import body, moves

def load(path):
    b = open(path, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20 + n]); m = struct.unpack_from('<I', b, 20 + n)[0]
    return j, bytearray(b[28 + n:28 + n + m])

def quat_to_mat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])

def mat_to_quat(m):
    """Unit quaternions x y z w, each in the half of its neighbour so that nothing turns the long way."""
    k = np.empty(m.shape[:-2] + (4, 4)); r = lambda i, j: m[..., i, j]
    k[..., 0, 0] = r(0, 0) - r(1, 1) - r(2, 2); k[..., 1, 1] = r(1, 1) - r(0, 0) - r(2, 2); k[..., 2, 2] = r(2, 2) - r(0, 0) - r(1, 1); k[..., 3, 3] = r(0, 0) + r(1, 1) + r(2, 2)
    k[..., 0, 1] = k[..., 1, 0] = r(0, 1) + r(1, 0); k[..., 0, 2] = k[..., 2, 0] = r(0, 2) + r(2, 0); k[..., 1, 2] = k[..., 2, 1] = r(1, 2) + r(2, 1)
    k[..., 0, 3] = k[..., 3, 0] = r(2, 1) - r(1, 2); k[..., 1, 3] = k[..., 3, 1] = r(0, 2) - r(2, 0); k[..., 2, 3] = k[..., 3, 2] = r(1, 0) - r(0, 1)
    q = np.linalg.eigh(k)[1][..., -1]
    for i in range(1, len(q)):
        if np.dot(q[i], q[i - 1]) < 0: q[i] = -q[i]
    return q

def skeleton(j):
    """Rest pose in the figure's space: turning of every bone, its place, its node, its parent node."""
    nodes = j['nodes']; parent = {c: i for i, n in enumerate(nodes) for c in n.get('children', [])}; R, T = {}, {}
    def solve(i):
        if i in R: return
        n = nodes[i]; r = quat_to_mat(n.get('rotation', [0, 0, 0, 1])); t = np.array(n.get('translation', [0, 0, 0]), float)
        if np.abs(np.array(n.get('scale', [1, 1, 1])) - 1).max() > 1e-4: raise SystemExit('node has a scale: ' + n.get('name', ''))
        if i in parent: p = parent[i]; solve(p); R[i] = R[p] @ r; T[i] = T[p] + R[p] @ t
        else: R[i], T[i] = r, t
    for i in range(len(nodes)): solve(i)
    return R, T, {n.get('name'): i for i, n in enumerate(nodes)}, parent

if __name__ == '__main__':
    src, out = sys.argv[1:3]; j, data = load(src); R, T, byname, parent = skeleton(j)
    missing = [b for b in body.ORDER if b not in byname]
    if missing: raise SystemExit('bones missing: ' + ' '.join(missing))
    P = {b: T[byname[b]] for b in body.ORDER}
    # drop the old clips and their numbers, then lay the new ones behind the rest
    used = set()
    for m in j['meshes']:
        for p in m['primitives']: used |= set(p['attributes'].values()) | {p['indices']}
    for s in j.get('skins', []): used.add(s['inverseBindMatrices'])
    keep = sorted(used); views = []; fresh = bytearray(); new_acc = {}; accs = []
    def view(raw):
        while len(fresh) % 4: fresh.append(0)
        views.append({'buffer': 0, 'byteOffset': len(fresh), 'byteLength': len(raw)}); fresh.extend(raw); return len(views) - 1
    seen = {}
    def old_view(i):
        if i not in seen:
            v = j['bufferViews'][i]; o = v.get('byteOffset', 0); k = view(data[o:o + v['byteLength']]); seen[i] = k
            for f in ('byteStride', 'target'):
                if f in v: views[k][f] = v[f]
        return seen[i]
    for i in keep: a = dict(j['accessors'][i]); a['bufferView'] = old_view(a['bufferView']); new_acc[i] = len(accs); accs.append(a)
    for m in j['meshes']:
        for p in m['primitives']: p['attributes'] = {k: new_acc[v] for k, v in p['attributes'].items()}; p['indices'] = new_acc[p['indices']]
    for s in j.get('skins', []): s['inverseBindMatrices'] = new_acc[s['inverseBindMatrices']]
    for im in j.get('images', []): im['bufferView'] = old_view(im['bufferView'])
    def numbers(v, kind, short=False):
        v = np.asarray(v); raw = np.round(v * 32767).astype('<i2').tobytes() if short else v.astype('<f4').tobytes()
        a = {'bufferView': view(raw), 'componentType': 5122 if short else 5126, 'count': len(v), 'type': kind}
        if short: a['normalized'] = True
        if kind == 'SCALAR': a['min'], a['max'] = [float(v.min())], [float(v.max())]
        accs.append(a); return len(accs) - 1
    clips = []; times = {}
    for name, move in moves.M.items():
        D, hips = body.dance(move, P); n = len(hips); wrap = lambda v: np.concatenate([v, v[:1]])
        if n not in times: times[n] = numbers(np.arange(n + 1) / body.FPS, 'SCALAR')
        ch, sa = [], []
        def track(node, path, v, kind, short): sa.append({'input': times[n], 'output': numbers(v, kind, short), 'interpolation': 'LINEAR'}); ch.append({'sampler': len(sa) - 1, 'target': {'node': node, 'path': path}})
        W = {b: D[b] @ R[byname[b]] for b in body.ORDER}
        for b in body.ORDER:
            if b == 'root': continue
            i = byname[b]; p = parent[i]; Wp = W[body.PARENT[b]] if j['nodes'][p].get('name') in body.ORDER else np.broadcast_to(R[p], (n, 3, 3))
            q = mat_to_quat(np.swapaxes(Wp, -1, -2) @ W[b]); q = wrap(q)
            if np.dot(q[-1], q[-2]) < 0: q[-1] = -q[-1]
            track(i, 'rotation', q, 'VEC4', True)
        i = byname['hips']; p = parent[i]; track(i, 'translation', wrap((hips - T[p]) @ R[p]), 'VEC3', False)
        clips.append({'name': name, 'channels': ch, 'samplers': sa})
    j['animations'] = clips; j['accessors'] = accs; j['bufferViews'] = views
    while len(fresh) % 4: fresh.append(0)
    j['buffers'] = [{'byteLength': len(fresh)}]; text = json.dumps(j, separators=(',', ':')).encode(); text += b' ' * (-len(text) % 4)
    open(out, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(text) + len(fresh)) + struct.pack('<II', len(text), 0x4E4F534A) + text + struct.pack('<II', len(fresh), 0x004E4942) + bytes(fresh))
    rows = [f"  {k}: {{ level: {m['level']}, feel: '{m['feel']}', beats: {m['beats']} }}," for k, m in moves.M.items()]
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../dances.ts'), 'w').write("// Written by dance/bake.py from dance/moves.py: run it again instead of changing this file.\nexport interface Move { /** 0 waiting, 1 simple, 2 rich, 3 great. */ level: number; feel: string; beats: number }\nexport const MOVES: Record<string, Move> = {\n" + '\n'.join(rows) + '\n};\n')
    print(len(clips), 'moves,', round(os.path.getsize(out) / 1e6, 2), 'MB')
