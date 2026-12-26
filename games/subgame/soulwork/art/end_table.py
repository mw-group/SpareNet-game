# The table of the last pictures (docs/SHOTS.md): takes models/bowls.glb apart, so that bowls can be cleared, turned over and set.
#   python3 art/end_table.py      -> assets/models/end-table.glb (board, legs and pot) and assets/models/end-bowl.glb (one bowl, its foot at 0)
# Both keep their piece of the painted sheet and nothing of the bones.
import io, json, struct
import numpy as np
from PIL import Image

HERE = __file__.rsplit('/', 2)[0] + '/assets/models/'
raw = open(HERE + 'bowls.glb', 'rb').read(); size = struct.unpack('<I', raw[12:16])[0]; doc = json.loads(raw[20:20 + size]); blob = raw[28 + size:]
KIND = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32, 5120: np.int8, 5122: np.int16}
def read(i):
    a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; t = KIND[a['componentType']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
    at = v.get('byteOffset', 0) + a.get('byteOffset', 0); step = v.get('byteStride') or np.dtype(t).itemsize * n
    q = np.stack([np.frombuffer(blob, t, n, at + k * step) for k in range(a['count'])]).astype(np.float64)
    return q / {np.uint8: 255, np.uint16: 65535, np.int8: 127, np.int16: 32767}[t] if a.get('normalized') else q

prim = doc['meshes'][next(n for n in doc['nodes'] if n.get('name') == 'table')['mesh']]['primitives'][0]
at, normal, uv = (read(prim['attributes'][k]) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0')); faces = read(prim['indices']).astype(int).reshape(-1, 3)
view = doc['bufferViews'][doc['images'][0]['bufferView']]; sheet = Image.open(io.BytesIO(blob[view.get('byteOffset', 0):view.get('byteOffset', 0) + view['byteLength']])).convert('RGB')

# Pieces that hang together.
spot = {}; same = [spot.setdefault(tuple(np.round(p, 4)), len(spot)) for p in at]; up = list(range(len(spot)))
def root(a):
    while up[a] != a: a = up[a]
    return a
for f in faces:
    for q in f[1:]: up[root(same[q])] = root(same[f[0]])
of = np.array([root(s) for s in same]); pieces = [np.flatnonzero(of == r) for r in dict.fromkeys(of)]
wide = lambda v: at[v].max(0) - at[v].min(0)
bowls = [v for v in pieces if wide(v)[1] < 0.08 and wide(v)[0] < 0.2]; rest = np.concatenate([v for v in pieces if not any(v is b for b in bowls)])
print(len(pieces), 'pieces,', len(bowls), 'bowls', [np.round((at[b].min(0) + at[b].max(0)) / 2, 2).tolist() for b in bowls])

def write(name, keep, move, most):
    new = {q: i for i, q in enumerate(keep)}; tri = np.array([[new[q] for q in f] for f in faces if f[0] in new], np.uint16)
    t = uv[keep]; edge = 6; w, h = sheet.size
    x0, y0 = np.maximum(0, np.floor(t.min(0) * [w, h]) - edge).astype(int); x1, y1 = np.minimum([w, h], np.ceil(t.max(0) * [w, h]) + edge).astype(int)
    cut = sheet.crop((x0, y0, x1, y1)); side = [2 ** int(np.ceil(np.log2(s))) for s in cut.size]; side = [min(s, most) for s in side]; t = (t * [w, h] - [x0, y0]) / [x1 - x0, y1 - y0]
    b = io.BytesIO(); cut.resize(side, Image.LANCZOS).save(b, 'JPEG', quality=88)
    parts = [(at[keep] + move).astype(np.float32), normal[keep].astype(np.float32), t.astype(np.float32), tri]; data = b''; views = []
    for p in [*(q.tobytes() for q in parts), b.getvalue()]:
        views.append({'buffer': 0, 'byteOffset': len(data), 'byteLength': len(p)}); data += p + b'\0' * (-len(p) % 4)
    acc = [{'bufferView': i, 'componentType': 5126 if i < 3 else 5123, 'count': p.size if i == 3 else len(p), 'type': ['VEC3', 'VEC3', 'VEC2', 'SCALAR'][i]} for i, p in enumerate(parts)]
    acc[0]['min'] = parts[0].min(0).tolist(); acc[0]['max'] = parts[0].max(0).tolist()
    out = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': name, 'mesh': 0}], 'meshes': [{'primitives': [{'attributes': {'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2}, 'indices': 3, 'material': 0}]}],
           'materials': [{'name': 'Ink', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0}, 'extensions': {'KHR_materials_unlit': {}}}], 'textures': [{'source': 0}], 'images': [{'bufferView': 4, 'mimeType': 'image/jpeg'}],
           'extensionsUsed': ['KHR_materials_unlit'], 'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': len(data)}]}
    j = json.dumps(out, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(HERE + name + '.glb', 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(data)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(data), b'BIN\0') + data)
    print(name, len(tri), 'faces', side, len(j) + len(data) + 28, 'bytes')
write('end-table', rest, np.zeros(3), 512)
one = bowls[3]; low, high = at[one].min(0), at[one].max(0); write('end-bowl', one, -np.array([(low[0] + high[0]) / 2, low[1], (low[2] + high[2]) / 2]), 128)
