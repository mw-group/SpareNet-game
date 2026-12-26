# The five kinds of weapons as small ink drawings, for atlas.py. Drawn by numbers, not painted: a shape, a rim that wavers a little,
# and a brush that runs dry along it. Handle on the left, point on the right; every kind at its true share of length.
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, K = 176, 48, 6
SIZE = (124, 34)  # what goes into the common file
# Each part: how black it is, whether the brush runs dry on it, and its outline on a field of W by H.
KINDS = {
    'short': [
        (1, False, [(26, 21), (52, 22), (52, 27), (26, 28), (23, 24.5)]), (1, False, [(52, 13), (57, 14), (57, 35), (52, 36)]),
        (.8, True, [(57, 18.5), (108, 17.5), (128, 24.5), (108, 31), (57, 30.5)]),
    ],
    'great': [
        (1, False, [(4, 21.5), (38, 22), (38, 27), (4, 27.5), (1, 24.5)]), (1, False, [(38, 8), (43, 9), (43, 40), (38, 41)]),
        (.8, True, [(43, 14), (152, 12.5), (174, 24), (156, 36), (43, 35)]),
    ],
    'axe': [
        (1, False, [(12, 25), (134, 22.5), (134, 27.5), (12, 30)]),
        (.85, True, [(114, 25), (108, 9), (120, 3), (138, 1.5), (152, 6), (146, 14), (134, 25)]), (1, False, [(116, 26), (130, 26), (124, 36), (112, 43), (116, 35)]),
    ],
    'hammer': [
        (1, False, [(10, 22.5), (128, 21.5), (128, 27), (10, 27.5)]), (.85, True, [(122, 5), (154, 3.5), (157, 44), (124, 45)]), (1, False, [(154, 20), (162, 21), (162, 28), (155, 29)]),
    ],
    'spear': [
        (1, False, [(1, 23), (138, 22.2), (138, 26.2), (1, 26.6)]), (1, False, [(132, 18), (137, 18), (137, 31), (132, 31)]), (.85, True, [(137, 21), (149, 15.5), (175, 24.2), (149, 33), (137, 28)]),
    ],
}


def noise(rng, w, h, fine):
    """Slow waves between -1 and 1."""
    a = Image.fromarray(rng.uniform(-1, 1, (max(2, h // fine + 2), max(2, w // fine + 2))).astype(np.float32))
    return np.asarray(a.resize((w, h), Image.BICUBIC))


def kinds():
    w, h, out, rng = W * K, H * K, {}, np.random.default_rng(7)
    Y, X = np.mgrid[0:h, 0:w]
    for name, parts in KINDS.items():
        dx, dy, ink = noise(rng, w, h, 7 * K) * K * 1.1 + noise(rng, w, h, 2 * K) * K * .5, noise(rng, w, h, 7 * K) * K * 1.1 + noise(rng, w, h, 2 * K) * K * .5, np.zeros((h, w), np.float32)
        for black, dry, line in parts:
            m = Image.new('L', (w, h))
            ImageDraw.Draw(m).polygon([(x * K, y * K) for x, y in line], fill=255)
            soft = np.asarray(m.filter(ImageFilter.GaussianBlur(K * .35))).astype(np.float32) / 255
            a = soft[np.clip(Y + dy, 0, h - 1).astype(int), np.clip(X + dx, 0, w - 1).astype(int)]
            if dry:
                # The rim keeps its ink; inside the hairs of the brush leave the paper showing, more so towards the point.
                deep = np.asarray(m.filter(ImageFilter.GaussianBlur(K * 2.2))).astype(np.float32) / 255
                x0, x1 = min(p[0] for p in line) * K, max(p[0] for p in line) * K
                hair = np.asarray(Image.fromarray(rng.uniform(0, 1, (h // 7, 9)).astype(np.float32)).resize((w, h), Image.BICUBIC))
                along = np.clip((X - x0) / (x1 - x0), 0, 1)
                a = a * black * (1 - np.clip((deep - .72) * 5, 0, 1) * np.clip(hair * 1.5 - .75 + along * .5, 0, 1) * .8)
            ink = np.maximum(ink, a)
        ink *= .93 + .07 * noise(rng, w, h, 12 * K)
        i = Image.fromarray((np.clip(ink, 0, 1) * 255).astype(np.uint8)).resize(SIZE, Image.LANCZOS)
        out['k-' + name] = Image.merge('RGBA', (*Image.new('RGB', SIZE, (36, 33, 30)).split(), i))
    return out
