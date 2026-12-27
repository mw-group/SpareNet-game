"""Makes files smaller for the way over the net, without a difference to be seen: python3 art/slim.py assets/models/x.glb assets/sheets/y.jpg ...

.glb: what nothing in the file asks for goes; how bones turn is kept in 16 bits instead of 32 (at most a few thousandths of a degree off);
a picture inside is packed anew if it was packed finer than 94 of 100. .jpg: packed anew if finer than 92.
A second time changes nothing more. The file from before is in git. Needs Pillow."""
import io, json, struct, sys
from PIL import Image, JpegImagePlugin


def picture(data, quality):
    im = Image.open(io.BytesIO(data))
    if im.format != 'JPEG':
        return data
    fresh = io.BytesIO()
    im.save(fresh, 'JPEG', quality=quality, optimize=True, subsampling=JpegImagePlugin.get_sampling(im))
    # Coarser tables than ours: it was packed as small before, and would only lose.
    if sum(im.quantization[0]) >= sum(Image.open(io.BytesIO(fresh.getvalue())).quantization[0]):
        return data
    return fresh.getvalue() if len(fresh.getvalue()) < len(data) * 0.95 else data


def used(j):
    """The accessors that something asks for."""
    out = set()
    for m in j.get('meshes', []):
        for p in m['primitives']:
            out |= set(p['attributes'].values()) | {p.get('indices')}
            for t in p.get('targets', []):
                out |= set(t.values())
    for a in j.get('animations', []):
        for s in a['samplers']:
            out |= {s['input'], s['output']}
    out |= {s.get('inverseBindMatrices') for s in j.get('skins', [])}
    return out - {None}


SIZE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
WIDTH = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}


def narrow(j, raw, inside, turns):
    """The numbers of these accessors one after the other, those of turning bones in 16 bits."""
    out, there = bytearray(), {}
    for i in sorted(inside, key=lambda i: j['accessors'][i].get('byteOffset', 0)):
        a = j['accessors'][i]
        at, size = a.get('byteOffset', 0), a['count'] * SIZE[a['type']] * WIDTH[a['componentType']]
        half = i in turns and a['componentType'] == 5126
        if (at, size, half) not in there:
            out += b'\0' * (-len(out) % 4)
            there[at, size, half] = len(out)
            if half:
                f = struct.unpack('<%df' % (size // 4), raw[at:at + size])
                out += struct.pack('<%dh' % len(f), *(max(-32767, min(32767, round(x * 32767))) for x in f))
            else:
                out += raw[at:at + size]
        a['byteOffset'] = there[at, size, half]
        if half:
            a.update(componentType=5122, normalized=True)
            a.pop('min', None), a.pop('max', None)
    return bytes(out)


def glb(data):
    n = struct.unpack('<I', data[12:16])[0]
    j, body, views = json.loads(data[20:20 + n]), data[28 + n:], []
    turns = {a['samplers'][c['sampler']]['output'] for a in j.get('animations', []) for c in a['channels'] if c['target']['path'] == 'rotation'}
    others = {a['samplers'][c['sampler']]['output'] for a in j.get('animations', []) for c in a['channels'] if c['target']['path'] != 'rotation'}
    keep, pictures = used(j), {i['bufferView'] for i in j.get('images', []) if 'bufferView' in i}
    sharing = {}
    for i in keep:
        a = j['accessors'][i]
        if 'sparse' in a:
            return data
        sharing.setdefault(a['bufferView'], []).append(i)
    whole = lambda v: body[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
    place = {}
    for at, v in enumerate(j['bufferViews']):
        if at in pictures:
            raw = picture(whole(v), 94)
        elif at not in sharing:
            continue
        else:
            raw, inside = whole(v), sharing[at]
            if 'byteStride' not in v and any(i in turns for i in inside):
                raw = narrow(j, raw, inside, turns - others)
        place[at] = len(views)
        views.append(({k: x for k, x in v.items() if k not in ('byteOffset', 'byteLength')}, raw))
    spare = [i for i in range(len(j['accessors'])) if i not in keep]
    if spare:  # Left out, and the others counted anew.
        now = {i: k for k, i in enumerate(sorted(keep))}
        j['accessors'] = [j['accessors'][i] for i in sorted(keep)]
        for m in j.get('meshes', []):
            for p in m['primitives']:
                p['attributes'] = {k: now[i] for k, i in p['attributes'].items()}
                if 'indices' in p:
                    p['indices'] = now[p['indices']]
                if 'targets' in p:
                    p['targets'] = [{k: now[i] for k, i in t.items()} for t in p['targets']]
        for a in j.get('animations', []):
            for s in a['samplers']:
                s['input'], s['output'] = now[s['input']], now[s['output']]
        for s in j.get('skins', []):
            if 'inverseBindMatrices' in s:
                s['inverseBindMatrices'] = now[s['inverseBindMatrices']]
    for a in j['accessors']:
        a['bufferView'] = place[a['bufferView']]
    for i in j.get('images', []):
        if 'bufferView' in i:
            i['bufferView'] = place[i['bufferView']]
    out, j['bufferViews'] = bytearray(), []
    for v, raw in views:
        out += b'\0' * (-len(out) % 4)
        j['bufferViews'].append({**v, 'byteOffset': len(out), 'byteLength': len(raw)})
        out += raw
    out += b'\0' * (-len(out) % 4)
    j['buffers'] = [{'byteLength': len(out)}]
    head = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode()
    head += b' ' * (-len(head) % 4)
    return struct.pack('<4sII', b'glTF', 2, 28 + len(head) + len(out)) + struct.pack('<I4s', len(head), b'JSON') + head + struct.pack('<I4s', len(out), b'BIN\0') + bytes(out)


for path in sys.argv[1:]:
    was = open(path, 'rb').read()
    now = glb(was) if path.endswith('.glb') else picture(was, 92)
    if len(now) < len(was):
        open(path, 'wb').write(now)
    print(path, len(was), '->', min(len(was), len(now)))
