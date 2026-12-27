"""The meadow of the Mud Bed and the hollow in it, made ready for the game: python3 soulwork/art/meadow.py <art-tool/build/soulwork-paint/meadow> <assets/sheets>   (painted after orders/meadow.txt)

Both get the same tone: brown like earth instead of violet, and a breath of green where a blade catches the light. The hollow fades away towards the border of its picture, so that it lies on the meadow without an edge;
its rim is at five eighths, as in art/hollow.py."""
import sys
import numpy as np
from PIL import Image

SRC, DST = sys.argv[1:3]; read = lambda n, s: np.asarray(Image.open(f'{SRC}/{n}.png').convert('RGB').resize((s, s), Image.LANCZOS)).astype(np.float32)
m, h = read('meadow', 1024), read('hollow', 512); k = np.array([195, 187, 176], np.float32) / m.mean((0, 1)); mean = m.mean((0, 1)) * k
# The whorls a little clearer than painted: from where the hero is seen the ground was one even tone.
m = mean + (m * k - mean) * 1.35; tips = np.clip((m.mean(2, keepdims=True) - mean.mean() - 8) / 24, 0, 1); m += tips * np.array([-9, 0, -11], np.float32); y, x = np.mgrid[:512, :512]; r = np.hypot(x - 255.5, y - 255.5) / 256; a = np.clip((0.97 - r) / 0.25, 0, 1); a = a * a * (3 - 2 * a)
Image.fromarray(np.clip(m + 0.5, 0, 255).astype(np.uint8)).save(f'{DST}/meadow.jpg', quality=90, subsampling=0)
h *= k; grey = h.mean(2, keepdims=True); h += (grey - h) * np.clip((165 - grey) / 60, 0, 1) * 0.45  # the light of the game makes dark brown orange
Image.fromarray(np.dstack([np.clip(h + 0.5, 0, 255), a * 255]).astype(np.uint8)).save(f'{DST}/hollow.png')
