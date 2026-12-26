"""The shelf with one thing missing holds the things of the first storey, as they are, without the kettle: python3 gap.py <parts folder> [--show]

It reads six-1(-far).glb and writes six-gap(-far).glb. Only whole things are left out and moved sideways, no shape is changed."""
import json
import struct
import sys

import numpy as np

P = sys.argv[1]
WIDE = 0.79  # the shelf is six metres wide and not eight: the places move together, the things keep their size
LEFT_OUT = 'kettle'


def load(name):
    d = open(f'{P}/{name}.glb', 'rb').read()
    k = struct.unpack('<I', d[12:16])[0]
    return json.loads(d[20:20 + k]), bytearray(d[28 + k:])


def things(g, b):
    """Triangles by the thing they belong to: things stand apart along x."""
    p = g['meshes'][0]['primitives'][0]
    a, i = g['accessors'][p['attributes']['POSITION']], g['accessors'][p['indices']]
    va, vi = g['bufferViews'][a['bufferView']], g['bufferViews'][i['bufferView']]
    oa, oi = va.get('byteOffset', 0) + a.get('byteOffset', 0), vi.get('byteOffset', 0) + i.get('byteOffset', 0)
    step = va.get('byteStride', 12)
    pos = np.array([struct.unpack_from('<3f', b, oa + step * n) for n in range(a['count'])])
    idx = np.frombuffer(bytes(b), '<u2' if i['componentType'] == 5123 else '<u4', i['count'], oi).reshape(-1, 3)
    spans = sorted((pos[t, 0].min(), pos[t, 0].max(), n) for n, t in enumerate(idx))
    groups, end = [], -1e9
    for lo, hi, n in spans:
        if lo > end + 0.02:
            groups.append([])
        groups[-1].append(n)
        end = max(end, hi)
    return pos, idx, groups, (oa, step, oi, i, p)


for far in ('', '-far'):
    g, b = load('six-1' + far)
    pos, idx, groups, (oa, step, oi, acc, prim) = things(g, b)
    boxes = [(pos[idx[q]].reshape(-1, 3).min(0).round(2).tolist(), pos[idx[q]].reshape(-1, 3).max(0).round(2).tolist(), len(q)) for q in groups]
    if '--show' in sys.argv:
        print('six-1' + far, *boxes, sep='\n  ')
        h, c = load('six-gap' + far)
        q, j, r, _ = things(h, c)
        print('six-gap' + far, *[(q[j[k]].reshape(-1, 3).min(0).round(2).tolist(), q[j[k]].reshape(-1, 3).max(0).round(2).tolist(), len(k)) for k in r], sep='\n  ')
        continue
    assert len(groups) == 6, len(groups)
    names = ('window', 'dog', 'kettle', 'umbrella', 'chair', 'lane')
    kept, low, high = [], [], []
    for name, q in zip(names, groups):
        used = np.unique(idx[q])
        if name == LEFT_OUT:
            continue
        mid = (pos[used, 0].min() + pos[used, 0].max()) / 2
        for n in used:
            struct.pack_into('<f', b, oa + step * int(n), float(pos[n, 0] + mid * (WIDE - 1)))
        kept += [idx[n] for n in q]
        low.append(pos[used, 0].min() + mid * (WIDE - 1))
        high.append(pos[used, 0].max() + mid * (WIDE - 1))
    assert all(a < b for a, b in zip(high, low[1:])), 'things touch'
    new = np.array(kept, dtype=idx.dtype).tobytes()
    b[oi:oi + len(new)] = new
    acc['count'] = len(kept) * 3
    box = g['accessors'][prim['attributes']['POSITION']]
    box['min'][0], box['max'][0] = float(min(low)), float(max(high))
    j = json.dumps(g).encode()
    j += b' ' * (-len(j) % 4)
    open(f'{P}/six-gap{far}.glb', 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(b), 0x004E4942) + bytes(b))
    print('six-gap' + far, len(kept), 'triangles')
