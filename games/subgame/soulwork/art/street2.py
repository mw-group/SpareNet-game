"""The second set of the street made ready for the game: python3 soulwork/art/street2.py <art-tool/models/sw-street-2/out> <new folder>, then node soulwork/art/parts.mjs lane <new folder>

Only places in the picture change, and the shape of three far models: the shut gate gets old dark boards, the shelf and its lasts darker wood, and what is far away the same tone as what is near.
Three parts get names of their own, because `bell`, `horn` and `housescale` are other things that the street and the endings use already."""
import json, os, struct, sys
import numpy as np

SRC, DST = sys.argv[1:3]; os.makedirs(DST, exist_ok=True)
NAMES = {'bell': 'bellframe', 'horn': 'hornstand', 'housescale': 'greatscale'}
KIND = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; WIDE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}


def read(path):
    raw = open(path, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; g = json.loads(raw[20:20 + n]); b = raw[28 + n:]
    def acc(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]
        return np.frombuffer(b, KIND[a['componentType']], a['count'] * WIDE[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, WIDE[a['type']])
    q = g['meshes'][0]['primitives'][0]; i = acc(q['indices']).astype(int).ravel(); v = g['bufferViews'][g['images'][0]['bufferView']]; o = v.get('byteOffset', 0)
    P, N, U = (acc(q['attributes'][k])[i].astype(float).reshape(-1, 3, w) for k, w in (('POSITION', 3), ('NORMAL', 3), ('TEXCOORD_0', 2)))
    return g, b[o:o + v['byteLength']], P, N, U * 1024


def write(path, g, picture, P, N, U):
    rows = np.concatenate([P, N, U / 1024], 2).reshape(-1, 8).astype('<f4'); rows, at = np.unique(rows, axis=0, return_inverse=True); at = at.ravel()
    parts = [at.astype('<u2').tobytes(), rows[:, :3].tobytes(), rows[:, 3:6].tobytes(), rows[:, 6:].tobytes(), picture]; views = []; size = 0; body = b''
    for q in parts: q2 = q + b'\0' * (-len(q) % 4); views.append({'buffer': 0, 'byteOffset': size, 'byteLength': len(q)}); size += len(q2); body += q2
    p = rows[:, :3]; new = {k: g[k] for k in ('asset', 'scene', 'scenes', 'nodes', 'materials', 'textures', 'samplers') if k in g}
    new['meshes'] = [{'name': 'hard', 'primitives': [{'attributes': {'POSITION': 1, 'NORMAL': 2, 'TEXCOORD_0': 3}, 'indices': 0, 'material': 0}]}]
    new['accessors'] = [{'bufferView': 0, 'componentType': 5123, 'count': len(at), 'type': 'SCALAR'}, {'bufferView': 1, 'componentType': 5126, 'count': len(p), 'type': 'VEC3', 'min': p.min(0).tolist(), 'max': p.max(0).tolist()},
                        {'bufferView': 2, 'componentType': 5126, 'count': len(p), 'type': 'VEC3'}, {'bufferView': 3, 'componentType': 5126, 'count': len(p), 'type': 'VEC2'}]
    new['bufferViews'] = views; new['images'] = [{**{k: v for k, v in g['images'][0].items() if k != 'bufferView'}, 'bufferView': 4}]; new['buffers'] = [{'byteLength': size}]
    t = json.dumps(new, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    open(path, 'wb').write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(t) + size, len(t), 0x4e4f534a) + t + struct.pack('<II', size, 0x4e4942) + body)


def within(U, box):
    """Triangles whose corners all lie in this part of the picture."""
    c = U.reshape(-1, 6); return (c[:, ::2].min(1) >= box[0] - 1) & (c[:, 1::2].min(1) >= box[1] - 1) & (c[:, ::2].max(1) <= box[2] + 1) & (c[:, 1::2].max(1) <= box[3] + 1)


def shift(U, k, a, b):
    """Moves these triangles from the part `a` of the picture to the part `b`."""
    a, b = np.array(a, float), np.array(b, float); U[k] = b[:2] + (U[k] - a[:2]) * (b[2:] - b[:2]) / (a[2:] - a[:2])


def quad(p, u):
    """Two triangles; p: four corners, counter-clockwise from the front."""
    p, u = np.array(p, float), np.array(u, float); n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n); k = [[0, 1, 2], [0, 2, 3]]
    return p[k], np.broadcast_to(n, (2, 3, 3)).copy(), u[k]


def join(keep, P, N, U, quads):
    q = [quad(*x) for x in quads]; return tuple(np.concatenate([a[keep]] + [x[i] for x in q]) for i, a in enumerate((P, N, U)))


# Parts of the picture lane.jpg: posts from black to pale, and the three old boards of a shutter.
PALE, GREY, DARK, BLACK = (312, 434, 400, 1009), (232, 434, 296, 1009), (85, 434, 143, 1009), (163, 434, 217, 1009)
BOARDS = (568, 314, 737, 429)
# The leaves of the gate: height 0.09 to 3.52, each 2.55 wide. Both read the boards from left to right: the two are no mirror of each other.

for file in sorted(os.listdir(SRC)):
    if not (file.startswith('sw-') and file.endswith('.glb')): continue
    name = file[3:-4]; far = name.endswith('-far'); base = name[:-4] if far else name; g, picture, P, N, U = read(os.path.join(SRC, file)); before = len(P)
    if name == 'landgate':
        leaf = within(U, (48, 40, 180, 396)) & (np.abs(P[..., 2] - 0.07).max(1) < 0.01)  # the boards begin anew behind the bar, at 1.34 to 1.66
        for t in np.flatnonzero(leaf):
            left = P[t, :, 0].mean() < 0; low = P[t, :, 1].max() < 1.4; U[t] = [[BOARDS[0] + ((x + 2.55) if left else x) / 2.55 * (BOARDS[2] - BOARDS[0]), BOARDS[3] - ((y - 0.09) / 1.25 if low else (y - 1.66) / 1.86) * (BOARDS[3] - BOARDS[1])] for x, y, _ in P[t]]
        sill = within(U, (770, 796, 1012, 1016)); shift(U, sill & within(U, (770, 796, 1012, 863)), (771, 797, 1010, 862), (536, 762, 752, 786)); shift(U, sill & within(U, (770, 977, 1012, 1016)), (771, 978, 1010, 1015), (536, 712, 752, 740))
    if name == 'landgate-far':
        front = P[..., 2].min(1) > 0.2; front &= N[..., 2].mean(1) > 0.5; z = 0.25; b = DARK
        def flat(x0, y0, x1, y1): return [[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]]
        def leafuv(): x0, y0, x1, y1 = BOARDS; return [[x0, y1], [x1, y1], [x1, y0], [x0, y0]]
        post = lambda c: [[c[0], c[3]], [c[2], c[3]], [c[2], c[1]], [c[0], c[1]]]
        P, N, U = join(~front, P, N, U, [(flat(-3, 0, -2.55, 3.52), post((10, 434, 65, 1009))), (flat(2.55, 0, 3, 3.52), post((10, 434, 65, 1009))), *[(flat(x, 3.52, x + 3, 4), [[85, 1009], [85, 434], [143, 434], [143, 1009]]) for x in (-3, 0)], (flat(-2.55, 0, 0, 3.52), leafuv()), (flat(0, 0, 2.55, 3.52), leafuv())])
        # The foot and the top came to a point in the middle, 5 cm before the front.
        P[..., 2] = np.where(P[..., 2] > 0.26, 0.25, P[..., 2]); P = P.round(3)
    if name == 'lasts-far':  # the simple shape had lost the lasts: the near one without what faces the wall and the floor
        g, picture, P, N, U = read(os.path.join(SRC, 'sw-lasts.glb')); n = N.mean(1); k = (n[:, 2] > -0.5) & (n[:, 1] > -0.5); P, N, U = P[k], N[k], U[k]
    if base == 'lasts':
        pale = within(U, (300, 425, 412, 1016)); wide = np.ptp(P[..., 0], 1) > 4; shift(U, pale & wide, PALE, DARK); shift(U, pale & ~wide, PALE, GREY); shift(U, within(U, (536, 820, 752, 1016)), (536, 824, 752, 1016), (320, 620, 392, 720))
    if name == 'horn-far':
        low = P[..., 1].mean(1) < 1.0; low &= within(U, (770, 880, 1012, 960)); U[low] = np.stack([264 + P[low][..., 0] * 30, 1000 - P[low][..., 1] * 240], 2)
    if name == 'bell-far':
        shift(U, within(U, (780, 876, 1012, 956)), (784, 880, 928, 952), (784, 903, 928, 952))
    if name == 'board-far':
        k = within(U, PALE); shift(U, k, (328, 472, 372, 632), (322, 690, 366, 850))
    if name == 'chute-far':
        bed = within(U, (770, 790, 1012, 860)); lead, track = (784, 800, 1000, 854), (784, 978, 1000, 1012); q = []
        for x0, x1, c in ((-1.8, -1.2, lead), (-1.2, -0.7, track), (-0.7, 0.7, lead), (0.7, 1.2, track), (1.2, 1.8, lead)): q.append(([[x0, 0.11, 2], [x1, 0.11, 2], [x1, 0.11, -2], [x0, 0.11, -2]], [[c[0], c[1]], [c[0], c[3]], [c[2], c[3]], [c[2], c[1]]]))
        for s in (-1, 1):
            a, b = BLACK, DARK; u = lambda c: [[c[0], c[3]], [c[0], c[1]], [c[2], c[1]], [c[2], c[3]]]
            q += [([[s * 2, 0, 2 * -s], [s * 2, 0, 2 * s], [s * 2, 0.5, 2 * s], [s * 2, 0.5, -2 * s]][::-1], u(a)[::-1]), ([[s * 1.8, 0.11, 2 * s], [s * 1.8, 0.11, -2 * s], [s * 1.8, 0.5, -2 * s], [s * 1.8, 0.5, 2 * s]][::-1], u(a)[::-1])]
            l, r = sorted((s * 1.8, s * 2)); q.append(([[l, 0.5, 2], [r, 0.5, 2], [r, 0.5, -2], [l, 0.5, -2]], [[b[0], b[3]], [b[2], b[3]], [b[2], b[1]], [b[0], b[1]]]))
        P, N, U = join(np.zeros(len(P), bool), P, N, U, q)
    write(os.path.join(DST, f'sw-{NAMES.get(base, base)}{"-far" if far else ""}.glb'), g, picture, P, N, U)
    if before != len(P): print(name, before, '->', len(P), 'triangles')
