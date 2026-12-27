"""The pan of the great scale, made ready for the game: python3 soulwork/art/pan.py <art-tool/build/soulwork-paint/panface/panface.png> <assets/sheets>   (painted after orders/panface.txt)

It lies once on the whole pan, whose middle is the zero of the map: the picture is laid from there, so its own middle is moved into its corner."""
import sys
import numpy as np
from PIL import Image

p = np.asarray(Image.open(sys.argv[1]).convert('RGB').resize((1024, 1024), Image.LANCZOS)).astype(np.float32); y, x = (np.mgrid[:1024, :1024] + 0.5) / 512 - 1; r = np.hypot(x, y)[..., None]
# Grey without a tint, as the other iron up here. The painted rings are drawn deeper, or from the height of an eye the pan is a blank; and it is darker towards its rim, which stands for the depth it has not got.
g = p.mean(2); q = r[..., 0]; k = np.minimum((q * 100).astype(int), 141); ring = (np.bincount(k.ravel(), g.ravel(), 142) / np.maximum(np.bincount(k.ravel(), minlength=142), 1)); ring = np.interp(q * 100 - 0.5, np.arange(142), ring)
g = ring + (g - ring) * np.where(q < 0.93, 2.6, 1); g = g * np.interp(q, [0, 0.35, 0.7, 0.95], [1.04, 1, 0.9, 0.72]); p = g[..., None] * np.array([1.0, 0.985, 0.955], np.float32)
p = np.where(r > 0.955, np.array([84, 81, 76], np.float32), p)
Image.fromarray(np.clip(np.roll(p, (512, 512), (0, 1)) + 0.5, 0, 255).astype(np.uint8)).save(sys.argv[2] + '/panface.jpg', quality=92, subsampling=0)
