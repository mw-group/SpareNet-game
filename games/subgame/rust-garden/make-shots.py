#!/usr/bin/env python3
"""Paint the shots as small shaded balls with a glow: python3 make-shots.py   (needs Pillow and NumPy)

They are 6 to 24 pixels on the screen, too small for a drawn picture; shading them by formula keeps them crisp.
"""
import os

import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
SCALE = 4


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def shot(name, w, h, radius, dark, body, light, halo, glow, core=None):
    """A ball, or a capsule when w > h, of `radius` in the middle of a w x h picture."""
    y, x = np.mgrid[0:h * SCALE, 0:w * SCALE]
    x, y = (x + 0.5) / SCALE - w / 2, (y + 0.5) / SCALE - h / 2
    half = max(0, w / 2 - h / 2)
    d = np.hypot(np.maximum(np.abs(x) - half, 0), y)
    k = np.clip(d / radius, 0, 1)[..., None]
    lit = np.clip(np.hypot(np.maximum(np.abs(x) - half, 0) * np.sign(x) + radius * 0.3, y + radius * 0.35) / (radius * 1.3), 0, 1)[..., None]
    color = rgb(light) * (1 - lit) + rgb(body) * lit
    if core:
        c = np.clip(1.35 - d / radius * 2, 0, 1)[..., None]
        color = color * (1 - c) + rgb(core) * c
    edge = np.clip((k - 0.7) / 0.3, 0, 1) ** 1.5
    color = color * (1 - edge) + rgb(dark) * edge
    spot = np.clip(1 - np.hypot(np.maximum(np.abs(x) - half, 0) * np.sign(x) + radius * 0.36, (y + radius * 0.42) * 1.3) / (radius * 0.32), 0, 1)[..., None]
    color = color * (1 - spot * 0.9) + 255 * spot * 0.9
    ball = np.clip((radius - d) * SCALE + 0.5, 0, 1)
    fade = np.clip(1 - (d - radius) / (h / 2 - radius), 0, 1) ** 2 * glow
    a = ball + (1 - ball) * fade
    mix = (ball / np.maximum(a, 1e-6))[..., None]
    out = np.dstack([color * mix + rgb(halo) * (1 - mix), a * 255])
    Image.fromarray(np.clip(out, 0, 255).round().astype('uint8'), 'RGBA').save(os.path.join(OUT, name + '.png'))


shot('shot_pea', 28, 28, 8, '#23753b', '#a4e03c', '#eaff8a', '#d9ff5e', 0.4)
shot('shot_pollen', 28, 28, 7.5, '#d9641e', '#ffc83a', '#fff3b0', '#ffd84a', 0.55)
shot('shot_walnut', 32, 32, 12, '#4a2c1c', '#a9642f', '#e0a468', '#ffd84a', 0.25)
shot('shot_vine', 76, 26, 6, '#23954e', '#7dffb0', '#eafff2', '#7dffb0', 0.6, '#ffffff')
shot('shot_enemy', 36, 36, 9.5, '#b80f45', '#ff2f6d', '#ff8fb0', '#ff2f6d', 0.6, '#ffffff')
shot('shot_drop', 34, 34, 9, '#1450a8', '#3f9cf0', '#c8f0ff', '#6fc8ff', 0.5, '#e8faff')
