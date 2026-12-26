"""The lower edge of the painted beam on the horizon, made hard:  python3 soulwork/art/beamedge.py <assets/far/beam.png>

far.py makes the picture, this comes after it. The brush left bites in the lower edge, and from below they looked like the foot of a cloud.
Each arm gets the edge of a timber: straight from joint to joint, a little lower at each iron band, down to the ring in the middle."""
import sys
import numpy as np
from PIL import Image, ImageDraw

F = 4  # drawn so many times larger
path = sys.argv[1]; im = Image.open(path).convert('RGBA'); w, h = im.size; a = np.asarray(im).astype(float).copy(); solid = a[..., 3] > 128
low = np.array([np.nonzero(solid[:, x])[0].max(initial=-1) for x in range(w)])
mask = Image.new('L', (w * F, h * F)); d = ImageDraw.Draw(mask)
for side in (0, 1):
    at = lambda x: x if side == 0 else w - 1 - x
    first, last, n = round(w * .04), round(w * .468), 7; steps = [round(first + (last - first) * i / n) for i in range(n + 1)]
    # The deepest point of each length of timber gives the line; every length begins a hand deeper than the one before it ended.
    line = np.maximum.accumulate([max(low[at(x)] for x in range(s, e)) for s, e in zip(steps, steps[1:])]); ys = [low[at(first)]] + [float(v) + 1 for v in line]
    for i, (s, e) in enumerate(zip(steps, steps[1:])):
        d.polygon([(at(x) * F + 2, y * F) for x, y in ((s, ys[i] - 12), (s, ys[i] + (1.5 if i else 0)), (e, ys[i + 1]), (e, ys[i + 1] - 16))], fill=255)
        if i: d.rectangle([(at(s) - 2.5) * F, (ys[i] - 14) * F, (at(s) + 2.5) * F, (ys[i] + 3.2) * F], fill=255)
m = np.asarray(mask.resize((w, h), Image.BOX)).astype(float) / 255; al = a[..., 3] / 255; over = m * (1 - al); out = al + over
a[..., :3] = np.where(out[..., None] > .01, (a[..., :3] * al[..., None] + 4 * over[..., None]) / np.maximum(out, .01)[..., None], a[..., :3]); a[..., 3] = out * 255
Image.fromarray(a.round().clip(0, 255).astype(np.uint8)).save(path, optimize=True); print('beam', w, h)
