"""The repeating grounds, 512 x 512, one picture for 4 x 4 metres (plain: 6 x 6; the walls runs, runs-old and well: 1024 x 1024 for 20 x 20; backprint: one mark on a wall, 4 x 4, not repeated; the low pan: low-paving 4 x 4, low-front 8 x 8, low-layer 16 x 8, low-layer-old 8 x 8):  python3 soulwork/art/ground.py <folder of the painted pictures> <folder for the results>

Only the lightness of the painting is kept. Its colour comes from one ramp from ink to paper, the same for the whole world, so that no ground
looks pinker or greener than the stone beside it. The numbers are middle lightness and strength of contrast."""
import os
import sys
import numpy as np
from PIL import Image

INK, PAPER = np.array([29, 27, 25.]), np.array([226, 221, 211.])
GROUNDS = {'stone': (158, 1.1), 'earth': (146, 1.15), 'rock': (150, 1.1), 'planks': (140, 1.05), 'plain': (188, 1.2), 'ledge': (156, 1.15), 'runs': (166, 0.4), 'runs-old': (138, 0.45), 'black': (82, 3.2), 'lead': (214, 1.5), 'well': (74, 1.15),
           'low-paving': (112, 1.25), 'low-front': (94, 1.75), 'low-layer': (92, 1.2), 'low-layer-old': (84, 1.2)}
# Those that are not 512 x 512: width and height.
SIZES = {'runs': (1024, 1024), 'runs-old': (1024, 1024), 'well': (1024, 1024), 'low-front': (1024, 1024), 'low-layer': (1024, 512)}

src, dst = sys.argv[1:3]
for name, (middle, strength) in GROUNDS.items():
    if not os.path.exists(f'{src}/{name}.png'):
        continue
    im = Image.open(f'{src}/{name}.png').convert('L')
    w, h = im.size
    p, q = SIZES.get(name, (512, 512))
    # Shrunk with its own neighbours around it, so that the borders still fit each other.
    wide = Image.new('L', (w * 3, h * 3))
    for x in range(3):
        for y in range(3):
            wide.paste(im, (x * w, y * h))
    a = np.asarray(wide.resize((p * 3, q * 3), Image.LANCZOS)).astype(float)[q:q * 2, p:p * 2]
    a = ((a - a.mean()) * strength + middle).clip(20, 235)
    if name == 'well':
        # The few pale edges are held back: at full strength one would count the repeats of the picture.
        a = np.where(a > middle + 14, middle + 14 + (a - middle - 14) * 0.45, a)
    k = ((a - 27) / (220 - 27)).clip(0, 1)[..., None]
    out = INK + (PAPER - INK) * k
    if name == 'low-layer':
        # The lamps behind the panes are the only colour down there.
        c = np.asarray(Image.open(f'{src}/{name}.png').convert('RGB').resize((p, q), Image.LANCZOS)).astype(float)
        lit = ((c[..., 0] - c[..., 2] - 40) / 30).clip(0, 1)[..., None]
        out = out * (1 - lit) + c * 0.95 * lit
    Image.fromarray(out.astype(np.uint8)).save(f'{dst}/{name}.jpg', quality=90)
    print(name, a.mean().round(1), np.percentile(a, [5, 95]).round())

# The hollow worn by a back lies on the wall of the well like a stain: its rim fades out, so that no square shows.
if os.path.exists(f'{src}/backprint.png'):
    a = np.asarray(Image.open(f'{src}/backprint.png').convert('L').resize((512, 512), Image.LANCZOS)).astype(float)
    middle, strength = GROUNDS['well']
    rim = np.concatenate([a[:20].ravel(), a[-20:].ravel(), a[:, :20].ravel(), a[:, -20:].ravel()]).mean()
    a = ((a - rim) * 1.5 + middle).clip(20, 235)
    k = ((a - 27) / (220 - 27)).clip(0, 1)[..., None]
    to_rim = np.minimum(np.arange(512), np.arange(512)[::-1]) / 60
    fade = np.minimum(to_rim[None], to_rim[:, None]).clip(0, 1)
    fade = fade * fade * (3 - 2 * fade)
    out = np.concatenate([INK + (PAPER - INK) * k, fade[..., None] * 255], 2)
    Image.fromarray(out.astype(np.uint8), 'RGBA').save(f'{dst}/backprint.png')
    print('backprint', a.mean().round(1), np.percentile(a, [5, 95]).round())
