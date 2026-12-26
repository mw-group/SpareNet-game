# Takes the satin shine off the dark cloth of a figure: bright streaks in charts of its texture whose middle tone is dark are pressed down. Geometry and motions stay as they are.
#   python3 dull.py <in.glb> <out.glb> [x0,y0,x1,y1]     the box, in texture pixels, is a part that shall stay pale; only its shine is taken
import io, json, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

raw = open(sys.argv[1], 'rb').read()
n = struct.unpack('<I', raw[12:16])[0]
doc, data = json.loads(raw[20:20 + n]), raw[20 + n + 8:]

def read(i):
    a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]
    c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; t = np.dtype({5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']])
    step, at = v.get('byteStride', 0) or t.itemsize * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.array([np.frombuffer(data, t, c, at + k * step) for k in range(a['count'])]).reshape(-1, c)

view = doc['bufferViews'][doc['images'][0]['bufferView']]; start = view.get('byteOffset', 0)
px = np.asarray(Image.open(io.BytesIO(data[start:start + view['byteLength']])).convert('L')).astype('f4'); H, W = px.shape; out = px.copy()
for prim in next(m for m in doc['meshes'] if m['name'] == 'body')['primitives']:
    uv, faces = read(prim['attributes']['TEXCOORD_0']).astype('f4'), read(prim['indices']).reshape(-1, 3).astype(int)
    seen = {}; same = [seen.setdefault(tuple(np.round(u * 4096).astype(int)), len(seen)) for u in uv]; up = list(range(len(seen)))
    def top(x):
        while up[x] != x: up[x] = up[up[x]]; x = up[x]
        return x
    for a, b, c in faces: up[top(same[a])] = top(same[b]); up[top(same[b])] = top(same[c])
    charts = {}
    for f in faces: charts.setdefault(top(same[f[0]]), []).append(f)
    for fs in charts.values():
        mask = Image.new('L', (W, H)); draw = ImageDraw.Draw(mask)
        for f in fs: draw.polygon([(uv[i][0] * W, uv[i][1] * H) for i in f], fill=255)
        q = np.asarray(mask.filter(ImageFilter.MaxFilter(9))) > 0
        if np.median(px[q]) < 72: out[q] = np.where(px[q] > 66, 66 + (px[q] - 66) * 0.22, px[q])
if len(sys.argv) > 3:
    x0, y0, x1, y1 = map(int, sys.argv[3].split(',')); r = px[y0:y1, x0:x1]; r = np.where(r > 120, 120 + (r - 120) * 0.2, r)
    e = np.clip(np.arange(x1 - x0) / 12, 0, 1)[None, :]; out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - e) + r * e
pic = io.BytesIO(); Image.fromarray(out.clip(0, 255).astype('u1')).convert('RGB').save(pic, 'JPEG', quality=95)

parts, at = [], 0
for v in doc['bufferViews']:
    d = pic.getvalue() if v is view else data[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
    v['byteOffset'], v['byteLength'] = at, len(d); d += b'\0' * (-len(d) % 4); parts.append(d); at += len(d)
doc['images'][0]['mimeType'] = 'image/jpeg'; doc['buffers'][0]['byteLength'] = at
j = json.dumps(doc, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); b = b''.join(parts)
open(sys.argv[2], 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(b), 0x4E4942) + b)
