# The small ink picture of a thing that has a model but was not painted: python3 still.py <model.glb> <cut folder>/t-<name>.png
# Seen from its flat side, lying from the lower left to the upper right like the painted ones, with a dark edge as if drawn round.
import io
import json
import struct
import sys
import numpy as np
from PIL import Image, ImageFilter

GLB, OUT = sys.argv[1:3]
SIZE, TURN = 1400, 45
raw = open(GLB, 'rb').read()
n = struct.unpack('<I', raw[12:16])[0]
j, data = json.loads(raw[20:20 + n]), raw[28 + n:]


def read(i):
    a = j['accessors'][i]
    v = j['bufferViews'][a['bufferView']]
    wide = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1}[a['type']]
    kind = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']]
    return np.frombuffer(data, kind, a['count'] * wide, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, wide)


p = j['meshes'][0]['primitives'][0]
at, face, uv, order = (read(i) for i in (p['attributes']['POSITION'], p['attributes']['NORMAL'], p['attributes']['TEXCOORD_0'], p['indices']))
v = j['bufferViews'][j['images'][0]['bufferView']]
skin = np.asarray(Image.open(io.BytesIO(data[v['byteOffset']:v['byteOffset'] + v['byteLength']])).convert('L')).astype(np.float32)
c, s = np.cos(np.radians(TURN)), np.sin(np.radians(TURN))
flat = np.stack([at[:, 2] * c + at[:, 1] * s, at[:, 2] * s - at[:, 1] * c], 1)
low, high = flat.min(0), flat.max(0)
k = (SIZE - 40) / (high - low).max()
flat = (flat - (low + high) / 2) * k + SIZE / 2
tone, deep, there = np.zeros((SIZE, SIZE), np.float32), np.full((SIZE, SIZE), -1e9), np.zeros((SIZE, SIZE), bool)
light = np.array([.55, .6, -.58])
for t in order.reshape(-1, 3):
    a, b, d = flat[t]
    area = (b[0] - a[0]) * (d[1] - a[1]) - (d[0] - a[0]) * (b[1] - a[1])
    if abs(area) < 1e-6:
        continue
    x0, y0 = np.floor(flat[t].min(0)).astype(int)
    x1, y1 = np.ceil(flat[t].max(0)).astype(int) + 1
    Y, X = np.mgrid[y0:y1, x0:x1]
    q = ((X - a[0]) * (d[1] - a[1]) - (d[0] - a[0]) * (Y - a[1])) / area
    r = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / area
    o = 1 - q - r
    w = np.stack([o, q, r], -1)
    z = w @ at[t][:, 0]
    use = (w.min(-1) >= -1e-4) & (z > deep[y0:y1, x0:x1])
    m = w @ uv[t]
    c0 = skin[(m[..., 1] % 1 * skin.shape[0]).astype(int) % skin.shape[0], (m[..., 0] % 1 * skin.shape[1]).astype(int) % skin.shape[1]]
    lit = .62 + .5 * np.clip((w @ face[t]) @ light, 0, 1)
    tone[y0:y1, x0:x1][use], deep[y0:y1, x0:x1][use], there[y0:y1, x0:x1][use] = (c0 * lit)[use], z[use], True
body = Image.fromarray((there * 255).astype(np.uint8))
inner = np.asarray(body.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
v = tone[there]
lo, hi = np.percentile(v, 3), np.percentile(v, 97)
tone = np.clip((tone - lo) / (hi - lo), 0, 1) * 150 + 38
tone = tone * inner + 26 * (1 - inner)
rgb = np.dstack([tone, tone * .975, tone * .94]).astype(np.uint8)
i = Image.fromarray(np.dstack([rgb, np.asarray(body.filter(ImageFilter.GaussianBlur(1)))]))
i.crop(i.getbbox()).save(OUT)
print(i.getbbox())
