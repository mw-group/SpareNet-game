"""The iron rim of the great pan: the side that faces the pan is washed lighter, so that the black shadow stands out from it (art/rimwash.py <soulwork>). Run once."""
import json, struct, sys
from pathlib import Path
from PIL import Image, ImageFilter
T = Path(sys.argv[1]); X0, Y0, X1, Y1 = 604, 974, 1008, 1018                        # a free place on the sheet: of this strip only its left end is used
p = T / 'assets/sheets/beamset.jpg'; im = Image.open(p).convert('RGB')
plate = im.crop((14, 506, 418, 600)); soft = plate.filter(ImageFilter.GaussianBlur(24))
def wash(v, s): return max(0, min(255, round(122 + (s - 62) * 0.5 + (v - s) * 1.5)))
px, sx = plate.load(), soft.load()
for y in range(plate.height):
    for x in range(plate.width): px[x, y] = tuple(wash(px[x, y][k], sx[x, y][k]) - (0, 2, 6)[k] for k in range(3))
im.paste(plate.resize((X1 - X0 + 8, Y1 - Y0 + 6), Image.LANCZOS), (X0 - 4, Y0 - 3)); im.save(p, quality=92, subsampling=0)
for n in ('panrim', 'panrim-far'):
    f = T / f'assets/parts/{n}.glb'; b = bytearray(f.read_bytes()); L = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + L]); B = 28 + L; q = j['meshes'][0]['primitives'][0]
    def at(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = {'VEC2': 8, 'VEC3': 12}[a['type']]; return B + v.get('byteOffset', 0) + a.get('byteOffset', 0), v.get('byteStride', k), a['count']
    (P, ps, c), (N, ns, _), (U, us, _) = (at(q['attributes'][k]) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0')); done = 0
    for i in range(c):
        x, y, z = struct.unpack_from('<3f', b, P + i * ps); nz = struct.unpack_from('<3f', b, N + i * ns)[2]
        if z > 0.07 and nz > 0.95 and y < 0.82: struct.pack_into('<2f', b, U + i * us, (X0 + (x + 1) / 2 * (X1 - X0)) / 1024, (Y1 - y / 0.81 * (Y1 - Y0)) / 1024); done += 1
    f.write_bytes(b); print(n, done, 'corners')
