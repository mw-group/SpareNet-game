// Cuts a model from a file in two where x is 0: node art/halves.mjs assets/parts/window-shut.glb writes window-shut-l.glb (x below 0) and window-shut-r.glb beside it.
import { readFileSync, writeFileSync } from 'node:fs';
const file = process.argv[2], b = readFileSync(file), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n)), bin = b.subarray(28 + n), prim = j.meshes[0].primitives[0];
const NAMES = ['POSITION', 'NORMAL', 'TEXCOORD_0'], SIZE = { SCALAR: 1, VEC2: 2, VEC3: 3 };
if (j.meshes.length !== 1 || j.meshes[0].primitives.length !== 1 || Object.keys(prim.attributes).some((k) => !NAMES.includes(k))) throw new Error('one mesh with places, normals and picture only');
const read = (i) => { const a = j.accessors[i], v = j.bufferViews[a.bufferView], size = SIZE[a.type], step = v.byteStride ?? size * (a.componentType === 5126 ? 4 : 2), at = (v.byteOffset ?? 0) + (a.byteOffset ?? 0); return Array.from({ length: a.count }, (_, k) => Array.from({ length: size }, (_, q) => (a.componentType === 5126 ? bin.readFloatLE(at + k * step + q * 4) : bin.readUInt16LE(at + k * step + q * 2)))); };
const cols = NAMES.map((k) => read(prim.attributes[k])), idx = read(prim.indices).map((q) => q[0]), corner = (i) => cols.flatMap((c) => c[i]);
for (const [end, side] of [['-l', -1], ['-r', 1]]) {
  const seen = new Map(), all = [], out = [], put = (v) => { const k = v.map((q) => q.toFixed(5)).join(); let i = seen.get(k); if (i === undefined) { seen.set(k, i = all.length); all.push(v); } return i; };
  for (let i = 0; i < idx.length; i += 3) {
    const t = [0, 1, 2].map((q) => corner(idx[i + q])), kept = [];
    for (let q = 0; q < 3; q++) { const a = t[q], c = t[(q + 1) % 3], u = a[0] * side, w = c[0] * side; if (u >= 0) kept.push(a); if ((u > 0 && w < 0) || (u < 0 && w > 0)) { const s = u / (u - w); kept.push(a.map((e, k) => (k === 0 ? 0 : e + (c[k] - e) * s))); } }
    if (!kept.some((v) => v[0] * side > 1e-4)) continue;
    const ids = kept.map(put); for (let q = 1; q + 1 < ids.length; q++) if (new Set([ids[0], ids[q], ids[q + 1]]).size === 3) out.push(ids[0], ids[q], ids[q + 1]);
  }
  const data = [[0, 3], [3, 6], [6, 8]].map(([a, z]) => Buffer.from(new Float32Array(all.flatMap((v) => v.slice(a, z))).buffer)); data.push(Buffer.from(new Uint16Array(out.length % 2 ? [...out, 0] : out).buffer));
  let at = 0; const views = data.map((d) => { const v = { buffer: 0, byteOffset: at, byteLength: d.length }; at += d.length; return v; }), span = (f) => [0, 1, 2].map((k) => f(...all.map((v) => Math.fround(v[k]))));
  const made = { ...j, buffers: [{ byteLength: at }], bufferViews: views, accessors: [...['VEC3', 'VEC3', 'VEC2'].map((type, i) => ({ bufferView: i, componentType: 5126, count: all.length, type, ...(i ? {} : { min: span(Math.min), max: span(Math.max) }) })), { bufferView: 3, componentType: 5123, count: out.length, type: 'SCALAR' }], meshes: [{ ...j.meshes[0], primitives: [{ ...prim, attributes: { POSITION: 0, NORMAL: 1, TEXCOORD_0: 2 }, indices: 3 }] }] };
  let text = JSON.stringify(made); text += ' '.repeat((4 - Buffer.byteLength(text) % 4) % 4); const head = (...q) => { const h = Buffer.alloc(q.length * 4); q.forEach((v, i) => h.writeUInt32LE(v, i * 4)); return h; }, body = Buffer.concat(data), json = Buffer.from(text);
  writeFileSync(file.replace(/\.glb$/, end + '.glb'), Buffer.concat([head(0x46546c67, 2, 28 + json.length + body.length, json.length, 0x4e4f534a), json, head(body.length, 0x004e4942), body])); console.log(end, out.length / 3, 'triangles,', all.length, 'corners');
}
