"""Turns pictures painted with ink on flat paper into ink with transparency, and makes the soft mist and lamp-light cards.

  python3 soulwork/art/ink.py <folder with balance.png and hills.png> <folder for the results>      (from games/subgame)

What is as light as the paper becomes clear, darker places become black ink of the same strength. The haze of the engine lies on these far cards as well,
so the ink is made stronger than painted by the factor in FAR."""
import sys
import numpy as np
from PIL import Image

INK, FAR = (14, 13, 12), {'hills': ((2048, 512), 2.55), 'balance': ((1024, 1024), 3.23)}


def clear(path, size, strength):
    im = np.asarray(Image.open(path).convert('RGB')).astype(float)
    paper = np.median(im[:20].reshape(-1, 3), 0)
    a = ((1 - (im / paper).mean(2)) / (1 - 37.7 / paper.mean())).clip(0, 1)
    a = np.where(a < 0.02, 0, a)
    alpha = Image.fromarray((a * 255).astype(np.uint8)).resize(size, Image.LANCZOS)
    alpha = Image.fromarray((np.asarray(alpha).astype(float) * strength).clip(0, 255).astype(np.uint8))
    out = Image.new('RGBA', size, INK + (0,))
    out.putalpha(alpha)
    return out


def mist(w=512, h=256):
    rng = np.random.default_rng(3)
    noise = sum(np.asarray(Image.fromarray((rng.random((2**k + 1, 2**k + 3)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(float) * 0.5**k for k in (1, 2, 3))
    noise = (noise - noise.min()) / np.ptp(noise)
    y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]
    soft = (1 - (np.abs(x)**2.2 + np.abs(y)**2)).clip(0, 1)**1.2
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = (255, 253, 247)
    out[..., 3] = (soft * (0.35 + 0.65 * noise) * 225).clip(0, 255)
    return Image.fromarray(out, 'RGBA')


def light(n=256):
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    return Image.fromarray(((1 - np.hypot(x, y)).clip(0, 1)[..., None]**2 * np.array([74, 46, 11])).astype(np.uint8))


if __name__ == '__main__':
    src, dst = sys.argv[1:3]
    for name, (size, strength) in FAR.items():
        clear(f'{src}/{name}.png', size, strength).save(f'{dst}/{name}.png')
    mist().save(f'{dst}/mist.png')
    light().save(f'{dst}/lit.png')
