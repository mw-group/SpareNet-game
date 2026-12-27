# The lead that clings to the hero's shins once he has sunk into it: models/lead-coat.glb, one piece for either leg, hung on the bone of the shin
# (y 0 the knee, y 0.436 the ankle). It stands a finger off the widest leggings of all sets, as measured over walk, run, roll, heavy blow and rest.
# Its picture is made of sheets/lead.jpg, the skin of the lead floor, and sheets/cast.jpg. Run in soulwork/: python3 art/leadcoat.py [out.glb]
import io, json, struct, sys
import numpy as np
from PIL import Image

# How far leggings reach from the bone, in millimetres: a row each 3 cm from y 0.175 on down, 24 directions from z towards x.
REACH = np.array([
    [58, 57, 59, 56, 62, 63, 69, 72, 80, 82, 86, 88, 89, 88, 79, 80, 73, 70, 63, 62, 56, 55, 54, 56],
    [55, 54, 56, 53, 59, 60, 67, 70, 77, 80, 84, 86, 87, 85, 77, 78, 70, 67, 61, 59, 53, 52, 51, 53],
    [54, 52, 55, 51, 57, 59, 65, 69, 75, 77, 82, 83, 84, 83, 75, 75, 68, 65, 59, 58, 52, 51, 50, 52],
    [51, 49, 52, 49, 54, 56, 62, 65, 70, 73, 80, 78, 79, 78, 72, 71, 64, 62, 56, 55, 49, 48, 47, 49],
    [50, 48, 50, 47, 52, 54, 61, 63, 68, 71, 76, 76, 77, 75, 70, 69, 62, 60, 55, 54, 48, 47, 46, 48],
    [51, 50, 52, 51, 54, 60, 64, 63, 66, 68, 73, 74, 73, 72, 68, 67, 62, 61, 60, 57, 53, 50, 50, 50],
    [54, 52, 54, 55, 58, 62, 67, 65, 67, 69, 72, 70, 71, 70, 68, 68, 64, 65, 62, 61, 56, 54, 53, 55],
    [59, 55, 55, 55, 58, 57, 60, 59, 61, 64, 68, 70, 72, 65, 63, 65, 63, 61, 57, 56, 55, 55, 56, 59],
    [61, 59, 57, 53, 53, 54, 57, 58, 59, 62, 64, 66, 68, 64, 62, 64, 59, 56, 56, 55, 54, 56, 59, 61],
    [58, 56, 54, 50, 50, 51, 54, 55, 56, 62, 62, 64, 65, 62, 60, 60, 56, 53, 53, 52, 52, 53, 56, 58]])
SIDES, GAP = 18, 0.011
TOP, FOOT = 0.165, 0.425

def reach(y, a):
    """The widest of the neighbourhood, so that no chord of the shell cuts a corner."""
    k = np.clip((y - 0.175) / 0.03, 0, len(REACH) - 1); rows = {int(k), min(int(k) + 1, len(REACH) - 1)}; c = a / 15
    return max(REACH[r][int(np.floor(c + d)) % 24] for r in rows for d in (-1, -0.5, 0, 0.5, 1)) / 1000

def wave(a, s): a = np.radians(a); return 0.5 * np.sin(2 * a + s) + 0.3 * np.sin(3 * a + s * 2.3) + 0.2 * np.sin(5 * a + s * 4.1)

# Tongues that ran down and stopped in a drop: direction, half width in degrees, where they end as a share of the height.
RUNS = ((12, 17, 0.52), (52, 14, 0.80), (96, 19, 0.63), (141, 13, 0.36), (178, 18, 0.88), (222, 15, 0.57), (262, 17, 0.74), (309, 20, 0.90), (340, 11, 0.42))

def runs(a, v):
    """How thick the tongues lie there, 0 to 1: a round back, swollen towards the drop at the end."""
    h = 0
    for c, w, e in RUNS:
        d = (a - c - 5 * np.sin(v * 5 + c) + 180) % 360 - 180; wide = w * (0.62 + 0.38 * np.exp(-((v - e + 0.07) / 0.10) ** 2)); end = np.clip((e - v) / 0.05, 0, 1) ** 0.5
        h = np.maximum(h, np.sqrt(np.clip(1 - (d / wide) ** 2, 0, 1)) * end * (0.55 + 0.45 * np.exp(-((v - e + 0.07) / 0.11) ** 2)) * np.clip(v / 0.08, 0, 1))
    return h

def shell():
    """Rings from the inside of the upper lip over the outside to the inside of the lower one: place, and how far down the picture."""
    rows = []
    for q, out, v in [(0.05, None, 0.0), (0.0, 0.0, None), (0.06, 0.006, None), (0.20, 0.003, None), (0.36, 0.003, None), (0.52, 0.004, None), (0.68, 0.005, None), (0.84, 0.008, None), (0.95, 0.010, None), (1.0, 0.001, None), (0.95, None, 1.0)]:
        ring = []
        for i in range(SIDES + 1):
            a = 360 * (i % SIDES) / SIDES
            # The upper rim lies in tongues, the lower one hangs in drops.
            top = TOP + 0.030 * wave(a, 0.7); foot = FOOT - 0.016 + 0.030 * wave(a, 2.9); y = top + (foot - top) * q
            r = reach(y, a) + GAP; r = r - 0.030 if out is None else r + out * (1 + 0.6 * wave(a, 5 + 3 * q)) + 0.010 * float(runs(a, q))
            ring.append(((np.sin(np.radians(a)) * r, y, np.cos(np.radians(a)) * r), (i / SIDES, 0.04 + 0.92 * q if v is None else v)))
        rows.append(ring)
    return rows

def build():
    rows = shell(); w = SIDES + 1; P = np.array([p for ring in rows for p, _ in ring], '<f4'); U = np.array([u for ring in rows for _, u in ring], '<f4'); T = []
    for r in range(len(rows) - 1):
        for i in range(SIDES): a, b, c, d = r * w + i, r * w + i + 1, (r + 1) * w + i, (r + 1) * w + i + 1; T += [(a, c, b), (b, c, d)]
    T = np.array(T, '<u2'); N = np.zeros_like(P); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    for k in range(3): np.add.at(N, T[:, k], f)
    for r in range(len(rows)): N[r * w] = N[r * w + SIDES] = N[r * w] + N[r * w + SIDES]
    mid = P * [1, 0, 1]
    if (N[w * 5:w * 6] * mid[w * 5:w * 6]).sum() < 0: T = T[:, [0, 2, 1]]; N = -N
    return P, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9), U, T

def picture():
    """The skin of the lead floor and strokes of the poured lead, as dark as lead that has gone cold; light and shadow lie on the tongues."""
    n = 256; sheet = lambda f, box: np.asarray(Image.open('assets/sheets/' + f).convert('RGB').crop(box).resize((n, n), Image.LANCZOS)).astype(float)
    skin = sheet('lead.jpg', (0, 0, 512, 512)); skin = 1 + (skin / skin.mean((0, 1)) - 1) * 2.5
    # The strokes meet themselves on the way round.
    pour = sheet('cast.jpg', (8, 14, 500, 200)).mean(2) / 255; pour = np.concatenate([pour[:, ::2], pour[:, ::-2]], 1); pour -= pour.mean()
    x = (np.arange(n) / n * 360)[None]; v = (np.arange(n)[:, None] / n - 0.04) / 0.92; bump = lambda d, w: np.exp(-(d / w) ** 2)
    h = runs(x, v); soft = np.asarray(Image.fromarray((h * 255).astype('u1')).resize((64, 64), Image.BILINEAR).resize((n, n), Image.BICUBIC)).astype(float) / 255
    # Lit from above and from one side: the upper left of a tongue is bright, below its drop lies its shadow.
    lit = lambda k, dy, dx: k - np.roll(np.vstack([k[:1]] * dy + [k[:-dy]]) if dy else k, dx, 1)
    tone = 0.36 + 0.16 * soft + 0.55 * lit(soft, 5, 4) - 0.30 * np.clip(np.vstack([h[:1]] * 9 + [h[:-9]]) - h, 0, 1) + 0.10 * pour
    tone += 0.22 * bump(v - 0.07, 0.025) - 0.22 * bump(v, 0.04) - 0.20 * bump(v - 1.0, 0.05) + 0.12 * bump(v - 0.93, 0.03) + 0.05 * np.cos(np.radians(x) - 0.7)
    o = io.BytesIO(); Image.fromarray(np.clip(tone[..., None] * skin * [252, 249, 243], 20, 225).astype('u1')).save(o, 'JPEG', quality=90); return o.getvalue()

def main(out):
    P, N, U, T = build(); blob, views = b'', []
    for x in (P.tobytes(), N.astype('<f4').tobytes(), U.tobytes(), T.tobytes(), picture()):
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(x)}); blob += x + b'\0' * (-len(x) % 4)
    acc = lambda v, t, c, n, **k: {'bufferView': v, 'type': t, 'componentType': c, 'count': n, **k}
    j = {'asset': {'version': '2.0', 'generator': 'art/leadcoat.py'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': 'lead-coat'}],
         'meshes': [{'name': 'lead-coat', 'primitives': [{'material': 0, 'attributes': {'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2}, 'indices': 3}]}],
         'materials': [{'name': 'LeadCoat', 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0, 'roughnessFactor': 1}, 'extensions': {'KHR_materials_unlit': {}}}],
         'accessors': [acc(0, 'VEC3', 5126, len(P), min=P.min(0).tolist(), max=P.max(0).tolist()), acc(1, 'VEC3', 5126, len(N)), acc(2, 'VEC2', 5126, len(U)), acc(3, 'SCALAR', 5123, T.size)],
         'bufferViews': views, 'buffers': [{'byteLength': len(blob)}], 'images': [{'name': 'lead-coat', 'mimeType': 'image/jpeg', 'bufferView': 4}], 'textures': [{'source': 0, 'sampler': 0}],
         'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 33071}], 'extensionsUsed': ['KHR_materials_unlit']}
    s = json.dumps(j, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4)
    open(out, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(s) + len(blob)) + struct.pack('<II', len(s), 0x4E4F534A) + s + struct.pack('<II', len(blob), 0x004E4942) + blob); print(out, len(T), 'triangles', 28 + len(s) + len(blob), 'bytes')

if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else 'assets/models/lead-coat.glb')
