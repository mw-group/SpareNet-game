# The two large scars in the plaster of the white city came back in rows on every great wall. They are painted over with plaster from beside them;
# the thin cracks stay. Run once, from soulwork/: python3 art/heal.py
import numpy as np
from PIL import Image
P = 'assets/sheets/white.jpg'; im = Image.open(P); q = im.quantization; m = np.asarray(im.convert('RGB')).astype(float); H, W = m.shape[:2]
wave = np.exp(-2 * (np.pi * 14) ** 2 * (np.fft.fftfreq(H)[:, None] ** 2 + np.fft.rfftfreq(W)[None] ** 2))[..., None]
soft = lambda a: np.fft.irfft2(np.fft.rfft2(a, axes=(0, 1)) * wave, (H, W), axes=(0, 1))
# Middle and half size of each scar, and how far away the plaster is taken from.
for (x, y, a, b), (dx, dy) in (((374, 85, 112, 78), (-190, 120)), ((56, 198, 58, 44), (120, 30))):
    v, u = np.mgrid[0:H, 0:W]; du = (u - x + W // 2) % W - W // 2; dv = (v - y + H // 2) % H - H // 2
    k = np.clip((1 - np.hypot(du / a, dv / b)) / 0.22, 0, 1); k = (k * k * (3 - 2 * k))[..., None]
    away = np.roll(m, (-dy, -dx), (0, 1)); tone = soft(m * (k == 0)) / np.maximum(soft((k == 0) * 1.0), 1e-3); tone = np.where(soft((k == 0) * 1.0) > 0.05, tone, away); m = m * (1 - k) + (away - soft(away) + tone) * k
Image.fromarray(m.round().clip(0, 255).astype(np.uint8)).save(P, qtables=q, subsampling=0); print('healed')
