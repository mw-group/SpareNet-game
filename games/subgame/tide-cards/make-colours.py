"""Pictures that come from others: python3 make-colours.py
Run it again after btn-red.png, star.png or arrow-up.png was drawn anew. Most of the work is done by the script of the train yard."""
import importlib.util
import os

import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('colours', os.path.join(here, '..', 'train-yard', 'make-colours.py'))
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
c.assets = os.path.join(here, 'assets')


def button(name, to):
    """The red button in another colour. The warm light on its upper corners leans to orange, so it goes back to red first."""
    a = c.read('btn-red')
    rgb = a[..., :3] / 255
    top, low = rgb.max(2), rgb.min(2)
    size = np.maximum(top - low, 1e-5)
    lean = (rgb[..., 1] - rgb[..., 2]) / size * 60
    # Only the painted face: its strong colours and, inside the rim, the pale light too.
    h, w = top.shape
    y, x = np.mgrid[0:h, 0:w]
    face = (x > w * 0.12) & (x < w * 0.88) & (y > h * 0.06) & (y < h * 0.86)
    k = np.clip((size / np.maximum(top, 1e-5) - np.where(face, 0.2, 0.5)) / 0.15, 0, 1) * np.clip((lean - 6) / 6, 0, 1) * (lean < 50)
    k = (k * (rgb[..., 0] >= top - 1e-6))[..., None]
    red = np.stack([top, low + size * 0.12, low], 2)
    a[..., :3] = (rgb * (1 - k) + red * k) * 255
    c.write('btn-' + name, a)
    c.colour('btn-' + name, 'btn-' + name, to)


def ebb():
    """The arrow of the ebb: the blue one upside down, in coral."""
    a = c.read('arrow-up')[::-1]
    rgb = a[..., :3] / 255
    top, low = rgb.max(2), rgb.min(2)
    k = np.clip((top - low) / np.maximum(top, 1e-5) * 1.6 - 0.2, 0, 1)[..., None]
    light = np.clip(top, 0, 1)[..., None]
    coral = light * np.array([1.0, 0.33, 0.27]) * 1.15 + np.clip(light - 0.8, 0, 1) * 0.6
    a = a.copy()
    a[..., :3] = (rgb * (1 - k) + coral * k) * 255
    c.write('arrow-down', a)


def ink(name):
    """Black suits really black, with a touch of blue; the light of the drawing stays."""
    a = c.read(name)
    g = a[..., :3] @ np.array([0.3, 0.55, 0.15], np.float32)
    part = a[..., 3] > 128
    g = g / g[part].mean()
    a[..., :3] = np.clip(g, 0, 4)[..., None] * np.array([30, 37, 54], np.float32)
    c.write(name, a)


def dent():
    """The empty place of a pearl: a round dent in the sand."""
    n = 96
    y, x = (np.mgrid[0:n, 0:n] - (n - 1) / 2) / (n / 2)
    r = np.hypot(x, y)
    a = np.zeros((n, n, 4), np.float32)
    inside = np.clip((0.8 - r) * 14, 0, 1)
    rim = np.exp(-((r - 0.82) / 0.07) ** 2)
    a[..., :3] = np.array([150, 104, 58]) + (rim * np.clip(y + 0.3, 0, 1))[..., None] * np.array([105, 130, 130])
    a[..., 3] = 255 * np.clip(inside * (0.34 - 0.24 * y) + rim * (0.3 + 0.35 * np.abs(y)), 0, 1)
    c.write('nopearl', a)


for name, to in (('green', (168, 0.85, 0.72)), ('blue', c.BLUE), ('plum', (232, 0.6, 0.92)), ('gold', c.YELLOW)):
    button(name, to)
c.dull('star', 'nostar', (226, 220, 206))
ebb()
dent()
for name in ('suit-spade', 'suit-club'):
    ink(name)
