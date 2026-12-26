# The noughts on the wall of the pillar: seen from afar the thread above a small ring looked like a plumb hanging there. Now each is an open
# ring twice as large, with a stroke slantwise through it; the new one has none yet. Also the two blue patches of cloth on the picture of the pillar turn grey.
# Run once, from soulwork/: python3 art/noughts.py. 
import json, struct, numpy as np
from PIL import Image

# The dark of the old stroke on the picture.
DARK = [0.9825, 0.72]


def ring(sides: int) -> tuple[list, list]:
    """An oval groove, a little uneven, as somebody cuts it with a chisel."""
    P, I = [], []
    for i in range(sides):
        a = 2 * np.pi * i / sides; r = 1 + 0.05 * np.sin(3 * a + 1)
        for k in (1, 0.72): P.append([np.sin(a) * 0.17 * r * k, -0.3 + np.cos(a) * 0.23 * r * k, 0.02])
        o, n = 2 * i, 2 * ((i + 1) % sides); I += [[o, o + 1, n], [n, o + 1, n + 1]]
    return P, I


for name in ('nought', 'nought-far', 'nought-new', 'nought-new-far'):
    path = f'assets/parts/{name}.glb'; b = open(path, 'rb').read(); long = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + long]); B = b[28 + long:]; p = d['meshes'][0]['primitives'][0]

    def read(i: int) -> np.ndarray:
        a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; t = {5126: '<f4', 5123: '<u2', 5125: '<u4'}[a['componentType']]
        return np.frombuffer(B, t, a['count'] * n, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, n)
    at = p['attributes']; P, N, T, I = read(at['POSITION']), read(at['NORMAL']), read(at['TEXCOORD_0']), read(p['indices']).reshape(-1, 3).astype(int); assert abs(P[:, 1].max() - 0.62) < 1e-3, 'done already'
    # What is not the old mark stays: chips, a chisel, dust.
    keep = I[~(P[I][:, :, 2] < 0.021).all(1)]; use = np.unique(keep); to = np.zeros(len(P), int); to[use] = np.arange(len(use)); P, N, T, I = P[use], N[use], T[use], to[keep]
    q, f = ring(8 if name.endswith('far') else 14)
    if 'new' not in name: c, s = np.cos(0.9), np.sin(0.9); n = len(q); q += [[u * c - w * s, -0.3 + u * s + w * c, 0.028] for u, w in ((-0.33, -0.012), (0.3, -0.026), (0.34, 0.014), (-0.3, 0.024))]; f += [[n, n + 1, n + 2], [n, n + 2, n + 3]]
    I = np.concatenate([I.reshape(-1, 3), np.array(f) + len(P)]); P = np.concatenate([P, q]); N = np.concatenate([N, [[0, 0, 1]] * len(q)]); T = np.concatenate([T, [DARK] * len(q)])
    data = [P.astype('<f4').tobytes(), N.astype('<f4').tobytes(), T.astype('<f4').tobytes(), I.astype('<u2').tobytes()]; data[3] += b'\0' * (-len(data[3]) % 4); starts = np.cumsum([0] + [len(x) for x in data]); n = len(P)
    d['bufferViews'] = [{'buffer': 0, 'byteOffset': int(starts[i]), 'byteLength': len(x), 'target': 34963 if i == 3 else 34962} for i, x in enumerate(data)]; d['buffers'] = [{'byteLength': int(starts[-1])}]
    d['accessors'] = [{'bufferView': 0, 'componentType': 5126, 'count': n, 'type': 'VEC3', 'min': [float(x) for x in P.astype('f4').min(0)], 'max': [float(x) for x in P.astype('f4').max(0)]}, {'bufferView': 1, 'componentType': 5126, 'count': n, 'type': 'VEC3'}, {'bufferView': 2, 'componentType': 5126, 'count': n, 'type': 'VEC2'}, {'bufferView': 3, 'componentType': 5123, 'count': int(I.size), 'type': 'SCALAR'}]
    p['attributes'] = {'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2}; p['indices'] = 3
    head = json.dumps(d, separators=(',', ':')).encode(); head += b' ' * (-len(head) % 4); body = b''.join(data)
    open(path, 'wb').write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(head) + len(body), len(head), 0x4E4F534A) + head + struct.pack('<II', len(body), 0x004E4942) + body); print(name, len(I), 'triangles')

im = Image.open('assets/sheets/shaft.jpg'); q = im.quantization; m = np.asarray(im.convert('RGB')).astype(float); blue = np.zeros(m.shape[:2], bool); blue[240:310, 460:862] = True
k = np.clip((m[..., 2] - m[..., 0] + 6) / 8, 0, 1) * blue; g = m @ [0.3, 0.59, 0.11]; m += (np.stack([g * 1.03, g, g * 0.95], -1) - m) * k[..., None]
Image.fromarray(m.round().clip(0, 255).astype(np.uint8)).save('assets/sheets/shaft.jpg', qtables=q, subsampling=0)
