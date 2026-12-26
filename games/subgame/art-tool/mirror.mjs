// node mirror.mjs <in.glb> <out.glb>: the same figure with left and right exchanged (x turned round), motions too. Same names, same picture.
// For engines that do not turn the faces when a model is drawn with a negative scale.
import { readFileSync, writeFileSync } from 'node:fs';
const [, , from, to] = process.argv, b = Buffer.from(readFileSync(from)), jl = b.readUInt32LE(12), g = JSON.parse(b.subarray(20, 20 + jl)), at = 20 + jl + 8;
const NUM = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }, SIZE = { 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4 }, done = new Set();
const each = (id, f) => { // f gets the byte offset of every element
  if (done.has(id)) return; done.add(id);
  const a = g.accessors[id], v = g.bufferViews[a.bufferView], n = NUM[a.type]; if (a.sparse) throw Error('sparse');
  const step = v.byteStride ?? n * SIZE[a.componentType], base = at + (v.byteOffset ?? 0) + (a.byteOffset ?? 0);
  for (let i = 0; i < a.count; i++) f(base + i * step, i, a);
};
const real = (id) => { if (g.accessors[id].componentType !== 5126) throw Error('only floats'); };
const flip = (id, parts) => { real(id); each(id, (o) => { for (const k of parts) b.writeFloatLE(-b.readFloatLE(o + 4 * k), o + 4 * k); }); };
const turn = (id) => { const a = g.accessors[id], s = SIZE[a.componentType], v = g.bufferViews[a.bufferView], o = at + (v.byteOffset ?? 0) + (a.byteOffset ?? 0);
  if (done.has(id)) return; done.add(id);
  for (let i = 0; i < a.count; i += 3) for (let k = 0; k < s; k++) { const p = o + (i + 1) * s + k, q = o + (i + 2) * s + k, t = b[p]; b[p] = b[q]; b[q] = t; } };
for (const m of g.meshes) for (const p of m.primitives) {
  if (p.targets || (p.mode ?? 4) !== 4 || p.indices === undefined) throw Error('not a plain indexed mesh');
  flip(p.attributes.POSITION, [0]); if (p.attributes.NORMAL !== undefined) flip(p.attributes.NORMAL, [0]); if (p.attributes.TANGENT !== undefined) flip(p.attributes.TANGENT, [0, 3]);
  const a = g.accessors[p.attributes.POSITION]; if (a.min[0] !== undefined && !a.turned) { [a.min[0], a.max[0]] = [-a.max[0], -a.min[0]]; a.turned = true; }
  turn(p.indices);
}
for (const a of g.accessors) delete a.turned;
for (const s of g.skins ?? []) if (s.inverseBindMatrices !== undefined) flip(s.inverseBindMatrices, [1, 2, 3, 4, 8, 12]);
for (const n of g.nodes) { if (n.matrix) for (const k of [1, 2, 3, 4, 8, 12]) n.matrix[k] *= -1; if (n.translation) n.translation[0] *= -1; if (n.rotation) { n.rotation[1] *= -1; n.rotation[2] *= -1; } }
const used = new Map();
for (const c of g.animations ?? []) for (const ch of c.channels) { const id = c.samplers[ch.sampler].output, p = ch.target.path; if (used.has(id) && used.get(id) !== p) throw Error('shared track'); used.set(id, p); }
for (const [id, p] of used) if (p === 'translation') flip(id, [0]); else if (p === 'rotation') flip(id, [1, 2]);
for (const id of used.keys()) { const a = g.accessors[id]; delete a.min; delete a.max; }
let j = Buffer.from(JSON.stringify(g)); j = Buffer.concat([j, Buffer.alloc((4 - (j.length % 4)) % 4, 32)]);
const rest = b.subarray(20 + jl), head = Buffer.alloc(20); b.copy(head, 0, 0, 20); head.writeUInt32LE(20 + j.length + rest.length, 8); head.writeUInt32LE(j.length, 12);
writeFileSync(to, Buffer.concat([head, j, rest])); console.log(to, 'mirrored');
