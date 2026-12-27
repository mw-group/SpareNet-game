# Adds single things behind the others, so that no other picture moves: python3 art/ui/add.py <folder with name.png on white> <name ...>
# things.png grows by a row when it is full; assets/ui/big gets one picture each, ui-atlas.ts the names and places. Run once for each thing.
# Out of a sheet of equal cells, row by row: add.py <folder/sheet.png> 4x3 <name ...>
import os
import re
import sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
UI, TABLE = os.path.join(HERE, '../../assets/ui'), os.path.join(HERE, '../../ui-atlas.ts')


def cut(i):
    a = np.asarray(i.convert('RGB')).astype(np.float32)
    al = 1 - a.min(2) / 255
    al = np.where(al < 0.02, 0, al)
    k = np.maximum(al, 1e-3)[..., None]
    a = np.clip(np.dstack([(a - 255 * (1 - k)) / k, al * 255]), 0, 255).astype(np.uint8)
    ys, xs = np.where(a[..., 3] > 24)
    return Image.fromarray(a).crop((max(0, xs.min() - 2), max(0, ys.min() - 2), xs.max() + 3, ys.max() + 3))


def fit(i, w, h):
    k = min(w / i.width, h / i.height)
    size = max(1, round(i.width * k)), max(1, round(i.height * k))
    a = np.asarray(i).astype(np.float32) / 255
    a = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
    b = np.dstack([np.asarray(Image.fromarray(a[..., c]).resize(size, Image.LANCZOS)) for c in range(4)])
    al = np.clip(b[..., 3:], 0, 1)
    j = Image.fromarray((np.clip(np.dstack([b[..., :3] / np.maximum(al, 1e-3), al]), 0, 1) * 255).astype(np.uint8))
    o = Image.new('RGBA', (w, h))
    o.paste(j, ((w - j.width) // 2, (h - j.height) // 2))
    return o


table = open(TABLE).read()
bag = Image.open(os.path.join(UI, 'things.png'))
assert bag.mode == 'RGBA', bag.mode
names, sheet = sys.argv[2:], None
if sys.argv[1].endswith('.png'):
    sheet, (cols, rows), names = Image.open(sys.argv[1]), map(int, names[0].split('x')), names[1:]
for at, name in enumerate(names):
    if "'t-%s'" % name in table:
        print(name, 'is there already')
        continue
    n = max(int(m) for m in re.findall(r"\['ui-things', (\d+),", table)) + 1
    high = (n // 7 + 1) * 144
    if high > bag.height:
        more = Image.new('RGBA', (bag.width, high))
        more.paste(bag, (0, 0))
        bag = more
    if sheet:
        w, h = sheet.width / cols, sheet.height / rows
        one = sheet.crop((round(at % cols * w), round(at // cols * h), round((at % cols + 1) * w), round((at // cols + 1) * h)))
    else:
        one = Image.open(os.path.join(sys.argv[1], name + '.png'))
    thing = cut(one)
    bag.paste(fit(thing, 140, 140), (n % 7 * 144 + 2, n // 7 * 144 + 2))
    one = Image.new('RGBA', (1040, 320))
    one.paste(fit(thing, 320, 320), (360, 0))
    one.quantize(128, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG).save(os.path.join(UI, 'big', name + '.png'), optimize=True)
    table = re.sub(r"(export const THINGS = \[.*?)\];", lambda m: m[1] + ", '%s'];" % name, table, count=1)
    table = re.sub(r"(\n  't-zero-sheet': [^\n]*)", lambda m: m[1] + "\n  't-%s': ['ui-things', %d, 144, 144, 2, 2]," % (name, n), table, count=1)
    print(name, 'at', n)
bag.save(os.path.join(UI, 'things.png'), optimize=True)
open(TABLE, 'w').write(table)
