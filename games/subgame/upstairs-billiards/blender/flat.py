"""Small flat pictures worked out from the balls: python3 flat.py (needs Pillow and numpy). Writes into assets/."""
import math
import os

import numpy as np
from PIL import Image

here = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(here, '../assets')


def sphere(n, over=3):
    """Position on the front of a ball for every pixel, and how much of the pixel it covers."""
    m = n * over
    y, x = np.mgrid[0:m, 0:m]
    x, y = (x + 0.5) / m * 2 - 1, 1 - (y + 0.5) / m * 2
    d = np.sqrt(x * x + y * y)
    z = np.sqrt(np.clip(1 - d * d, 0, 1))
    return x, y, z, np.clip((0.985 - d) * m / 2 + 0.5, 0, 1)


def save(name, rgba, n):
    Image.fromarray((np.clip(rgba, 0, 1) * 255).round().astype('uint8'), 'RGBA').resize((n, n), Image.LANCZOS).save(os.path.join(OUT, name + '.png'))


def over(base, a, color):
    """Lay a colour with the strength a over premultiplied paint."""
    return base * (1 - a[..., None]) + np.dstack([np.full_like(a, c) for c in color] + [np.ones_like(a)]) * a[..., None]


def light(x, y, z, top):
    """What lies over a ball: the shadow side, the shine of three lamps and the green of the cloth from below."""
    up = z if top else y * 0.94 + z * 0.34
    p = np.zeros((*x.shape, 4))
    p = over(p, 0.62 * np.clip((0.42 - up) / 1.25, 0, 1) ** 1.15, (0.02, 0.03, 0.03))
    p = over(p, 0.30 * np.clip(1 - z, 0, 1) ** 2.2, (0.0, 0.0, 0.0))
    if not top:
        p = over(p, 0.20 * np.clip(-y - 0.35, 0, 1) * np.clip(1.3 - z, 0, 1), (0.25, 0.75, 0.5))
    for lx in (-0.25, 0, 0.25):
        # A lamp above mirrored in the ball: a small flattened disc.
        cx, cy = (lx * 0.8, 0.0) if top else (lx, 0.60 + 0.03 * math.cos(lx * 6))
        e = np.sqrt(((x - cx) / 0.095) ** 2 + ((y - cy) / (0.095 if top else 0.05)) ** 2)
        p = over(p, 0.92 * np.clip((1.15 - e) / 0.35, 0, 1), (1.0, 0.96, 0.86))
    p = over(p, 0.20 * np.clip(up - 0.35, 0, 1), (1.0, 0.93, 0.78))
    return p


def straight(p, a):
    out = p.copy()
    k = np.maximum(p[..., 3:4], 1e-6)
    out[..., :3] = p[..., :3] / k
    out[..., 3] = p[..., 3] * a
    return out


x, y, z, a = sphere(192)
for name, top in (('shade', False), ('shade-top', True)):
    save(name, straight(light(x, y, z, top), a), 192)

# The balls as small pictures, the number to the front.
x, y, z, a = sphere(96)
for n in range(16):
    skin = np.asarray(Image.open(os.path.join(here, 'tex', f'ball-{n}.png')).convert('RGB')).astype(float) / 255
    h, w = skin.shape[:2]
    u = (0.25 + np.arctan2(x, z) / (2 * math.pi)) % 1
    v = 0.5 - np.arcsin(np.clip(y, -1, 1)) / math.pi
    c = skin[np.clip((v * h).astype(int), 0, h - 1), np.clip((u * w).astype(int), 0, w - 1)]
    s = light(x, y, z, False)
    c = c * (1 - s[..., 3:4]) + s[..., :3]
    save(f'icon-{n}', np.dstack([c, a]), 96)

# The cue ball from the front, for choosing where the tip goes.
x, y, z, a = sphere(256, 2)
shade = 0.62 + 0.38 * np.clip(y * 0.45 + z * 0.75, 0, 1)
c = np.dstack([0.98 * shade, 0.95 * shade, 0.87 * shade])
for r, k in ((0.5, 0.10), (0.985, 0.0)):
    ring = np.clip(1 - np.abs(np.sqrt(x * x + y * y) - r) / 0.012, 0, 1) * k
    c = c * (1 - ring[..., None])
save('spin', np.dstack([c, a]), 256)

# The soft shadow under a ball.
n = 128
yy, xx = np.mgrid[0:n, 0:n]
d = np.hypot((xx + 0.5) / n * 2 - 1, (yy + 0.5) / n * 2 - 1)
save('shadow', np.dstack([np.zeros((n, n, 3)), 0.72 * np.clip(1 - d, 0, 1) ** 1.35]), n)
