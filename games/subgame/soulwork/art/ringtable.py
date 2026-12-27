# The table before the houses of the south side with the worn marks of seven bowls (content/places.ts, look-rings): the table of the shaft, cleared.
#   python3 art/ringtable.py [folder of the parts]     -> ringtable.glb and ringtable-far.glb, painted on the same sheet (sheets/shaft.jpg)
# The painted top has the shadows of the things that stood on it, so it is laid anew with four boards; the marks lie on it as dark rings, one of them worn through to the middle.
import json, math, struct, sys
import numpy as np

DIR = (sys.argv[1] if len(sys.argv) > 1 else __file__.rsplit('/', 2)[0] + '/assets/parts') + '/'
KIND = {5126: np.float32, 5123: np.uint16}; WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}; TOP = 0.82
BOARD, DARK = (420, 131, 870, 180), (80, 905, 760, 935)  # on the sheet, in its 1024 points
MARKS = [(-0.95, -0.66), (-0.05, -0.7), (0.86, -0.64), (-1.02, 0.6), (-0.1, 0.66), (0.8, 0.62), (1.12, 0.0)]; DEEP = 4

def read(name):
    raw = open(DIR + name + '.glb', 'rb').read(); size = struct.unpack('<I', raw[12:16])[0]; doc = json.loads(raw[20:20 + size]); blob = raw[28 + size:]
    def get(i):
        a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; n = WIDTH[a['type']]
        return np.frombuffer(blob, KIND[a['componentType']], a['count'] * n, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, n)
    p = doc['meshes'][0]['primitives'][0]; f = get(p['indices']).reshape(-1, 3); return [get(p['attributes'][k])[f] for k in ('POSITION', 'NORMAL', 'TEXCOORD_0')]

def write(name, P, N, U):
    flat = np.concatenate([P.reshape(-1, 3), N.reshape(-1, 3), U.reshape(-1, 2)], 1).astype(np.float32).round(5); rows, index = np.unique(flat, axis=0, return_inverse=True)
    parts = [rows[:, :3], rows[:, 3:6], rows[:, 6:], index.reshape(-1).astype(np.uint16)]; data = b''; views = []
    for p in parts: views.append({'buffer': 0, 'byteOffset': len(data), 'byteLength': p.nbytes}); data += p.tobytes(); data += b'\0' * (-len(data) % 4)
    acc = [{'bufferView': i, 'componentType': 5126 if i < 3 else 5123, 'count': len(p), 'type': ['VEC3', 'VEC3', 'VEC2', 'SCALAR'][i]} for i, p in enumerate(parts)]
    acc[0].update(min=parts[0].min(0).tolist(), max=parts[0].max(0).tolist())
    out = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': 'sw-' + name}], 'meshes': [{'name': 'hard', 'primitives': [{'attributes': {'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2}, 'indices': 3, 'material': 0}]}],
           'buffers': [{'byteLength': len(data)}], 'extensionsUsed': ['KHR_materials_unlit'], 'materials': [{'name': 'set', 'extensions': {'KHR_materials_unlit': {}}, 'pbrMetallicRoughness': {'metallicFactor': 0, 'roughnessFactor': 1}}], 'accessors': acc, 'bufferViews': views}
    j = json.dumps(out, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(DIR + name + '.glb', 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(data)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(data), b'BIN\0') + data); print(name, len(P), 'triangles')

up = lambda q: [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
def cover(quads):
    """Flat pieces that look upwards: each four corners (x, z) with their place on the sheet, and their height."""
    P, U = [], []
    for corners, places, y in quads:
        for t in up(range(4)):
            a, b, c = (np.array([corners[k][0], y, corners[k][1]]) for k in t); side = np.cross(b - a, c - a)[1]
            if abs(side) < 1e-9: continue
            t = t if side > 0 else t[::-1]
            P.append([[corners[k][0], y, corners[k][1]] for k in t]); U.append([[places[k][0] / 1024, places[k][1] / 1024] for k in t])
    P = np.array(P); return P, np.tile([0.0, 1.0, 0.0], (len(P), 3, 1)), np.array(U)

def boards():
    x0, y0, x1, y1 = BOARD
    for i in range(4):
        a, b = -1 + i * 0.5, -0.5 + i * 0.5; s, e = (x0, x1) if i % 2 else (x1, x0); yield [(-1.4, a), (1.4, a), (1.4, b), (-1.4, b)], [(s, y0), (e, y0), (e, y1), (s, y1)], TOP
def marks():
    x0, y0, x1, y1 = DARK
    for i, (x, z) in enumerate(MARKS):
        rings = [(0.2, 0.1), (0.1, 0.0)] if i == DEEP else [(0.165, 0.125)]; n = 20
        for far, near in rings:
            for k in range(n):
                a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; at = lambda r, t: (x + r * math.cos(t), z + r * math.sin(t)); u = lambda t: x0 + (x1 - x0) * (0.5 + 0.5 * math.cos(t))
                yield [at(far, a), at(far, b), at(near, b), at(near, a)], [(u(a), y0), (u(b), y0), (u(b), y1), (u(a), y1)], TOP + 0.012

for far in ('', '-far'):
    P, N, U = read('table-level' + far); keep = (P[..., 1].max(1) < TOP + 0.005) & ~((P[..., 1].min(1) > TOP - 0.01) & (N[..., 1].mean(1) > 0.9)); P, N, U = P[keep], N[keep], U[keep]
    p, n, u = cover([*boards(), *([] if far else marks())]); write('ringtable' + far, np.concatenate([P, p]), np.concatenate([N, n]), np.concatenate([U, u]))
