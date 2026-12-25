# Two soft round pictures with clear edges: assets/sheets/halo.png, the bare paper that a painter leaves round a figure, and
# assets/sheets/lit.png, what the lamp throws on the ground. Both are laid over, not added: haze would turn an added picture into a pale square.
import math, os, struct, zlib

def soft(name, n, color, most, power):
    rows = b''
    for y in range(n):
        rows += b'\0'
        for x in range(n):
            d = math.hypot((x + .5) / n * 2 - 1, (y + .5) / n * 2 - 1); k = max(0, 1 - d); a = (k * k * (3 - 2 * k)) ** power
            rows += bytes((*color, round(most * a)))
    chunk = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/sheets', name + '.png'), 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', n, n, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(rows, 9)) + chunk(b'IEND', b''))

soft('halo', 96, (0xe2, 0xdd, 0xd3), 205, 1)
soft('lit', 128, (0xf2, 0xa2, 0x48), 170, 0.9)
