# The three lower men of sw-linked fall away from the topmost in three motions. The motion file says so by moving the mesh `lower`, which a skinned mesh takes no notice of.
# This puts a bone `apart` between the hands of the first and the ankles of the second, hangs `lower` on it, and gives the movement to that bone.
#   python3 soulwork-linked-apart.py <body.glb> <motions.glb> <out body.glb> <out motions.glb>
import json, struct, sys
import numpy as np

def load(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]
    return json.loads(b[20:20 + n]), bytearray(b[28 + n:])
def save(p, j, b):
    while len(b) % 4: b.append(0)
    j['buffers'] = [{'byteLength': len(b)}]; t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    open(p, 'wb').write(b'glTF' + struct.pack('<II', 2, 28 + len(t) + len(b)) + struct.pack('<I', len(t)) + b'JSON' + t + struct.pack('<I', len(b)) + b'BIN\0' + bytes(b))
def view(j, b, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5121: 'u1', 5123: '<u2'}[a['componentType']]; k = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; w = np.dtype(t).itemsize
    return np.ndarray((a['count'], k), t, b, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', w * k), w))
def add(j, b, x, kind):
    while len(b) % 4: b.append(0)
    x = np.asarray(x, '<f4'); j['bufferViews'].append({'buffer': 0, 'byteOffset': len(b), 'byteLength': x.nbytes}); b.extend(x.tobytes())
    a = {'bufferView': len(j['bufferViews']) - 1, 'componentType': 5126, 'count': len(x), 'type': kind}
    if kind == 'SCALAR': a['min'] = [float(x.min())]; a['max'] = [float(x.max())]
    j['accessors'].append(a); return len(j['accessors']) - 1
def matrix(t, q):
    x, y, z, w = np.asarray(q) / np.linalg.norm(q); m = np.eye(4)
    m[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]; m[:3, 3] = t; return m

def part(j, b):
    """The new bone, in place at rest."""
    name = {n.get('name'): i for i, n in enumerate(j['nodes'])}; hands, legs = name['ahands'], name['blegs']; it = len(j['nodes'])
    j['nodes'].append({'name': 'apart', 'children': [legs]}); kids = j['nodes'][hands]['children']; kids[kids.index(legs)] = it
    skin = j['skins'][0]; old = view(j, b, skin['inverseBindMatrices']).copy(); at = skin['joints'].index(hands); skin['joints'].append(it); skin['inverseBindMatrices'] = add(j, b, np.vstack([old, old[at]]), 'MAT4')
    low = [p for n in j['nodes'] if n.get('name') == 'lower' for p in j['meshes'][n['mesh']]['primitives']]; high = {p['attributes']['JOINTS_0'] for n in j['nodes'] if n.get('name') == 'upper' for p in j['meshes'][n['mesh']]['primitives']}
    for p in low:
        i = p['attributes']['JOINTS_0']; assert i not in high; v = view(j, b, i); n = int((v == at).sum()); v[v == at] = len(skin['joints']) - 1; print('hung on the new bone:', n)
    return it, hands, name['lower']

body, bb = load(sys.argv[1]); part(body, bb); save(sys.argv[3], body, bb)
moves, mb = load(sys.argv[2]); it, hands, lower = part(moves, mb); up = {c: i for i, n in enumerate(moves['nodes']) for c in n.get('children', [])}
for a in moves['animations']:
    own = [c for c in a['channels'] if c['target']['node'] == lower]
    if not own: continue
    tracks = {(c['target']['node'], c['target']['path']): (view(moves, mb, a['samplers'][c['sampler']]['input'])[:, 0].copy(), view(moves, mb, a['samplers'][c['sampler']]['output']).copy()) for c in a['channels']}
    def at(n, path, t, rest):
        k = tracks.get((n, path))
        if not k: return np.array(moves['nodes'][n].get(path, rest), float)
        T, V = k; i = int(np.clip(np.searchsorted(T, t), 1, len(T) - 1)); q = np.clip((t - T[i - 1]) / (T[i] - T[i - 1]), 0, 1); x, y = V[i - 1], V[i]
        if len(x) == 4 and x @ y < 0: y = -y
        return x + (y - x) * q
    def world(n, t):
        m = matrix(at(n, 'translation', t, [0, 0, 0]), at(n, 'rotation', t, [0, 0, 0, 1])); return world(up[n], t) @ m if n in up else m
    end = max(T[-1] for T, _ in tracks.values()); times = np.unique(np.round(np.concatenate([np.arange(0, end, 1 / 60), [end]] + [tracks[(lower, 'translation')][0]]), 5)); rest = np.array(moves['nodes'][lower].get('translation', [0, 0, 0]), float)
    put = [world(hands, t)[:3, :3].T @ (at(lower, 'translation', t, [0, 0, 0]) - rest) for t in times]
    a['channels'] = [c for c in a['channels'] if c not in own]; a['samplers'].append({'input': add(moves, mb, times[:, None], 'SCALAR'), 'output': add(moves, mb, put, 'VEC3')})
    a['channels'].append({'sampler': len(a['samplers']) - 1, 'target': {'node': it, 'path': 'translation'}}); print(a['name'], 'falls', round(float(np.max(np.linalg.norm(put, axis=1))), 2), 'm')
save(sys.argv[4], moves, mb)
