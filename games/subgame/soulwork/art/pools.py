# The lead that was poured out and lies cold on the ground: painted skin (paint/ground-lead.jpg) and gloss (sheets/cast.jpg) laid into two
# outlines, a broad one and a long one, on one sheet with clear surroundings; between them a strip of wet ink, black and smooth, with the sky on it. Run: python3 art/pools.py <assets>
import json
import struct
import sys
import numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
HERE = Path(__file__).resolve().parent
rng = np.random.default_rng(12)
grey = lambda f, box=None: np.asarray((Image.open(f).convert('L').crop(box) if box else Image.open(f).convert('L')), np.float32) / 255
blur = lambda a, r: np.asarray(Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
SKIN = grey(HERE / 'paint/ground-lead.jpg'); SKIN = SKIN - blur(SKIN, 26); SKIN = np.where(SKIN < -0.1, -0.1 + (SKIN + 0.1) * 0.35, SKIN)  # its few black specks and slits are too much for so small a thing
GLOSS = grey(HERE.parent / 'assets/sheets/cast.jpg', (8, 40, 504, 280))
def noise(h, w, sy, sx):
    a = rng.random((max(2, int(h / sy) + 3), max(2, int(w / sx) + 3))).astype(np.float32)
    return np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC))
def pick(a, y, x):
    h, w = a.shape; y = np.abs((y + h) % (2 * h) - h).clip(0, h - 1); x = np.abs((x + w) % (2 * w) - w).clip(0, w - 1); return a[y.astype(int), x.astype(int)]
def outline(wide, long, per, tongues, seed):
    """How far inside its edge every dot is, in metres, `per` dots a metre, running down the picture; and where that dot is."""
    global rng; rng = np.random.default_rng(seed); w, h = int(wide * per), int(long * per); v, u = np.mgrid[0:h, 0:w].astype(np.float32); m, t = (u + 0.5) / per - wide / 2, (v + 0.5) / per
    # Blunt where it was poured, tongues where it came to a stand.
    x = np.linspace(-1, 1, w); front = long - 0.1 - 0.16 * long / 2.6 * (1 - np.clip(1 - np.abs(np.interp(x, tongues[0], tongues[1])), 0, 1)) - 0.55 * wide / 2 * np.abs(x) ** 3
    lump = lambda n, s: np.interp(np.linspace(0, n, h), np.arange(n + 1), rng.random(n + 1)) * s
    n = int(long / 0.34); side = [wide / 2 - 0.02 - blur(np.repeat(((lump(n, 0.15 * wide ** 0.8) + lump(n * 3, 0.05)))[:, None], 9, 1), 14)[:, 4] for _ in (0, 1)]
    a = np.minimum(side[0][:, None] + m, side[1][:, None] - m); b = np.minimum(front[None, :] - t, t - 0.05 - 0.28 * wide / 2 * np.abs(x[None, :]) ** 2.5); r = 0.45; k = np.clip(0.5 + 0.5 * (b - a) / r, 0, 1); d = b * (1 - k) + a * k - r * k * (1 - k)
    d += (noise(h, w, per * 0.13, per * 0.13) - 0.5) * 0.09 + (noise(h, w, per * 0.035, per * 0.035) - 0.5) * 0.022
    return d, m, t, w, h
def pool(wide, long, per, tongues, seed):
    d, m, t, w, h = outline(wide, long, per, tongues, seed)
    # The skin: painted folds, bent the way it ran, thrown up closer where it was stopped.
    bow = 0.32 * wide * (2 * m / wide) ** 2; s = SKIN.shape[0] / 1.9; drift = (noise(h, w, per * 0.5, per * 0.5) - 0.5) * 0.12
    folds = pick(SKIN, (t + bow + drift + seed * 0.37) * s * 1.05, (m + wide / 2 + drift) * s * 0.9 + seed * 190) + 0.6 * pick(SKIN, (t * 1.6 + bow * 1.9 + 0.8) * s, (m * 1.3 + 2 + drift) * s)
    # The gloss: broad and streaked across, the way the sky lies on metal.
    g = pick(GLOSS, (t + bow * 0.7 + drift * 2) * 190, (m + wide / 2) * 300 + seed * 90); g = blur(g, 1.2); big = noise(h, w, per * 0.36, per * 0.8); shine = np.clip((g - 0.36) * 1.9, 0, 1) * np.clip((big - 0.2) * 2.4, 0, 1)
    tone = 0.5 + 0.16 * (noise(h, w, per * 0.3, per * 0.45) - 0.5) + 0.5 * shine + folds * 1.5
    # The rim: thick and round, a bright line on its shoulder, ink below that is broad here and thin there.
    ink = 0.018 + 0.055 * np.clip(noise(h, w, per * 0.4, per * 0.4) * 1.7 - 0.45, 0, 1); rim = np.clip((d - 0.004) / ink, 0, 1); tone = tone * rim ** 0.8 + 0.085 * (1 - rim ** 0.8)
    tone += 0.3 * np.exp(-((d - ink * 1.5 - 0.012) / 0.012) ** 2) * np.clip(noise(h, w, per * 0.22, per * 0.22) * 2.2 - 0.75, 0, 1) - 0.1 * np.exp(-((d - ink * 1.5 - 0.055) / 0.03) ** 2)
    tone += (rng.random((h, w)) - 0.5) * 0.035
    alpha = np.clip(d / 0.012 + 0.5, 0, 1); soft = np.clip((d + 0.05) / 0.05, 0, 1) ** 2 * 0.4  # a breath of ink on the ground beside it
    return np.clip(tone, 0.05, 0.86) * (alpha > 0), np.maximum(alpha, soft * (0.4 + 0.6 * noise(h, w, per * 0.2, per * 0.2)))
def ink(wide, long, per, tongues, seed):
    d, m, t, w, h = outline(wide, long, per, tongues, seed)
    d = np.minimum(d + 0.045, np.minimum(wide / 2 - np.abs(m), np.minimum(t, long - t)) - 0.012 - 0.02 * noise(h, w, per * 0.1, per * 0.1))  # as wide as the ground it makes slippery
    # Drops that flew ahead and to the sides.
    for _ in range(26):
        r = 0.012 + 0.03 * rng.random() ** 2; x, y = (rng.random() - 0.5) * (wide - 2 * r), long * (0.55 + 0.42 * rng.random()) - r; d = np.maximum(d, r - np.hypot(m - x, (t - y) * 0.7))
    # Black, a little lighter where it is thin. The sky lies on it: one broad pale breath, brushed out the way it ran, and a few fine lines beside it that swell and thin like strokes.
    big = noise(h, w, per * 0.75, per * 0.3); streak = pick(GLOSS, (m + wide / 2) * 250 + seed * 20, t * 90 + seed * 70); inside = np.clip((d - 0.03) / 0.07, 0, 1); inside = inside * inside * (3 - 2 * inside)
    tone = 0.07 + 0.045 * noise(h, w, per * 0.3, per * 0.2) + inside * np.clip((big - 0.48) / 0.4, 0, 1) ** 1.3 * (0.12 + 0.75 * np.clip(blur(streak, 1.5) - 0.22, 0, 1))
    for k, (at, a, b) in enumerate(((-0.16, 0.25, 1.35), (0.13, 1.1, 2.1), (-0.05, 1.9, 2.95), (0.2, 0.45, 0.85))):
        run = np.clip((t - a) / (b - a), 0, 1); thick = 0.004 + 0.013 * np.maximum(0, np.sin(np.pi * run)) * (0.5 + 0.5 * np.sin(run * 11 + k * 2)); line = at * wide + 0.035 * np.sin(t * 3.1 + k * 1.7) + 0.012 * np.sin(t * 9 + k)
        tone += 0.5 * np.clip((thick - np.abs(m - line)) / 0.006 + 0.5, 0, 1) * np.maximum(0, np.sin(np.pi * run)) ** 0.6 * np.clip(noise(h, w, per * 0.11, per * 0.05) * 2 - 0.35, 0, 1) * inside
    # It stands up at its edge: a thin line of light just inside, broken.
    tone += 0.42 * np.exp(-((d - 0.026) / 0.008) ** 2) * np.clip(noise(h, w, per * 0.2, per * 0.2) * 2.6 - 0.95, 0, 1)
    tone += (rng.random((h, w)) - 0.5) * 0.02
    alpha = np.clip(d / 0.01 + 0.5, 0, 1); soft = np.clip((d + 0.075) / 0.075, 0, 1) ** 1.6 * 0.55 * np.clip((wide / 2 - np.abs(m)) / 0.04, 0, 1)  # what the ground drinks of it
    return np.clip(tone, 0.05, 0.8) * (alpha > 0), np.maximum(alpha, soft * (0.35 + 0.65 * noise(h, w, per * 0.12, per * 0.12)))
def put(sheet, one, box):
    c, a = one; c = np.maximum(c, 0.06); rgb = np.stack([c * 1.0, c * 0.985, c * 0.955, a], -1); im = Image.fromarray(np.uint8(np.clip(rgb, 0, 1) * 255), 'RGBA').transpose(Image.ROTATE_90)
    x, y, w, h = box; im = im.resize((w, h), Image.LANCZOS); sheet.paste(im, (x, y))
if __name__ == '__main__':
    S = Image.new('RGBA', (512, 512), (16, 16, 15, 0))
    put(S, pool(2, 2.6, 400, ([-1, -0.62, -0.3, 0.12, 0.5, 0.8, 1], [1, 0.25, 0.75, 0, 0.55, 0.3, 1]), 3), (0, 0, 512, 200))
    put(S, ink(0.9, 3.4, 400, ([-1, -0.7, -0.35, 0, 0.3, 0.65, 1], [1, 0.4, 0.9, 0.1, 0.7, 0, 1]), 12), (0, 202, 512, 96))
    L = Image.new('RGBA', (1024, 104), (16, 16, 15, 0)); put(L, pool(1.2, 6, 340, ([-1, -0.5, 0.1, 0.6, 1], [1, 0.5, 0, 0.6, 1]), 8), (0, 2, 1024, 100))
    S.paste(L.crop((0, 0, 512, 104)), (0, 300)); S.paste(L.crop((512, 0, 1024, 104)), (0, 408)); S.save(Path(sys.argv[1]) / 'sheets/pools.png')
    # Flat pieces, a metre wide and running from z 0 to z 1; the long one takes two strips of the sheet.
    def flat(name, strips):
        pos, uv, ix = [], [], []
        for k, (x, y, w, h) in enumerate(strips):
            n = len(strips); e = 0.5 / 512
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)): pos.append((b - 0.5, 0, (k + a) / n)); uv.append(((x + a * w) / 512 + e * (1 - 2 * a), (y + (1 - b) * h) / 512 + e * (2 * b - 1)))
            ix += [4 * k + i for i in (0, 1, 2, 0, 2, 3)]
        P = b''.join(struct.pack('<3f', *p) for p in pos); N = struct.pack('<3f', 0, 1, 0) * len(pos); U = b''.join(struct.pack('<2f', *u) for u in uv); I = b''.join(struct.pack('<H', i) for i in ix); I += b'\0' * (-len(I) % 4); B = P + N + U + I; views, at = [], 0
        for part, t in ((P, 34962), (N, 34962), (U, 34962), (I, 34963)): views.append({'buffer': 0, 'byteOffset': at, 'byteLength': len(part), 'target': t}); at += len(part)
        acc = [{'bufferView': i, 'componentType': 5126, 'count': len(pos), 'type': t} for i, t in enumerate(('VEC3', 'VEC3', 'VEC2'))]; acc[0].update(min=[min(p[k] for p in pos) for k in range(3)], max=[max(p[k] for p in pos) for k in range(3)]); acc.append({'bufferView': 3, 'componentType': 5123, 'count': len(ix), 'type': 'SCALAR'})
        H = json.dumps({'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': name}], 'materials': [{'name': name, 'doubleSided': True, 'pbrMetallicRoughness': {'metallicFactor': 0, 'roughnessFactor': 1}}], 'meshes': [{'name': name, 'primitives': [{'attributes': {'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2}, 'indices': 3, 'material': 0}]}], 'buffers': [{'byteLength': len(B)}], 'bufferViews': views, 'accessors': acc}).encode(); H += b' ' * (-len(H) % 4)
        (Path(sys.argv[1]) / f'models/{name}.glb').write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(H) + len(B)) + struct.pack('<I4s', len(H), b'JSON') + H + struct.pack('<I4s', len(B), b'BIN\0') + B)
    flat('pool-wide', [(0, 0, 512, 200)]); flat('pool-ink', [(0, 202, 512, 96)]); flat('pool-long', [(0, 300, 512, 104), (0, 408, 512, 104)])
