# Walls with a coat of plaster (plaster.jpg, the street) or limewash (white.jpg, the city on the pan) were the emptiest on the way: python3 art/coats.py <old sheets> <sheets>
# Under both lies a wall of stones that is in the game already. Everywhere its courses press through a little, and where the coat is worn thin one sees the stones, with a broken edge round them.
# The old sheets are those before this change: running it on its own result would lay the stones on twice.
import sys
import numpy as np
from PIL import Image


def low(a, s):
    """Blurred by s pixels, and on over the border."""
    h, w = a.shape[:2]; fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.rfftfreq(w)[None]; g = np.exp(-2 * (np.pi * s) ** 2 * (fx * fx + fy * fy))
    return np.fft.irfft2(np.fft.rfft2(a, axes=(0, 1)) * (g if a.ndim == 2 else g[..., None]), s=(h, w), axes=(0, 1))


def coat(picture, stones, times, seed, ghost, bare, tone, contrast, rim, size, ragged):
    """`ghost`: how strongly the courses press through; `bare`: the share without a coat; `tone`: how light the stones are there."""
    p = np.asarray(picture.convert('RGB')).astype(float); H, W = p.shape[:2]; s = np.asarray(stones.convert('L').resize((W // times, H), Image.LANCZOS)).astype(float); s = np.tile(s, (1, times))
    r = np.random.default_rng(seed); unit = lambda q: (q - q.mean()) / q.std()
    n = unit(unit(low(r.standard_normal((H, W)), size)) + unit(low(r.standard_normal((H, W)), size / 4)) * 0.45 + unit(low(r.standard_normal((H, W)), 3)) * ragged)
    # The coat comes off along the joints first: what is bare ends where a stone ends rather than in the middle of it.
    relief = s - low(s, 40); n = n - np.clip(relief, -40, 20) / 40 * 0.25; edge = np.quantile(n, 1 - bare); k = 1 / (1 + np.exp(-(n - edge) * 26))
    # Single specks and strokes would look like marks somebody has made: only whole patches are bare.
    k = k / (1 + np.exp(-(low(k, 13) - 0.46) * 22))
    thin = 0.35 + 0.65 / (1 + np.exp(-(n - edge + 0.9) * 3))
    out = p + (np.minimum(relief, 6) * ghost * thin * (1 - k))[..., None]
    wall = tone + relief * contrast + (s - np.median(s)) * 0.25; out = out * (1 - k)[..., None] + (wall[..., None] * np.array([1.0, 0.972, 0.945])) * k[..., None]
    # The broken edge: lit from above, so its upper rim throws a line of shadow on the stones and its lower rim shines.
    slope = np.roll(k, 1, 0) - np.roll(k, -1, 0); slope = slope + np.roll(slope, 1, 0); shadow = low(np.clip(-slope, 0, 1), 1.1); shine = low(np.clip(slope, 0, 1), 0.7)
    around = np.abs(k - np.roll(k, 1, 1)); out = out - (shadow * rim + low(around, 0.8) * rim * 0.7)[..., None] + (shine * rim * 0.45)[..., None]
    return Image.fromarray(out.clip(0, 252).round().astype(np.uint8))


if __name__ == '__main__':
    old, to = sys.argv[1:3]; o = lambda n: Image.open(f'{old}/{n}.jpg')
    # The seeds were chosen by eye: with others the bare patches looked like hearts or little umbrellas.
    white = coat(o('white'), o('masonry'), 2, 47, 0.8, 0.16, 186, 0.95, 80, 42, 0.10); plaster = coat(o('plaster'), o('oldstone'), 1, 11, 0.5, 0.17, 134, 0.75, 60, 34, 0.08)
    white.save(f'{to}/white.jpg', quality=90, subsampling=0); plaster.save(f'{to}/plaster.jpg', quality=90, subsampling=0)
