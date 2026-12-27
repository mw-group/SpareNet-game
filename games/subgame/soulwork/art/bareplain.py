# The ground of the plain (orders/bareplain.txt): Codex' painting, laid over itself mirrored and at half size through soft patches, so that the grass stands close
# in some places and thin in others. The mean tone stays the same everywhere, or the repetition shows from afar.   python3 art/bareplain.py
from pathlib import Path
import numpy as np
from PIL import Image
here = Path(__file__).resolve().parent
SOURCE = here / '../../art-tool/build/soulwork-paint/bareplain/bareplain.png'


def low(a, s):
    """Blurred by s pixels, and on over the border."""
    h, w = a.shape; fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.rfftfreq(w)[None]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * s) ** 2 * (fx * fx + fy * fy)), s=(h, w))


def ground(source):
    a = np.asarray(Image.open(source).convert('L').resize((2048, 1024))).astype(float); r = np.random.default_rng(7)
    def patches(s, over, steep): n = low(r.standard_normal(a.shape), s); return 1 / (1 + np.exp(-(n / n.std() - over) * steep))
    def put(d, dx, dy): return np.roll(d, (dy, dx), (0, 1))
    d = np.minimum(a - low(a, 90), 6)
    small = np.tile(np.asarray(Image.fromarray(d.astype(np.float32)).resize((1024, 512), Image.LANCZOS)), (2, 2)); one, two = patches(150, 0.1, 4), patches(110, 0.3, 5)
    ink = np.minimum.reduce([d * (0.35 + 0.65 * one), put(d[:, ::-1], 700, 300) * one, put(small[::-1], 150, 90) * one * 0.95, put(small[:, ::-1], 900, 400) * two * 0.9, put(d[::-1], 1300, 610) * two])
    ink = np.minimum(ink, low(ink, 1.6) * 1.5); v = (ink - low(ink, 60) * 0.45) * 2.3; v = np.where(v > 0, v * 0.6, v) + low(a - np.median(a), 25) * 1.2
    v = (216 + np.asarray(Image.fromarray(v.astype(np.float32)).resize((1024, 512), Image.LANCZOS))).clip(60, 234)
    ink, paper = np.array([29, 27, 25.]), np.array([226, 221, 211.])
    return Image.fromarray((ink + (paper - ink) * ((v - 27) / 193).clip(0, 1.05)[..., None]).clip(0, 255).round().astype(np.uint8))


if __name__ == '__main__': ground(SOURCE).save(here / '../assets/sheets/bareplain.jpg', quality=90)
