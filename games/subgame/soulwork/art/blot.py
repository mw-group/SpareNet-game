"""The washed ink under the feet: a flat round fan of 90 triangles, one metre to each side, ink only in the alpha of its corners.
python3 blot.py <out.glb>"""
import json, math, struct, sys
N = 18; RINGS = [(0.42 / 1.32, 0.46), (0.8 / 1.32, 0.27), (1.0, 0.0)]; MID = 0.54
wob = lambda i: 1 + 0.03 * math.sin(i * 2 * math.pi * 3 / N + 1) + 0.022 * math.sin(i * 2 * math.pi * 7 / N + 2)
pos, col, ix = [(0, 0, 0)], [(1, 1, 1, MID)], []
for r, a in RINGS:
    for i in range(N): t = i / N * 2 * math.pi; q = r * wob(i) / 1.05; pos.append((math.cos(t) * q, 0, math.sin(t) * q)); col.append((1, 1, 1, a))
for i in range(N):
    j = (i + 1) % N; ix += [0, 1 + j, 1 + i]
    for k in range(len(RINGS) - 1): a = 1 + k * N; b = a + N; ix += [a + i, b + j, b + i, a + i, a + j, b + j]
P = b''.join(struct.pack('<3f', *p) for p in pos); C = b''.join(struct.pack('<4f', *c) for c in col); I = b''.join(struct.pack('<H', i) for i in ix); I += b'\0' * (-len(I) % 4)
view = lambda o, b, t: {'buffer': 0, 'byteOffset': o, 'byteLength': len(b), 'target': t}
head = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': 'blot'}], 'materials': [{'name': 'blot_clear', 'doubleSided': True, 'alphaMode': 'BLEND', 'pbrMetallicRoughness': {'baseColorFactor': [1, 1, 1, 1]}}],
  'meshes': [{'name': 'blot', 'primitives': [{'attributes': {'POSITION': 0, 'COLOR_0': 1}, 'indices': 2, 'material': 0}]}], 'buffers': [{'byteLength': len(P + C + I)}], 'bufferViews': [view(0, P, 34962), view(len(P), C, 34962), view(len(P + C), I, 34963)],
  'accessors': [{'bufferView': 0, 'componentType': 5126, 'count': len(pos), 'type': 'VEC3', 'min': [min(p[k] for p in pos) for k in range(3)], 'max': [max(p[k] for p in pos) for k in range(3)]}, {'bufferView': 1, 'componentType': 5126, 'count': len(col), 'type': 'VEC4'}, {'bufferView': 2, 'componentType': 5123, 'count': len(ix), 'type': 'SCALAR'}]}
H = json.dumps(head).encode(); H += b' ' * (-len(H) % 4); B = P + C + I
open(sys.argv[1], 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(H) + len(B)) + struct.pack('<I4s', len(H), b'JSON') + H + struct.pack('<I4s', len(B), b'BIN\0') + B)
