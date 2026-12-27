# What is painted over the ground of the Mud Bed: the skin of a hollow, and the wet line along a shore (map/areas/mud.mjs lays both, `lays`).
#   python3 art/hollow.py [folder of the parts]     -> lair.glb, pressed.glb and shore.glb
#   python3 art/hollow.py pictures                  -> first pictures for both, sheets/hollow.png and sheets/shore.png
# hollow: one wide and long where its rim is, in the picture at 0.625 of the way from the middle to the border; the top of the picture is its head, +z.
# lair: the ground of the hollow itself, round and without folds, to be painted with the picture of the land; map/areas/mud.mjs has the same shape, coarser, for the feet.
#   pressed is its skin, a finger above it. The outermost ring of the lair lies under the land round it, so that no light comes through.
# shore: one stroke of a brush, one long (x) and one wide (z), z 0 in the water; it fades at both ends, so that strokes laid over each other make one line.
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
RINGS, SIDES, REACH, OVER = [(1.6, 0), (1.3, 0.012), (1.08, 0.026), (0.95, 0.008), (0.84, -0.043), (0.72, -0.093), (0.56, -0.124), (0.3, -0.134)], 24, 1.6, 0.012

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
def tri(P, N, U, corners, places):
    a, b, c = (np.array(q, float) for q in corners); n = np.cross(b - a, c - a)
    if n[1] < 0: corners, places, n = corners[::-1], places[::-1], -n
    P.append(corners); N.append([n / np.linalg.norm(n)] * 3); U.append(places)
# Its light: rounder than its shape, and only half as strong, like the land's.
def normal(n, i):
    lo, hi = RINGS[min(n + 1, len(RINGS) - 1)], RINGS[max(n - 1, 0)]; g = 0 if n in (0, len(RINGS) - 1) or hi[0] == lo[0] else (hi[1] - lo[1]) / (hi[0] - lo[0]) * 0.55; w = (i + 0.5) / SIDES * 2 * np.pi; v = np.array([-g * np.sin(w), 1, -g * np.cos(w)]); return v / np.linalg.norm(v)
def shell(over, tuck):
    P, N, U = [], [], []
    def put(q):
        a, b, c = (np.array(v[0], float) for v in q)
        if np.cross(b - a, c - a)[1] < 0: q = q[::-1]
        P.append([v[0] for v in q]); N.append([v[1] for v in q]); U.append([v[2] for v in q])
    def at(n, i):
        k, y = RINGS[n]; w = (i + 0.5) / SIDES * 2 * np.pi; x, z = np.sin(w) * k, np.cos(w) * k; return (x, y + over, z), normal(n, i), (0.5 + x / REACH / 2, 0.5 - z / REACH / 2)
    for i in range(SIDES):
        for n in range(len(RINGS) - 1):
            q = [at(n, i), at(n, i + 1), at(n + 1, i + 1), at(n + 1, i)]; put([q[0], q[1], q[2]]); put([q[0], q[2], q[3]])
        n = len(RINGS) - 1; put([at(n, i), at(n, i + 1), ((0, RINGS[-1][1] + over, 0), (0, 1, 0), (0.5, 0.5))])
        if tuck:
            a, b = at(0, i), at(0, i + 1); out = lambda v: ((v[0][0] * 1.05, -0.02, v[0][2] * 1.05), v[1], v[2]); put([out(a), out(b), b]); put([out(a), b, a])
    return np.array(P, float), np.array(N, float), np.array(U, float)
write('lair', *shell(0, True)); write('pressed', *shell(OVER, False))
P, N, U = [], [], []; q = [((0, 0, 0), (0, 0.99)), ((1, 0, 0), (1, 0.99)), ((1, 0, 1), (1, 0.01)), ((0, 0, 1), (0, 0.01))]
for t in ((0, 1, 2), (0, 2, 3)): tri(P, N, U, [q[j][0] for j in t], [q[j][1] for j in t])
write('shore', np.array(P, float), np.array(N, float), np.array(U, float))
