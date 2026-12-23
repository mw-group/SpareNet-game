"""Turns the drawn garments (grey cloth on a green dummy) into cloth masks for the game.

python3 games/subgame/cloud-tailor/cut.py [names...]
Reads art-tool/build/cloud-tailor/<name>.png, writes games/subgame/cloud-tailor/assets/wear/<name>.png:
grey = light and shadow of the cloth, alpha = where cloth is. An open coat gives two pictures, <name> and
<name>-back (the inside of its back, which lies behind the body).
"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, '..', 'art-tool', 'build', 'cloud-tailor')
OUT = os.path.join(HERE, 'assets', 'wear')
W, H = 620, 1240
OPEN = {'o-coat', 'o-jacket', 'o-cardigan'}


def islands(mask, least):
    """Removes specks: keeps only pieces of at least `least` pixels (4-neighbours, by run merging)."""
    h, w = mask.shape
    parent = []
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    rows, before, size = [], [], []
    for y in range(h):
        line = mask[y].astype(np.int8)
        edge = np.diff(np.concatenate([[0], line, [0]]))
        now = []
        for a, b in zip(np.where(edge == 1)[0], np.where(edge == -1)[0]):
            i = len(parent); parent.append(i); size.append(b - a)
            for (c, d, j) in before:
                if c < b and d > a:
                    p, q = find(i), find(j)
                    if p != q: parent[q] = p; size[p] += size[q]
            now.append((a, b, i))
        rows.append(now); before = now
    out = np.zeros_like(mask)
    for y, now in enumerate(rows):
        for a, b, i in now:
            if size[find(i)] >= least: out[y, a:b] = True
    return out


def cut(name):
    raw = np.asarray(Image.open(os.path.join(RAW, name + '.png')).convert('RGBA')).astype(np.float32)
    r, g, b, a = [raw[..., i] for i in range(4)]
    green = np.clip((g - np.maximum(r, b) - 8) / 120, 0, 1)
    cloth = np.clip((1 - green) * 1.3 - 0.15, 0, 1) * a / 255
    solid = islands(cloth > 0.5, 500)
    near = np.asarray(Image.fromarray(solid).convert('L').filter(ImageFilter.MaxFilter(5))) > 0
    cloth = cloth * near
    light = np.clip(np.maximum(r, b) / np.maximum(1 - green, 0.45), 0, 255)
    # The rim is mixed with green or with nothing: take its light from further inside.
    inside = (cloth > 0.97)
    li, wi = light * inside, inside.astype(np.float32)
    for _ in range(3):
        li = sum(np.roll(li, s, ax) for ax in (0, 1) for s in (-1, 0, 1)) / 6
        wi = sum(np.roll(wi, s, ax) for ax in (0, 1) for s in (-1, 0, 1)) / 6
        light = np.where(inside | (wi < 1e-3), light, li / np.maximum(wi, 1e-3))
    middle = np.median(light[cloth > 0.97])
    light = np.clip(light / middle * 200, 0, 255)
    parts = {name: cloth}
    if name in OPEN: parts = split(name, cloth, green * a / 255)
    for part, cover in parts.items():
        im = np.dstack([light, light, light, cover * 255]).astype(np.uint8)
        # Shrink light and cover apart, so that nothing dark creeps in at the rim.
        l = Image.fromarray(im[..., 0]).resize((W, H), Image.LANCZOS)
        c = Image.fromarray(im[..., 3]).resize((W, H), Image.LANCZOS)
        out = Image.merge('RGBA', (l, l, l, c))
        os.makedirs(OUT, exist_ok=True)
        out.save(os.path.join(OUT, part + '.png'))
    print(name, list(parts), 'middle light', round(float(middle)))


def split(name, cloth, green):
    """Front panels and inner back of a coat worn open: the back shows only between the inner edges of the panels."""
    h, w = cloth.shape
    mid = w // 2 - 5
    left, right = {}, {}
    for y in range(h):
        body = np.where(green[y] > 0.6)[0]
        body = body[(body > w * 0.3) & (body < w * 0.7)]
        if len(body) == 0: continue
        row = cloth[y] > 0.5
        if not row[:mid].any() or not row[mid:].any(): continue
        if body[0] > 5 and row[body[0] - 5: body[0]].any(): left[y] = body[0]
        if body[-1] < w - 6 and row[body[-1] + 1: body[-1] + 6].any(): right[y] = body[-1]
    back = np.zeros_like(cloth)
    if not left or not right: return {name: cloth}
    ys = np.arange(h)
    def line(side):
        keys = np.array(sorted(side)); vals = np.array([side[k] for k in keys], float)
        kernel = np.ones(15) / 15
        return np.interp(ys, keys, np.convolve(np.pad(vals, 7, 'edge'), kernel, 'valid'))
    # Where a leg or a fold hides the edge the finds jump: keep to the straight line through most of them.
    def true(side):
        keys = np.array(sorted(side)); vals = np.array([side[k] for k in keys], float)
        low = keys > min(keys) + 0.45 * (max(keys) - min(keys))
        fit = np.polyfit(keys[low], vals[low], 1)
        for _ in range(4):
            good = low & (np.abs(np.polyval(fit, keys) - vals) < max(5, np.median(np.abs(np.polyval(fit, keys[low]) - vals[low])) * 1.5))
            fit = np.polyfit(keys[good], vals[good], 1)
        kept = {k: v for k, v, l in zip(keys, vals, low) if not l or abs(np.polyval(fit, k) - v) < 6}
        for y in range(int(max(kept)) + 1, h): kept[y] = np.polyval(fit, y)
        return kept
    left, right = true(left), true(right)
    l, r = line(left), line(right)
    top = max(min(left), min(right))
    xs = np.arange(w)[None, :]
    inner = (xs > l[:, None] + 1) & (xs < r[:, None] - 1) & (ys[:, None] > top + 40)
    back = np.where(inner, cloth, 0)
    if (back > 0.5).sum() < 4000: return {name: np.where(inner, 0, cloth)}
    return {name: np.where(inner, 0, cloth), name + '-back': back}


if __name__ == '__main__':
    names = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(RAW) if f[1] == '-' and f[0] in 'tbdoshn' and f.endswith('.png'))
    for n in names: cut(n)
