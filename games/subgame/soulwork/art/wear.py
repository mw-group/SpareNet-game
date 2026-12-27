# Cuts an outfit of the hero (one file, four meshes, one picture) into four files that can be fetched when they are worn, each with a small picture of its own:
#   python3 art/wear.py <outfit.glb> <folder>      writes <folder>/wear-<set>-<head|body|arms|legs>.glb
# Every patch of the picture is moved as it is (never turned), only as much smaller as it has to be; corners, weights and bones stay untouched.
import io, json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image

SIZE = {'head': (512, 256), 'body': (512, 512), 'arms': (256, 256), 'legs': (512, 256)}  # sides that are powers of two get small versions for afar
GAP = 4
KIND = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}
WIDE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

def load(path):
    b = Path(path).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]

def values(j, raw, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; w = WIDE[a['type']]; t = np.dtype(KIND[a['componentType']]); step = v.get('byteStride') or w * t.itemsize
    at = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.stack([np.frombuffer(raw, t, w, at + k * step) for k in range(a['count'])]).copy()

def islands(uv, tri):
    """Triangles that hang together in the picture: corners at the same place of it count as one."""
    _, same = np.unique(np.round(uv * 8192).astype(int), axis=0, return_inverse=True); same = same.reshape(-1); up = np.arange(same.max() + 1)
    def top(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for t in same[tri]:
        a = top(t[0])
        for q in t[1:]: up[top(q)] = a
    return np.array([top(i) for i in same])

def shelve(boxes, scale, W, H):
    """Rows of boxes, the highest first; None when they do not fit."""
    x = y = GAP; row = 0; out = {}
    for k in sorted(boxes, key=lambda k: -(boxes[k][3] - boxes[k][1])):
        a = boxes[k]; w, h = int(np.ceil((a[2] - a[0]) * scale)) + 1, int(np.ceil((a[3] - a[1]) * scale)) + 1
        if x + w + GAP > W: x = GAP; y += row + GAP; row = 0
        if x + w + GAP > W or y + h + GAP > H: return None
        out[k] = (x, y, w, h); x += w + GAP; row = max(row, h)
    return out

def cut(source, folder):
    j, raw = load(source); view = j['bufferViews'][j['images'][0]['bufferView']]; sheet = Image.open(io.BytesIO(raw[view.get('byteOffset', 0):][:view['byteLength']])).convert('RGB'); S = np.array(sheet.size, float)
    skin = j['skins'][0]; total = 0
    for i, node in enumerate(j['nodes']):
        if 'mesh' not in node: continue
        name = node['name']; slot = name.rsplit('-', 1)[1]; W, H = SIZE[slot]; prims = j['meshes'][node['mesh']]['primitives']; assert len(prims) == 1, name
        p = prims[0]; at = {k: values(j, raw, v) for k, v in p['attributes'].items()}; tri = values(j, raw, p['indices']).reshape(-1, 3); uv = at['TEXCOORD_0'].astype(float) * S; land = islands(at['TEXCOORD_0'], tri)
        assert uv.min() >= 0 and (uv <= S).all(), name + ': the picture repeats'
        boxes = {k: np.r_[uv[land == k].min(0), uv[land == k].max(0)] for k in np.unique(land)}
        lo, hi = .1, 1.
        if shelve(boxes, 1., W, H): lo = 1.
        else:
            for _ in range(24):
                mid = (lo + hi) / 2; lo, hi = (mid, hi) if shelve(boxes, mid, W, H) else (lo, mid)
        put = shelve(boxes, lo, W, H); new = Image.new('RGB', (W, H), tuple(int(v) for v in np.array(sheet).reshape(-1, 3).mean(0))); moved = uv.copy()
        for k, (x, y, w, h) in put.items():
            a = boxes[k]; m = GAP / 2; box = (a[0] - m / lo, a[1] - m / lo, a[0] + (w + m) / lo, a[1] + (h + m) / lo); w2, h2 = int(w + 2 * m), int(h + 2 * m)
            new.paste(sheet.transform((w2, h2), Image.Transform.EXTENT, box, Image.Resampling.BICUBIC) if lo > .75 else sheet.resize((w2, h2), Image.Resampling.LANCZOS, box=tuple(np.clip(box, 0, [*S, *S]))), (int(x - m), int(y - m)))
            moved[land == k] = (uv[land == k] - a[:2]) * lo + (x, y)
        at['TEXCOORD_0'] = (moved / (W, H)).astype('f4')
        # The file: the bones as they were, this one mesh, this picture.
        g = {k: j[k] for k in ('asset', 'scene', 'scenes') if k in j}; body = bytearray(); g['bufferViews'] = []; g['accessors'] = []
        def add(data, view_only=False, **more):
            while len(body) % 4: body.append(0)
            g['bufferViews'].append({'buffer': 0, 'byteOffset': len(body), 'byteLength': len(data)}); body.extend(data)
            if view_only: return len(g['bufferViews']) - 1
            g['accessors'].append({'bufferView': len(g['bufferViews']) - 1, **more}); return len(g['accessors']) - 1
        kinds = {v: k for k, v in KIND.items()}; form = {v: k for k, v in WIDE.items()}
        def arr(a, **more): return add(a.tobytes(), componentType=kinds[a.dtype.str[1:]], count=len(a), type=form[a.shape[1]], **more)
        used = {k: arr(v, **({'min': [float(q) for q in v.min(0)], 'max': [float(q) for q in v.max(0)]} if k == 'POSITION' else {})) for k, v in at.items()}
        index = arr(tri.reshape(-1, 1).astype('u2')); bind = arr(values(j, raw, skin['inverseBindMatrices'])); buf = io.BytesIO(); new.save(buf, 'JPEG', quality=92, subsampling=0); pic = add(buf.getvalue(), True)
        keep = [k for k, q in enumerate(j['nodes']) if 'mesh' not in q or k == i]; to = {k: n for n, k in enumerate(keep)}
        nodes = []
        for k in keep:
            q = {a: b for a, b in j['nodes'][k].items() if a not in ('children', 'mesh', 'skin')}; kids = [to[c] for c in j['nodes'][k].get('children', []) if c in to]
            if kids: q['children'] = kids
            if k == i: q.update(mesh=0, skin=0)
            nodes.append(q)
        g['nodes'] = nodes; g['scenes'] = [{**j['scenes'][j.get('scene', 0)], 'nodes': [to[c] for c in j['scenes'][j.get('scene', 0)]['nodes'] if c in to]}]; g['scene'] = 0
        g['skins'] = [{**{a: b for a, b in skin.items() if a not in ('joints', 'skeleton', 'inverseBindMatrices')}, 'joints': [to[c] for c in skin['joints']], 'inverseBindMatrices': bind, **({'skeleton': to[skin['skeleton']]} if 'skeleton' in skin else {})}]
        mat = json.loads(json.dumps(j['materials'][p.get('material', 0)])); (mat.get('pbrMetallicRoughness') or mat).setdefault('baseColorTexture', {})['index'] = 0; mat['name'] = name.split('-')[0].capitalize() + slot.capitalize()
        g['materials'] = [mat]; g['textures'] = [{'source': 0, 'sampler': 0}]; g['samplers'] = [{'magFilter': 9729, 'minFilter': 9987}]; g['images'] = [{'bufferView': pic, 'mimeType': 'image/jpeg', 'name': name}]
        g['meshes'] = [{'name': name, 'primitives': [{'attributes': used, 'indices': index, 'material': 0}]}]
        for k in ('extensionsUsed', 'extensionsRequired'):
            if k in j: g[k] = j[k]
        while len(body) % 4: body.append(0)
        g['buffers'] = [{'byteLength': len(body)}]; text = json.dumps(g, ensure_ascii=False).encode(); text += b' ' * (-len(text) % 4)
        out = Path(folder) / f'wear-{name}.glb'; out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(text) + len(body)) + struct.pack('<II', len(text), 0x4E4F534A) + text + struct.pack('<II', len(body), 0x004E4942) + body)
        mb = W * H * 4 * 4 / 3 / 1e6; total += mb; print(f'{out.name}: {len(tri)} triangles, {len(boxes)} patches at {lo:.2f} of their size, {W} x {H}, {mb:.2f} MB on the card, {out.stat().st_size // 1024} KB')
    print(f'together {total:.2f} MB')

if __name__ == '__main__': Path(sys.argv[2]).mkdir(parents=True, exist_ok=True); cut(sys.argv[1], sys.argv[2])
