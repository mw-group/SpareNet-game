"""The trees of the last land are of paper: their crowns become warm white, light and shade of the painting stay.

Run once after the build of the set:  python3 paper.py  (in this folder). Changes the one picture that all files of the set
carry, only where the crowns lie, and lets the leaves of the sapling use the same part (its old leaf also belongs to the rose)."""
import glob, io, json, os, struct
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
CROWN, FAR = (592, 704, 1024, 1024), (880, 0, 1024, 46)       # of m5-tree and of m5-tree-far, in points of the picture
LEAF, TO = (880, 480), (604, 712)                             # the sapling's leaf, and where it goes
SHADE, MIDDLE, LIGHT = (136, 114, 106), (228, 212, 187), (255, 250, 236)


def read(path):
    raw = open(path, 'rb').read()
    n = struct.unpack_from('<I', raw, 12)[0]
    return json.loads(raw[20:20 + n]), bytearray(raw[28 + n:])


def picture(j, body):
    v = j['bufferViews'][j['images'][0]['bufferView']]
    a = v.get('byteOffset', 0)
    return bytes(body[a:a + v['byteLength']])


def paper(image, box):
    part = np.asarray(image.crop(box)).astype(np.float32)
    grey = part @ np.array([0.45, 0.35, 0.2], np.float32)
    lo, hi = np.percentile(grey, [2, 98])
    k = np.clip((grey - lo) / (hi - lo), 0, 1)[..., None] ** 0.8
    a, b, c = (np.array(t, np.float32) for t in (SHADE, MIDDLE, LIGHT))
    out = np.where(k < 0.5, a + (b - a) * k * 2, b + (c - b) * (k * 2 - 1))
    image.paste(Image.fromarray(out.clip(0, 255).astype(np.uint8)), box[:2])


def write(path, j, body, jpeg):
    """Puts the new picture into the file; whatever lies behind the old one moves."""
    views = j['bufferViews']
    which = j['images'][0]['bufferView']
    out = bytearray()
    for i, v in enumerate(views):
        a = v.get('byteOffset', 0)
        data = jpeg if i == which else bytes(body[a:a + v['byteLength']])
        out += b'\0' * (-len(out) % 4)
        v['byteOffset'], v['byteLength'] = len(out), len(data)
        out += data
    out += b'\0' * (-len(out) % 4)
    j['buffers'][0]['byteLength'] = len(out)
    head = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode()
    head += b' ' * (-len(head) % 4)
    size = 12 + 8 + len(head) + 8 + len(out)
    with open(path, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, size) + struct.pack('<I4s', len(head), b'JSON') + head)
        f.write(struct.pack('<I4s', len(out), b'BIN\0') + out)


files = sorted(glob.glob(os.path.join(OUT, '*.glb')))
sets = {f: read(f) for f in files}
old = {picture(*s) for s in sets.values()}
assert len(old) == 1, 'the files of the set carry different pictures'
image = Image.open(io.BytesIO(old.pop())).convert('RGB')
assert 'paper' not in sets[files[0]][0]['asset'].get('extras', {}), 'done before'
paper(image, CROWN)
paper(image, FAR)
store = io.BytesIO()
image.save(store, 'JPEG', quality=92, subsampling=0)
for f, (j, body) in sets.items():
    j['asset'].setdefault('extras', {})['paper'] = True
    if os.path.basename(f) == 'm5-sapling.glb':
        a = j['accessors'][j['meshes'][0]['primitives'][0]['attributes']['TEXCOORD_0']]
        v = j['bufferViews'][a['bufferView']]
        uv = np.frombuffer(body, '<f4', a['count'] * 2, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, 2).copy()
        leaf = (uv[:, 0] * 1024 > LEAF[0]) & (uv[:, 1] * 1024 > LEAF[1])
        uv[leaf] += np.array([(TO[0] - LEAF[0]) / 1024, (TO[1] - LEAF[1]) / 1024], np.float32)
        at = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        body[at:at + uv.nbytes] = uv.astype('<f4').tobytes()
        for k, name in ((0, 'min'), (1, 'max')):
            if name in a: a[name] = [float(t) for t in (uv.min(0) if k == 0 else uv.max(0))]
    write(f, j, body, store.getvalue())
print(len(files), 'files, picture', len(store.getvalue()) // 1024, 'KB')
