"""The ground of the Mud Bed, made ready for the game: python3 soulwork/art/turf.py <art-tool/build/soulwork-paint/turf> <assets/sheets>   (painted after orders/turf.txt)

Grey-brown instead of violet, and what is green a dull grey-green: the light of the game is warm and takes blue away."""
import sys
import numpy as np
from PIL import Image

SRC, DST = sys.argv[1:3]; MEAN, EVEN = np.array([190, 180, 169], np.float32), 0.95
read = lambda n, s: np.asarray(Image.open(f'{SRC}/{n}.png').convert('RGB').resize((s, s), Image.LANCZOS)).astype(np.float32)
m = read('turf', 1024); mean = m.mean((0, 1)); grey = m.mean(2, keepdims=True)

def toned(p):
    g = p.mean(2, keepdims=True); green = np.clip((p[..., 1:2] - p[..., 0:1] + 2) / 24, 0, 1)
    return MEAN * (1 + (g / mean.mean() - 1) * EVEN) + green * np.array([-34, 4, -44], np.float32)

Image.fromarray(np.clip(toned(m) + 0.5, 0, 255).astype(np.uint8)).save(f'{DST}/meadow.jpg', quality=88, subsampling=0)
# The hollow lies on the meadow without an edge: outside its ring it fades away.
h = toned(read('hollow', 512)); h = MEAN + (h - MEAN) * np.where(h.mean(2, keepdims=True) < MEAN.mean(), 1.12, 1); y, x = np.mgrid[:512, :512] / 511 - 0.5; r = np.hypot(x / 0.25, (y - 0.01) / 0.385); a = np.clip((1.3 - r) / 0.24, 0, 1); a = a * a * (3 - 2 * a)
Image.fromarray(np.clip(np.dstack([h, a * 255]) + 0.5, 0, 255).astype(np.uint8)).save(f'{DST}/hollow.png')
# The line along the water is wet earth, not black.
s = np.asarray(Image.open(f'{DST}/shore.png').convert('RGBA')).copy(); s[..., :3] = (112, 99, 88); Image.fromarray(s).save(f'{DST}/shore.png')
