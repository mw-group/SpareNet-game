"""Lets the two bands of mist before the pillar come and go softly, else it looks sawn in three where the sky behind is clear:
  python3 soulwork/art/bands.py <pillar.png as great.py made it> <result>"""
import sys
import numpy as np
from PIL import Image

src, dst = sys.argv[1:3]
im = np.asarray(Image.open(src)).copy()
h, w = im.shape[:2]
y, x = np.mgrid[0:h, 0:w].astype(float)
keep = np.ones((h, w))
for middle, seed in ((364, 0.4), (623, 2.1)):
    wave = 16 * np.sin(x / 71 + seed) + 8 * np.sin(x / 29 + 3 * seed)
    d = (np.abs(y - middle - wave) - 14) / np.where(y < middle + wave, 95, 70)
    d = d.clip(0, 1)
    keep *= d * d * (3 - 2 * d)
im[..., 3] = (im[..., 3] * keep).round().astype(np.uint8)
Image.fromarray(im).save(dst)
