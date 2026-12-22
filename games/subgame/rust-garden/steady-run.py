#!/usr/bin/env python3
"""Make the run frames of hero.png steady: python3 steady-run.py   (needs Pillow and NumPy)

Every frame of the sheet was drawn on its own, so head and arms sit a little differently in each and tremble
when the frames follow each other. This lines the run frames up by head and chest and then gives all of them
the same upper body, so that only the legs move and the hands stay on the seed cannon.
Running it again on its own result changes next to nothing. Run it after hero.png has been drawn anew.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FILE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'assets/hero.png')
OUT = sys.argv[2] if len(sys.argv) > 2 else FILE
COLUMNS, W, H = 4, 192, 192
RUN = range(4, 12)
BODY = 4                       # the frame that gives its upper body to all the others
HEAD = (45, 8, 160, 118)       # head and chest in that frame: left, top, right, bottom
GROUND = 184                   # lowest pixel of the feet
WAIST = 124                    # height of the cut between body and legs


sheet = Image.open(FILE).convert('RGBA')


def cell(i):
    x, y = i % COLUMNS * W, i // COLUMNS * H
    return sheet.crop((x, y, x + W, y + H))


def pre(image):
    """Colours multiplied by opacity, as they must be for shifting and mixing."""
    a = np.asarray(image).astype(np.float32).copy()
    a[..., :3] *= a[..., 3:] / 255
    return a


def picture(a):
    a = a.copy()
    a[..., :3] /= np.maximum(a[..., 3:], 1) / 255
    return Image.fromarray(np.clip(a, 0, 255).round().astype(np.uint8))


def moved(image, scale, dx, dy):
    big = image if scale == 1 else image.resize((round(W * scale), round(H * scale)), Image.BICUBIC)
    out = Image.new('RGBA', (W, H))
    out.paste(big, (-dx, -dy))
    return out


def line_up(image, target, box):
    """Size and place at which a frame covers the target best."""
    x0, y0, x1, y1 = box
    want, best = target[y0:y1:2, x0:x1:2], None
    for scale in (1, 0.96, 0.98, 1.02, 1.04):
        a = np.pad(pre(moved(image, scale, 0, 0)), ((40, 40), (40, 40), (0, 0)))
        near = (0, 0)
        for step, reach in ((4, 24), (1, 3)):
            cx, cy = near
            found = None
            for dy in range(cy - reach, cy + reach + 1, step):
                for dx in range(cx - reach, cx + reach + 1, step):
                    e = np.abs(a[40 + y0 + dy:40 + y1 + dy:2, 40 + x0 + dx:40 + x1 + dx:2] - want).mean()
                    if found is None or e < found[0]:
                        found = (e, dx, dy)
            near = found[1:]
        if best is None or found[0] < best[0] - 0.05:
            best = (found[0], scale, *near)
    return best


ys = np.mgrid[0:H, 0:W][0]
body = pre(cell(BODY))
frames = {}
for i in RUN:
    e, scale, dx, dy = line_up(cell(i), body, HEAD)
    print(f'frame {i}: head was off by {dx}, {dy} pixels, size {scale}')
    legs = np.clip((ys - WAIST) / 12 + 0.5, 0, 1)
    frames[i] = pre(moved(cell(i), scale, dx, dy)) * legs[..., None] + body * (1 - legs[..., None])
# All frames go up or down together until the lowest foot stands on the ground.
low = max(int(np.nonzero(f[..., 3].max(1) > 128)[0].max()) for f in frames.values()) + 1
result = {i: moved(picture(f), 1, 0, low - GROUND) for i, f in frames.items()}

for i, image in result.items():
    sheet.paste(image, (i % COLUMNS * W, i // COLUMNS * H))
sheet.save(OUT)
