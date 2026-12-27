// Three shapes that are nothing but a curve, computed and not modelled:  node art/air.mjs   ->  assets/parts/sky.glb, cord-bent.glb, pan-rim.glb
// sky        two rings of painted cloud round the eye (assets/far/clouds-small.png, the upper half the high ones, the lower half the banks): one draw.
// pan-rim    the slope of the low pan with all its streets (assets/sheets/panwall.jpg), round the place where one walks; open towards the berth, where the pan has no wall.
// cord-bent  the lamplighter's cord between two knots, one metre apart along z, hanging down a quarter of a metre and a little to the side in an S.
import { writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const out = join(dirname(fileURLToPath(import.meta.url)), '../assets/parts');
function save(name, { p, n, t, i }, color) {
  const f = (l) => { const b = Buffer.alloc(l.length * 4); l.forEach((v, k) => b.writeFloatLE(v, k * 4)); return b; }, ix = Buffer.alloc((i.length + i.length % 2) * 2); i.forEach((v, k) => ix.writeUInt16LE(v, k * 2));
  const views = [f(p), f(n), f(t), ix], range = (k, m) => [0, 1, 2].map((c) => m(...p.filter((_, q) => q % 3 === c))); let at = 0; const c = p.length / 3;
  const g = { asset: { version: '2.0' }, scene: 0, scenes: [{ nodes: [0] }], nodes: [{ mesh: 0, name }], meshes: [{ name, primitives: [{ attributes: { POSITION: 0, NORMAL: 1, TEXCOORD_0: 2 }, indices: 3, material: 0 }] }], materials: [{ name: 'set', pbrMetallicRoughness: { baseColorFactor: color, metallicFactor: 0 } }],
    bufferViews: views.map((b, k) => { const v = { buffer: 0, byteOffset: at, byteLength: b.length, target: k === 3 ? 34963 : 34962 }; at += b.length; return v; }), buffers: [{ byteLength: at }],
    accessors: [{ bufferView: 0, componentType: 5126, count: c, type: 'VEC3', min: range(0, Math.min), max: range(0, Math.max) }, { bufferView: 1, componentType: 5126, count: c, type: 'VEC3' }, { bufferView: 2, componentType: 5126, count: c, type: 'VEC2' }, { bufferView: 3, componentType: 5123, count: i.length, type: 'SCALAR' }] };
  let text = Buffer.from(JSON.stringify(g)); text = Buffer.concat([text, Buffer.alloc((4 - text.length % 4) % 4, 0x20)]); const head = Buffer.alloc(20), mid = Buffer.alloc(8); head.write('glTF', 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + text.length + at, 8); head.writeUInt32LE(text.length, 12); head.writeUInt32LE(0x4e4f534a, 16); mid.writeUInt32LE(at, 0); mid.writeUInt32LE(0x004e4942, 4);
  writeFileSync(join(out, name + '.glb'), Buffer.concat([head, text, mid, ...views])); console.log(name, i.length / 3, 'triangles');
}
// Each stretch has corners of its own, so that its picture runs from one border to the other and nothing outside the sheet is asked for. `rows`: radius, height, place in the picture.
const sky = { p: [], n: [], t: [], i: [] }, SIDES = 12;
for (const { repeat, turn, rows } of [{ repeat: 2, turn: 75, rows: [[178, 60, 0.498], [150, 158, 0.23], [95, 225, 0.002]] }, { repeat: 3, turn: 70, rows: [[172, 2, 0.998], [154, 122, 0.502]] }])
  for (let q = 0; q + 1 < rows.length; q++) for (let k = 0; k < SIDES; k++) {
    const each = SIDES / repeat, at = sky.p.length / 3; for (const [r, y, v] of [rows[q], rows[q + 1]]) for (const e of [0, 1]) { const w = (k + e) / SIDES * Math.PI * 2 + turn * Math.PI / 180; sky.p.push(Math.sin(w) * r, y, Math.cos(w) * r); sky.n.push(0, 1, 0); sky.t.push(((k % each) + e) / each * 0.998 + 0.001, v); }
    sky.i.push(at, at + 2, at + 1, at + 1, at + 2, at + 3);
  }
save('sky', sky, [1, 1, 1, 1]);
// Radius, height, place in the picture. The files come in with left and right changed over: the berth, west of it, lies at a quarter turn. Towards it the slope sinks from step to step, as a bowl does at its lip, and the picture slides down with it: its roofs are the rim everywhere.
const rim = { p: [], n: [], t: [], i: [] }, ROUND = 16, EACH = 4, SLOPE = [[118, 0, 0.8], [133, 34, 0.46], [160, 77, 0.04]], SINKS = [12, 38, 61, 74];
const upTo = (h) => { const [a, b] = h < SLOPE[1][1] ? SLOPE : SLOPE.slice(1), k = (h - a[1]) / (b[1] - a[1]); return a.map((v, i) => v + (b[i] - v) * k); };
for (let k = 1; k < ROUND - 1; k++) {
  const at = rim.p.length / 3, high = [0, 1].map((e) => SINKS[Math.min(k + e - 1, ROUND - 1 - k - e)] ?? SLOPE[2][1]);
  for (let q = 0; q < 3; q++) for (const e of [0, 1]) { const [r, y, v] = upTo(q === 2 ? high[e] : q * Math.min(SLOPE[1][1], high[e] / 2)), w = (k + e) / ROUND * Math.PI * 2 + Math.PI / 2; rim.p.push(Math.sin(w) * r, y, Math.cos(w) * r); rim.n.push(0, 1, 0); rim.t.push(((k % EACH) + e) / EACH * 0.998 + 0.001, v - upTo(high[e])[2] + SLOPE[2][2]); }
  for (const q of [at, at + 2]) rim.i.push(q, q + 1, q + 2, q + 1, q + 3, q + 2);
}
save('pan-rim', rim, [1, 1, 1, 1]);
const cord = { p: [], n: [], t: [], i: [] }, RINGS = 9, THIN = 0.013;
for (let r = 0; r < RINGS; r++) { const z = r / (RINGS - 1), x = 0.03 * Math.sin(z * 2 * Math.PI), y = -4 * 0.25 * z * (1 - z), l = Math.hypot(1, 1 - 2 * z); for (let k = 0; k < 4; k++) { const a = (k + 0.5) * Math.PI / 2, u = Math.cos(a), v = Math.sin(a); cord.p.push(x + u * THIN, y + v * THIN / l, z + v * THIN * (1 - 2 * z) / l); cord.n.push(u, v / l, v * (1 - 2 * z) / l); cord.t.push(0.01, 0.01); } }
for (let r = 0; r + 1 < RINGS; r++) for (let k = 0; k < 4; k++) { const a = r * 4 + k, b = r * 4 + (k + 1) % 4; cord.i.push(a, b, a + 4, b, b + 4, a + 4); }
save('cord-bent', cord, [0.584, 0.521, 0.397, 1]);
