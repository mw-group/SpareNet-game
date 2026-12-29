"""Keep a set of GLB masters as glTF with every image stored once.
python3 store.py <from> <to>   the images go to <to>/../cv-maps, named by their content.
Each <name>.glb becomes <name>.gltf + <name>.bin; nothing is recompressed."""
import hashlib, json, os, struct, sys

def store(src, to, maps):
    data = open(src, 'rb').read()
    n = struct.unpack('<I', data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    start = 20 + n
    size = struct.unpack('<I', data[start:start + 4])[0]
    blob = data[start + 8:start + 8 + size]
    views = doc.get('bufferViews', [])
    gone = set()
    for im in doc.get('images', []):
        if 'bufferView' not in im: continue
        v = views[im['bufferView']]
        at = v.get('byteOffset', 0)
        raw = blob[at:at + v['byteLength']]
        name = hashlib.sha1(raw).hexdigest()[:16] + ('.png' if im['mimeType'] == 'image/png' else '.jpg')
        path = os.path.join(maps, name)
        if not os.path.exists(path): open(path, 'wb').write(raw)
        gone.add(im.pop('bufferView'))
        im['uri'] = os.path.relpath(path, to)
    out, new, index = bytearray(), [], {}
    for i, v in enumerate(views):
        if i in gone: continue
        while len(out) % 4: out.append(0)
        at = v.get('byteOffset', 0)
        index[i] = len(new)
        new.append({**v, 'byteOffset': len(out)})
        out += blob[at:at + v['byteLength']]
    def fix(o):
        if isinstance(o, dict):
            for k, x in o.items():
                if k == 'bufferView': o[k] = index[x]
                else: fix(x)
        elif isinstance(o, list):
            for x in o: fix(x)
    for k, part in doc.items():
        if k != 'bufferViews': fix(part)
    name = os.path.splitext(os.path.basename(src))[0]
    doc['bufferViews'] = new
    doc['buffers'] = [{'uri': name + '.bin', 'byteLength': len(out)}]
    open(os.path.join(to, name + '.bin'), 'wb').write(out)
    json.dump(doc, open(os.path.join(to, name + '.gltf'), 'w'), separators=(',', ':'))

if __name__ == '__main__':
    src, to = sys.argv[1:3]
    maps = os.path.join(os.path.dirname(os.path.abspath(to)), 'cv-maps')
    os.makedirs(to, exist_ok=True); os.makedirs(maps, exist_ok=True)
    for f in sorted(os.listdir(src)):
        if f.endswith('.glb'): store(os.path.join(src, f), os.path.abspath(to), maps)
