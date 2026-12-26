"""Makes the height pictures of the sample from its colour pictures:  python3 games/reliefcheck/make-height.py

The painted stone is light on the slabs and dark in the joints, cracks and brush marks, so lightness stands in for
height: the lightest half is the top, the ink goes down, and the brush's darks on a slab make it worn and uneven.
Nothing is flattened and no rim is softened by rule: that was tried (flat slabs with eased rims, slabs set at
different levels) and looked worse than this. The picture is smoothed with its own copies around it, so that the
height repeats as the colour does."""
import os
import numpy as np
from PIL import Image, ImageFilter

here = os.path.dirname(os.path.abspath(__file__))
for name in ('stone', 'ledge', 'rock'):
    im = Image.open(f'{here}/assets/{name}.jpg').convert('L')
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
    Image.fromarray((height * 255).round().astype(np.uint8), 'L').save(f'{here}/assets/{name}-h.png')
    print(f'{name}-h.png', w, h, 'share at the top', round(float((height > 0.98).mean()), 2))
