"""Makes finished .glb models light: smaller to load, fewer draws, less to work out. Nothing changes to the eye.

    python3 pack.py file.glb ...                 (plain Python with numpy; run it after Blender has written the files)

Used for the models of windbend, ebb-court and saltwind; files that are packed already stay as they are.
- Normals go: the light is in the corner colours, the stage paints without them. Corners that are then alike become one.
- Meshes on the same skeleton (or on nodes that nothing moves) with the same paint become one mesh, which is one draw.
- Colours take the 256 steps of a screen, places half a millimetre, weights 1/255: numbers that repeat pack well.
- Movements that only repeat the rest pose go; a track that never changes keeps one key.
"""

import json
import re
import struct
import sys

import numpy as np

TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
STEP = 2048


def load(path):
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    return json.loads(b[20:20 + n]), b[28 + n:]


def reader(doc, data):
    def read(i):
        a = doc['accessors'][i]
        v = doc['bufferViews'][a['bufferView']]
        t, w = TYPES[a['componentType']], WIDTH[a['type']]
        size = np.dtype(t).itemsize
        at, step = v.get('byteOffset', 0) + a.get('byteOffset', 0), v.get('byteStride', size * w)
        raw = np.frombuffer(data, np.uint8, count=step * (a['count'] - 1) + size * w, offset=at)
        rows = np.lib.stride_tricks.as_strided(raw, (a['count'], size * w), (step, 1)).copy()
        out = rows.view(t).reshape(a['count'], w)
        return out / np.iinfo(t).max if a.get('normalized') else out
    return read


def screen(c):
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)


def linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def pack(path):
    doc, data = load(path)
    if doc['asset'].get('extras') == 'packed':
        return None
    read = reader(doc, data)
    out, views, accs = b'', [], []

    def view(raw):
        nonlocal out
        out += b'\0' * (-len(out) % 4)
        views.append(dict(buffer=0, byteOffset=len(out), byteLength=len(raw)))
        out += raw
        return len(views) - 1

    def put(a, kind, comp, **k):
        accs.append(dict(bufferView=view(np.ascontiguousarray(a).tobytes()), componentType=comp, count=len(a), type=kind, **k))
        return len(accs) - 1

    nodes = doc['nodes']
    moved = {c['target']['node'] for a in doc.get('animations', []) for c in a['channels']}
    rest = {i: (n.get('translation', [0, 0, 0]), n.get('rotation', [0, 0, 0, 1]), n.get('scale', [1, 1, 1])) for i, n in enumerate(nodes)}
    paint = [re.search(r'_(shine|glow|cut|clear)$', m['name']) for m in doc['materials']]

    def alike(m):
        q = doc['materials'][m]
        return json.dumps([paint[m] and paint[m][1], q.get('alphaMode'), q.get('doubleSided'), q.get('pbrMetallicRoughness')])

    # What may be drawn together, in the order of the file.
    lots = {}
    for i, n in enumerate(nodes):
        if 'mesh' not in n:
            continue
        free = i not in moved and not n.get('children') and rest[i] == ([0, 0, 0], [0, 0, 0, 1], [1, 1, 1]) and not any(i in p.get('children', []) for p in nodes if p.get('skin') is None and 'mesh' in p)
        up = next((k for k, p in enumerate(nodes) if i in p.get('children', [])), -1)
        for p in doc['meshes'][n['mesh']]['primitives']:
            m = p.get('material', 0)
            lots.setdefault((n.get('skin', -1), up, alike(m), '' if free else i, 'TEXCOORD_0' in p['attributes']), []).append((i, p))
    meshes, keep = [], {}
    for (skin, up, _, _, _), lot in lots.items():
        rows, faces, start, uvs = [], [], 0, []
        for _, p in lot:
            at = p['attributes']
            pos = np.round(np.float64(read(at['POSITION'])) * STEP)
            col = np.round(np.clip(screen(np.float64(read(at['COLOR_0']))), 0, 1) * 255) if 'COLOR_0' in at else np.full((len(pos), 3), 255)
            if col.shape[1] == 3:
                col = np.concatenate([col, np.full((len(col), 1), 255)], 1)
            else:
                col[:, 3] = np.round(read(at['COLOR_0'])[:, 3] * 255)
            if 'WEIGHTS_0' in at:
                w = np.float64(read(at['WEIGHTS_0']))
                w = w / w.sum(1, keepdims=True) * 255
                whole = np.round(w)
                whole[np.arange(len(w)), w.argmax(1)] += 255 - whole.sum(1)
                bone = np.where(whole > 0, read(at['JOINTS_0']), 0)
            else:
                whole = bone = np.zeros((len(pos), 4))
            uv = np.round(np.float64(read(at['TEXCOORD_0'])) * 4096) if 'TEXCOORD_0' in at else np.zeros((len(pos), 2))
            uvs.append('TEXCOORD_0' in at)
            rows.append(np.concatenate([pos, col, bone, whole, uv], 1))
            faces.append((read(p['indices']).ravel() if 'indices' in p else np.arange(len(pos))).astype(np.int64) + start)
            start += len(pos)
        rows, f = np.concatenate(rows), np.concatenate(faces)
        _, first, back = np.unique(rows, axis=0, return_index=True, return_inverse=True)
        f = back.ravel()[f].reshape(-1, 3)
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        # Corners in the order in which the triangles use them.
        order, seen = np.unique(f.ravel(), return_index=True)
        order = order[np.argsort(seen)]
        new = np.zeros(len(first), np.int64)
        new[order] = np.arange(len(order))
        f, v = new[f], rows[first[order]]
        q = np.float32(v[:, :3] / STEP)
        clear = (v[:, 6] < 255).any()
        rgb = linear(v[:, 3:6] / 255)
        c = np.uint16(np.round((np.concatenate([rgb, v[:, 6:7] / 255], 1) if clear else rgb) * 65535))
        at = dict(POSITION=put(q, 'VEC3', 5126, min=q.min(0).tolist(), max=q.max(0).tolist()), COLOR_0=put(c, 'VEC4' if clear else 'VEC3', 5123, normalized=True))
        if skin >= 0:
            at.update(JOINTS_0=put(np.uint8(v[:, 7:11]), 'VEC4', 5121), WEIGHTS_0=put(np.uint8(v[:, 11:15]), 'VEC4', 5121, normalized=True))
        if uvs[0]:
            at['TEXCOORD_0'] = put(np.float32(v[:, 15:17] / 4096), 'VEC2', 5126)
        big = len(v) > 65535
        host, p = lot[0]
        prim = dict(attributes=at, indices=put((np.uint32 if big else np.uint16)(f.ravel()), 'SCALAR', 5125 if big else 5123), material=p.get('material', 0))
        if host in keep:
            meshes[keep[host]]['primitives'].append(prim)
        else:
            keep[host] = len(meshes)
            meshes.append(dict(name=nodes[host]['name'], primitives=[prim]))
    # Nodes whose mesh went into another one are left out.
    gone = {i for i, n in enumerate(nodes) if 'mesh' in n and i not in keep and i not in moved and not n.get('children')}
    number = {i: k for k, i in enumerate(i for i in range(len(nodes)) if i not in gone)}
    fresh = []
    for i, n in enumerate(nodes):
        if i in gone:
            continue
        n = {k: v for k, v in n.items() if k not in ('mesh', 'children', 'extras')}
        if i in keep:
            n['mesh'] = keep[i]
        else:
            n.pop('skin', None)
        kids = [number[c] for c in nodes[i].get('children', []) if c not in gone]
        if kids:
            n['children'] = kids
        fresh.append(n)
    scene = doc['scenes'][doc.get('scene', 0)]
    new = dict(asset=dict(version='2.0', extras='packed'), scene=0, scenes=[dict(nodes=[number[i] for i in scene['nodes'] if i not in gone])], nodes=fresh, meshes=meshes, materials=doc['materials'])
    if doc.get('skins'):
        new['skins'] = [dict(joints=[number[i] for i in s['joints']], inverseBindMatrices=put(np.float32(read(s['inverseBindMatrices'])), 'MAT4', 5126)) for s in doc['skins']]
    clips, times = [], {}
    for a in doc.get('animations', []):
        channels, samplers, end = [], [], max(float(read(s['input']).max()) for s in a['samplers'])
        lasts = False
        for c in a['channels']:
            s, what = a['samplers'][c['sampler']], c['target']['path']
            t, v = np.float32(read(s['input'])), np.float64(read(s['output']))
            if s.get('interpolation') == 'CUBICSPLINE':
                v = v.reshape(len(t), 3, -1)[:, 1]
            home = np.array(rest[c['target']['node']][('translation', 'rotation', 'scale').index(what)], float)
            still = np.abs(v - v[0]).max() < 1e-4
            same = min(np.abs(v[0] - home).max(), np.abs(v[0] + home).max() if what == 'rotation' else 9) < 1e-4
            if still and same:
                continue
            if still:
                t, v = t[:1] * 0, v[:1]
            lasts = lasts or float(t.max()) >= end - 1e-6
            key = t.tobytes()
            if key not in times:
                times[key] = put(t, 'SCALAR', 5126)
            grid = 16384 if what == 'rotation' else 8192
            samplers.append(dict(input=times[key], output=put(np.float32(np.round(v * grid) / grid), 'VEC4' if what == 'rotation' else 'VEC3', 5126), **({'interpolation': 'STEP'} if s.get('interpolation') == 'STEP' else {})))
            channels.append(dict(sampler=len(samplers) - 1, target=dict(node=number[c['target']['node']], path=what)))
        if not lasts:  # a clip lasts as long as its last key
            c = a['channels'][0]['target']
            home = np.float32(rest[c['node']][('translation', 'rotation', 'scale').index(c['path'])])
            had = next((q for q in channels if q['target'] == dict(node=number[c['node']], path=c['path'])), None)
            if had:
                home = np.float32(reader(new | dict(accessors=accs, bufferViews=views), out)(samplers[had['sampler']]['output'])[-1])
                channels.remove(had)
            samplers.append(dict(input=put(np.float32([0, end]), 'SCALAR', 5126), output=put(np.stack([home, home]), 'VEC4' if len(home) == 4 else 'VEC3', 5126)))
            channels.append(dict(sampler=len(samplers) - 1, target=dict(node=number[c['node']], path=c['path'])))
        clips.append(dict(name=a['name'], channels=channels, samplers=samplers))
    if clips:
        new['animations'] = clips
    if doc.get('images'):
        new['images'] = [dict(mimeType=im.get('mimeType', 'image/png'), bufferView=view(data[(w := doc['bufferViews'][im['bufferView']]).get('byteOffset', 0):w.get('byteOffset', 0) + w['byteLength']])) for im in doc['images']]
        new['textures'], new['samplers'] = doc['textures'], doc.get('samplers', [{}])
    new.update(accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(out))])
    j = json.dumps(new, separators=(',', ':')).encode()
    j += b' ' * (-len(j) % 4)
    out += b'\0' * (-len(out) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(out)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(out), 0x004E4942) + out)
    return sum(len(m['primitives']) for m in meshes)


if __name__ == '__main__':
    import os
    before = after = 0
    for path in sys.argv[1:]:
        a = os.path.getsize(path)
        n = pack(path)
        before, after = before + a, after + os.path.getsize(path)
        if n:
            print(os.path.basename(path), a // 1024, 'to', os.path.getsize(path) // 1024, 'KB,', n, 'draws')
    print('together', before // 1024, 'to', after // 1024, 'KB')
