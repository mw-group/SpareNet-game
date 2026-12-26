# The walls of the shaft are forty metres wide: at that distance the joints of the painted blocks turn into a woven pattern.
# This softens the two wall paintings on the finished picture and leaves everything else as it is. Run it after art/parts.mjs has written shaft.jpg:
#   python3 art/calm.py            reads the painting inside art-tool/models/sw-pillar-1/out/sw-shaft.glb, writes assets/sheets/shaft.jpg
import io, json, struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

home = Path(__file__).resolve().parent.parent
raw = (home.parent / 'art-tool/models/sw-pillar-1/out/sw-shaft.glb').read_bytes()
size = struct.unpack_from('<I', raw, 12)[0]
g = json.loads(raw[20:20 + size])
v = g['bufferViews'][g['images'][0]['bufferView']]
at = 28 + size + v.get('byteOffset', 0)
im = Image.open(io.BytesIO(raw[at:at + v['byteLength']])).convert('RGB')

JOINT, WASH = 0.5, 0.25  # what is left of the joints and of the washes
for box in ((0, 0, 262, 388), (884, 0, 1024, 248)):  # the wall, the back of the niche
    part = im.crop(box)
    a = np.asarray(part, np.float32)
    # Edges are carried on, so that the borders keep fitting each other.
    p = 24
    wide = Image.fromarray(np.pad(np.asarray(part), ((p, p), (p, p), (0, 0)), 'wrap'))
    soft = np.asarray(wide.filter(ImageFilter.GaussianBlur(7)), np.float32)[p:-p, p:-p]
    mean = a.mean((0, 1))
    out = mean + (soft - mean) * WASH + (a - soft) * JOINT
    im.paste(Image.fromarray(np.clip(out, 0, 255).astype('uint8')), box)
im.save(home / 'assets/sheets/shaft.jpg', quality=92, subsampling=0)
print('shaft.jpg', (home / 'assets/sheets/shaft.jpg').stat().st_size >> 10, 'KB')
