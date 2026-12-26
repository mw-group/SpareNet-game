"""Replace 16 px tiles in this baseline JFIF, without recompressing nearby trim.

Pillow uses the source quantization and subsampling for the fresh paint. For
the final stream copy each tile's AC bits verbatim from the selected image.
Only DC deltas depend on the previous tile, so recalculate those in order.
"""
from io import BytesIO
from PIL import Image
import numpy as np


def header(jpg):
    assert jpg.startswith(b'\xff\xd8') and jpg.endswith(b'\xff\xd9')
    pos, tables = 2, {}
    while True:
        marker = jpg[pos:pos+2]
        end = pos + 2 + int.from_bytes(jpg[pos+2:pos+4], 'big')
        data = jpg[pos+4:end]
        if marker == b'\xff\xc4':
            code, it, table = 0, iter(data[17:]), {}
            for length, count in enumerate(data[1:17], 1):
                for _ in range(count):
                    table[f'{code:0{length}b}'] = next(it)
                    code += 1
                code <<= 1
            tables[data[0]] = table
        elif marker == b'\xff\xc0':
            assert data == bytes.fromhex('080400040003012200021101031101')
        elif marker == b'\xff\xda':
            assert data == bytes.fromhex('03010002110311003f00')
            return end, tables
        pos = end


def blocks(jpg, start, tables):
    raw = jpg[start:-2].replace(b'\xff\x00', b'\xff')
    bits = ''.join(f'{x:08b}' for x in raw)
    last = [0, 0, 0]
    pos = 0
    def symbol(table):
        nonlocal pos
        end = pos + 1
        while bits[pos:end] not in table:
            end += 1
            assert end - pos <= 16
        value = table[bits[pos:end]]
        pos = end
        return value

    for _ in range(64**2):
        for c in (0, 0, 0, 0, 1, 2):
            k = int(c != 0)
            n = symbol(tables[k])
            if n:
                v = int(bits[pos:pos+n], 2)
                last[c] += v if bits[pos] == '1' else v + 1 - (1 << n)
                pos += n
            ac, count = pos, 1
            while count < 64:
                run = symbol(tables[k+16])
                if not run:
                    break
                count += 1 + (run >> 4)
                pos += run & 15
            yield c, last[c], bits[ac:pos]
    assert 0 <= len(bits)-pos < 8


def splice(original, paint, replace):
    assert replace.shape == (64, 64)
    im = Image.open(BytesIO(original))
    out = BytesIO()
    Image.fromarray(paint).save(out, 'JPEG', qtables=im.quantization, subsampling=2)
    new = out.getvalue()
    a, tables = header(original)
    b, other = header(new)
    assert tables == other
    dc = [{v:k for k,v in tables[i].items()} for i in (0, 1)]
    prev, encoded = [0, 0, 0], []
    old_blocks, new_blocks = blocks(original,a,tables), blocks(new,b,tables)
    for i,(old,fresh) in enumerate(zip(old_blocks,new_blocks,strict=True)):
        c, value, ac = fresh if replace.flat[i//6] else old
        delta = value - prev[c]
        prev[c] = value
        n = delta.bit_length()
        encoded.append(dc[int(c!=0)][n])
        if n:
            encoded.append(f'{delta if delta>0 else delta+(1<<n)-1:0{n}b}')
        encoded.append(ac)
    bits = ''.join(encoded)
    bits += '1' * (-len(bits)%8)
    entropy = int(bits,2).to_bytes(len(bits)//8,'big')
    return original[:a] + entropy.replace(b'\xff', b'\xff\x00') + b'\xff\xd9'
