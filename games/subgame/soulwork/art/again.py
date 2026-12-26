"""The things of the field once more, so that no two beside each other are alike: python3 art/again.py
Reads assets/parts/{heap,clock,mattress}*.glb and writes heap-m (the heap in a mirror), clock-b to clock-i (other hands) and the underside of the mattress, which is quilted. Running it again changes nothing."""
import json, struct
from pathlib import Path
import numpy as np
OUT = Path(__file__).resolve().parent.parent / 'assets/parts'

def read(name):
    b = (OUT / f'{name}.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); d = b[28 + n:]; q = j['meshes'][0]['primitives'][0]
    def get(k):
        c = j['accessors'][k]; v = j['bufferViews'][c['bufferView']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[c['type']]; return np.frombuffer(d, {5126: '<f4', 5123: '<u2'}[c['componentType']], c['count'] * w, v.get('byteOffset', 0) + c.get('byteOffset', 0)).reshape(-1, w).copy()
    return j, [*(get(q['attributes'][k]) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0')), get(q['indices']).reshape(-1, 3)]
def write(name, j, parts):
    data, views, acc = b'', [], []
    for k, b in enumerate(parts):
        b = b.reshape(-1).astype('<u2') if k == 3 else b.astype('<f4'); raw = b.tobytes(); views.append({'buffer': 0, 'byteOffset': len(data), 'byteLength': len(raw), 'target': 34963 if k == 3 else 34962}); data += raw + b'\0' * (-len(raw) % 4)
        acc.append({'bufferView': k, 'componentType': 5123 if k == 3 else 5126, 'count': len(b), 'type': ['VEC3', 'VEC3', 'VEC2', 'SCALAR'][k], **({'min': b.min(0).tolist(), 'max': b.max(0).tolist()} if k == 0 else {})})
    q = {'attributes': {'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2}, 'indices': 3, 'material': 0}
    t = json.dumps({**j, 'meshes': [{'name': 'hard', 'primitives': [q]}], 'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': len(data)}]}).encode(); t += b' ' * (-len(t) % 4)
    (OUT / f'{name}.glb').write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(data)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(data), b'BIN\0') + data)

for n in ('', '-far'):
    j, (p, m, u, i) = read('heap' + n); p[:, 0] *= -1; m[:, 0] *= -1; write('heap-m' + n, j, [p, m, u, i[:, ::-1]])
    # The underside of the mattress, seen when it stands: the quilted piece of the picture, with its buttons.
    j, (p, m, u, i) = read('mattress' + n); low = m[:, 1] < -0.8; x, z = p[low, 0], p[low, 2]
    u[low] = np.stack([np.interp(z, [-1.98, 1.95], [10, 216]) / 1024, np.interp(x, [-2.57, 2.57], [690, 791]) / 1024], 1); write('mattress' + n, j, [p, m, u, i])

# The rope of a house where it goes up into the mist: it grows thin.
j, (p, m, u, i) = read('rope-taut-far'); p[p[:, 1] > 2] *= [0.2, 1, 0.2]; write('rope-up', j, [p, m, u, i])

# The dial lies round this point of the picture; a plain disc covers the painted hands, and new ones lie on it.
DIAL, R = np.array([868, 76]) / 1024, 34 / 1024
j, (P, N, U, I) = read('clock')
for a in I:
    e = np.stack([U[a[1]] - U[a[0]], U[a[2]] - U[a[0]]], 1)
    if abs(np.linalg.det(e)) < 1e-6: continue
    s = np.linalg.solve(e, DIAL - U[a[0]])
    if s.min() > -1e-3 and s.sum() < 1.001 and N[a[0]][2] > 0.9: f = np.stack([P[a[1]] - P[a[0]], P[a[2]] - P[a[0]]], 1); mid = P[a[0]] + f @ s; per = f @ np.linalg.inv(e); break
right, down = per[:, 0] * R, per[:, 1] * R
at = lambda t, r: mid + right * np.sin(t) * r - down * np.cos(t) * r
def flat(pts, uvs, up): return [np.array(v) for v in ([q + np.array([0, 0, up]) for q in pts], [[0, 0, 1]] * len(pts), uvs)]
for name, hour, minute in zip('bcdefghi', (4.6, 7.2, 11.4, 1.3, 8.8, 5.9, 2.85, 9.55), (36, 12, 24, 40, 5, 54, 51, 33)):
    more = []; ts = [2 * np.pi * k / 12 for k in range(12)]; more.append((*flat([at(t, 1) for t in ts], [((868 + 9 * np.sin(t)) / 1024, (94 - 5 * np.cos(t)) / 1024) for t in ts], 0.004), [(0, k, k + 1) for k in range(1, 11)]))
    for t, l, w in ((hour * np.pi / 6, 0.55, 0.11), (minute * np.pi / 30, 0.86, 0.08)):
        q = t + np.pi / 2; more.append((*flat([at(t, -0.16), at(q, w), at(t, l), at(q, -w)], [(700 / 1024, 300 / 1024)] * 4, 0.007), [(0, 1, 2), (0, 2, 3)]))
    p, m, u, i = P, N, U, I
    for a, b, c, d in more:
        d = np.array(d); g = np.cross(a[d[0][1]] - a[d[0][0]], a[d[0][2]] - a[d[0][0]]); d = d if g[2] > 0 else d[:, ::-1]; i = np.vstack([i, d + len(p)]); p, m, u = np.vstack([p, a]), np.vstack([m, b]), np.vstack([u, c])
    write('clock-' + name, j, [p, m, u, i])
