# Moves the shape in a .glb against its origin: python3 art-tool/shift.py <x> <y> <z> <file.glb> ...   (metres, y up)
# With --below <y> first, only what lies under that height is moved.
import json, struct, sys

args = sys.argv[1:]
below = float(args[1]) if args[0] == '--below' else float('inf')
args = args[2:] if args[0] == '--below' else args
by = [float(v) for v in args[:3]]
for path in args[3:]:
    raw = bytearray(open(path, 'rb').read())
    size = struct.unpack_from('<I', raw, 12)[0]
    g = json.loads(raw[20:20 + size])
    data = 20 + size + 8
    for i in {p['attributes']['POSITION'] for m in g['meshes'] for p in m['primitives']}:
        a = g['accessors'][i]
        v = g['bufferViews'][a['bufferView']]
        start, step = data + v.get('byteOffset', 0) + a.get('byteOffset', 0), v.get('byteStride', 12)
        rows = []
        for n in range(a['count']):
            at = start + n * step
            old = struct.unpack_from('<3f', raw, at)
            if old[1] < below:
                struct.pack_into('<3f', raw, at, *(p + d for p, d in zip(old, by)))
            rows.append(struct.unpack_from('<3f', raw, at))
        a['min'], a['max'] = [min(c) for c in zip(*rows)], [max(c) for c in zip(*rows)]
    text = json.dumps(g, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    rest = bytes(raw[20 + size:])
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 20 + len(text) + len(rest)) + struct.pack('<I4s', len(text), b'JSON') + text + rest)
    print(path.split('/')[-1], [round(c, 2) for r in rows[:1] for c in a['min'] + a['max']])
