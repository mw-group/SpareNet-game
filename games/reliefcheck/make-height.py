"""Makes the height picture of the sample from its colour picture:  python3 games/reliefcheck/make-height.py

The painted stone is light on the slabs and dark in the joints and cracks, so lightness stands in for height: the
slabs are the top (white, and flat, so that nothing swims on them), the ink lines go down. The picture is smoothed
with its own copies around it, so that the height repeats as the colour does."""
import os
import numpy as np
from PIL import Image, ImageFilter

here = os.path.dirname(os.path.abspath(__file__))
im = Image.open(f'{here}/assets/stone.jpg').convert('L')
w, h = im.size
wide = Image.new('L', (w * 3, h * 3))
for x in range(3):
    for y in range(3):
        wide.paste(im, (x * w, y * h))
soft = np.asarray(wide.filter(ImageFilter.GaussianBlur(1.6))).astype(float)[h:h * 2, w:w * 2]
low, top = np.percentile(soft, 3), np.percentile(soft, 55)
height = np.clip((soft - low) / (top - low), 0, 1)
# A soft shoulder instead of a hard rim: steep walls are what breaks up at flat angles.
height = height * height * (3 - 2 * height)
Image.fromarray((height * 255).round().astype(np.uint8), 'L').save(f'{here}/assets/stone-h.png')
print('stone-h.png', w, h, 'share at the top', round(float((height > 0.98).mean()), 2))
