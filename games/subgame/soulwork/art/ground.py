"""The repeating grounds, 512 x 512, one picture for 4 x 4 metres (plain: 6 x 6; the walls runs and runs-old: 1024 x 1024 for 20 x 20):  python3 soulwork/art/ground.py <folder of the painted pictures> <folder for the results>

Only the lightness of the painting is kept. Its colour comes from one ramp from ink to paper, the same for the whole world, so that no ground
looks pinker or greener than the stone beside it. The numbers are middle lightness and strength of contrast."""
import os
import sys
import numpy as np
from PIL import Image

INK, PAPER = np.array([29, 27, 25.]), np.array([226, 221, 211.])
GROUNDS = {'stone': (158, 1.1), 'earth': (146, 1.15), 'rock': (150, 1.1), 'planks': (140, 1.05), 'plain': (188, 1.2), 'ledge': (156, 1.15), 'runs': (166, 0.4), 'runs-old': (138, 0.45), 'black': (82, 3.2), 'lead': (214, 1.5)}

src, dst = sys.argv[1:3]
for name, (middle, strength) in GROUNDS.items():
    if not os.path.exists(f'{src}/{name}.png'):
        continue
    im = Image.open(f'{src}/{name}.png').convert('L')
    w, h = im.size
    k = 1024 if name.startswith('runs') else 512
    # Shrunk with its own neighbours around it, so that the borders still fit each other.
    wide = Image.new('L', (w * 3, h * 3))
    for x in range(3):
        for y in range(3):
            wide.paste(im, (x * w, y * h))
    a = np.asarray(wide.resize((k * 3, k * 3), Image.LANCZOS)).astype(float)[k:k * 2, k:k * 2]
    a = ((a - a.mean()) * strength + middle).clip(20, 235)
    k = ((a - 27) / (220 - 27)).clip(0, 1)[..., None]
    Image.fromarray((INK + (PAPER - INK) * k).astype(np.uint8)).save(f'{dst}/{name}.jpg', quality=90)
    print(name, a.mean().round(1), np.percentile(a, [5, 95]).round())
