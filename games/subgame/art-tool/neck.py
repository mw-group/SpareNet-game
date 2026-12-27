# Closes the ring round the neck of a piece of clothes: python3 -B neck.py <in.glb> <out.glb> <mesh> [how near, of its radius] [metres down]
# Only corners of the open edge round the neck are moved, nothing is added. Run it once on an outfit: every run pulls the ring closer.
import struct, sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'soulwork/art'))
from wear import load, values

def main():
    src, out, name = sys.argv[1:4]
    near = float(sys.argv[4]) if len(sys.argv) > 4 else .62
    down = float(sys.argv[5]) if len(sys.argv) > 5 else .01
    j, raw = load(src)
    p = j['meshes'][next(n for n in j['nodes'] if n.get('name') == name)['mesh']]['primitives'][0]
    k = p['attributes']['POSITION']
    P = values(j, raw, k)
    T = values(j, raw, p['indices']).reshape(-1, 3)
    # Corners at the same place count as one, or every seam of the picture would look like an open edge.
    _, at = np.unique(np.round(P * 1e4).astype(int), axis=0, return_inverse=True)
    at = at.reshape(-1)
    edge = Counter(tuple(sorted((at[t[a]], at[t[b]]))) for t in T for a, b in ((0, 1), (1, 2), (2, 0)))
    ring = {v for e, n in edge.items() if n == 1 for v in e}
    on = np.array([a in ring for a in at]) & (np.hypot(P[:, 0], P[:, 2]) < .13) & (P[:, 1] > 1.38) & (P[:, 1] < 1.62)
    Q = P.copy()
    Q[on, 0] *= near
    Q[on, 2] *= near
    Q[on, 1] -= down
    a = j['accessors'][k]
    v = j['bufferViews'][a['bufferView']]
    b = bytearray(Path(src).read_bytes())
    start = 28 + struct.unpack('<I', b[12:16])[0] + v.get('byteOffset', 0) + a.get('byteOffset', 0)
    step = v.get('byteStride') or 12
    for i in np.flatnonzero(on):
        b[start + i * step:start + i * step + 12] = Q[i].astype('<f4').tobytes()
    Path(out).write_bytes(b)
    print(name, on.sum(), 'corners of the neck ring moved')

main()
