"""Makes the arrow keys of the game out of the one drawn key (pictures/arrow.png): turned to the four directions and
given their colours, and in grey for a pressed arrow; and the star that is not won yet.   python3 pictures/arrows.py   (needs numpy and Pillow)"""
import os
import numpy as np
from PIL import Image

here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); img = os.path.join(here, 'assets/img')
src = Image.open(os.path.join(here, 'pictures/arrow.png')).convert('RGBA')
a = np.asarray(src).astype(float); rgb, alpha = a[..., :3], a[..., 3:]
light = rgb.max(-1, keepdims=True) / 255; white = rgb.min(-1, keepdims=True) / 255
def paint(colour, strength=1.0, solid=1.0):
    c = np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)], float)
    # dark glass takes a breath of the colour, light takes all of it, the white of the arrow stays white
    body = np.array([15, 16, 44.]) + c * .10
    out = body + (c - body) * np.clip(light * 1.15 - .12, 0, 1) * strength; out = out + (255 - out) * np.clip(white * 1.5 - .35, 0, 1) * strength
    return Image.fromarray(np.concatenate([np.clip(out, 0, 255), alpha * solid], -1).astype(np.uint8))
for i, (colour, turn) in enumerate([('#ff4fae', 90), ('#ffb94a', 180), ('#4df0b0', 0), ('#35d8ff', -90)]):
    paint(colour).rotate(turn).save(os.path.join(img, f'arrow-{i}.png'))
for i, turn in enumerate([90, 180, 0, -90]):
    flat = np.concatenate([np.zeros_like(rgb) + np.array([128, 136, 208.]), alpha * (.14 + .4 * np.clip(light - .5, 0, 1) + .34 * np.clip(white * 1.5 - .5, 0, 1))], -1)
    Image.fromarray(flat.astype(np.uint8)).rotate(turn).save(os.path.join(img, f'done-{i}.png'))

# The star that is not won yet: the same star without its light.
on = np.asarray(Image.open(os.path.join(img, 'star-on.png')).convert('RGBA')).astype(float); grey = on[..., :3].mean(-1, keepdims=True)
Image.fromarray(np.concatenate([grey * .34 + np.array([16, 16, 44.]), on[..., 3:] * .8], -1).clip(0, 255).astype(np.uint8)).save(os.path.join(img, 'star-off.png'))
