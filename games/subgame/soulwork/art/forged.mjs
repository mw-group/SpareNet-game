// Two small things of iron and of lead, each worked out from a few numbers: node art/forged.mjs assets/models
import { writeFileSync } from 'node:fs';

/** Writes one mesh: corners, the way each looks, its place on the picture, its colour, and the triangles. */
function save(name, pos, nor, uv, col, idx) {
  const parts = [new Float32Array(pos), new Float32Array(nor), new Float32Array(uv), new Float32Array(col), new Uint16Array(idx)].map((a) => Buffer.from(a.buffer));
  let size = 0; const views = parts.map((b) => { const v = { buffer: 0, byteOffset: size, byteLength: b.length }; size += b.length; return v; }), count = pos.length / 3;
  const span = (f) => [0, 1, 2].map((q) => f(...pos.filter((_, i) => i % 3 === q)));
  const json = Buffer.from(JSON.stringify({ asset: { version: '2.0' }, scene: 0, scenes: [{ nodes: [0] }], nodes: [{ mesh: 0, name }], materials: [{ name }], buffers: [{ byteLength: size }], bufferViews: views,
  meshes: [{ primitives: [{ attributes: { POSITION: 0, NORMAL: 1, TEXCOORD_0: 2, COLOR_0: 3 }, indices: 4, material: 0 }] }],
  accessors: [...['VEC3', 'VEC3', 'VEC2', 'VEC4'].map((type, i) => ({ bufferView: i, componentType: 5126, count, type, ...(i ? {} : { min: span(Math.min), max: span(Math.max) }) })), { bufferView: 4, componentType: 5123, count: idx.length, type: 'SCALAR' }] })), text = Buffer.concat([json, Buffer.alloc((4 - json.length % 4) % 4, 32)]), bin = Buffer.concat([...parts, Buffer.alloc((4 - size % 4) % 4)]);
  const head = (a, ...rest) => { const b = Buffer.alloc(4 * (1 + rest.length)); [a, ...rest].forEach((q, i) => b.writeUInt32LE(q, i * 4)); return b; };
  writeFileSync(`${process.argv[2]}/${name}.glb`, Buffer.concat([head(0x46546c67, 2, 12 + 8 + text.length + 8 + bin.length), head(text.length, 0x4e4f534a), text, head(bin.length, 0x004e4942), bin])); console.log(name, idx.length / 3, 'triangles');
}

// ───── link.glb: one link of the thin chain between the last two great links (chain-link.ts).
// A forged bar bent round: dark inside, its outer edges worn, bright where the next link rubs on it. It wears the riveted band of sheets/parts.jpg,
// between two rivets, so it costs no picture. Middle at 0, upright along y, flat along z. Its colour comes from the part that places it.

/** Half its width and height, how thick the iron is, and how much of a corner is cut off. With this height two links a pitch of 0.24 apart just touch. */
const X = 0.085, Y = 0.16, T = 0.04, CUT = 0.034, EDGE = 0.011;
/** Dots of the band in the picture (1024 a side) between two rivets, and its upper and lower rim. */
const BAND = [[408, 520], [565, 677]], TOP = 757, LOW = 815, SIDE = 1024;
/** The ends wear the pale paper of the same picture, darkened to the tone of the band except in the middle, where the next link keeps them bright. */
const PALE = [897, 951, 770, 786], DULL = 0.3;
/** Round it, the same corners on the outside and the inside: the outside is cut by CUT, the inside by less. A corner in the middle of either end, where the next link lies. */
const round = (x, y, c) => [[0, y], [x - c, y], [x, y - c], [x, -y + c], [x - c, -y], [0, -y], [-x + c, -y], [-x, -y + c], [-x, y - c], [-x + c, y]];
const outer = round(X, Y, CUT), rim = round(X - EDGE, Y - EDGE, CUT - EDGE * 0.6), inner = round(X - T, Y - T, 0.016);
const n = outer.length, z = T / 2;
/** Lines that run round it, from the back over the outside to the front and home through the hole: which outline, how far forward, how far down the band. */
const lines = [[inner, -z, 1], [rim, -z, 0.3], [outer, -z + EDGE, 0.12], [outer, z - EDGE, 0.02], [rim, z, 0.3], [inner, z, 1]];
/** How light the face from this line to the next is at its two sides, on the bare bar and where it is rubbed. */
const LIGHT = [[[0.4, 0.66], [1, 0.6]], [[0.95, 0.9], [0.6, 0.55]], [[0.78, 0.78], [0.5, 0.5]], [[0.9, 0.95], [0.55, 0.6]], [[0.66, 0.4], [0.6, 1]], [[0.26, 0.26], [1, 1]]];
const pos = [], nor = [], uv = [], col = [], idx = [];
const sub = (a, b) => a.map((v, i) => v - b[i]), cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const along = [0]; for (let i = 0; i < n; i++) { const a = outer[i], b = outer[(i + 1) % n]; along.push(along[i] + Math.hypot(a[0] - b[0], a[1] - b[1])); }
const half = along[n / 2];
for (let i = 0; i < n; i++) for (let k = 0; k < lines.length; k++) {
  const j = (i + 1) % n, [a, za, va] = lines[k], [b, zb, vb] = lines[(k + 1) % lines.length], home = k === lines.length - 1;
  const p = [[...a[i], za], [...a[j], za], [...b[j], zb], [...b[i], zb]], m = cross(sub(p[1], p[0]), sub(p[3], p[0])), long = Math.hypot(...m), at = pos.length / 3;
  const side = i < n / 2 ? 0 : 1, u = [i, i + 1].map((q) => { const w = (along[q] - side * half) / half, [from, to] = BAND[side]; return (from + (to - from) * w) / SIDE; });
  const down = home ? [0.6, 0.95] : [va, vb], v = down.map((q) => (TOP + (LOW - TOP) * q) / SIDE), rubbed = [i, j].map((q) => q % (n / 2) === 0 ? 1 : 0);
  const end = rubbed[0] || rubbed[1];
  if (end) { u[0] = (rubbed[0] ? PALE[0] : PALE[1]) / SIDE; u[1] = (rubbed[1] ? PALE[0] : PALE[1]) / SIDE; for (const q of [0, 1]) v[q] = (PALE[2] + (PALE[3] - PALE[2]) * down[q]) / SIDE; }
  p.forEach((q, c) => {
    pos.push(...q); nor.push(...m.map((w) => -w / long)); uv.push(u[c === 1 || c === 2 ? 1 : 0], v[c > 1 ? 1 : 0]);
    const s = c > 1 ? 1 : 0, r = rubbed[c === 1 || c === 2 ? 1 : 0], w = LIGHT[k][r][s] * (end && !r ? DULL : 1); col.push(w, w, w, 1);
  });
  idx.push(at, at + 2, at + 1, at, at + 3, at + 2);
}
save('link', pos, nor, uv, col, idx);

// ───── plummet.glb: the lead that goes down the shaft of the pillar the first time (scene.ts, plumb). Its tip at 0, its ring at 0.94. It wears the lead of
// sheets/gate.jpg, which the pillar has anyway. Its widest edge is rubbed from the walls of the shaft, tip and throat are dark.
{
  const SIDES = 14, LEAD = [842, 962, 872, 1012], RINGS = [[0, 0.02, 0.5], [0.3, 0.147, 0.62], [0.655, 0.288, 0.72], [0.69, 0.3, 1], [0.725, 0.292, 1], [0.76, 0.27, 0.74], [0.92, 0.13, 0.5], [0.94, 0.115, 0.75], [0.94, 0.02, 0.35]];
  const pos = [], nor = [], uv = [], col = [], idx = [], up = [0]; for (let i = 1; i < RINGS.length; i++) up.push(up[i - 1] + Math.hypot(RINGS[i][0] - RINGS[i - 1][0], RINGS[i][1] - RINGS[i - 1][1]));
  for (let i = 0; i + 1 < RINGS.length; i++) for (let k = 0; k < SIDES; k++) {
    const [y0, r0, w0] = RINGS[i], [y1, r1, w1] = RINGS[i + 1], a = k / SIDES * Math.PI * 2, b = (k + 1) / SIDES * Math.PI * 2, long = Math.hypot(y1 - y0, r1 - r0), n = pos.length / 3;
    // Over the picture and back again, so that no seam shows.
    const over = (q) => LEAD[0] + (LEAD[1] - LEAD[0]) * Math.abs(1 - ((q / SIDES * 4) % 2)), down = (q) => LEAD[3] - (LEAD[3] - LEAD[2]) * up[q] / up[up.length - 1];
    for (const [t, y, r, w, c, q] of [[a, y0, r0, w0, k, i], [b, y0, r0, w0, k + 1, i], [b, y1, r1, w1, k + 1, i + 1], [a, y1, r1, w1, k, i + 1]]) {
      pos.push(Math.cos(t) * r, y, Math.sin(t) * r); nor.push(Math.cos(t) * (y1 - y0) / long, (r0 - r1) / long, Math.sin(t) * (y1 - y0) / long); uv.push(over(c) / 1024, down(q) / 1024); col.push(w, w, w, 1);
    }
    idx.push(n, n + 2, n + 1, n, n + 3, n + 2);
  }
  save('plummet', pos, nor, uv, col, idx);
}
