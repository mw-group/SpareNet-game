"""Makes the height picture of the sample from its colour picture:  python3 games/reliefcheck/make-height.py

The painted stone is light on the slabs and dark in the joints and cracks. The slabs are made the top, white and
quite flat, so that nothing swims on them; only the joints go down, over a slope about 3 to 4 cm wide (the picture
covers 4 m, so one dot is 8 mm). A steep rim is what breaks up at flat angles. The picture is worked with its own
copies around it, so that the height repeats as the colour does."""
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
soft = np.asarray(wide.filter(ImageFilter.GaussianBlur(1.2))).astype(float)
# What is clearly darker than the stone around it is joint; brush marks on the slabs are not.
around = np.asarray(wide.filter(ImageFilter.GaussianBlur(14))).astype(float)
joint = ((around - soft) > 30).astype(np.uint8) * 255
# Blurred, then tightened: a slope of about four dots on each side of a joint.
ramp = np.asarray(Image.fromarray(joint, 'L').filter(ImageFilter.GaussianBlur(2.2))).astype(float)[h:h * 2, w:w * 2] / 255
t = np.clip((ramp - 0.1) / (0.65 - 0.1), 0, 1)
height = 1 - t * t * (3 - 2 * t)
Image.fromarray((height * 255).round().astype(np.uint8), 'L').save(f'{here}/assets/stone-h.png')
print('stone-h.png', w, h, 'flat top', round(float((height > 0.98).mean()), 2), 'bottom', round(float((height < 0.05).mean()), 2))
