"""The slope of the low pan round its horizon:  python3 soulwork/art/panwall.py <folder with panwall.png> <assets/sheets>

panwall.png as painted (orders/panwall-2.txt: pure magenta above the roofs) becomes panwall.png, 1024 x 512, bent round the pan by art/air.mjs (pan-rim) and
repeated side by side; above the roofs it is see-through. Like the pictures of far.py it hangs in the haze, so part of what the haze will add is taken out of
it beforehand: HAZE is its share at 150 metres (BOWL in scene.ts). FADE: how much paler than painted the uppermost homes are, for they are the farthest."""
import sys
import numpy as np
from PIL import Image, ImageFilter

HAZE, FADE, SEAM, PAPER = 0.1, 0.1, 10, np.array([255, 252, 244], np.float32)
im = Image.open(f'{sys.argv[1]}/panwall.png').convert('RGB'); a = np.asarray(im).astype(np.float32)
# The sky is all that joins the upper border and leans towards magenta; one pixel of the roofs' edge goes with it.
sky = np.minimum(a[..., 0], a[..., 2]) - a[..., 1] > 40; solid = Image.fromarray(np.where(sky, 0, 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)); s = np.asarray(solid).astype(np.float32)[..., None] / 255
wide = 1024 + SEAM; small = lambda v: np.stack([np.asarray(Image.fromarray(v[..., k]).resize((wide, 512), Image.LANCZOS)) for k in range(v.shape[2])], 2)
al = small(s).clip(0, 1); p = small(a * s) / np.maximum(al, 0.02); p = np.where(al > 0.05, p, 120).clip(0, 255)
# What leaves on the right comes in again on the left.
k = np.linspace(0, 1, SEAM, dtype=np.float32)[None, :, None]; join = lambda v: np.concatenate([v[:, 1024:] * (1 - k) + v[:, :SEAM] * k, v[:, SEAM:1024]], 1); q, al = join(p), join(al)[..., 0]
# No column darker or lighter than the others: one would count the repeats.
tone = (q.mean(2) * al).sum(0) / al.sum(0); f = np.fft.rfft(tone); f[1:4] *= 0.4; q *= (np.fft.irfft(f, 1024) / tone)[None, :, None]
g = q.mean(2, keepdims=True); c = (((g ** 2.2 - HAZE * PAPER.mean() ** 2.2) / (1 - HAZE)).clip(0)) ** (1 / 2.2)
# What the haze would have to be darker than black for stays a dark grey: the hero is the darkest thing. The colour stays that of the painting.
c = np.maximum(c, g * 0.86)
# Only the windows are coloured; the ink is the grey of the walls before it.
hue = q / np.maximum(g, 1); warm = ((hue[..., :1] - hue[..., 2:]) / 0.5).clip(0, 1) ** 2; c = c * (hue * warm + np.array([1.015, 1, 0.96], np.float32) * (1 - warm))
# From so far off a home is a few dots: light fronts and dark lanes stand further apart than on the painting.
m = c.mean(); c = np.where(warm > 0.3, c * 1.12, (c - m) * 1.3 + m * 0.94).clip(18, 236)
up = np.linspace(1, 0, 512, dtype=np.float32)[:, None, None] ** 1.4 * FADE * (1 - 0.7 * warm); c = (c ** 2.2 * (1 - up) + (PAPER * 0.93) ** 2.2 * up) ** (1 / 2.2)
Image.fromarray((np.dstack([c.clip(0, 252), al * 255]) / 4).round().clip(0, 63).astype(np.uint8) * 4 | np.array([0, 0, 0, 3], np.uint8)).save(f'{sys.argv[2]}/panwall.png'); print(q.mean().round(), c.mean().round())
