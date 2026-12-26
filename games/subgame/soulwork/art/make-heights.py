"""Makes the height pictures of the carved floors from their colour pictures:  python3 games/subgame/soulwork/art/make-heights.py

The way of games/reliefcheck/make-height.py, first version, which is the one that was chosen: lightness stands in for
height, the lightest half is the top, the ink goes down, nothing is flattened by rule. The result is kept at half the
size of the colour picture: it is smooth anyway (a millimetre off on average), and there are 150 MB for all pictures."""
import os
import numpy as np
from PIL import Image, ImageFilter

sheets = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sheets')
for name in ('stone', 'rock', 'ledge'):
    im = Image.open(f'{sheets}/{name}.jpg').convert('L')
    w, h = im.size
    wide = Image.new('L', (w * 3, h * 3))
    for x in range(3):
        for y in range(3):
            wide.paste(im, (x * w, y * h))
    soft = np.asarray(wide.filter(ImageFilter.GaussianBlur(1.6))).astype(float)[h:h * 2, w:w * 2]
    low, top = np.percentile(soft, 3), np.percentile(soft, 55)
    height = np.clip((soft - low) / (top - low), 0, 1)
    # A soft shoulder instead of a hard rim.
    height = height * height * (3 - 2 * height)
    out = Image.fromarray((height * 255).round().astype(np.uint8), 'L').resize((w // 2, h // 2), Image.BOX)
    out.save(f'{sheets}/{name}-h.png')
    print(f'{name}-h.png', out.size)
