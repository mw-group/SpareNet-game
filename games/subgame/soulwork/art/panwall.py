"""The slope of the low pan round its horizon:  python3 soulwork/art/panwall.py <folder with panwall.png> <assets/sheets>

panwall.png as painted (orders/panwall.txt) becomes panwall.jpg, 1024 x 512, bent round the pan by art/air.mjs (pan-rim) and repeated side by side. Like the
pictures of far.py it hangs in the haze, so part of what the haze will add is taken out of it beforehand: HAZE is its share at 150 metres (BOWL in scene.ts)."""
import sys
import numpy as np
from PIL import Image

HAZE, SEAM, PAPER = 0.12, 96, np.array([255, 252, 244], np.float32)
im = Image.open(f'{sys.argv[1]}/panwall.png').convert('RGB'); wide = 1024 + SEAM
p = np.asarray(im.resize((wide, 512), Image.LANCZOS)).astype(np.float32)
# What leaves on the right comes in again on the left.
k = np.linspace(0, 1, SEAM, dtype=np.float32)[None, :, None]; q = p[:, :1024].copy(); q[:, :SEAM] = p[:, 1024:] * (1 - k) + p[:, :SEAM] * k
# No column darker or lighter than the others: one would count the repeats.
tone = q.mean((0, 2)); f = np.fft.rfft(tone); f[1:5] *= 0.25; q *= (np.fft.irfft(f, 1024) / tone)[None, :, None]
g = q.mean(2, keepdims=True); c = (((g ** 2.2 - HAZE * PAPER.mean() ** 2.2) / (1 - HAZE)).clip(0)) ** (1 / 2.2)
# What the haze would have to be darker than black for stays a dark grey: the hero is the darkest thing. The colour stays that of the painting.
c = np.maximum(c, g * 0.86)
# Only the windows are coloured; the ink is the grey of the walls before it.
hue = q / g; warm = ((hue[..., :1] - hue[..., 2:]) / 0.5).clip(0, 1) ** 2; c = c * (hue * warm + np.array([1.015, 1, 0.96], np.float32) * (1 - warm))
Image.fromarray(c.clip(0, 255).round().astype(np.uint8)).save(f'{sys.argv[2]}/panwall.jpg', quality=88, subsampling=0); print(q.mean().round(), c.mean().round())
