"""The one chair and the door of the pit in the first area on a small sheet of their own: python3 art/odds.py

Each was the only thing there that wears its sheet (drop, traces): two large pictures to be fetched before the first step, for two things.
Cuts what they wear out of the two sheets, at the same size, and writes assets/sheets/odds.jpg and assets/parts/oddchair, pitdoor (.glb, -far.glb).
Run again after a new chair.glb, lowdoor.glb, drop.jpg or traces.jpg. Needs Pillow."""
import json, struct
from PIL import Image

SIDE, EDGE = 1024, 5


def load(name):
    b = open(f'assets/parts/{name}.glb', 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    return json.loads(b[20:20 + n]), bytearray(b[28 + n:])


def coords(j, body):
    """Where the picture places of a file lie in it, and which three belong together."""
    for m in j['meshes']:
        for p in m['primitives']:
            a = j['accessors'][p['attributes']['TEXCOORD_0']]
            v = j['bufferViews'][a['bufferView']]
            at, step = v.get('byteOffset', 0) + a.get('byteOffset', 0), v.get('byteStride', 8)
            i = j['accessors'][p['indices']]
            w = j['bufferViews'][i['bufferView']]
            assert a['componentType'] == 5126 and i['componentType'] == 5123
            index = struct.unpack_from('<%dH' % i['count'], body, w.get('byteOffset', 0) + i.get('byteOffset', 0))
            yield [at + k * step for k in range(a['count'])], [index[t:t + 3] for t in range(0, len(index), 3)]


def patches(names):
    """Boxes that hold everything the files wear; none lies over another."""
    out = []
    for n in names:
        j, body = load(n)
        for places, faces in coords(j, body):
            for f in faces:
                p = [struct.unpack_from('<2f', body, places[k]) for k in f]
                x, y = [q[0] * SIDE for q in p], [q[1] * SIDE for q in p]
                out.append([max(0, int(min(x)) - EDGE), max(0, int(min(y)) - EDGE), min(SIDE, int(max(x)) + 1 + EDGE), min(SIDE, int(max(y)) + 1 + EDGE)])
    i = 0
    while i < len(out):
        a = out[i]
        k = next((k for k in range(i + 1, len(out)) if a[0] < out[k][2] and out[k][0] < a[2] and a[1] < out[k][3] and out[k][1] < a[3]), None)
        if k is None:
            i += 1
            continue
        b = out.pop(k)
        out[i] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
        i = 0
    return out


SETS = [('drop', 'chair', 'oddchair'), ('traces', 'lowdoor', 'pitdoor')]
boxes = [(s, tuple(b)) for s, part, _ in SETS for b in patches([part, part + '-far'])]
sheet, place, x, y, tall = Image.new('RGB', (SIDE, SIDE), (90, 87, 82)), {}, 0, 0, 0
from_ = {s: Image.open(f'assets/sheets/{s}.jpg').convert('RGB') for s, _, _ in SETS}
# In rows, the tallest first; at places that are multiples of eight, as the packing of the picture works in squares of eight.
for s, b in sorted(boxes, key=lambda q: q[1][1] - q[1][3]):
    w, h = b[2] - b[0], b[3] - b[1]
    if x + w > SIDE:
        x, y, tall = 0, y + tall, 0
    sheet.paste(from_[s].crop(b), (x, y))
    place[s, b] = (x - b[0], y - b[1])
    x, tall = -(-(x + w) // 8) * 8, max(tall, -(-h // 8) * 8)
assert y + tall <= SIDE
sheet.save('assets/sheets/odds.jpg', quality=92, optimize=True, subsampling=0)
print('odds.jpg', len(boxes), 'pieces, down to', y + tall)
for s, part, new in SETS:
    for tail in ('', '-far'):
        j, body = load(part + tail)
        for places, faces in coords(j, body):
            for f in faces:
                p = [struct.unpack_from('<2f', body, places[k]) for k in f]
                cx, cy = sum(q[0] for q in p) / 3 * SIDE, sum(q[1] for q in p) / 3 * SIDE
                dx, dy = next(d for (t, b), d in place.items() if t == s and b[0] <= cx <= b[2] and b[1] <= cy <= b[3])
                for k in f:
                    j.setdefault('moved', {})[places[k]] = (dx, dy)
        for at, (dx, dy) in j.pop('moved').items():
            u, v = struct.unpack_from('<2f', body, at)
            struct.pack_into('<2f', body, at, u + dx / SIDE, v + dy / SIDE)
        for a in j['accessors']:
            if a['type'] == 'VEC2':
                a.pop('min', None), a.pop('max', None)
        head = json.dumps(j, separators=(',', ':')).encode()
        head += b' ' * (-len(head) % 4)
        open(f'assets/parts/{new}{tail}.glb', 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(head) + len(body)) + struct.pack('<I4s', len(head), b'JSON') + head + struct.pack('<I4s', len(body), b'BIN\0') + bytes(body))
