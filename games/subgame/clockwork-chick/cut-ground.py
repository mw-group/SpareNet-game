#!/usr/bin/env python3
"""Cut the drawn grounds into the tiles of the game: python3 cut-ground.py   (needs Pillow and NumPy)

ground1.png becomes soil1.png, and in the colours of RAMPS (dark to light) soil2.png and soil3.png for the other levels. A tile picture holds 16 columns of 48 shown pixels in five rows: middle, left end (cut in the
even columns, then in the odd ones) and right end (the same) of a piece of ground. The ends have a round shoulder and fall into shade. The surface lies ABOVE shown pixels
under the upper edge of a tile. Run it again after a ground has been drawn anew.
"""
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
S, COLS, CELL, ABOVE = 2, 16, 48, 20

RAMPS = {
    2: [(0, '#20242c'), (70, '#3b434f'), (125, '#667382'), (190, '#a9b8c6'), (255, '#eef6ff')],
    3: [(0, '#24112a'), (70, '#4c2744'), (125, '#7f4a66'), (190, '#e09a9c'), (255, '#ffe6d8')],
}

for n in (1, 2, 3):
    im = np.asarray(Image.open(os.path.join(HERE, 'assets/ground1.png')).convert('RGBA')).astype(np.float32)
    if n in RAMPS:
        light = im[..., :3] @ np.array([0.3, 0.59, 0.11], np.float32)
        for i in range(3):
            im[..., i] = np.interp(light, [v for v, _ in RAMPS[n]], [int(c[1 + 2 * i:3 + 2 * i], 16) for _, c in RAMPS[n]])
    h, w = im.shape[:2]
    filled = (im[..., 3] > 200).mean(axis=1)
    surface = int(np.argmax(filled > 0.5))
    top = max(0, surface - ABOVE * S)
    im = im[top:]
    im = np.concatenate([np.zeros((max(0, ABOVE * S - surface), w, 4), np.float32), im])
    h = im.shape[0] - im.shape[0] % 2
    im = im[:h]
    # The last rows run into one flat colour, so that a plain rectangle can go on below.
    end = im[-8:, :, :3].mean(axis=(0, 1))
    k = np.clip((np.arange(h) - (h - 70)) / 60, 0, 1)[:, None, None]
    im[..., :3] = im[..., :3] * (1 - k) + end * k
    im[h - 20:, :, 3] = 255

    y = np.arange(h)[:, None] - ABOVE * S
    cw = CELL * S
    x = np.arange(cw)[None, :]
    R = 16 * S
    inside = np.where((y < R) & (x < R), R - np.hypot(R - x, R - np.maximum(y, -R)), 99)
    cap = np.clip(inside + 0.5, 0, 1)
    shade = 0.5 + 0.5 * np.clip(x / (18 * S), 0, 1)
    shade = np.where(y > 12 * S, shade, 0.75 + 0.25 * np.clip(x / (18 * S), 0, 1))
    # Keep the shade out of the flat colour at the very bottom.
    shade = shade + (1 - shade) * k[:, :, 0]

    rows = []
    # An end is cut in every other column only: its neighbours in the picture stay whole, so nothing of them shows as a hairline.
    for kind, odd in ((0, 0), (1, 0), (1, 1), (2, 0), (2, 1)):
        row = im.copy()
        row[-2:, :, 3] = 0
        for c in range(COLS):
            cell = row[:, c * cw:(c + 1) * cw]
            if kind and c % 2 == odd:
                m, s = (cap, shade) if kind == 1 else (cap[:, ::-1], shade[:, ::-1])
                cell[..., 3] *= m
                cell[..., :3] *= s[..., None]
        rows.append(row)
    out = np.concatenate(rows)
    Image.fromarray(np.clip(out, 0, 255).round().astype('uint8'), 'RGBA').save(os.path.join(HERE, f'assets/soil{n}.png'), optimize=True)
    print(n, 'surface row', surface, 'tile', CELL, 'x', h / S, 'colour below #%02x%02x%02x' % tuple(int(round(v)) for v in end))
