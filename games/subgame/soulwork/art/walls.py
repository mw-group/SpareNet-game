"""The painted walls, 1024 a side, in the ink of the world, and how high each point lies (256 a side): python3 soulwork/art/walls.py <painted folder> <results>

masonry: one picture for 4 x 4 metres, crag 10 x 10, oldstone 5 x 5 (orders bigwalls.txt and shaftstone.txt), plaster, slabs and slates 4 x 4 and 512 a side (street.txt)."""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
INK, PAPER = np.array([29, 27, 25.]), np.array([226, 221, 211.])
# middle lightness and contrast
WALLS = {'masonry': (150, 1.12), 'crag': (146, 1.2), 'oldstone': (134, 1.15), 'plaster': (150, 1.1), 'slabs': (148, 1.1), 'slates': (112, 1.05)}
EVEN = {'plaster': 0.5, 'slabs': 0.4, 'slates': 0.4, 'masonry': 0.75, 'oldstone': 0.4, 'crag': 0.3}
SMALL = ('plaster', 'slabs', 'slates')
def wide(im):
    w, h = im.size; o = Image.new('L', (w * 3, h * 3))
    for x in range(3):
        for y in range(3): o.paste(im, (x * w, y * h))
    return o
src, dst = sys.argv[1:3]
for n, (mid, k) in WALLS.items():
    f = f'{src}/{n}.jpg' if os.path.exists(f'{src}/{n}.jpg') else f'{src}/{n}.png'
    if not os.path.exists(f): continue
    a = np.asarray(wide(Image.open(f).convert('L')).resize((3072, 3072), Image.LANCZOS)).astype(float)[1024:2048, 1024:2048]
    if n in EVEN:  # stones that differ much in tone make a chequered wall from afar
        b = np.asarray(wide(Image.fromarray(a.clip(0, 255).astype(np.uint8), 'L')).filter(ImageFilter.GaussianBlur(34))).astype(float)[1024:2048, 1024:2048]
        a = a - (b - b.mean()) * EVEN[n]
    a = ((a - a.mean()) * k + mid).clip(20, 235); m = mid - 26
    if n != 'crag': a = np.where(a < m, m - (m - a) * 0.55, a)  # joints are weak in the picture; near him the depth of the relief darkens them
    t = ((a - 27) / 193).clip(0, 1)[..., None]
    done = Image.fromarray((INK + (PAPER - INK) * t).astype(np.uint8))
    (done.resize((512, 512), Image.BOX) if n in SMALL else done).save(f'{dst}/{n}.jpg', quality=90)
    im = Image.fromarray(a.astype(np.uint8), 'L')
    soft = np.asarray(wide(im).filter(ImageFilter.GaussianBlur(3.2))).astype(float)[1024:2048, 1024:2048]
    low, top = np.percentile(soft, 3), np.percentile(soft, 55); q = np.clip((soft - low) / (top - low), 0, 1); q = q * q * (3 - 2 * q)
    Image.fromarray((q * 255).round().astype(np.uint8), 'L').resize((256, 256), Image.BOX).save(f'{dst}/{n}-h.png')
    print(n, os.path.basename(f), a.mean().round(), np.percentile(a, [5, 95]).round())
