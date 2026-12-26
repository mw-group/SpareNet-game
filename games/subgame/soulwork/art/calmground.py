"""Two grounds put right without painting them anew: python3 art/calmground.py [folder of assets/sheets]
lead: the skin of cooling lead lies flat and milky; the folds are pieces of their own along the walls (joints.ts), not a pattern that repeats like a dry river bed.
slabs: every stone is one flat stone between dark joints; the light and dark patches on it are no hollows.
Run it once on the pictures as they were painted (07's commit 909c158a), not on its own result."""
import sys
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
S = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / 'assets/sheets'

def tiled(a, f):
    """A filter on a picture that repeats."""
    h, w = a.shape; im = Image.fromarray(np.tile(np.clip(a, 0, 255).round().astype(np.uint8), (3, 3))); return np.asarray(f(im)).astype(float)[h:2 * h, w:2 * w]
def soft(a, r):
    """The same without rounding: through the waves of the picture."""
    h, w = a.shape; fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]; return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * r) ** 2 * (fx ** 2 + fy ** 2)), s=a.shape)
grow = lambda n: lambda im: im.filter(ImageFilter.MaxFilter(n))
def save(rgb, name): Image.fromarray(np.clip(rgb, 0, 255).round().astype(np.uint8)).save(S / name, quality=92, subsampling=0)

# ───── lead ─────
P = np.asarray(Image.open(S / 'lead.jpg').convert('RGB')).astype(float); g = P.mean(2)
fold = (np.abs(soft(g, 1.2) - np.median(g)) > 9).astype(float) * 255; mask = soft(tiled(fold, grow(17)), 3) / 255; mask = np.clip(mask * 1.6, 0, 1)[..., None]
fresh = np.random.default_rng(3); tone = np.median(P.reshape(-1, 3), 0)
def waves(r, k): n = soft(fresh.normal(size=g.shape), r); return n / n.std() * k
# The grain of the paper is taken from the picture itself, a quarter further on where a fold lies.
grain = P - np.stack([soft(P[..., c], 3) for c in range(3)], 2); by = (int(g.shape[0] * 0.31), int(g.shape[1] * 0.45)); other = np.roll(grain, by, (0, 1)); bad = np.roll(mask, by, (0, 1)); grain = grain * (1 - mask) + other * mask * (1 - bad) + waves(0.7, 1.6)[..., None] * mask * bad
h, w = g.shape; y, x = np.mgrid[0:h, 0:w]; bend = waves(38, 1.0); milk = np.sin(2 * np.pi * (2 * y / h) + bend * 1.7) * 1.8 + waves(26, 1.7)
save(tone + milk[..., None] + grain * 0.9, 'lead.jpg'); Image.new('L', (256, 256), 255).save(S / 'lead-h.png')

# ───── slabs ─────
P = np.asarray(Image.open(S / 'slabs.jpg').convert('RGB')).astype(float); g = P.mean(2); thin = tiled(g, lambda im: im.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.MinFilter(17))) - g
on = np.clip((soft(thin, 1.0) - 16) / 16, 0, 1) > 0.62
# A joint is long: what hangs together over many pixels is one, a brush stroke within a stone is not.
seen = np.zeros(on.shape, int); sizes = [0]
for y0, x0 in zip(*np.nonzero(on)):
    if seen[y0, x0]: continue
    n = len(sizes); q = deque([(y0, x0)]); seen[y0, x0] = n; c = 0
    while q:
        a, b = q.popleft(); c += 1
        for d in range(-2, 3):
            for e in range(-2, 3):
                u, v = (a + d) % on.shape[0], (b + e) % on.shape[1]
                if on[u, v] and not seen[u, v]: seen[u, v] = n; q.append((u, v))
    sizes.append(c)
keep = np.isin(seen, [n for n, c in enumerate(sizes) if n and c > 1200]) * 255.0; print('joints', sorted(sizes)[-5:]); joint = np.clip(soft(tiled(keep, grow(3)), 1.3) / 255 * 1.15, 0, 1)
broad = np.stack([soft(P[..., c], 9) for c in range(3)], 2); mean = P.reshape(-1, 3).mean(0); near = np.clip(soft(tiled(keep, grow(3)), 9) / 255 * 1.5, 0, 1)
flat = mean + (broad - mean) * 0.45 + (P - broad) * 0.7
save(flat * (1.05 - 0.16 * near[..., None]) * (1 - 0.4 * joint[..., None]), 'slabs.jpg')
up = 1 - np.clip(soft(joint, 1.2), 0, 1); up = up * up * (3 - 2 * up); Image.fromarray((up * 255).round().astype(np.uint8)).resize((g.shape[1] // 2, g.shape[0] // 2), Image.BOX).save(S / 'slabs-h.png')
