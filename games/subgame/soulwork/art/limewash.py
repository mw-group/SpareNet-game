"""The walls of the white city: python3 soulwork/art/limewash.py <folder with wall.png> <assets/sheets>

wall.png as painted (orders/limewash.txt) becomes white.jpg: its lower half, 1024 x 512, 10 x 5 metres, repeated both ways."""
import sys
import numpy as np
from PIL import Image

p = np.asarray(Image.open(f'{sys.argv[1]}/wall.png').convert('RGB').resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
TOP, SOFT = 515, 64; k = np.linspace(0, 1, SOFT, dtype=np.float32)[:, None, None]; q = np.roll(p, -TOP, 0); p = q[:512].copy(); p[:SOFT] = q[512:512 + SOFT] * (1 - k) + p[:SOFT] * k
# Two of the four holes are closed again, with wall from where it fits best round them: repeated every five metres they made the wall look dotted.
grey = p.mean(2); H, W = grey.shape; ys, xs = np.mgrid[0:H, 0:W]
for cx, cy, rx, ry in ((139, 218, 92, 74), (884, 268, 84, 70)):
    away = np.hypot((xs - cx) / rx, (ys - cy) / ry); ring = (away > 0.75) & (away < 1.05); body = away < 1; best = None
    for dy in range(-240, 241, 16):
        for dx in range(0, W, 16):
            q = np.roll(grey, (dy, dx), (0, 1)); 
            if abs(dy) < 2 * ry and min(dx, W - dx) < 2 * rx or np.percentile(q[body], 0.4) < 150: continue
            e = float(((q - grey)[ring] ** 2).mean()); best = min(best or (e, dy, dx), (e, dy, dx))
    k = np.clip((1 - away) / 0.3, 0, 1)[..., None].astype(np.float32); p = p * (1 - k) + np.roll(p, best[1:], (0, 1)) * k; grey = p.mean(2)
light = p.mean(2, keepdims=True); mid = float(np.median(light))
# The washes a little deeper, so that they are still seen from ten metres; warm grey instead of pink; the holes lighter, or from afar they look shot into it.
new = np.where(light > mid - 40, 221 + (light - mid) * 1.1, 221 - 58 + (light - mid + 40) * 0.5)
Image.fromarray(np.clip(new + (p - light) * 0.55 + np.array([0.5, 0.5, -1.5], np.float32) + 0.5, 0, 252).astype(np.uint8)).save(f'{sys.argv[2]}/white.jpg', quality=90, subsampling=0)
