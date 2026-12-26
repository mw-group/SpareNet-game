# Takes hard white glints out of a figure's painted texture: small nearly white streaks that make cloth and skin look wet. Big pale patches and everything that is not nearly white stay as they are.
#   python3 calm.py in.glb out.glb [mesh whose paint stays as it is ...]
import io, json, struct, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
src, out, keep = sys.argv[1], sys.argv[2], sys.argv[3:]
OVER, SIZE, WHITE = 36, 13, 150  # how much brighter than its surroundings a streak may stay; its width in pixels; what counts as nearly white
b = open(src, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); body = b[28 + n:]
views = [body[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for v in j['bufferViews']]
def read(k):
  a = j['accessors'][k]; v = j['bufferViews'][a['bufferView']]; t, size = {5126: ('f', 4), 5125: ('I', 4), 5123: ('H', 2)}[a['componentType']]; w = {'SCALAR': 1, 'VEC2': 2}[a['type']]
  step, at = v.get('byteStride', size * w), a.get('byteOffset', 0); return [struct.unpack_from('<%d%s' % (w, t), views[a['bufferView']], at + i * step) for i in range(a['count'])]
for im in j['images']:
  k = im['bufferView']; pic = Image.open(io.BytesIO(views[k])); g = pic.convert('L')
  low = g.filter(ImageFilter.MinFilter(SIZE)).filter(ImageFilter.MaxFilter(SIZE)).filter(ImageFilter.GaussianBlur(2))
  calm = ImageChops.lighter(ImageChops.darker(g, low.point(lambda v: min(255, v + OVER))), g.point(lambda v: min(v, WHITE)))
  own = Image.new('L', g.size, 0); draw = ImageDraw.Draw(own)
  for m in j['meshes']:
    if m['name'] not in keep: continue
    for p in m['primitives']:
      uv = read(p['attributes']['TEXCOORD_0']); ids = [q[0] for q in read(p['indices'])]
      for i in range(0, len(ids), 3): draw.polygon([(uv[q][0] * g.width, uv[q][1] * g.height) for q in ids[i:i + 3]], fill=255)
  calm.paste(g, mask=own); o = io.BytesIO(); calm.convert(pic.mode).save(o, 'JPEG' if im['mimeType'].endswith('jpeg') else 'PNG', quality=93); views[k] = o.getvalue()
  print(im.get('name'), pic.size, 'calmed', round(sum(ImageChops.subtract(g, calm).histogram()[8:]) * 100 / (g.width * g.height), 1), '%')
data = b''
for v, d in zip(j['bufferViews'], views):
  data += b'\0' * (-len(data) % 4); v['byteOffset'], v['byteLength'] = len(data), len(d); data += d
data += b'\0' * (-len(data) % 4); j['buffers'][0]['byteLength'] = len(data); t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
open(out, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(data)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(data), b'BIN\0') + data)
