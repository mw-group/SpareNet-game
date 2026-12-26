# Moves points of the finished house prop, nothing else: the long thin handle made it a paddle. Now the timber is thick from the shoe to the notch, with one hewn grip at the origin.
#   python3 soulwork-prop-thick.py <in.glb> <out.glb>
import json, struct, sys
b = bytearray(open(sys.argv[1], 'rb').read()); n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20 + n]); base = 28 + n
# height before, height after, half width before, half width after
KEYS = [(-0.45, -0.45, 0.043, 0.088), (-0.44, -0.44, 0.050, 0.092), (-0.40, -0.36, 0.049, 0.092), (-0.39, -0.35, 0.044, 0.086), (-0.38, -0.34, 0.037, 0.084), (-0.35, -0.17, 0.037, 0.082), (-0.21, -0.10, 0.042, 0.043),
        (0.0, 0.0, 0.037, 0.037), (0.07, 0.08, 0.041, 0.041), (0.15, 0.15, 0.062, 0.080), (0.25, 0.25, 0.083, 0.085), (2, 2, 1, 1)]
def at(y):
  for (a, A, w, W), (c, C, v, V) in zip(KEYS, KEYS[1:]):
    if a - 0.005 <= y <= c + 0.0001:
      k = max(0, (y - a) / (c - a)); return A + (C - A) * k, (W / w) * (1 - k) + (V / v) * k
p = j['meshes'][0]['primitives'][0]; a = j['accessors'][p['attributes']['POSITION']]; v = j['bufferViews'][a['bufferView']]; o = base + v.get('byteOffset', 0) + a.get('byteOffset', 0); step = v.get('byteStride', 12); got = []
for i in range(a['count']):
  x, y, z = struct.unpack_from('<3f', b, o + i * step); Y, k = at(y); q = (x * k, Y, z * k); struct.pack_into('<3f', b, o + i * step, *q); got.append(q)
for key, f in (('min', min), ('max', max)):
  new = [f(q[c] for q in got) for c in range(3)]; assert all(abs(m - w) < 0.02 for m, w in zip(new, a[key])), new; a[key] = [float(f'{m:.6f}') for m in new]
text = json.dumps(j, separators=(',', ':')).encode(); text += b' ' * (-len(text) % 4); rest = bytes(b[20 + n:]); out = b'glTF' + struct.pack('<II', 2, 20 + len(text) + len(rest)) + struct.pack('<I', len(text)) + b'JSON' + text + rest
open(sys.argv[2], 'wb').write(out)
