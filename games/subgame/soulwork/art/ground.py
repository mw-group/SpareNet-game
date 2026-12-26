"""The repeating grounds, 512 x 512, one picture for 4 x 4 metres (plain: 6 x 6; the walls runs, runs-old and well: 1024 x 1024 for 20 x 20; backprint: one mark on a wall, 4 x 4, not repeated; lead: 8 x 8; the low pan: low-paving 4 x 4, low-front 8 x 8, low-layer 16 x 8, low-layer-old 8 x 8):  python3 soulwork/art/ground.py <folder of the painted pictures> <folder for the results>

Only the lightness of the painting is kept. Its colour comes from one ramp from ink to paper, the same for the whole world, so that no ground
looks pinker or greener than the stone beside it. The numbers are middle lightness and strength of contrast."""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

INK, PAPER = np.array([29, 27, 25.]), np.array([226, 221, 211.])
GROUNDS = {'stone': (158, 1.1), 'earth': (146, 1.15), 'rock': (150, 1.1), 'planks': (140, 1.05), 'plain': (188, 1.2), 'ledge': (156, 1.15), 'runs': (166, 0.4), 'runs-old': (138, 0.45), 'black': (82, 3.2), 'lead': (196, 1.9), 'well': (74, 1.15),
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

# The hollow worn by a back: only the hollow itself with its rim, and the two of the heels, so that the stone of the wall goes on round them.
if os.path.exists(f'{src}/backprint.png'):
    im = Image.open(f'{src}/backprint.png').convert('L').resize((512, 512), Image.LANCZOS)
    a = ((np.asarray(im).astype(float) - 60) * 1.05 + 62).clip(27, 200)
    # Its outline in hundredths of the picture, left half; the right one is alike.
    half = [(50, 22), (42, 20.5), (33, 16.5), (25, 17), (19, 21), (17, 27), (19, 35), (24, 45), (25.5, 53), (22.5, 61), (20.5, 69), (22, 76), (27, 79.5), (50, 80.5)]
    mask = Image.new('L', (1024, 1024))
    draw = ImageDraw.Draw(mask)
    draw.polygon([(x * 10.24, y * 10.24) for x, y in half + [(100 - x, y) for x, y in half[::-1]]], fill=255)
    for x in (33, 67):
        draw.ellipse([(x - 8) * 10.24, 83.5 * 10.24, (x + 8) * 10.24, 98 * 10.24], fill=255)
    fade = np.asarray(mask.filter(ImageFilter.GaussianBlur(9)).resize((512, 512), Image.BOX)).astype(float)
    k = ((a - 27) / (220 - 27)).clip(0, 1)[..., None]
    out = np.concatenate([INK + (PAPER - INK) * k, fade[..., None]], 2)
    Image.fromarray(out.astype(np.uint8), 'RGBA').save(f'{dst}/backprint.png')
    print('backprint', a.mean().round(1), np.percentile(a, [5, 95]).round())
