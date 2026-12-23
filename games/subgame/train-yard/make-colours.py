"""Pictures that need no drawing of their own.

The red engine, waggon, station, badge and button get their other colours here, the grey waggon too, so that all five trains have
exactly the same shape; the dull star and heart come from the bright ones; the white marks and the barrier are plain shapes.
Run it again after one of the pictures it starts from was drawn anew:  python3 make-colours.py, then node make-curves.mjs
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

assets = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
# Hue in degrees, how strong and how bright compared with the red one.
BLUE, YELLOW, GREEN, PURPLE = (212, 0.88, 1.0), (45, 0.9, 1.14), (142, 0.82, 0.82), (266, 0.62, 0.95)
TEAL = (188, 0.85, 0.72)


def read(name):
    return np.asarray(Image.open(os.path.join(assets, name + '.png')).convert('RGBA')).astype(np.float32)


def write(name, a):
    Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(assets, name + '.png'))


def colour(source, name, to):
    """Everything red becomes another colour; wood, brass, navy and white stay."""
    a = read(source)
    rgb = a[..., :3] / 255
    top, low = rgb.max(2), rgb.min(2)
    size = np.maximum(top - low, 1e-5)
    red = (rgb[..., 0] >= top - 1e-6) & (size > 0.02)
    lean = np.abs(rgb[..., 1] - rgb[..., 2]) / size * 60
    k = np.where(red, np.clip((24 - lean) / 8, 0, 1), 0)[..., None]
    hue, strong, bright = to
    sat = np.clip(size / np.maximum(top, 1e-5) * strong, 0, 1)
    val = np.clip(top * bright, 0, 1)
    # Yellow in the shade turns to orange, not to green.
    h = (hue - (18 * np.clip((0.8 - val) / 0.5, 0, 1) if 30 < hue < 70 else 0)) / 60 % 6
    h = np.broadcast_to(h, val.shape)
    f = lambda n: val * (1 - sat * np.clip(np.minimum((n + h) % 6, 4 - (n + h) % 6), 0, 1))
    new = np.stack([f(5), f(3), f(1)], 2)
    a[..., :3] = (rgb * (1 - k) + new * k) * 255
    write(name, a)


def even(name):
    """The same light from end to end, so that no step shows where two pieces of rail meet."""
    a = read(name)
    rgb = a[..., :3]
    column = rgb.mean(0)
    n = 31
    pad = np.pad(column, ((n // 2, n // 2), (0, 0)), 'edge')
    soft = np.stack([np.convolve(pad[:, c], np.ones(n) / n, 'valid') for c in range(3)], 1)
    a[..., :3] = rgb * (column.mean(0) / soft)[None]
    write(name, a)


def dull(source, name, tint):
    a = read(source)
    g = a[..., :3] @ np.array([0.3, 0.55, 0.15], np.float32) / 255
    g = 0.55 + (g - g.mean()) * 0.35
    a[..., :3] = g[..., None] * np.array(tint, np.float32)
    write(name, a)


def stripes(name, w, h, parts, turned=False):
    """A round bar of coloured pieces [share, colour]; light along one long side, shade along the other."""
    big = 4
    im = Image.new('RGB', (w * 3 * big, h * 3 * big))
    d, at, whole = ImageDraw.Draw(im), 0, sum(p[0] for p in parts)
    for share, c in parts:
        end = at + share / whole
        d.rectangle([0, at * im.height, im.width, end * im.height] if turned else [at * im.width, 0, end * im.width, im.height], fill=c)
        at = end
    shape = Image.new('L', im.size)
    edge = 6 * big
    ImageDraw.Draw(shape).rounded_rectangle([edge, edge, im.width - edge - 1, im.height - edge - 1], (min(im.size) / 2 - edge) * (0.5 if turned else 1), fill=255)
    a = np.asarray(im.resize((w * 3, h * 3), Image.LANCZOS)).astype(np.float32)
    m = np.asarray(shape.resize((w * 3, h * 3), Image.LANCZOS)).astype(np.float32)
    across = np.linspace(-1, 1, w * 3)[None, :] if turned else np.linspace(-1, 1, h * 3)[:, None]
    light = np.exp(-((across + 0.42) / 0.2) ** 2) * 90 - np.clip(across - 0.1, 0, 1) * 75
    write(name, np.dstack([a + light[..., None], m]))


def mark(name, draw):
    """A white shape with a soft shade at its lower edge."""
    n, big = 78, 4
    shape = Image.new('L', (n * big, n * big))
    draw(ImageDraw.Draw(shape), n * big / 26)
    shape = shape.resize((n, n), Image.LANCZOS)
    m = np.asarray(shape).astype(np.float32) / 255
    up = np.asarray(shape.filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255
    shade = np.clip(up - np.roll(up, -5, 0), 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = 255 - shade[..., None] * np.array([70, 62, 48], np.float32)
    out[..., 3] = m * 255
    write(name, out)


if __name__ == '__main__':
    even('wood')
    even('gold')
    for kind in ('engine', 'car', 'station', 'disc'):
        for n, to in enumerate((BLUE, YELLOW, GREEN, PURPLE), 1):
            colour(kind + '0', kind + str(n), to)
    for name, to in (('green', GREEN), ('blue', TEAL), ('plum', PURPLE), ('gold', YELLOW)):
        colour('btn-red', 'btn-' + name, to)
    # Waggons that nobody has taken along yet are dark, to stand out on the light rails.
    colour('car0', 'waggon', (222, 0.6, 0.42))
    stripes('gate', 64, 14, [(1, '#e5383b'), (1, '#ffffff')] * 3 + [(1, '#e5383b')])
    dull('star', 'nostar', (232, 230, 222))
    dull('heart', 'noheart', (70, 118, 124))
    disc = lambda d, k, x, r, fill=255: d.ellipse([(x - r) * k, (13 - r) * k, (x + r) * k, (13 + r) * k], fill=fill)
    bar = lambda d, k, w, h: d.rounded_rectangle([(13 - w) * k, (13 - h) * k, (13 + w) * k, (13 + h) * k], 2 * k, fill=255)
    mark('mark0', lambda d, k: disc(d, k, 13, 9))
    mark('mark1', lambda d, k: (disc(d, k, 13, 11), disc(d, k, 13, 5.5, 0)))
    mark('mark2', lambda d, k: (bar(d, k, 11, 3.4), bar(d, k, 3.4, 11)))
    mark('mark3', lambda d, k: (disc(d, k, 7, 5.2), disc(d, k, 19, 5.2)))
    mark('mark4', lambda d, k: bar(d, k, 11, 4))
