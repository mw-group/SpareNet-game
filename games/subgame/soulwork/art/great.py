"""The parts of the great balance and the hills as ink with transparency, cut to their outline:
  python3 soulwork/art/great.py <folder with beam, white, lead, pillar .png> <folder with hills.png> <folder for the results>

What is as light as the paper is clear. The ink is as strong as painted; whoever places the pictures in haze makes it stronger there."""
import sys
import numpy as np
from PIL import Image

INK = (40, 38, 35)
SIZES = {'beam': (2048, 256), 'white': (512, 1024), 'lead': (512, 1024), 'pillar': (512, 1024), 'hills': (2048, 512)}

great, far, dst = sys.argv[1:4]
for name, size in SIZES.items():
    im = np.asarray(Image.open(f'{far if name == "hills" else great}/{name}.png').convert('RGB')).astype(float)
    paper = np.median(im[:20].reshape(-1, 3), 0)
    a = ((1 - (im / paper).mean(2)) / (1 - np.mean(INK) / paper.mean())).clip(0, 1)
    a = np.where(a < 0.02, 0, a)
    if name != 'hills':
        ys, xs = np.where(a > 0.03)
        a = np.pad(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 4)
        print(name, 'outline, width : height =', round(a.shape[1] / a.shape[0], 3))
    out = Image.new('RGBA', size, INK + (0,))
    out.putalpha(Image.fromarray((a * 255).astype(np.uint8)).resize(size, Image.LANCZOS))
    out.save(f'{dst}/{name}.png')
