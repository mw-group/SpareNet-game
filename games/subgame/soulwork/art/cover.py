"""The cover of the game in its shapes and languages: python3 art/cover.py
The painting the owner chose is art/cover/cover.png, 1672 x 941: nobody paints over it. art/cover/square.png is the same painting with more sky and more mist (orders/cover-square.txt);
the first is laid back over it here, so that every shape and light in it stays what it was. The titles are those of the title screen, art/cover/title-{zh,ja,en}.png, black on white.
Writes art/cover/out/{wide,square}-{zh,ja,en}.jpg and icon.png."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
HERE = Path(__file__).resolve().parent / 'cover'; OUT = HERE / 'out'; OUT.mkdir(exist_ok=True)
LEFT, TOP, SIDE = 96, 360, 1480  # where the painting lies on the square: from its point LEFT on, TOP points down
SEAM = 60                        # over so many points at its upper and lower edge it goes over into the added part

def title(lang):
    t = np.asarray(Image.open(HERE / f'title-{lang}.png').convert('L')).astype(float); a = np.clip((235 - t) / 150, 0, 1); ys, xs = np.where(a > 0.2)
    return Image.fromarray(np.dstack([np.full(a.shape + (3,), 24), a * 255]).astype(np.uint8), 'RGBA').crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))

def lines(t, n):
    """The title in n rows: cut at the widest gaps between its letters, as evenly as they allow."""
    if n == 1: return [t]
    full = np.asarray(t)[..., 3].max(0) > 40; w = len(full); gaps, k = [], 0
    while k < w:
        if not full[k]:
            e = k
            while e < w and not full[e]: e += 1
            gaps.append((k, e)); k = e
        else: k += 1
    big = max(b - a for a, b in gaps); a, b = min((g for g in gaps if g[1] - g[0] > big * 0.6), key=lambda g: abs((g[0] + g[1]) / 2 - w / 2))
    return [p.crop(p.getbbox()) for p in (t.crop((0, 0, a, t.height)), t.crop((b, 0, w, t.height)))]

def lay(p, t, x, y, wide, rows=1, gap=0.04):
    """Lays the title on the picture, `wide` points wide at its longest row, and returns how high it is."""
    parts = lines(t, rows); k = wide / max(q.width for q in parts); y0 = y
    for q in parts:
        q = q.resize((round(q.width * k), round(q.height * k)), Image.LANCZOS); p.paste(q, (x, round(y)), q); y += q.height * (1 + gap)
    return y - y0

wide = Image.open(HERE / 'cover.png').convert('RGB'); part = wide.crop((LEFT, 0, LEFT + SIDE, wide.height)); more = Image.open(HERE / 'square.png').convert('RGB').resize((SIDE, SIDE), Image.LANCZOS)
ramp = np.full(wide.height, 255.0); edge = np.linspace(0, 255, SEAM); ramp[:SEAM] = edge; ramp[-SEAM:] = edge[::-1]
square = more.copy(); square.paste(part, (0, TOP), Image.fromarray(np.repeat(ramp[:, None], SIDE, 1).astype(np.uint8)))
same = np.abs(np.asarray(square)[TOP + SEAM:TOP + wide.height - SEAM].astype(int) - np.asarray(part)[SEAM:-SEAM].astype(int)).max(); assert same == 0, same
WIDE = {'zh': (84, 56, 702, 1), 'ja': (84, 56, 702, 1), 'en': (84, 48, 620, 2)}; SQUARE = {'zh': (110, 96, 1260, 1), 'ja': (110, 96, 1260, 1), 'en': (110, 90, 960, 2)}
for lang in ('zh', 'ja', 'en'):
    t = title(lang)
    for name, base, (x, y, w, rows) in (('wide', wide, WIDE[lang]), ('square', square, SQUARE[lang])): p = base.copy(); lay(p, t, x, y, w, rows); p.save(OUT / f'{name}-{lang}.jpg', quality=92, subsampling=0)
# The icon: the person on the raised pan, the ropes running together above; no words. It must still be read at 48 points.
wide.crop((1061, 122, 1561, 622)).resize((512, 512), Image.LANCZOS).save(OUT / 'icon.png')
