// Makes what the shadow on the scale holds: every weapon of the hero's right hand as thin ink with a soft edge, like the shadow itself (art/inkman.mjs). No picture.
// To be run again whenever a weapon has changed:   node art/inkarms.mjs
// assets/models/inkarms.glb: one part for each weapon, `ink-<weapon>`, standing in the hand as the weapon's own file does (the hand scale has a second one with its pan out, `ink-hand-scale-swung`).
// assets/models/inkline.glb: the line and the bob of the plumb with their motions.
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = (p) => fileURLToPath(new URL(p, import.meta.url)), dir = mkdtempSync(join(tmpdir(), 'inkarms-'));
/** Weapon: its file and the parts of it that are shown while it is only held. */
const ARMS = {
  hook: ['hook', 'axe'], pole: ['pole', 'sw-pole'], maul: ['maul', 'sw-maul'], shears: ['shears', 'knife'], pendulum: ['pendulum', 'sw-pendulum'], 'coat-stand': ['coatstand', 'sw-coatstand'], rule: ['rule', 'great'],
  'minute-hand': ['minute-hand', 'great'], plumb: ['plumb', 'held'], ladle: ['ladle', 'ladle'], 'casting-spike': ['casting-spike', 'spike'], 'hand-scale': ['hand-scale', 'still'], 'hand-scale-swung': ['hand-scale', 'swung'],
  'smoothing-iron': ['smoothing-iron', 'iron', 'sole'], 'prop-post': ['prop-post', 'prop'], 'push-board': ['push-board', 'board'], 'rope-spool': ['rope-spool', 'spool', 'end'], 'rust-knife': ['rust-knife', 'knife'], 'lead-cutter': ['lead-cutter', 'great'], 'kindling-axe': ['kindling-axe', 'axe'],
};
/** So far up while the ink is made: what lies low runs out into the ground there, and a weapon has no feet. */
const UP = 10, SIZE = { 5121: 1, 5123: 2, 5125: 4, 5126: 4 };
const open = (file) => { const f = readFileSync(here(`../assets/models/${file}.glb`)), n = f.readUInt32LE(12); return { g: JSON.parse(f.subarray(20, 20 + n)), D: f.subarray(28 + n) }; };
const read = ({ g, D }, i, wide) => {
  const a = g.accessors[i], v = g.bufferViews[a.bufferView], s = SIZE[a.componentType], step = v.byteStride ?? wide * s, o = (v.byteOffset ?? 0) + (a.byteOffset ?? 0), out = [];
  for (let k = 0; k < a.count; k++) for (let j = 0; j < wide; j++) { const p = o + k * step + j * s; out.push(a.componentType === 5126 ? D.readFloatLE(p) : a.componentType === 5125 ? D.readUInt32LE(p) : a.componentType === 5123 ? D.readUInt16LE(p) : D[p]); }
  return out;
};
const save = (to, g, buf) => { let j = Buffer.from(JSON.stringify(g)); j = Buffer.concat([j, Buffer.alloc((4 - j.length % 4) % 4, 32)]); const h = Buffer.alloc(20), h2 = Buffer.alloc(8); h.writeUInt32LE(0x46546C67, 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + j.length + buf.length, 8); h.writeUInt32LE(j.length, 12); h.writeUInt32LE(0x4E4F534A, 16); h2.writeUInt32LE(buf.length, 0); h2.writeUInt32LE(0x004E4942, 4); writeFileSync(to, Buffer.concat([h, j, h2, buf])); };

const bytes = [], views = [], acc = [], meshes = []; let at = 0;
const put = (typed, type, componentType, count) => { const b = Buffer.from(typed.buffer, typed.byteOffset, typed.byteLength), pad = Buffer.alloc((4 - b.length % 4) % 4); bytes.push(b, pad); views.push({ buffer: 0, byteOffset: at, byteLength: b.length }); at += b.length + pad.length; acc.push({ bufferView: views.length - 1, componentType, count, type }); return acc.length - 1; };
/** `at` moves a point into the space of the hand. */
function weapon(name, file, parts, at = (p) => p) {
  const P = [], I = [];
  for (const part of parts) { const m = file.g.meshes.find((q) => q.name === part); if (!m) throw Error(`${name}: no part ${part}`); for (const p of m.primitives) { const base = P.length / 3, ps = read(file, p.attributes.POSITION, 3); for (let k = 0; k < ps.length; k += 3) { const [x, y, z] = at([ps[k], ps[k + 1], ps[k + 2]]); P.push(x, y + UP, z); } for (const i of read(file, p.indices, 1)) I.push(base + i); } }
  const n = P.length / 3, W = new Float32Array(n * 4); for (let k = 0; k < n; k++) W[k * 4] = 1;
  meshes.push({ name: 'ink-' + name, primitives: [{ attributes: { POSITION: put(new Float32Array(P), 'VEC3', 5126, n), JOINTS_0: put(new Uint8Array(n * 4), 'VEC4', 5121, n), WEIGHTS_0: put(W, 'VEC4', 5126, n) }, indices: put(new Uint32Array(I), 'SCALAR', 5125, I.length), material: 0 }] });
}
// The sword is a part of the hero himself and stands where it is in his hand at rest.
{ const h = open('hero-now'), s = h.g.skins[0], k = s.joints.findIndex((j) => h.g.nodes[j].name === 'gripR'), M = read(h, s.inverseBindMatrices, 16).slice(k * 16, k * 16 + 16);
  weapon('sword', h, ['sword'], ([x, y, z]) => [0, 1, 2].map((r) => M[r] * x + M[4 + r] * y + M[8 + r] * z + M[12 + r])); }
for (const [name, [file, ...parts]] of Object.entries(ARMS)) weapon(name, open(file), parts);
const down = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, -UP, 0, 1]), bind = put(down, 'MAT4', 5126, 1);
const raw = join(dir, 'arms.glb'), line = join(dir, 'line.glb');
save(raw, { asset: { version: '2.0' }, scene: 0, scenes: [{ nodes: [0] }], nodes: [{ name: 'arms', children: [1, ...meshes.map((_, i) => i + 2)] }, { name: 'hand' }, ...meshes.map((m, mesh) => ({ name: m.name, mesh, skin: 0 }))], meshes, skins: [{ joints: [1], inverseBindMatrices: bind }], animations: [], accessors: acc, bufferViews: views }, Buffer.concat(bytes));
{ const p = open('plumb'); for (const q of p.g.nodes) if (q.mesh !== undefined && !['line', 'bob'].includes(p.g.meshes[q.mesh].name)) { delete q.mesh; delete q.skin; } const used = [...new Set(p.g.nodes.filter((q) => q.mesh !== undefined).map((q) => q.mesh))]; p.g.meshes = used.map((i) => p.g.meshes[i]); for (const q of p.g.nodes) if (q.mesh !== undefined) q.mesh = used.indexOf(q.mesh); delete p.g.images; delete p.g.textures; save(line, p.g, p.D); }
// A blade is thinner than an arm: its edge runs out less far, and no small cube may swallow it. The tone is that of inkman.mjs, the hands' share of it.
Object.assign(process.env, { TONE: process.env.TONE ?? '6,5,4', SPREAD: '0.45', CUBE: '0.03' });
for (const [from, to] of [[raw, 'inkarms'], [line, 'inkline']]) execFileSync(process.execPath, [here('../../art-tool/shade.mjs'), from, here(`../assets/models/${to}.glb`)], { stdio: 'inherit' });
