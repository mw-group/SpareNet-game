"""Writes flat-coloured land into one .glb: one mesh for every square of the map and every material."""

import json
import struct

import numpy as np

SIDE = 150  # metres, one square
WIDE, HIGH = 800, 160  # half the size of the box all positions are measured in, metres


class File:
    def __init__(self, middle):
        self.middle, self.lots = middle, {}
        self.bin, self.views, self.acc, self.meshes, self.nodes = b'', [], [], [], []
        self.mats, self.images, self.faces = [], [], 0
        self.whole = set()  # materials that stay one piece: what is far away on every side

    def view(self, data, target=None):
        self.bin += b'\0' * (-len(self.bin) % 4)
        self.views.append(dict(buffer=0, byteOffset=len(self.bin), byteLength=len(data), **({'target': target} if target else {})))
        self.bin += data
        return len(self.views) - 1

    def material(self, name, picture=None, both=False, color=(1, 1, 1, 1), mime='image/png'):
        m = dict(name=name, doubleSided=both, pbrMetallicRoughness=dict(baseColorFactor=color))
        if picture:
            self.images.append(dict(mimeType=mime, bufferView=self.view(picture)))
            m['pbrMetallicRoughness']['baseColorTexture'] = dict(index=len(self.images) - 1)
        self.mats.append(m)
        return len(self.mats) - 1

    def add(self, p, c, uv, f, mat):
        """p, c (0 to 1, as seen), uv for every corner; f triangles, seen from above in the game when they turn the other way than a clock there."""
        if len(f):
            p, f = np.asarray(p, float), np.asarray(f)
            self.lots.setdefault(mat, []).append((p, np.clip(np.asarray(c, float), 0, 1), np.broadcast_to(np.asarray(uv, float), (len(p), 2)), f))

    def cut(self):
        """Everything of one material becomes one mesh per square of the map: few draws, and what is behind the viewer costs nothing."""
        side = SIDE
        for mat, lots in self.lots.items():
            start = np.cumsum([0] + [len(q[0]) for q in lots])
            p, c, uv = (np.concatenate([q[k] for q in lots]) for k in range(3))
            f = np.concatenate([q[3] + s for q, s in zip(lots, start)])
            e = p[f]
            f = f[np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1) > 1e-6]  # nothing without a surface
            if mat in self.whole:
                self.piece(self.mats[mat]['name'], p, c, uv, f, mat)
                continue
            where = np.floor(p[f].mean(1)[:, [0, 2]] / side).astype(int)
            for key in np.unique(where, axis=0):
                self.piece(f"{self.mats[mat]['name']}{key[0]}_{key[1]}", p, c, uv, f[(where == key).all(1)], mat)

    def piece(self, name, p, c, uv, f, mat):
        used, f = np.unique(f, return_inverse=True)
        f = f.reshape(-1, 3)[:, ::-1]
        # Whole numbers on one grid for all pieces, so that neighbours meet; colours in the steps a screen has; both also pack well.
        q = np.int16(np.round((p[used] - self.middle) * [-1, 1, 1] / [WIDE, HIGH, WIDE] * 32767))
        seen = np.round(c[used] * 255) / 255
        lin = np.where(seen <= 0.04045, seen / 12.92, ((seen + 0.055) / 1.055) ** 2.4)
        col = np.uint16(np.round(np.concatenate([lin, np.ones((len(lin), 1))], 1) * 65535))
        t = uv[used]
        t = np.float32(np.round((t - np.floor(t.min(0))) * 256) / 256)

        def acc(a, comp, kind, target, **k):
            self.acc.append(dict(bufferView=self.view(a.tobytes(), target), componentType=comp, count=len(a), type=kind, **k))
            return len(self.acc) - 1
        at = dict(POSITION=acc(q, 5122, 'VEC3', 34962, normalized=True, min=q.min(0).tolist(), max=q.max(0).tolist()), COLOR_0=acc(col, 5123, 'VEC4', 34962, normalized=True), TEXCOORD_0=acc(t, 5126, 'VEC2', 34962))
        big = len(used) > 65535
        ix = acc((np.uint32 if big else np.uint16)(f.ravel()).reshape(-1, 1), 5125 if big else 5123, 'SCALAR', 34963)
        self.meshes.append(dict(name=name, primitives=[dict(attributes=at, indices=ix, material=mat)]))
        m = self.middle
        self.nodes.append(dict(name=name, mesh=len(self.meshes) - 1, translation=[-m[0], m[1], m[2]], scale=[WIDE, HIGH, WIDE]))
        self.faces += len(f)

    def save(self, path):
        self.cut()
        doc = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=list(range(len(self.nodes))))], nodes=self.nodes, meshes=self.meshes, materials=self.mats, accessors=self.acc, bufferViews=self.views, buffers=[dict(byteLength=len(self.bin))])
        if self.images:
            doc.update(images=self.images, textures=[dict(source=i, sampler=0) for i in range(len(self.images))], samplers=[dict(wrapS=10497, wrapT=10497)])
        j = json.dumps(doc, separators=(',', ':')).encode()
        j += b' ' * (-len(j) % 4)
        b = self.bin + b'\0' * (-len(self.bin) % 4)
        with open(path, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(b), 0x004E4942) + b)
