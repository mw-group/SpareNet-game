# Writes the two test models of this check game as .glb files, with nothing but Python's own library:
#   python3 games/modelcheck/make-models.py
# figure.glb: a column with three bones (root, spine, head), a picture packed into the file, a lamp on top whose
#   material name ends in _shine, a hat that is its own object hanging on the head bone, an empty "hold_top" to
#   carry things, and four clips: idle, walk, attack and swell (which changes the size of a bone).
# crate.glb: a box without bones, painted with corner colours, standing on a turned and moved node.
import json, math, os, struct, zlib

def to_linear(hexcolor):
    # glTF stores colours in linear light; the engine turns them back, so the screen shows this hex colour.
    out = []
    for i in (1, 3, 5):
        c = int(hexcolor[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return out + [1.0]

def png(width, height, pixel):
    rows = b''.join(b'\x00' + b''.join(bytes(pixel(x, y)) for x in range(width)) for y in range(height))
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(rows, 9)) + chunk(b'IEND', b'')

class File:
    def __init__(self):
        self.bin = bytearray(); self.views = []; self.accessors = []
    def view(self, data):
        while len(self.bin) % 4: self.bin.append(0)
        self.views.append({'buffer': 0, 'byteOffset': len(self.bin), 'byteLength': len(data)})
        self.bin.extend(data)
        return len(self.views) - 1
    def acc(self, rows, fmt, kind, ctype, bounds=False):
        flat = [v for row in rows for v in (row if isinstance(row, (list, tuple)) else [row])]
        a = {'bufferView': self.view(struct.pack('<%d%s' % (len(flat), fmt), *flat)), 'componentType': ctype, 'count': len(rows), 'type': kind}
        if bounds:
            cols = list(zip(*rows)) if isinstance(rows[0], (list, tuple)) else [rows]
            a['min'] = [min(c) for c in cols]; a['max'] = [max(c) for c in cols]
        self.accessors.append(a)
        return len(self.accessors) - 1
    def prim(self, geo, material):
        attrs = {'POSITION': self.acc(geo['P'], 'f', 'VEC3', 5126, True), 'NORMAL': self.acc(geo['N'], 'f', 'VEC3', 5126)}
        if 'UV' in geo: attrs['TEXCOORD_0'] = self.acc(geo['UV'], 'f', 'VEC2', 5126)
        if 'C' in geo: attrs['COLOR_0'] = self.acc(geo['C'], 'f', 'VEC4', 5126)
        if 'J' in geo:
            attrs['JOINTS_0'] = self.acc(geo['J'], 'B', 'VEC4', 5121)
            attrs['WEIGHTS_0'] = self.acc(geo['W'], 'f', 'VEC4', 5126)
        return {'attributes': attrs, 'indices': self.acc(geo['I'], 'H', 'SCALAR', 5123), 'material': material}
    def write(self, path, gltf):
        while len(self.bin) % 4: self.bin.append(0)
        gltf.update({'asset': {'version': '2.0', 'generator': 'modelcheck'}, 'accessors': self.accessors, 'bufferViews': self.views, 'buffers': [{'byteLength': len(self.bin)}]})
        text = json.dumps(gltf, separators=(',', ':')).encode()
        text += b' ' * ((4 - len(text) % 4) % 4)
        body = struct.pack('<I4s', len(text), b'JSON') + text + struct.pack('<I4s', len(self.bin), b'BIN\0') + bytes(self.bin)
        with open(path, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 12 + len(body)) + body)
        print(path, 12 + len(body), 'bytes')

def column(height=1.8, radius=0.25, rings=12, sides=8):
    g = {'P': [], 'N': [], 'UV': [], 'J': [], 'W': [], 'I': []}
    for i in range(rings + 1):
        y = height * i / rings
        for s in range(sides + 1):
            a = 2 * math.pi * s / sides
            g['P'].append((radius * math.cos(a), y, radius * math.sin(a))); g['N'].append((math.cos(a), 0.0, math.sin(a))); g['UV'].append((s / sides, 1 - i / rings))
            # Bone 0 holds the lowest third, 1 the middle, 2 the top; near a border two bones share a corner.
            t = y / height * 3; b = min(2, int(t)); f = t - b
            if b < 2 and f > 0.7: w = (f - 0.7) / 0.6; g['J'].append((b, b + 1, 0, 0)); g['W'].append((1 - w, w, 0.0, 0.0))
            elif b > 0 and f < 0.3: w = (0.3 - f) / 0.6; g['J'].append((b, b - 1, 0, 0)); g['W'].append((1 - w, w, 0.0, 0.0))
            else: g['J'].append((b, 0, 0, 0)); g['W'].append((1.0, 0.0, 0.0, 0.0))
    for i in range(rings):
        for s in range(sides):
            a = i * (sides + 1) + s; b = a + 1; c = a + sides + 1; d = c + 1
            g['I'] += [a, c, b, b, c, d]
    return g

def box(centre, half, joint=None, colors=None):
    # `half` is one number or three. `colors` gives the colour of the faces looking along -x, +x, -y, +y, -z, +z.
    h = half if isinstance(half, (list, tuple)) else (half, half, half)
    g = {'P': [], 'N': [], 'I': []}
    if joint is not None: g['J'] = []; g['W'] = []
    if colors: g['C'] = []
    for axis in range(3):
        for sign in (-1, 1):
            n = [0.0, 0.0, 0.0]; n[axis] = float(sign); u = (axis + 1) % 3; v = (axis + 2) % 3; base = len(g['P'])
            for du, dv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = [0.0, 0.0, 0.0]; p[axis] = sign * h[axis]; p[u] = du * h[u]; p[v] = dv * h[v]
                g['P'].append((centre[0] + p[0], centre[1] + p[1], centre[2] + p[2])); g['N'].append(tuple(n))
                if joint is not None: g['J'].append((joint, 0, 0, 0)); g['W'].append((1.0, 0.0, 0.0, 0.0))
                if colors: g['C'].append(tuple(to_linear(colors[axis * 2 + (sign > 0)])))
            g['I'] += [base, base + 1, base + 2, base, base + 2, base + 3] if sign > 0 else [base, base + 2, base + 1, base, base + 3, base + 2]
    return g

def turn_x(a): return (math.sin(a / 2), 0.0, 0.0, math.cos(a / 2))
def turn_z(a): return (0.0, 0.0, math.sin(a / 2), math.cos(a / 2))

def clip(f, name, seconds, tracks, fps=30):
    n = int(seconds * fps) + 1
    times = f.acc([i / fps for i in range(n)], 'f', 'SCALAR', 5126, True)
    samplers = []; channels = []
    for node, path, fn in tracks:
        rows = [fn(i / (n - 1)) for i in range(n)]
        samplers.append({'input': times, 'output': f.acc(rows, 'f', 'VEC4' if path == 'rotation' else 'VEC3', 5126), 'interpolation': 'LINEAR'})
        channels.append({'sampler': len(samplers) - 1, 'target': {'node': node, 'path': path}})
    return {'name': name, 'samplers': samplers, 'channels': channels}

here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
os.makedirs(here, exist_ok=True)

# figure.glb. Nodes: 0 body (mesh), 1 root, 2 spine, 3 head, 4 hold_top, 5 hat (mesh, hangs on head),
# 6 hold_slant (an empty beside the spine that lies slanted, as an arm bone from Blender does).
# The slant: 60 degrees about z, then 40 degrees about x.
_z, _x = math.radians(60) / 2, math.radians(40) / 2
SLANT = [math.cos(_z) * math.sin(_x), -math.sin(_z) * math.sin(_x), math.sin(_z) * math.cos(_x), math.cos(_z) * math.cos(_x)]
f = File()
def stripes(x, y):
    if (x - 32) ** 2 + (y - 12) ** 2 < 100: return (0xf2, 0xe6, 0xc8, 255)
    return (0x5b, 0x7d, 0x3a, 255) if y % 8 < 4 else (0xc9, 0xd3, 0x6a, 255)
body = f.prim(column(), 0)
lamp = f.prim(box((0, 1.95, 0), 0.12, joint=2), 1)
hat = f.prim(box((0, 0, 0), (0.34, 0.05, 0.34), colors=['#3a6ea5'] * 6), 2)
picture = f.view(png(64, 64, stripes))
inverse = f.acc([[1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, -y, 0, 1] for y in (0.0, 0.6, 1.2)], 'f', 'MAT4', 5126)
wave = lambda k: math.sin(2 * math.pi * k)
NODES = [
        {'name': 'body', 'mesh': 0, 'skin': 0},
        {'name': 'root', 'children': [2]},
        {'name': 'spine', 'translation': [0, 0.6, 0], 'children': [3, 6]},
        {'name': 'head', 'translation': [0, 0.6, 0], 'children': [4, 5]},
        {'name': 'hold_top', 'translation': [0, 0.9, 0]},
        {'name': 'hat', 'translation': [0, 0.62, 0], 'mesh': 1},
        {'name': 'hold_slant', 'translation': [0.45, 0.3, 0], 'rotation': SLANT},
]
f.write(os.path.join(here, 'figure.glb'), {
    'scene': 0, 'scenes': [{'name': 'figure', 'nodes': [0, 1]}],
    'nodes': NODES,
    'meshes': [{'name': 'body', 'primitives': [body, lamp]}, {'name': 'hat', 'primitives': [hat]}],
    'skins': [{'joints': [1, 2, 3], 'inverseBindMatrices': inverse}],
    'materials': [
        {'name': 'body', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0}},
        {'name': 'lamp_shine', 'pbrMetallicRoughness': {'baseColorFactor': to_linear('#ffd060'), 'metallicFactor': 0}},
        {'name': 'felt', 'doubleSided': True, 'pbrMetallicRoughness': {'metallicFactor': 0}},
    ],
    'textures': [{'source': 0}], 'images': [{'bufferView': picture, 'mimeType': 'image/png'}],
    'animations': [
        clip(f, 'idle', 1.0, [(2, 'rotation', lambda k: turn_z(0.08 * wave(k))), (3, 'rotation', lambda k: turn_z(0.04 * wave(k)))]),
        clip(f, 'walk', 0.8, [(2, 'rotation', lambda k: turn_x(0.5 * wave(k))), (3, 'rotation', lambda k: turn_x(-0.3 * wave(k)))]),
        clip(f, 'attack', 0.5, [(2, 'rotation', lambda k: turn_x(1.0 * math.sin(math.pi * k))), (3, 'rotation', lambda k: turn_x(1.0 * math.sin(math.pi * k)))]),
        clip(f, 'swell', 1.0, [(3, 'scale', lambda k: (1 + k, 1 + k, 1 + k))]),
    ],
})

# figure-more.glb: motions only, for the same bones (Thing.learn). 'tip' moves the hat, which no clip of figure.glb does; 'walk' takes the place of the other one.
m = File()
m.write(os.path.join(here, 'figure-more.glb'), {
    'scene': 0, 'scenes': [{'name': 'figure', 'nodes': [0, 1]}],
    'nodes': [{k: v for k, v in n.items() if k not in ('mesh', 'skin')} for n in NODES],
    'animations': [
        clip(m, 'tip', 1.0, [(5, 'translation', lambda k: (0, 0.62 + 0.5 * math.sin(math.pi * k), 0)), (2, 'rotation', lambda k: turn_z(0.3 * wave(k)))]),
        clip(m, 'walk', 1.2, [(2, 'rotation', lambda k: turn_x(0.5 * wave(k))), (3, 'rotation', lambda k: turn_x(-0.3 * wave(k)))]),
    ],
})

# crate.glb. One box, a different colour on every side, on a node that is moved up and turned a quarter round y.
c = File()
sides = ['#b5651d', '#8c4a12', '#5a3410', '#d9a05b', '#a0561a', '#c47a2c']
c.write(os.path.join(here, 'crate.glb'), {
    'scene': 0, 'scenes': [{'name': 'crate', 'nodes': [0]}],
    'nodes': [{'name': 'crate', 'mesh': 0, 'translation': [0, 0.4, 0], 'rotation': [0, math.sin(math.pi / 4), 0, math.cos(math.pi / 4)]}],
    'meshes': [{'name': 'crate', 'primitives': [c.prim(box((0, 0, 0), 0.4, colors=sides), 0), c.prim(box((0, 0.46, 0), 0.06, colors=['#fff0a0'] * 6), 1)]}],
    'materials': [{'name': 'wood', 'pbrMetallicRoughness': {'metallicFactor': 0}}, {'name': 'stud_shine', 'pbrMetallicRoughness': {'metallicFactor': 0}}],
})
