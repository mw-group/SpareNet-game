"""Small flat pictures worked out by numbers: python3 flat.py (needs Pillow and numpy). Writes into assets/."""
import os

import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets')
y, x = np.mgrid[0:256, 0:256] + 0.5


def save(name, color, a, size):
    px = np.concatenate([np.full((256, 256, 3), color, 'f'), np.clip(a, 0, 1)[..., None] * 255], -1)
    Image.fromarray(px.astype('uint8'), 'RGBA').resize((size, size), Image.LANCZOS).save(os.path.join(OUT, name + '.png'))


# A shadow with a soft edge, and the cord of a net: four meshes with knots.
r = np.hypot(x - 128, y - 128) / 128
save('shadow', (14, 10, 26), np.clip(1.15 - r * 1.15, 0, 1) ** 0.8 * 0.95, 96)
save('shadow-ball', (10, 8, 22), np.clip((0.86 - r) * 9, 0, 1) * 0.78, 96)
u, v = np.abs((x % 64) - 32), np.abs((y % 64) - 32)
cord = np.clip(3.4 - np.minimum(u, v), 0, 1)
save('net', (240, 232, 210), np.maximum(cord, np.clip(7.5 - np.hypot(u, v), 0, 1)), 128)
