"""Lets the floating robes take the light of the sky from every side: python3 soulwork/art/robes.py <assets/parts/robe-*.glb ...>

Run once, after `node art/parts.mjs high <art-tool/models/sw-high-2/out>`. Thin white cloth lets light through; with the true directions of its faces the side in the shade was as dark as wood, and the robes are to be the whitest things of the white city.
Every normal is turned upward; the folds are in the picture."""
import json, struct, sys
import numpy as np

for path in sys.argv[1:]:
    raw = bytearray(open(path, 'rb').read()); n = struct.unpack('<I', raw[12:16])[0]; g = json.loads(raw[20:20 + n])
    for q in {p['attributes']['NORMAL'] for m in g['meshes'] for p in m['primitives']}:
        a = g['accessors'][q]; v = g['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126 and v.get('byteStride', 12) == 12
        at = 28 + n + v.get('byteOffset', 0) + a.get('byteOffset', 0); N = np.frombuffer(bytes(raw[at:at + a['count'] * 12]), '<f4').reshape(-1, 3) * 0.7 + [0, 0.8, 0]
        raw[at:at + a['count'] * 12] = (N / np.linalg.norm(N, axis=1, keepdims=True)).astype('<f4').tobytes()
    open(path, 'wb').write(raw)
