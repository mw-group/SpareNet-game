"""Pictures of the real figure in a move, from the finished game file: python3 dance/mesh.py <game.glb> <out.jpg> [--side 40] move[:from-to] ...
Eight moments of the first half of every move (or of the beats given), drawn triangle by triangle. For judging, not part of the game."""
import io, json, struct, sys
import numpy as np
from PIL import Image, ImageDraw
from bake import load, quat_to_mat, mat_to_quat

T = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
args = sys.argv[1:]; side = float(args.pop(args.index('--side') + 1)) if '--side' in args else 0.0
if '--side' in args: args.remove('--side')
j, data = load(args[0])
def read(i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = K[a['type']]; t = np.dtype(T[a['componentType']]); step = v.get('byteStride', t.itemsize * k); o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    x = np.ndarray((a['count'], k), t, bytes(data), o, (step, t.itemsize)).astype(float)
    return x / {5122: 32767, 5121: 255, 5123: 65535}[a['componentType']] if a.get('normalized') else x
im = j['images'][0]; v = j['bufferViews'][im['bufferView']]; tex = np.asarray(Image.open(io.BytesIO(bytes(data[v['byteOffset']:v['byteOffset'] + v['byteLength']]))).convert('RGB'))
skin = j['skins'][0]; inv = read(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); parts = []
for m in j['meshes']:
    for p in m['primitives']:
        a = p['attributes']; f = read(p['indices']).astype(int).reshape(-1, 3); uv = read(a['TEXCOORD_0'])[f].mean(1) % 1; col = tex[(uv[:, 1] * (tex.shape[0] - 1)).astype(int), (uv[:, 0] * (tex.shape[1] - 1)).astype(int)]
        w = read(a['WEIGHTS_0']); parts.append((np.c_[read(a['POSITION']), np.ones(len(w))], read(a['JOINTS_0']).astype(int), w / w.sum(1, keepdims=True), f, col))
nodes = j['nodes']; parent = {c: i for i, n in enumerate(nodes) for c in n.get('children', [])}
def pose(clip, t):
    loc = {i: (np.array(n.get('translation', [0, 0, 0]), float), np.array(n.get('rotation', [0, 0, 0, 1]), float)) for i, n in enumerate(nodes)}
    for c in clip['channels']:
        s = clip['samplers'][c['sampler']]; tt = CACHE.setdefault(s['input'], read(s['input'])[:, 0]) if s['input'] not in CACHE else CACHE[s['input']]
        if s['output'] not in CACHE: CACHE[s['output']] = read(s['output'])
        val = CACHE[s['output']][min(len(tt) - 1, int(round(t * 30)))]; i = c['target']['node']; loc[i] = (val, loc[i][1]) if c['target']['path'] == 'translation' else (loc[i][0], val)
    G = {}
    def go(i):
        if i in G: return G[i]
        m = np.eye(4); m[:3, :3] = quat_to_mat(loc[i][1]); m[:3, 3] = loc[i][0]; G[i] = go(parent[i]) @ m if i in parent else m; return G[i]
    return np.stack([go(n) for n in skin['joints']]) @ inv
CACHE = {}; W, H, S = 230, 330, 150
def cell(clip, t):
    im = Image.new('RGB', (W, H), (118, 116, 150)); d = ImageDraw.Draw(im); a = np.radians(side); M = pose(clip, t); out = []
    d.ellipse([W / 2 - 75, H - 34, W / 2 + 75, H - 8], fill=(92, 90, 124))
    for pos, jj, w, f, col in parts:
        q = np.einsum('vk,vkij,vj->vi', w, M[jj], pos)[:, :3]; x = q[:, 0] * np.cos(a) - q[:, 2] * np.sin(a); z = q[:, 0] * np.sin(a) + q[:, 2] * np.cos(a); xy = np.c_[W / 2 + x * S, H - 20 - q[:, 1] * S + z * 14]
        tri = xy[f]; area = (tri[:, 1, 0] - tri[:, 0, 0]) * (tri[:, 2, 1] - tri[:, 0, 1]) - (tri[:, 2, 0] - tri[:, 0, 0]) * (tri[:, 1, 1] - tri[:, 0, 1]); zz = z[f].mean(1)
        for k in np.nonzero(area < 0)[0]: out.append((zz[k], tri[k], col[k]))
    for z, tri, c in sorted(out, key=lambda o: o[0]): d.polygon([tuple(p) for p in tri], fill=tuple(int(v) for v in c))
    return im
rows = []
for arg in args[2:]:
    name, _, span = arg.partition(':'); clip = next(c for c in j['animations'] if c['name'] == name); n = CACHE.setdefault(clip['samplers'][0]['input'], read(clip['samplers'][0]['input'])[:, 0])[-1] * 2; b0, b1 = map(float, span.split('-')) if span else (0, min(4, n))
    row = Image.new('RGB', (W * 8, H))
    for k in range(8): row.paste(cell(clip, (b0 + (b1 - b0) * k / 8) / 2), (k * W, 0))
    ImageDraw.Draw(row).text((5, 5), arg, fill=(255, 255, 0)); rows.append(row)
sheet = Image.new('RGB', (W * 8, H * len(rows)))
for k, r in enumerate(rows): sheet.paste(r, (0, k * H))
sheet.save(args[1], quality=88)
