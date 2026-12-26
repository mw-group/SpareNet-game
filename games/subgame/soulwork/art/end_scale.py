"""The small scale beside a house door, taken off it, for the one picture in which it still moves (shots.ts): python3 art/end_scale.py
Reads assets/parts/housedoor*.glb. Writes the doors without it (housedoor*-bare.glb), and its beam and pans by themselves (housescale.glb), hung from 0, 0."""
import json, os, struct
import numpy as np

PARTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'parts')
PIN = (1.1, 1.79)
TYPES = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}


def read(name):
    raw = open(f'{PARTS}/{name}.glb', 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; j = json.loads(raw[20:20 + n]); rest = raw[28 + n:]
    p = j['meshes'][0]['primitives'][0]
    def of(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]
        assert 'byteStride' not in v or v['byteStride'] == 4 * c
        return np.frombuffer(rest, TYPES[a['componentType']], a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], c)
    a = p['attributes']; return j, of(a['POSITION']), of(a['NORMAL']), of(a['TEXCOORD_0']), of(p['indices']).reshape(-1, 3)


def write(name, j, pos, nor, uv, tri):
    used, back = np.unique(tri, return_inverse=True); data, views, access = b'', [], []
    for k, (q, kind, target) in enumerate([(pos[used], 'VEC3', 34962), (nor[used], 'VEC3', 34962), (uv[used], 'VEC2', 34962), (back.reshape(-1, 1).astype(np.uint16), 'SCALAR', 34963)]):
        b = (q if k == 3 else q.astype(np.float32)).tobytes(); views.append({'buffer': 0, 'byteOffset': len(data), 'byteLength': len(b), 'target': target})
        access.append({'bufferView': k, 'componentType': 5123 if k == 3 else 5126, 'count': len(q), 'type': kind, **({'min': q.min(0).tolist(), 'max': q.max(0).tolist()} if k == 0 else {})}); data += b + b'\0' * (-len(b) % 4)
    out = {**j, 'accessors': access, 'bufferViews': views, 'buffers': [{'byteLength': len(data)}]}; mesh = j['meshes'][0]
    out['meshes'] = [{**mesh, 'primitives': [{**mesh['primitives'][0], 'attributes': {'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2}, 'indices': 3}]}]
    head = json.dumps(out, separators=(',', ':')).encode(); head += b' ' * (-len(head) % 4)
    with open(f'{PARTS}/{name}.glb', 'wb') as f: f.write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(head) + len(data), len(head), 0x4E4F534A) + head + struct.pack('<II', len(data), 0x004E4942) + data)
    print(name, len(tri), 'triangles')


for name in ('housedoor', 'housedoor-new'):
    for far in ('', '-far'):
        j, pos, nor, uv, tri = read(name + far); x, y = pos[tri][..., 0], pos[tri][..., 1]
        # What holds it stays on the wall; from afar there is no telling the two apart.
        hung = x.min(1) > 0.8; held = hung & (x.min(1) > 1.06) & (x.max(1) < 1.14) & (y.min(1) > 1.7)
        write(name + '-bare' + far, j, pos, nor, uv, tri[~hung | (held & (far == ''))])
        if name == 'housedoor-new' and not far: write('housescale', j, pos - np.array([*PIN, 0], np.float32), nor, uv, tri[hung & ~held])
