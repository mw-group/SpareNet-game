"""Writes a painted part once more with left and right changed over:  python3 art/mirror.py assets/parts/gateleaf.glb assets/parts/gateleaf-b.glb"""
import json
import struct
import sys
import numpy as np

b = bytearray(open(sys.argv[1], 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); base = 28 + n
KIND, WIDE = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}, {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def view(i):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; assert 'byteStride' not in v or v['byteStride'] == WIDE[a['type']] * np.dtype(KIND[a['componentType']]).itemsize
    return a, np.frombuffer(b, KIND[a['componentType']], a['count'] * WIDE[a['type']], base + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, WIDE[a['type']])
done = set()
for m in g['meshes']:
    for p in m['primitives']:
        for k in ('POSITION', 'NORMAL', 'TANGENT'):
            i = p['attributes'].get(k)
            if i is None or i in done: continue
            done.add(i); a, d = view(i); d[:, 0] *= -1
            if k == 'POSITION': a['min'], a['max'] = d.min(0).tolist(), d.max(0).tolist()
        if p['indices'] not in done: done.add(p['indices']); _, d = view(p['indices']); t = d.reshape(-1, 3); t[:, [1, 2]] = t[:, [2, 1]]
j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); rest = bytes(b[20 + n:])
open(sys.argv[2], 'wb').write(struct.pack('<III', 0x46546C67, 2, 20 + len(j) + len(rest)) + struct.pack('<II', len(j), 0x4E4F534A) + j + rest); print(sys.argv[2], len(j) + len(rest))
