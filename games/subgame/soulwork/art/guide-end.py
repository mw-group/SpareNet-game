"""The lamplighter as the last pictures of the endings need her (docs/SHOTS.md): her own file, nothing of her looks changed.
   python3 art/guide-end.py        from assets/models/guide.glb, to be run again whenever that one changes
guide-out.glb: her lamp has gone out, and no light of it lies on her dress any more.
guide-up.glb: in `up-idle` and `up-ground` she looks up: neck and head lean back, all else goes on as before.
Both have only the movements in which she waits.
assets/parts/lamp-out.glb: the lamp on its post with dark panes, from lamp.glb. Needs Pillow and numpy."""
import io, json, math, os, struct, sys
import numpy as np
from PIL import Image, ImageFilter

DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/models')
b = open(os.path.join(DIR, 'guide.glb'), 'rb').read()
n = struct.unpack('<I', b[12:16])[0]
SRC, BIN = json.loads(b[20:20 + n]), b[28 + n:]
KEEP = ['idle', 'look', 'ground-idle', 'ground-look']
# Degrees each leans back about its own side axis.
LEAN = {'chest': -4, 'neck': -12, 'head': -16}
# On the sheet gate.jpg.
DARK = (0.477, 0.892)
# Where the sheet has the lamp's light painted on stone and wood (left, top, right, bottom), and the places without it that are taken instead.
COLD = [((0.42, 0.598, 0.59, 0.695), (0.568, 0.45, 0.698, 0.55)),
        ((0.41, 0.7, 0.6, 0.77), (0.17, 0.66, 0.36, 0.73)),
        ((0.601, 0.6, 0.665, 0.683), (0.02, 0.69, 0.084, 0.773)),
        ((0.68, 0.76, 0.98, 0.838), (0.68, 0.6, 0.98, 0.665))]
SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
WIDE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def view_bytes(i):
    v = SRC['bufferViews'][i]
    o = v.get('byteOffset', 0)
    return BIN[o:o + v['byteLength']]


def dark():
    """The panes go dark like old glass; bodice and sleeves lose the warm light and keep their folds. Face, hands and hair stay."""
    im = np.asarray(Image.open(io.BytesIO(view_bytes(SRC['images'][0]['bufferView']))).convert('RGB')).astype(np.float32)
    size = im.shape[0] / 1000

    def area(x0, y0, x1, y1, soft=0):
        m = Image.new('L', (im.shape[1], im.shape[0]), 0)
        m.paste(255, tuple(round(q * size) for q in (x0, y0, x1, y1)))
        return np.asarray(m.filter(ImageFilter.GaussianBlur(soft)) if soft else m).astype(np.float32)[..., None] / 255

    lum = im @ np.array([0.3, 0.59, 0.11], np.float32)
    # What the lamp adds is told by how much redder than blue a place is; cloth without it is nearly grey.
    warm = np.clip((im[..., 0] - im[..., 2] - 12) / 110, 0, 1)
    cool = np.stack([lum * f for f in (1.005, 0.99, 0.975)], -1) * (1 - 0.16 * warm)[..., None]
    for q in ((0, 505, 316, 709), (317, 507, 502, 765), (0, 766, 655, 1000)):
        m = area(*q)
        im = im * (1 - m) + cool * m
    pane = np.stack([np.clip(lum * 0.17 + 14, 0, 70) * f for f in (1.0, 0.97, 0.92)], -1)
    m = area(789, 256, 995, 332, 1.5)
    im = im * (1 - m) + pane * m
    out = io.BytesIO()
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(out, 'JPEG', quality=90)
    return out.getvalue()


def times(q, d):
    """This turn, and before it one of d degrees about the bone's own x."""
    s, c = math.sin(math.radians(d) / 2), math.cos(math.radians(d) / 2)
    x, y, z, w = q
    return w * s + x * c, y * c + z * s, z * c - y * s, w * c - x * s


def write(name, image=None, up=False):
    g = json.loads(json.dumps(SRC))
    views, blobs, at = [], [], 0

    def put(data, old=None):
        nonlocal at
        views.append({**{k: q for k, q in (old or {}).items() if k in ('byteStride', 'target')}, 'buffer': 0, 'byteOffset': at, 'byteLength': len(data)})
        data += b'\0' * (-len(data) % 4)
        blobs.append(data)
        at += len(data)
        return len(views) - 1

    anims = g['animations'] = [a for a in g['animations'] if a['name'] in KEEP]
    for src, to in (('idle', 'up-idle'), ('ground-idle', 'up-ground')) if up else ():
        a = json.loads(json.dumps(next(q for q in anims if q['name'] == src)))
        a['name'] = to
        for c in a['channels']:
            bone = g['nodes'][c['target']['node']]['name']
            if c['target']['path'] != 'rotation' or bone not in LEAN:
                continue
            s = dict(a['samplers'][c['sampler']])
            q = SRC['accessors'][s['output']]
            v = SRC['bufferViews'][q['bufferView']]
            f, top = {5122: ('h', 32767), 5126: ('f', 1)}[q['componentType']]
            o, step = v.get('byteOffset', 0) + q.get('byteOffset', 0), v.get('byteStride', 4 * SIZE[q['componentType']])
            new = b''.join(struct.pack('<4f', *times([x / top for x in struct.unpack_from('<4' + f, BIN, o + k * step)], LEAN[bone])) for k in range(q['count']))
            g['accessors'].append({'componentType': 5126, 'count': q['count'], 'type': 'VEC4', 'new': new})
            s['output'] = len(g['accessors']) - 1
            a['samplers'].append(s)
            c['sampler'] = len(a['samplers']) - 1
        anims.append(a)

    # Only what is still used is written.
    use, acc = {}, []

    def keep(i):
        if i not in use:
            a = dict(g['accessors'][i])
            new = a.pop('new', None)
            if new is not None:
                a['bufferView'] = put(new)
            else:
                v = SRC['bufferViews'][a['bufferView']]
                wide = SIZE[a['componentType']] * WIDE[a['type']]
                step, o = v.get('byteStride', wide), v.get('byteOffset', 0) + a.get('byteOffset', 0)
                a['bufferView'], a['byteOffset'] = put(BIN[o:o + step * (a['count'] - 1) + wide], v), 0
            acc.append(a)
            use[i] = len(acc) - 1
        return use[i]

    for m in g['meshes']:
        for p in m['primitives']:
            p['attributes'] = {k: keep(i) for k, i in p['attributes'].items()}
            p['indices'] = keep(p['indices'])
    for s in g['skins']:
        s['inverseBindMatrices'] = keep(s['inverseBindMatrices'])
    for a in anims:
        used = sorted({c['sampler'] for c in a['channels']})
        a['samplers'] = [{**a['samplers'][i], 'input': keep(a['samplers'][i]['input']), 'output': keep(a['samplers'][i]['output'])} for i in used]
        for c in a['channels']:
            c['sampler'] = used.index(c['sampler'])
    for i, q in enumerate(g['images']):
        q['bufferView'] = put(image if image and i == 0 else view_bytes(q['bufferView']))
    body = b''.join(blobs)
    g.update(accessors=acc, bufferViews=views, buffers=[{'byteLength': len(body)}])
    j = json.dumps(g, separators=(',', ':')).encode()
    j += b' ' * (-len(j) % 4)
    to = os.path.join(DIR, name + '.glb')
    with open(to, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(body)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(body), b'BIN\0') + body)
    print(name, os.path.getsize(to) // 1024, 'KB', [a['name'] for a in anims])


def lamp():
    """Its panes are a mesh of their own: they take their colour from a dark, even place of the same sheet. Stone and wood lose the light painted on them."""
    parts = os.path.join(DIR, '../parts')
    f = bytearray(open(os.path.join(parts, 'lamp.glb'), 'rb').read())
    n = struct.unpack('<I', f[12:16])[0]
    g = json.loads(f[20:20 + n])
    for m in g['meshes']:
        a = g['accessors'][m['primitives'][0]['attributes']['TEXCOORD_0']]
        v = g['bufferViews'][a['bufferView']]
        o = 28 + n + v.get('byteOffset', 0) + a.get('byteOffset', 0)
        for k in range(a['count']):
            x, y = struct.unpack_from('<2f', f, o + 8 * k)
            if m['name'] == 'hard-light':
                x, y = DARK
            else:
                for p, q in COLD:
                    if p[0] <= x <= p[2] and p[1] <= y <= p[3]:
                        x, y = (q[i] + (w - p[i]) / (p[i + 2] - p[i]) * (q[i + 2] - q[i]) for i, w in enumerate((x, y)))
                        break
            struct.pack_into('<2f', f, o + 8 * k, x, y)
    open(os.path.join(parts, 'lamp-out.glb'), 'wb').write(f)


write('guide-out', image=dark())
lamp()
write('guide-up', up=True)
