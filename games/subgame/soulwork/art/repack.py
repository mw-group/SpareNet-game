#!/usr/bin/env python3
"""The picture of a figure on half the room: python3 repack.py <in.glb> <out.glb> [--size 1024x512] [--face u0,v0,u1,v1,times]

Every piece of the picture is laid anew. A piece that is smooth gives up its points first, one with fine drawing keeps them; which gives how much is counted, not guessed: each piece is
made smaller and large again in steps, across and along, and the step that costs the figure least comes next, until all pieces fit. --face marks a part of the old picture that counts so many times.
Only the picture and the places on it change: bodies, bones and motions stay as they are. The figure has to have one picture.
Used on 27 December 2026 (from 1024x1024): leadback, recarver, leaner, straightener, bowls without --face; tethered .4,.1,.57,.3,4; ahead and ahead2 0,0,.49,.3,4; boaster .28,.55,.56,.9,4; hookarm .2,0,.65,.28,2; scribe .12,.08,.4,.31,2.
Tried and not taken, because one saw it from two metres: measurer, swallower."""
import io, json, struct, sys
import numpy as np
from PIL import Image, ImageDraw

STEPS = [1, .93, .87, .81, .75, .7, .65, .6, .56, .52, .48, .44, .4]
CELL, MARGIN = 2, 3
# How much worse one bad piece is than many slightly bad ones.
EVEN = 1.3
KIND = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def read(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]
    return json.loads(b[20:20 + n]), bytearray(b[28 + n:])


def values(d, b, i):
    a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; t = np.dtype(KIND[a['componentType']]); c = WIDE[a['type']]
    o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0) or t.itemsize * c
    r = np.stack([np.frombuffer(b, t, a['count'], o + k * t.itemsize) if st == t.itemsize * c and c == 1 else np.ndarray(a['count'], t, b, o + k * t.itemsize, (st,)) for k in range(c)], 1)
    return r / np.iinfo(t).max if a.get('normalized') else r.astype(float)


def parts(d, b):
    """Every primitive that wears the picture: number of its places on it, corners, triangles."""
    out, had = [], set()
    for m in d['meshes']:
        for p in m['primitives']:
            if 'baseColorTexture' not in d['materials'][p['material']].get('pbrMetallicRoughness', {}): continue
            k = p['attributes']['TEXCOORD_0']; assert k not in had, 'two parts share their places'; had.add(k)
            out.append((k, values(d, b, p['attributes']['POSITION']), values(d, b, k), values(d, b, p['indices']).astype(int).reshape(-1, 3)))
    return out


def pieces(uv, tris, W, H):
    """Which corners hang together on the picture, and which of those lie on the same points: one number for each corner."""
    _, v = np.unique(np.round(uv * [W * 4, H * 4]).astype(np.int64), axis=0, return_inverse=True); v = v.ravel(); up = list(range(v.max() + 1))
    def top(x):
        while up[x] != x: up[x] = up[up[x]]; x = up[x]
        return x
    for a, b, c in v[tris]: up[top(a)] = top(b); up[top(b)] = top(c)
    of = np.array([top(x) for x in v]); owner = np.full((H, W), -1)
    for i in np.unique(of[tris]):
        M = Image.new('1', (W, H)); D = ImageDraw.Draw(M)
        for t in tris[of[tris[:, 0]] == i]: D.polygon([tuple(q) for q in np.clip(uv[t] * [W, H], 0, [W - 1, H - 1])], fill=1)
        m = np.asarray(M); hit, n = np.unique(owner[m], return_counts=True)
        for h, k in zip(hit, n):
            if h >= 0 and k > 12 and top(h) != top(i): up[top(h)] = top(i)
        owner[m] = i
    return np.array([top(x) for x in v])


def grown(m, n):
    for _ in range(n):
        q = m.copy(); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; m = q
    return m


def shrunk(a, size):
    """The picture smaller, so that the card, which draws straight lines between the points, comes as near to the old one as it can: what is missing after enlarging is put back a few times."""
    h, w = a.shape[:2]; to = lambda q, z, how: np.stack([np.asarray(Image.fromarray(q[..., c]).resize(z, how)) for c in range(3)], 2); s = to(a, size, Image.LANCZOS)
    for _ in range(5): s = np.clip(s + to(a - to(s, (w, h), Image.BILINEAR), size, Image.BILINEAR), 0, 255)
    return s, to(s, (w, h), Image.BILINEAR)


class Piece:
    def __init__(s, pic, mask, box, weight):
        s.box, s.weight, s.at = box, weight, (0, 0); x0, y0, x1, y1 = box; s.pic = pic.crop(box); s.mask = mask[y0:y1, x0:x1]; s.a = np.asarray(s.pic).astype(np.float32); s.w, s.h = x1 - x0, y1 - y0; s.known = {}
    def size(s, k): return max(6, round(s.w * STEPS[k[0]])), max(6, round(s.h * STEPS[k[1]]))
    def loss(s, k):
        """What the figure loses with this piece so small: squared difference, times its share of the body."""
        if k not in s.known:
            g = s.a.mean(2); h, w = g.shape; q = Image.fromarray(g); z = np.asarray(q.resize(s.size(k), Image.LANCZOS)); up = lambda z: np.asarray(Image.fromarray(z).resize((w, h), Image.BILINEAR))
            for _ in range(2): z = np.clip(z + np.asarray(Image.fromarray(g - up(z)).resize(s.size(k), Image.BILINEAR)), 0, 255)
            e = (up(z) - g)[s.mask]; s.known[k] = float((e ** 2).mean() + 0.02 * np.percentile(np.abs(e), 99) ** 2) ** EVEN * s.weight if k != (0, 0) else 0.
        return s.known[k]
    def room(s, k):
        w, h = s.size(k); return w * h * s.mask.mean() + (w + h) * 2 * 3
    def cells(s, k, turned):
        w, h = s.size(k); m = grown(np.asarray(Image.fromarray(s.mask).resize((w, h), Image.NEAREST)), 2)
        if turned: m = m.T
        H, W = m.shape; q = np.zeros((-(-H // CELL) * CELL, -(-W // CELL) * CELL), bool); q[:H, :W] = m
        return q.reshape(q.shape[0] // CELL, CELL, -1, CELL).any((1, 3))


def lay(ps, ks, W, H):
    """Puts every piece where it fits lowest, the largest first; None if they do not all fit."""
    full = np.zeros((H // CELL, W // CELL), np.float32); out = {}; F = np.fft.rfft2; shape = (H // CELL * 2, W // CELL * 2)
    for i in sorted(range(len(ps)), key=lambda i: -np.prod(ps[i].size(ks[i])) - max(ps[i].size(ks[i])) * 40):
        best = None; seen = F(full, shape)
        for turned in (False, True):
            m = ps[i].cells(ks[i], turned); h, w = m.shape
            if h > full.shape[0] or w > full.shape[1]: continue
            hit = np.fft.irfft2(seen * np.conj(F(m.astype(np.float32), shape)), shape)[:full.shape[0] - h + 1, :full.shape[1] - w + 1] < .5
            if not hit.any(): continue
            y, x = np.nonzero(hit); c = (x + w) * 1000 + y; j = c.argmin()
            if best is None or c[j] < best[0]: best = (c[j], x[j], y[j], turned, m)
        if best is None: return None
        _, x, y, turned, m = best; full[y:y + m.shape[0], x:x + m.shape[1]] += m; out[i] = (x * CELL, y * CELL, turned)
    return out


def main():
    a = sys.argv[1:]; opt = lambda n, d: a[a.index(n) + 1] if n in a else d
    W, H = map(int, opt('--size', '1024x512').split('x')); face = [float(v) for v in opt('--face', '0,0,0,0,1').split(',')]
    d, b = read(a[0]); assert len(d['images']) == 1, 'more than one picture'; im = d['images'][0]; v = d['bufferViews'][im['bufferView']]
    pic = Image.open(io.BytesIO(bytes(b[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]))).convert('RGB'); w0, h0 = pic.size
    P = parts(d, b); uv = np.concatenate([q[2] for q in P]); pos = np.concatenate([q[1] for q in P]); n = np.cumsum([0] + [len(q[2]) for q in P]); tris = np.concatenate([q[3] + k for q, k in zip(P, n)])
    of = pieces(uv, tris, w0, h0); T = pos[tris]; area = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; area /= area.sum(); ids = np.unique(of[tris]); ps = []
    for i in ids:
        mine = of[tris[:, 0]] == i; q = uv[tris[mine]].reshape(-1, 2) * [w0, h0]; box = (*np.maximum(np.floor(q.min(0)).astype(int) - MARGIN, 0), *np.minimum(np.ceil(q.max(0)).astype(int) + MARGIN, [w0, h0])); M = Image.new('1', (w0, h0)); D = ImageDraw.Draw(M)
        for t in uv[tris[mine]]: D.polygon([tuple(z) for z in np.clip(t * [w0, h0], 0, [w0 - 1, h0 - 1])], fill=1)
        c = q.mean(0) / [w0, h0]; ps.append(Piece(pic, np.asarray(M), tuple(int(z) for z in box), area[mine].sum() * (face[4] if face[0] < c[0] < face[2] and face[1] < c[1] < face[3] else 1)))
    ks = [(0, 0)] * len(ps); total = sum(p.room(k) for p, k in zip(ps, ks)); last = len(STEPS) - 1; tried = 0
    def smaller():
        nonlocal total; best = None
        for i, p in enumerate(ps):
            for k in ((ks[i][0] + 1, ks[i][1]), (ks[i][0], ks[i][1] + 1), (ks[i][0] + 1, ks[i][1] + 1)):
                if max(k) > last: continue
                gain = p.room(ks[i]) - p.room(k)
                if gain > 1:
                    c = (p.loss(k) - p.loss(ks[i])) / gain
                    if best is None or c < best[0]: best = (c, i, k, gain)
        _, i, k, gain = best; ks[i] = k; total -= gain
    while total > W * H * 0.97: smaller()
    while (places := lay(ps, ks, W, H)) is None:
        tried += 1; goal = total - W * H * 0.012
        while total > goal: smaller()
    new = np.zeros((H, W, 3), np.uint8); full = np.zeros((H, W), bool); out = uv.copy()
    for i, p in enumerate(ps):
        x, y, turned = places[i]; w, h = p.size(ks[i]); q = shrunk(p.a, (w, h))[0].round().astype(np.uint8) if ks[i] != (0, 0) else np.asarray(p.pic); m = grown(np.asarray(Image.fromarray(p.mask).resize((w, h), Image.NEAREST)), 2)
        if turned: q, m = q.transpose(1, 0, 2), m.T
        q, m = q[:H - y, :W - x], m[:H - y, :W - x]; s = (slice(y, y + m.shape[0]), slice(x, x + m.shape[1])); new[s][m] = q[m]; full[s] |= m
        c = of == ids[i]; l = (uv[c] * [w0, h0] - p.box[:2]) * [w / p.w, h / p.h]; out[c] = ((l[:, ::-1] if turned else l) + [x, y]) / [W, H]
    # The free ground takes the colours beside it, so that the small versions for the distance have no foreign edge.
    A, f = new.astype(np.float32), full.astype(np.float32); stack = [(A * f[..., None], f)]
    while min(stack[-1][1].shape) > 1: c, g = stack[-1]; r = lambda z: (z[::2, ::2] + z[1::2, ::2] + z[::2, 1::2] + z[1::2, 1::2]); stack.append((r(c), r(g)))
    low = stack[-1][0] / np.maximum(stack[-1][1], 1e-6)[..., None]
    for c, g in stack[-2::-1]: low = np.where((g > 0)[..., None], c / np.maximum(g, 1e-6)[..., None], low.repeat(2, 0).repeat(2, 1)[:g.shape[0], :g.shape[1]])
    f = io.BytesIO(); kind = im['mimeType'].split('/')[1].upper(); Image.fromarray(np.clip(low, 0, 255).round().astype(np.uint8)).save(f, kind, **({'quality': 93, 'subsampling': 0} if kind == 'JPEG' else {})); f = f.getvalue()
    for (k, _, _, _), i in zip(P, range(len(P))):
        q = d['accessors'][k]; z = d['bufferViews'][q['bufferView']]; t = np.dtype(KIND[q['componentType']]); st = z.get('byteStride', 0) or t.itemsize * 2; o = z.get('byteOffset', 0) + q.get('byteOffset', 0); r = out[n[i]:n[i + 1]]
        if q.get('normalized'): r = np.clip(np.round(r * np.iinfo(t).max), 0, np.iinfo(t).max)
        for c in (0, 1): np.ndarray(q['count'], t, b, o + c * t.itemsize, (st,))[:] = r[:, c]
        if 'min' in q: q['min'], q['max'] = r.min(0).tolist(), r.max(0).tolist()
    # The buffer again, with the new picture in the place of the old one.
    buf = bytearray()
    for i, z in enumerate(d['bufferViews']):
        o = z.get('byteOffset', 0); q = f if i == im['bufferView'] else b[o:o + z['byteLength']]; buf += bytes(-len(buf) % 4); z['byteOffset'] = len(buf); z['byteLength'] = len(q); buf += q
    buf += bytes(-len(buf) % 4); d['buffers'][0]['byteLength'] = len(buf); j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(a[1], 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(buf)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(buf), b'BIN\0') + buf)
    s = [STEPS[k[0]] * STEPS[k[1]] for k in ks]; print(a[0].split('/')[-1], f'{w0}x{h0} -> {W}x{H}, {len(ps)} pieces, tried {tried + 1} times, difference {np.sqrt(sum(p.loss(k) ** (1 / EVEN) * p.weight ** (1 - 1 / EVEN) for p, k in zip(ps, ks))):.1f} of 255, whole pieces {sum(v > .99 for v in s)}, smallest {min(s):.2f}, ground used {total / W / H:.2f}, picture {len(f) // 1000} KB')


main()
