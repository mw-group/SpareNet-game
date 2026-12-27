"""Takes the square plate off the round mouths of the chain (assets/parts/oval, round and their simple forms) and sets the lip against
a wall half a metre thick: the plate is drawn as part of the wall (dress.ts, mouths), so that rust and rivets run on through it.
Run once after art/parts.mjs has put the two parts in: python3 art/mouths.py. A file that has no plate any more is left alone."""
import json, pathlib, struct

HERE = pathlib.Path(__file__).resolve().parent.parent / 'assets/parts'
WALL = 0.25                                             # half the thickness of the wall


def strip(name: str, high: float) -> None:
    path = HERE / (name + '.glb'); raw = bytearray(path.read_bytes()); size = struct.unpack('<I', raw[12:16])[0]
    doc = json.loads(raw[20:20 + size]); body = 28 + size; part = doc['meshes'][0]['primitives'][0]; far = name.endswith('-far')

    def spot(i: int) -> tuple[dict, int, dict]:
        a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]
        return a, body + v.get('byteOffset', 0) + a.get('byteOffset', 0), v
    a, at, view = spot(part['attributes']['POSITION']); step = view.get('byteStride') or 12
    points = [struct.unpack_from('<3f', raw, at + i * step) for i in range(a['count'])]
    b, start, _ = spot(part['indices']); kind = {5123: 'H', 5125: 'I'}[b['componentType']]; index = struct.unpack_from(f"<{b['count']}{kind}", raw, start)
    kept = []
    for i in range(0, len(index), 3):
        deep = {round(points[k][2], 2) for k in index[i:i + 3]}
        if deep == {-0.39, 0.39} if far else not deep <= {-0.3, 0.3}: kept += index[i:i + 3]
    if len(kept) == len(index): print(name, 'has no plate'); return
    for i, (x, y, z) in enumerate(points):
        if far: x, y = x * 1.015, high / 2 + (y - high / 2) * 1.05
        elif abs(abs(z) - 0.3) < 0.01: z = (WALL - 0.02) * (1 if z > 0 else -1)
        struct.pack_into('<3f', raw, at + i * step, x, y, z)
    used = [struct.unpack_from('<3f', raw, at + i * step) for i in set(kept)]
    a['min'], a['max'] = [min(p[k] for p in used) for k in range(3)], [max(p[k] for p in used) for k in range(3)]
    struct.pack_into(f'<{len(kept)}{kind}', raw, start, *kept); b['count'] = len(kept); b.pop('min', None); b.pop('max', None)
    text = json.dumps(doc, separators=(',', ':')).encode(); text += b' ' * (-len(text) % 4); rest = bytes(raw[20 + size:])
    path.write_bytes(raw[:8] + struct.pack('<II', 20 + len(text) + len(rest), len(text)) + b'JSON' + text + rest)
    print(name, len(index) // 3, 'to', len(kept) // 3, 'triangles')


for one, tall in (('oval', 4.1), ('oval-far', 4.1), ('round', 4.2), ('round-far', 4.2)): strip(one, tall)
