"""The ground of the Mud Bed, made ready for the game: python3 soulwork/art/turf.py <art-tool/build/soulwork-paint/turf> <assets/sheets>   (painted after orders/turf.txt)

Grey-brown instead of violet, and what is green a dull grey-green: the light of the game is warm and takes blue away."""
import sys
import numpy as np
from PIL import Image, ImageFilter

SRC, DST = sys.argv[1:3]; MEAN, EVEN = np.array([190, 180, 169], np.float32), 0.95
read = lambda n, s: np.asarray(Image.open(f'{SRC}/{n}.png').convert('RGB').resize((s, s), Image.LANCZOS)).astype(np.float32)
m = read('turf', 1024); mean = m.mean((0, 1))

def smooth(p, wide):
    """Blurred as a picture that repeats."""
    f = [np.exp(-2 * (np.pi * wide * np.fft.fftfreq(n)) ** 2) for n in p.shape[:2]]; return np.fft.ifft2(np.fft.fft2(p, axes=(0, 1)) * np.outer(*f)[..., None], axes=(0, 1)).real.astype(np.float32)

# Patches and tufts are kept weak, the blades as they are: seen flat from ten metres the first are drawn out into lines across, the second only become one tone.
broad, tufts = smooth(m, 22), smooth(m, 6); m = mean + (broad - mean) * 0.3 + (tufts - broad) * 0.38 + (m - tufts)

def toned(p):
    g = p.mean(2, keepdims=True); green = np.clip((p[..., 1:2] - p[..., 0:1] + 2) / 24, 0, 1)
    return MEAN * (1 + (g / mean.mean() - 1) * EVEN) + green * np.array([-34, 4, -44], np.float32)

Image.fromarray(np.clip(toned(m) + 0.5, 0, 255).astype(np.uint8)).save(f'{DST}/meadow.jpg', quality=88, subsampling=0)
# The hollow lies on the meadow without an edge: outside its ring it fades away.
h = toned(read('hollow', 512)); h = MEAN + (h - MEAN) * np.where(h.mean(2, keepdims=True) < MEAN.mean(), 1.12, 1); y, x = np.mgrid[:512, :512] / 511 - 0.5; r = np.hypot(x / 0.25, (y - 0.01) / 0.385)
# The dark line inside its rim twice as wide, or from five metres it is not seen: the dark blades there are drawn on inwards, and the grass behind them lies in their shade.
dark = np.asarray(Image.fromarray(np.clip(h, 0, 255).astype(np.uint8)).filter(ImageFilter.MinFilter(13)).filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32); k = np.clip((0.93 - r) / 0.08, 0, 1) * np.clip((r - 0.45) / 0.3, 0, 1); h = h + (np.minimum(dark + (h - 150) * 0.25, h) - h) * k[..., None] * 0.85
a = np.clip((1.3 - r) / 0.24, 0, 1); a = a * a * (3 - 2 * a) * np.clip((0.485 - np.maximum(abs(x), abs(y))) / 0.03, 0, 1)
Image.fromarray(np.clip(np.dstack([h, a * 255]) + 0.5, 0, 255).astype(np.uint8)).save(f'{DST}/hollow.png')
# The line along the water is wet earth, not black. Clear at its lower edge too: in the small versions of a picture that repeats one edge shines through at the other.
s = np.asarray(Image.open(f'{DST}/shore.png').convert('RGBA')).copy(); s[..., :3] = (112, 99, 88); s[-28:, :, 3] = np.minimum(s[-28:, :, 3], np.clip(np.linspace(300, -60, 28), 0, 255)[:, None]); Image.fromarray(s).save(f'{DST}/shore.png')
