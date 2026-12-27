# Brings the hem of a hood down onto the shoulders, so that it does not hang in the air over the clothes of another set:
#   python3 -B hood.py <in.glb> <out.glb> <mesh> [metres down] [how much nearer at the hem] [bare head: file:mesh]
# What is also in the bare head (face, hair, neck) stays where it is. Done once on build/wear/wear-robe-head.glb (.05 .2): whoever cuts the robe anew (soulwork/art/wear.py, faint.mjs) runs it again.
import struct, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'soulwork/art'))
from wear import load, values

def corners(path, name):
    j, raw = load(path)
    k = j['meshes'][next(n for n in j['nodes'] if n.get('name') == name)['mesh']]['primitives'][0]['attributes']['POSITION']
    return j, k, values(j, raw, k)

def main():
    src, out, name = sys.argv[1:4]
    down = float(sys.argv[4]) if len(sys.argv) > 4 else .05
    near = float(sys.argv[5]) if len(sys.argv) > 5 else .2
    bare, mesh = (sys.argv[6] if len(sys.argv) > 6 else str(HERE.parent / 'soulwork/art/hero.glb') + ':part-head').rsplit(':', 1)
    j, k, P = corners(src, name)
    H = corners(bare, mesh)[2]
    cloth = np.sqrt(((P[:, None] - H[None]) ** 2).sum(2)).min(1) > .002
    # All of it at the hem (1.55 m), nothing from 1.66 m on.
    f = np.clip((1.66 - P[:, 1]) / .11, 0, 1) ** 1.3 * cloth
    Q = P.copy()
    Q[:, 0] *= 1 - near * f
    Q[:, 1] -= down * f
    Q[:, 2] = -.03 + (Q[:, 2] + .03) * (1 - near * f)
    a = j['accessors'][k]
    v = j['bufferViews'][a['bufferView']]
    b = bytearray(Path(src).read_bytes())
    start = 28 + struct.unpack('<I', b[12:16])[0] + v.get('byteOffset', 0) + a.get('byteOffset', 0)
    step = v.get('byteStride') or 12
    for i in np.flatnonzero(f):
        b[start + i * step:start + i * step + 12] = Q[i].astype('<f4').tobytes()
    Path(out).write_bytes(b)
    print(name, (f > 0).sum(), 'corners of the hood moved')

main()
