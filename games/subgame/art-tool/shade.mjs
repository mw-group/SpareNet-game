// Makes the shadow on the scale out of the hero himself: the same body, bones, motions and clothes, no picture, no face, a wash of thin ink with a soft edge.
//   node shade.mjs <hero.glb> <out.glb> [clip,clip,...]      without a list all motions stay
// Each part of him is one solid skin of thin ink, and round it six more of the same tone, each a little wider and thinner (the paint "clear"), so that the edge runs out as on wet paper,
// here broad, there narrow. Because all skins have one tone, nothing of the cloth or the face shows inside. Below the knees the solid skin becomes clear as well and runs out into the ground.
import { readFileSync, writeFileSync } from 'node:fs';
const [, , from, to, list] = process.argv, b = readFileSync(from), n = b.readUInt32LE(12), g = JSON.parse(b.subarray(20, 20 + n)), D = b.subarray(28 + n);
const WIDE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }, SIZE = { 5121: 1, 5123: 2, 5125: 4, 5126: 4 };
const get = (i) => {
  const a = g.accessors[i], v = g.bufferViews[a.bufferView], w = WIDE[a.type], s = SIZE[a.componentType], step = v.byteStride ?? w * s, o = (v.byteOffset ?? 0) + (a.byteOffset ?? 0), out = [];
  for (let k = 0; k < a.count; k++) for (let j = 0; j < w; j++) {
    const p = o + k * step + j * s;
    out.push(a.componentType === 5126 ? D.readFloatLE(p) : a.componentType === 5125 ? D.readUInt32LE(p) : a.componentType === 5123 ? D.readUInt16LE(p) / (a.normalized ? 65535 : 1) : D[p] / (a.normalized ? 255 : 1));
  }
  return out;
};
/** How far out each skin lies in metres (before it is made uneven), how thick its ink is. TONE is the ink itself (as light, not as on the screen), ARMS how much darker what strikes is. SPREAD makes the wet edge so many times as wide. */
const SKINS = [[0, 1], [0.006, 0.2], [0.014, 0.15], [0.024, 0.11], [0.037, 0.08], [0.053, 0.055], [0.073, 0.035]].map(([o, i]) => [o * Number(process.env.SPREAD ?? 1), i]), TONE = (process.env.TONE ?? '25,23,20').split(',').map(Number), ARMS = 0.72, FADE = 0.42;
/** How broad the wet edge is at a place, 0.25 to 1.75: slow, so that no step and no thorn appears. */
const broad = (x, y, z) => 1 + 0.45 * Math.sin(y * 6.1 + 2.2 * Math.sin(x * 4.3 + 0.7)) + 0.3 * Math.sin(x * 7.7 - z * 5.2 + 1.9 * Math.sin(y * 3.7));
/** Slow blots over the body, 0 to 1. */
const blot = (x, y, z) => 0.5 + 0.25 * Math.sin(x * 9 + 1.7 * Math.sin(y * 5 + z * 4)) + 0.25 * Math.sin(y * 7 - z * 8 + 2 * Math.sin(x * 6));
/** The soft edge has no use for fingers and folds: all points in one small cube become the one nearest to their middle, and what has no surface any more is left out. */
const CUBE = Number(process.env.CUBE ?? 0.06);
function coarse(T, one, P) {
  const cubes = new Map(), at = (k, j) => P[one[k] * 3 + j], key = (k) => [0, 1, 2].map((j) => Math.floor(at(k, j) / CUBE)).join();
  one.forEach((_, k) => { const q = key(k); if (!cubes.has(q)) cubes.set(q, []); cubes.get(q).push(k); });
  const to = []; for (const all of cubes.values()) {
    const mid = [0, 1, 2].map((j) => all.reduce((n, k) => n + at(k, j), 0) / all.length), far = (k) => Math.hypot(...mid.map((v, j) => at(k, j) - v)), best = all.reduce((x, k) => (far(k) < far(x) ? k : x)); for (const k of all) to[k] = best;
  }
  const out = [], had = new Set(); for (let k = 0; k < T.length; k += 3) { const t = [to[T[k]], to[T[k + 1]], to[T[k + 2]]], id = [...t].sort((a, q) => a - q).join(); if (new Set(t).size === 3 && !had.has(id)) { had.add(id); out.push(...t); } }
  return out;
}
const parts = [], views = [], acc = [], meshes = [], kept = new Map();
let at = 0, faces = 0;
const push = (buf, target) => {
  const pad = Buffer.alloc((4 - buf.length % 4) % 4);
  parts.push(buf, pad); views.push({ buffer: 0, byteOffset: at, byteLength: buf.length, ...(target ? { target } : {}) }); at += buf.length + pad.length;
  return views.length - 1;
};
const put = (typed, type, componentType, count, more = {}, target) => { acc.push({ bufferView: push(Buffer.from(typed.buffer, typed.byteOffset, typed.byteLength), target), componentType, count, type, ...more }); return acc.length - 1; };
g.meshes.forEach((m, mi) => {
  if (m.name === 'sword') return;
  const p = m.primitives[0], P = get(p.attributes.POSITION), J = get(p.attributes.JOINTS_0), W = get(p.attributes.WEIGHTS_0), I = get(p.indices);
  // One point for all that lie in the same place, so that no skin tears along a seam of the picture.
  const seen = new Map(), one = [], id = [], T = [];
  for (let k = 0; k < P.length / 3; k++) { const key = [0, 1, 2].map((j) => Math.round(P[k * 3 + j] * 2e4)).join(); if (!seen.has(key)) { seen.set(key, one.length); one.push(k); } id.push(seen.get(key)); }
  for (let k = 0; k < I.length; k += 3) { const t = [id[I[k]], id[I[k + 1]], id[I[k + 2]]]; if (t[0] !== t[1] && t[1] !== t[2] && t[0] !== t[2]) T.push(...t); }
  const c = one.length, S = SKINS.length, N = new Float64Array(c * 3), v = (k, j) => P[one[k] * 3 + j];
  for (let k = 0; k < T.length; k += 3) {
    const [a, q, d] = [T[k], T[k + 1], T[k + 2]], e = [0, 1, 2].map((j) => v(q, j) - v(a, j)), f = [0, 1, 2].map((j) => v(d, j) - v(a, j));
    const x = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]];
    for (const r of [a, q, d]) for (let j = 0; j < 3; j++) N[r * 3 + j] += x[j];
  }
  const pos = new Float32Array(c * S * 3), col = new Uint8Array(c * S * 4), jo = new Uint8Array(c * S * 4), we = new Uint8Array(c * S * 4), rough = coarse(T, one, P), ix = new Uint16Array(T.length + rough.length * (S - 1)), lo = [9, 9, 9], hi = [-9, -9, -9];
  let to = 0;
  if (c * S > 65535) throw Error(`${m.name}: too many points`);
  const arms = /hands|arms/.test(m.name) ? ARMS : 1;
  SKINS.forEach(([out, ink], s) => {
    for (let k = 0; k < c; k++) {
      const o = s * c + k, l = Math.hypot(N[k * 3], N[k * 3 + 1], N[k * 3 + 2]) || 1, x = v(k, 0), y = v(k, 1), z = v(k, 2), w = out * broad(x, y, z);
      for (let j = 0; j < 3; j++) { const q = (pos[o * 3 + j] = v(k, j) + (N[k * 3 + j] / l) * w); lo[j] = Math.min(lo[j], q); hi[j] = Math.max(hi[j], q); }
      const low = Math.max(0, Math.min(1, y / FADE)), tone = arms * (0.86 + 0.3 * blot(x, y, z)) * (1.25 - 0.25 * Math.min(1, y / 1.2));
      col.set([...TONE.map((q) => Math.round(q * tone)), Math.round(255 * ink * (0.26 + 0.74 * low * low * (3 - 2 * low)))], o * 4);
      let sum = 0;
      for (let j = 0; j < 4; j++) { jo[o * 4 + j] = J[one[k] * 4 + j]; we[o * 4 + j] = Math.round(255 * W[one[k] * 4 + j]); sum += we[o * 4 + j]; }
      we[o * 4] += 255 - sum;
    }
    for (const q of s ? rough : T) ix[to++] = q + s * c;
  });
  // What lies below FADE goes from the solid skin to the clear ones.
  const three = []; for (let k = 0; k < T.length; k += 3) three.push([T[k], T[k + 1], T[k + 2]]);
  const above = three.filter((t) => t.every((q) => v(q, 1) >= FADE)), solid = above.length * 3; ix.set([...above, ...three.filter((t) => !above.includes(t))].flat());
  faces += ix.length / 3; kept.set(mi, meshes.length);
  const attributes = { POSITION: put(pos, 'VEC3', 5126, c * S, { min: lo, max: hi }, 34962), COLOR_0: put(col, 'VEC4', 5121, c * S, { normalized: true }, 34962), JOINTS_0: put(jo, 'VEC4', 5121, c * S, {}, 34962), WEIGHTS_0: put(we, 'VEC4', 5121, c * S, { normalized: true }, 34962) };
  meshes.push({ name: m.name, primitives: [[0, solid, 0], [solid, ix.length, 1]].filter(([a, z]) => z > a).map(([a, z, material]) => ({ attributes, indices: put(ix.slice(a, z), 'SCALAR', 5123, z - a, {}, 34963), material })) });
});
const moved = new Map(), carry = (i) => {
  if (!moved.has(i)) {
    const a = g.accessors[i], v = g.bufferViews[a.bufferView], o = (v.byteOffset ?? 0) + (a.byteOffset ?? 0), { byteOffset, bufferView, ...rest } = a;
    acc.push({ ...rest, bufferView: push(Buffer.from(D.subarray(o, o + a.count * WIDE[a.type] * SIZE[a.componentType]))) }); moved.set(i, acc.length - 1);
  }
  return moved.get(i);
};
const skins = g.skins.map((s) => ({ ...s, inverseBindMatrices: carry(s.inverseBindMatrices) })), want = list?.split(',');
const animations = g.animations.filter((a) => !want || want.includes(a.name)).map((a) => ({ ...a, samplers: a.samplers.map((s) => ({ ...s, input: carry(s.input), output: carry(s.output) })) }));
// The places of the meshes left out stay as empty nodes: the numbers of the others do not change.
const nodes = g.nodes.map((o) => { if (o.mesh === undefined) return o; const { mesh, skin, ...rest } = o; return kept.has(mesh) ? { ...rest, mesh: kept.get(mesh), skin } : rest; });
const materials = ['ink', 'ink_clear'].map((name) => ({ name, ...(name === 'ink' ? {} : { alphaMode: 'BLEND' }), pbrMetallicRoughness: { baseColorFactor: [1, 1, 1, 1], metallicFactor: 0 }, extensions: { KHR_materials_unlit: {} } }));
let j = Buffer.from(JSON.stringify({ asset: g.asset, scene: g.scene, scenes: g.scenes, nodes, meshes, skins, animations, materials, extensionsUsed: ['KHR_materials_unlit'], accessors: acc, bufferViews: views, buffers: [{ byteLength: at }] }));
j = Buffer.concat([j, Buffer.alloc((4 - j.length % 4) % 4, 32)]);
const h = Buffer.alloc(20), h2 = Buffer.alloc(8);
h.writeUInt32LE(0x46546C67, 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + j.length + at, 8); h.writeUInt32LE(j.length, 12); h.writeUInt32LE(0x4E4F534A, 16); h2.writeUInt32LE(at, 0); h2.writeUInt32LE(0x004E4942, 4);
writeFileSync(to, Buffer.concat([h, j, h2, ...parts]));
console.log(`${to}: ${faces} triangles, ${animations.length} motions, ${Math.round((28 + j.length + at) / 1024)} KB`);
