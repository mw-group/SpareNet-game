# What is painted over the ground of the Mud Bed: the skin of a hollow, and the wet line along a shore. In the map both lie on the ground's own net (map/areas/mud.mjs writes them); here the skin
# is a flat piece for the hollows of the ending (shots.ts).
#   python3 art/hollow.py [folder of the parts]     -> pressed.glb
#   python3 art/hollow.py pictures                  -> the first pictures for both, since painted anew: sheets/hollow.png and sheets/shore.png
# hollow: 3.2 metres square, the rim an uneven oval 2.4 by 1.5; the top of the picture is its head, +z.
# shore: one stroke of a brush, x along the shore, the bottom of the picture in the water; it fades at both ends, so that strokes laid over each other make one line.
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))

if sys.argv[1:] == ['pictures']:
    from PIL import Image, ImageDraw, ImageFilter
    rng = np.random.default_rng(7); S = 1024; yy, xx = np.mgrid[0:S, 0:S]; u, v = (xx - S / 2) / (S / 2), (yy - S / 2) / (S / 2); ang = np.arctan2(u, -v)
    # A little uneven, not drawn with a compass.
    r = np.hypot(u, v) * (1 + 0.035 * np.sin(ang * 2 + 0.6) + 0.025 * np.sin(ang * 3 + 2) + 0.012 * np.sin(ang * 7)) / 0.625
    soft = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    # Strokes that all run to the head, and noise drawn out the same way.
    im = Image.new('L', (S, S), 128); d = ImageDraw.Draw(im)
    for _ in range(5200):
        x, y = rng.uniform(0, S, 2); l = rng.uniform(50, 130); bend = (x / S - 0.5) * 26 + rng.normal(0, 7); tone = int(np.clip(rng.normal(128, 34), 40, 215)); d.line([(x, y), (x + bend * 0.4, y - l * 0.5), (x + bend, y - l)], fill=tone, width=int(rng.integers(3, 8)))
    grain = (np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)), float) - 128) / 128
    grass, damp, wet = np.array([150, 134, 110.]), np.array([116, 100, 80.]), np.array([66, 54, 42.])
    ragged = r + grain * 0.045; inside = 1 - soft(0.86, 1.02, ragged)
    head = 0.5 + 0.5 * np.cos(ang); line = np.exp(-((ragged - 0.9) / 0.075) ** 2) * np.clip(0.25 + 0.95 * head ** 0.8 + 0.12 * np.sin(ang * 5 + 1), 0.15, 1)
    pale = np.exp(-(r / 0.5) ** 2)[..., None] * 0.45; base = damp * (1 - pale) + grass * pale; col = base * (1 + 0.3 * grain[..., None]); col = col * (1 - line[..., None] * 0.92) + wet * line[..., None] * 0.92
    # Outside only the shadow of a few blades of the rim, which lean outward.
    lip = np.exp(-((ragged - 1.09) / 0.07) ** 2) * np.clip(-grain * 1.6, 0, 0.45)
    alpha = np.clip(np.maximum(inside * (0.62 + 0.12 * grain) + line * 0.4, lip), 0, 0.97) * (1 - soft(1.3, 1.5, r))
    Image.fromarray(np.dstack([np.clip(col, 0, 255), alpha * 255]).astype(np.uint8), 'RGBA').resize((512, 512), Image.LANCZOS).save(HERE + '/../assets/sheets/hollow.png')
    # The shore: across the picture upwards from the water; darkest where the water ends, then damp, then nothing. Both ends fade.
    W, H = 256, 128; x = np.arange(W) / W * 2 * np.pi; wave = 0.05 * np.sin(x) + 0.035 * np.sin(2 * x + 1) + 0.02 * np.sin(5 * x); t = (1 - (np.arange(H) + 0.5) / H)[:, None] + wave[None, :]
    a = np.where(t < 0.2, soft(0.0, 0.2, t), 1 - soft(0.24, 0.9, t) ** 0.6); a = np.clip(a, 0, 1) * 0.9 * soft(0, 0.05, 1 - (np.arange(H) + 0.5) / H)[:, None] * soft(0, 0.06, (np.arange(H) + 0.5) / H)[:, None] * soft(0, 0.17, np.minimum(x, 2 * np.pi - x) / 2 / np.pi)[None, :]
    Image.fromarray(np.dstack([np.broadcast_to(wet, (H, W, 3)), a * 255]).astype(np.uint8), 'RGBA').save(HERE + '/../assets/sheets/shore.png')
    sys.exit()

sys.argv = [sys.argv[0], *(sys.argv[1:] or [os.path.dirname(HERE) + '/assets/parts'])]
source = open(HERE + '/ringtable.py').read().split('\nup = lambda')[0]; exec(source)  # only its read and write
# Flat, 3.2 metres square, as the picture is meant.
P, N, U = [], [], []; q = [((-1.6, 0, -1.6), (0, 1)), ((1.6, 0, -1.6), (1, 1)), ((1.6, 0, 1.6), (1, 0)), ((-1.6, 0, 1.6), (0, 0))]
for t in ((0, 2, 1), (0, 3, 2)): P.append([q[j][0] for j in t]); N.append([(0, 1, 0)] * 3); U.append([q[j][1] for j in t])
write('pressed', np.array(P, float), np.array(N, float), np.array(U, float))
