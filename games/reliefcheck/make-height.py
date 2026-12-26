"""Makes the height pictures of the sample from its colour pictures:  python3 games/reliefcheck/make-height.py

The painted stone is light on the slabs and dark in the joints and cracks. The slabs are made the top, white and
quite flat, so that nothing swims on them; only the joints go down, over a slope a few centimetres wide (a picture
covers 4 m, so one dot is 8 mm). A steep rim is what breaks up at flat angles. Each picture is worked with its own
copies around it, so that the height repeats as the colour does."""
import os
import numpy as np
from PIL import Image, ImageFilter

here = os.path.dirname(os.path.abspath(__file__))


def make(name, darker, around, soft, slope, low, high, swell=0.0, down=1.0, least=0):
    """`darker`: how much darker than the stone within `around` dots a dot must be to count as joint. `slope`: the
    blur that turns the joints into slopes, tightened between `low` and `high`. `swell`: how much of the depth the
    broad light and dark of the brush takes, for a face without joints that should still not be a board. `down`: how far
    of the whole depth the joints go: cracks in a rock face are shallower than joints between slabs. `least`: see below."""
    im = Image.open(f'{here}/assets/{name}.jpg').convert('L')
    w, h = im.size
    wide = Image.new('L', (w * 3, h * 3))
    for x in range(3):
        for y in range(3):
            wide.paste(im, (x * w, y * h))
    fine = np.asarray(wide.filter(ImageFilter.GaussianBlur(soft))).astype(float)
    # What is clearly darker than the stone around it is joint; brush marks on the slabs are not.
    far = np.asarray(wide.filter(ImageFilter.GaussianBlur(around))).astype(float)
    joint = ((far - fine) > darker).astype(np.uint8) * 255
    if least:
        # Single dark specks are no cracks: only what has more joint around it stays.
        thick = np.asarray(Image.fromarray(joint, 'L').filter(ImageFilter.GaussianBlur(4))).astype(float) / 255
        joint = ((joint > 0) & (thick > least)).astype(np.uint8) * 255
    ramp = np.asarray(Image.fromarray(joint, 'L').filter(ImageFilter.GaussianBlur(slope))).astype(float)[h:h * 2, w:w * 2] / 255
    t = np.clip((ramp - low) / (high - low), 0, 1)
    height = 1 - down * t * t * (3 - 2 * t)
    if swell:
        broad = np.asarray(wide.filter(ImageFilter.GaussianBlur(9))).astype(float)[h:h * 2, w:w * 2]
        lo, hi = np.percentile(broad, 3), np.percentile(broad, 97)
        height *= 1 - swell * (1 - np.clip((broad - lo) / (hi - lo), 0, 1))
    Image.fromarray((height * 255).round().astype(np.uint8), 'L').save(f'{here}/assets/{name}-h.png')
    print(f'{name}-h.png', w, h, 'top', round(float((height > 0.95).mean()), 2), 'bottom', round(float((height < 0.05).mean()), 2), 'mean', round(float(height.mean()), 2))


make('stone', 30, 14, 1.2, 2.2, 0.1, 0.65)
# The wall of cut blocks: thin drawn joints.
make('ledge', 22, 10, 0.8, 1.8, 0.08, 0.6)
# The quiet wall: only its few cracks, and those shallow. A swell under the brush's darks was tried and made mud of it.
make('rock', 20, 10, 1.6, 2.6, 0.12, 0.7, down=0.6, least=0.17)
