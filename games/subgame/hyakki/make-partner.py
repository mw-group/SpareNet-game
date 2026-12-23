#!/usr/bin/env python3
"""The second hero: the finished pictures of the first one with everything red turned blue-green.

    python3 make-partner.py      (needs Pillow and numpy; run it again after the hero's pictures have changed)
"""
import os
import numpy as np
from PIL import Image

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'img')
TURN = 138  # of 256 steps round the colour wheel
for name in ('hero', 'heroBody', 'heroBack', 'heroArm', 'heroLeg'):
    picture = Image.open(os.path.join(HERE, name + '.png')).convert('RGBA')
    hsv = np.asarray(picture.convert('RGB').convert('HSV')).copy()
    hue = hsv[..., 0].astype(int)
    red = ((hue < 18) | (hue > 225)) & (hsv[..., 1] > 120)
    hsv[..., 0] = np.where(red, (hue + TURN) % 256, hue).astype(np.uint8)
    turned = np.asarray(Image.fromarray(hsv, 'HSV').convert('RGB'))
    alpha = np.asarray(picture)[..., 3]
    Image.fromarray(np.dstack([turned, alpha]), 'RGBA').save(os.path.join(HERE, name + '2.png'))
