# The bare paper that a painter leaves round a figure: assets/sheets/halo.png, paper colour, soft to all sides.
import math, os, struct, zlib
N = 96; rows = b''
for y in range(N):
    rows += b'\0'
    for x in range(N):
        d = math.hypot((x + .5) / N * 2 - 1, (y + .5) / N * 2 - 1); k = max(0, 1 - d) ; a = k * k * (3 - 2 * k)
        rows += bytes((0xe2, 0xdd, 0xd3, round(205 * a)))
chunk = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/sheets/halo.png'), 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', N, N, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(rows, 9)) + chunk(b'IEND', b''))
