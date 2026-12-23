// Builds the pine for far away by hand: five ragged layers on the bent axis of the near pine, 42 triangles.
// node pine-far.mjs <pine-far.glb>  replaces the shape in the file; the picture inside stays as it is.
import { readFileSync, writeFileSync } from 'node:fs';
const file = process.argv[2], b = readFileSync(file), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n)), old = 28 + n;
const pos = [], nor = [], uv = [], idx = [];
const face = (p, t) => { const [a, c, d] = p, u = c.map((w, i) => w - a[i]), v = d.map((w, i) => w - a[i]), m = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], h = Math.hypot(...m); for (let k = 0; k < 3; k++) { idx.push(pos.length / 3); pos.push(...p[k]); nor.push(...m.map((w) => w / h)); uv.push(...t[k]); } };
/** Every layer: height and radius of its rim, how far the rim is shifted along x, top (x, y), turn. */
const LAYERS = [[1.66, 1.8, 0, 0.02, 3.95, 0.2], [2.72, 1.66, -0.02, 0.05, 4.95, 0.75], [3.78, 1.4, 0, 0.16, 5.95, 0.1], [4.86, 1.2, 0.12, 0.5, 6.7, 0.65], [5.92, 0.85, 0.42, 1.01, 7.4, 0.3]];
LAYERS.forEach(([y, r, x, tx, ty, turn], k) => { const rim = Array.from({ length: 6 }, (_, i) => { const a = turn + i * Math.PI / 3, w = r * (1 + 0.07 * Math.sin(i * 2.4 + k)); return [x + Math.cos(a) * w, y + 0.17 * Math.sin(i * 3.1 + k * 1.7), Math.sin(a) * w]; });
  rim.forEach((p, i) => { const q = rim[(i + 1) % 6], u = 0.31 + (i % 3) * 0.1; face([q, p, [tx, ty, 0]], [[u + 0.1, 0.6], [u, 0.6], [u + 0.05, 0.365]]); });
  if (!k) for (let i = 1; i < 5; i++) face([rim[0], rim[i], rim[i + 1]], [[0.4, 0.365], [0.5, 0.365], [0.45, 0.39]]); });
for (let i = 0; i < 4; i++) { const p = (a, r, y) => [Math.cos(a * Math.PI / 2) * r, y, Math.sin(a * Math.PI / 2) * r], a = [p(i + 1, 0.38, -0.4), p(i, 0.38, -0.4), p(i, 0.26, 2.05), p(i + 1, 0.26, 2.05)], t = [[0.75, 0.68], [0.66, 0.68], [0.66, 0.45], [0.75, 0.45]]; for (const q of [[0, 1, 2], [0, 2, 3]]) face(q.map((w) => a[w]), q.map((w) => t[w])); }
const im = j.bufferViews[j.images[0].bufferView], pic = b.subarray(old + (im.byteOffset ?? 0), old + (im.byteOffset ?? 0) + im.byteLength);
const f = (a) => Buffer.from(new Float32Array(a).buffer), parts = [f(pos), f(nor), f(uv), Buffer.from(new Uint16Array(idx).buffer), pic]; let at = 0; const list = [];
j.bufferViews = parts.map((p, i) => { const v = { buffer: 0, byteOffset: at, byteLength: p.length, ...(i < 3 && { target: 34962 }), ...(i === 3 && { target: 34963 }) }, pad = (4 - p.length % 4) % 4; list.push(p, Buffer.alloc(pad)); at += p.length + pad; return v; });
const c = pos.length / 3, side = (g) => [0, 1, 2].map((k) => Math.fround(g(...pos.filter((_, i) => i % 3 === k))));
j.accessors = [{ bufferView: 0, componentType: 5126, count: c, type: 'VEC3', min: side(Math.min), max: side(Math.max) }, { bufferView: 1, componentType: 5126, count: c, type: 'VEC3' }, { bufferView: 2, componentType: 5126, count: c, type: 'VEC2' }, { bufferView: 3, componentType: 5123, count: c, type: 'SCALAR' }];
Object.assign(j.meshes[0].primitives[0], { attributes: { POSITION: 0, NORMAL: 1, TEXCOORD_0: 2 }, indices: 3 }); j.images[0].bufferView = 4; j.buffers = [{ byteLength: at }];
let js = Buffer.from(JSON.stringify(j)); js = Buffer.concat([js, Buffer.alloc((4 - js.length % 4) % 4, 32)]); const head = Buffer.alloc(20), bin = Buffer.alloc(8);
b.copy(head, 0, 0, 20); head.writeUInt32LE(28 + js.length + at, 8); head.writeUInt32LE(js.length, 12); bin.writeUInt32LE(at, 0); bin.write('BIN\0', 4, 'latin1'); writeFileSync(file, Buffer.concat([head, js, bin, ...list])); console.log(c / 3, 'triangles');
