// Makes the ground of Bramblepost out of land.ts and things.ts: blocks of 100 m at two levels of detail with their light and
// colours, and the map. Run after every change of those two files:
//   node make-world.mjs [land]     (land: 1, 2 or 3; Node 22.18 or newer reads .ts files by itself)
import { mkdirSync, writeFileSync } from 'node:fs';
import { deflateSync } from 'node:zlib';
import { registerHooks } from 'node:module';
import { join } from 'node:path';
const here = import.meta.dirname, out = join(here, 'assets');
mkdirSync(out, { recursive: true });
registerHooks({ resolve: (s, c, next) => next(/^\.\/[a-z0-9-]+$/.test(s) ? s + '.ts' : s, c) });
const id = Number(process.argv[2] ?? 1), tag = id === 1 ? '' : id;
const { enter, hold } = await import('./regions.ts'); (await import('./content/lands.ts')).default.forEach((l, i) => hold(i + 1, l)); enter(id);
const { Ground, EDGE, CELL, blooms, kindAt, lush, noise, woods, soft } = await import('./land.ts');
const { nature, built, SHAPES } = await import('./things.ts');

const g = new Ground(), N = g.n, trees = nature(g), houses = built(g);
const rgb = (t) => [1, 3, 5].map((i) => parseInt(t.slice(i, i + 2), 16) / 255), mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
// The second land is grey, violet and moss green.
const PALETTE = { 1: { grass: '#74b843', grass2: '#97d150', deep2: '#5cae4c', gold: '#c6da5c', long: '#7fb848', dry: '#a9d254', dry2: '#93c84e', wood: '#5fa04b', wood2: '#7bb04e' }, 5: { grass: '#b98078', grass2: '#cf9d86', deep2: '#97626a', gold: '#e2bf88', long: '#a8696a', dry: '#d6ad8b', dry2: '#c99a80', wood: '#9a6a68', wood2: '#b5857a', path: '#efdfbd', rock: '#a58a8c', rock2: '#8a717a', sand: '#c9a58d', wet: '#a07f78', deep: '#6d5560', stone: '#dccbae', thorn: '#5e3347' }, 4: { grass: '#cfd6d8', grass2: '#dfe4e2', deep2: '#bccbd0', gold: '#e4dcc4', long: '#c4cabd', dry: '#d8d6c6', dry2: '#cbd0c8', wood: '#c6d2dc', wood2: '#d6dee4', snow: '#f1f5fa', snow2: '#dde7f2', ice: '#a3cfe4', ice2: '#c3e2ee', path: '#cbbfb6', rock: '#a39d9c', rock2: '#8b8890', stone: '#b9b4b0' }, 3: { grass: '#a9bd6a', grass2: '#c3cc7c', deep2: '#8fae66', gold: '#e6cf86', long: '#b9b06a', dry: '#dcc98a', dry2: '#cbbf7a', wood: '#9aa860', wood2: '#b5ad6c', path: '#d8bd90', rock: '#b3a184', rock2: '#97907c', sand: '#ffeab6', wet: '#c9b184', deep: '#3f9a98', stone: '#c9b68c' }, 2: { grass: '#7f9455', grass2: '#9aa862', deep2: '#5f7f52', gold: '#b9a566', heath: '#b0949c', heath2: '#bda39c', heather: '#ab919c', long: '#9a8a86', dry: '#a3a468', dry2: '#8f9c60', wood: '#6b7d48', wood2: '#8a8f4e', path: '#b8ada0', rock: '#9aa1a9', rock2: '#7d848f', sand: '#8d7d6c', wet: '#5f564f', deep: '#35505c', slate: '#949ca8', stone: '#a5a9b0' } };
const C = Object.fromEntries(Object.entries({ grass: '#7fb34a', grass2: '#a9cf58', deep2: '#569a50', gold: '#e2d267', heather: '#a48fb0', long: '#8aa845', dry: '#bfd05c', dry2: '#a6c655', wood: '#6c9c4e', wood2: '#8fa852', path: '#cfae7c', rock: '#9a9088', rock2: '#7f7a80', sand: '#e2cf9c', wet: '#a99a72', deep: '#3f7f86', field: '#a98352', thorn: '#5b4350', stone: '#b9ae98', heath: '#8f62a0', heath2: '#a97fb4', peat: '#6b5a4c', slate: '#8c97ac', ...PALETTE[id] }).map(([k, v]) => [k, rgb(v)]));

// Light: the sun stands in the south-west, not too high; hills throw soft shadows.
const SUN = [-0.62, 0.42, -0.6], len = Math.hypot(...SUN), L = SUN.map((v) => v / len);
function shadow(x, y, z) {
  let k = 1;
  for (let d = 3; d < 95; d *= 1.17) { const over = g.at(x + L[0] * d, z + L[2] * d) - (y + L[1] * d); k = Math.min(k, 1 - soft(-0.02 * d, 0.05 * d, over)); if (k < 0.02) break; }
  return k;
}
// Dark below trees and beside walls.
const dark = new Float32Array(N * N);
for (const p of [...trees, ...houses]) {
  const s = SHAPES[p.model]; if (!s) continue;
  const tree = /oak|pine|birch|old|bent|fir$|m5-tree/.test(p.model), r = (tree ? { oak: 3.1, pine: 2.2, birch: 2.2, old: 9, 'm2-bent': 2.2, 'm3-pine': 2.8, 'm4-fir': 1.7, 'm5-tree': 2.2 }[p.model] : Math.max(...s.map((q) => Math.hypot(q[1], q[2]) + Math.max(q[3], q[4]))) + 0.6) * p.size;
  // A low sun: everything throws a long shade over the ground to the north-east.
  const flat = Math.hypot(L[0], L[2]), ux = -L[0] / flat, uz = -L[2] / flat, tall = (tree ? { oak: 6, pine: 7, birch: 6, old: 11, 'm2-bent': 5, 'm3-pine': 5.5, 'm4-fir': 6, 'm5-tree': 5.5 }[p.model] : Math.max(...s.map((q) => q[7] ?? q[6]))) * p.size;
  const far = Math.min(24, (tall * flat) / L[1]), wide = r * (tree ? 0.72 : 0.8), reach = far + r + 2;
  if (p.model === 'bridge' || p.model === 'pier' || p.model === 'briar' || p.model === 'm4-peaks' || p.model === 'm5-oldest' || p.model === 'm5-floor') continue;
  for (let j = Math.floor((p.z - reach + EDGE) / CELL); j <= (p.z + reach + EDGE) / CELL; j++) for (let i = Math.floor((p.x - reach + EDGE) / CELL); i <= (p.x + reach + EDGE) / CELL; i++) {
    if (i < 0 || j < 0 || i >= N || j >= N) continue;
    const dx = i * CELL - EDGE - p.x, dz = j * CELL - EDGE - p.z, along = dx * ux + dz * uz, side = Math.abs(dx * uz - dz * ux), k = j * N + i;
    const by = (tree ? 0.36 : 0.32) * soft(wide + 1.3, wide * 0.55, side) * soft(-r - 0.8, r * 0.2, along) * soft(far + 1, far * 0.62, along);
    dark[k] = Math.max(dark[k], 1 - (1 - dark[k]) * (1 - by * (dark[k] > 0.3 ? 0.45 : 1)));
  }
}
// Which of the four pictures of the ground lies on a corner: [earth, rock, sand], the rest is grass.
const LAID = { path: [1, 0, 0], field: [1, 0, 0], peat: [1, 0, 0], thorn: [0.8, 0.2, 0], wood: [0.35, 0, 0], rock: [0, 1, 0], slate: [0, 1, 0], stone: [0, 1, 0], sand: [0, 0, 1], wet: [0, 0, 1] };
const colors = new Float32Array(N * N * 3), shares = new Float32Array(N * N * 3), kinds = [];
for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
  const x = i * CELL - EDGE, z = j * CELL - EDGE, y = g.corner(i, j), kind = kindAt(g, x, z), a = noise(x, z, 19, 50), b = noise(x, z, 6, 51);
  kinds.push(kind);
  const laid = [...(LAID[kind] ?? [0, 0, 0])]; if (y < 0.5) { const k = soft(0.5, -0.4, y); laid[0] *= 1 - k; laid[1] *= 1 - k * 0.5; laid[2] = Math.max(laid[2], k * (1 - laid[1])); }
  shares.set(laid, (j * N + i) * 3);
  let c = kind === 'grass' ? mix(C.grass, C.grass2, a) : kind === 'dry' ? mix(C.dry, C.dry2, a) : kind === 'wood' ? mix(C.wood, C.wood2, a) : kind === 'rock' ? mix(C.rock, C.rock2, b) : kind === 'heath' ? mix(C.heath, C.heath2, a) : kind === 'slate' ? mix(C.slate, C.rock2, a * 0.6) : kind === 'snow' ? mix(C.snow, C.snow2, a * 0.8) : kind === 'ice' ? mix(C.ice, C.ice2, b) : C[kind];
  // Soft borders between meadow and dry grass, and between meadow and wood.
  if (kind === 'heath') { c = mix(c, C.grass, soft(0.75, 0.5, lush(x, z)) * 0.8); c = mix(c, C.deep2, soft(0.55, 0.75, noise(x, z, 58, 70)) * 0.45); }
  if (kind === 'grass' || kind === 'dry') {
    // Broad patches as a painter lays them: deep green in the hollows, gold on the backs of the hills, heather, long grass, flowers.
    const big = noise(x, z, 58, 70), mid = noise(x, z, 23, 71), low = (g.at(x + 14, z) + g.at(x - 14, z) + g.at(x, z + 14) + g.at(x, z - 14)) / 4 - y;
    c = mix(c, C.deep2, soft(0.5, 0.68, big) * 0.85); c = mix(c, C.gold, soft(0.42, 0.26, big) * soft(0.35, 0.6, mid) * 0.9);
    c = mix(c, C.deep2, soft(0.6, 2.4, low) * 0.7); c = mix(c, C.gold, soft(0.7, 2.6, -low) * 0.45);
    c = mix(c, C.heather, soft(0.66, 0.76, noise(x, z, 31, 72)) * soft(12, 17, y) * 0.75);
    c = mix(c, C.long, lush(x, z) * 0.6); c = mix(c, [0.97, 0.9, 0.66], Math.min(1, blooms(x, z)) * 0.16);
  }
  if (kind === 'grass') { c = mix(c, C.dry, soft(0.46, 0.6, noise(x, z, 40, 23)) * 0.8); c = mix(c, C.wood, soft(0.05, 0.5, woods(x, z)) * 0.9); }
  if (id === 3 && kind === 'sand') {
    // What the sea covers twice a day: damp sand with ripples across the wind, and the line of weed where it turns back.
    const damp = soft(1.75, 0.9, y), ripple = 0.5 + 0.5 * Math.sin((z + noise(x, z, 17, 80) * 16) * 1.15);
    c = mix(c, C.wet, damp * (0.3 + 0.55 * ripple * soft(0.35, 0.6, noise(x, z, 26, 81)))); c = mix(c, [0.42, 0.46, 0.3], soft(0.24, 0.05, Math.abs(y - 1.75 - (b - 0.5) * 0.3)) * 0.42);
  }
  // The floor of the quarry is seen without its water one day.
  if (id === 2 && kind === 'slate' && y < 0.5) c = mix(c, C.rock2, soft(0.5, -4, y) * 0.7); else {
  if (y < 0.5) c = mix(c, C.wet, soft(0.5, -0.4, y));
  if (y < -0.3) c = mix(c, C.deep, soft(-0.3, -3, y));
  }
  // Cliffs: broad lighter and darker masses, and wavy bands one above the other.
  let mass = 1;
  if (LAID[kind]?.[1] === 1) { const wave = Math.sin((y + noise(x, z, 24, 91) * 9) * 0.62); mass = 0.84 + 0.3 * noise(x, z, 33, 90) + 0.045 * wave; if (kind === 'rock') c = mix(c, C.rock2, soft(0.45, 0.7, noise(x, z, 41, 92)) * 0.6); }
  const s = g.slope(x, z, 1.4), l = Math.hypot(s.x, 1, s.z), n = [-s.x / l, 1 / l, -s.z / l], lit = Math.max(0, n[0] * L[0] + n[1] * L[1] + n[2] * L[2]);
  const sun = lit * shadow(x, y + 0.4, z), hollow = soft(2.5, -1.5, y - (g.at(x + 7, z) + g.at(x - 7, z) + g.at(x, z + 7) + g.at(x, z - 7)) / 4) * 0.16;
  const k = (id === 4 ? 0.9 + 0.24 * sun : kind === 'wood' ? 0.8 + 0.42 * sun : id === 1 ? 0.66 + 0.58 * sun : id === 3 ? 0.93 + 0.3 * sun : 0.8 + 0.42 * sun) * (1 - Math.min(0.42, dark[j * N + i]) * (id === 4 ? 0.62 : 1)) * (1 - hollow) * (0.94 + 0.12 * b) * mass;
  // Shade is a little bluer than sunlight.
  // Snow throws light back: its shade is pale.
  const cold = (id === 4 ? 0.6 : 1) * Math.min(1, 1 - Math.min(1, sun * 1.7) + dark[j * N + i]);
  colors.set([c[0] * k * (1.05 - 0.17 * cold), c[1] * k * (1 - 0.05 * cold), c[2] * k * (0.97 + (id === 1 ? 0.3 : 0.12) * cold)].map((v) => Math.min(1, v)), (j * N + i) * 3);
}

/** Writes one mesh as a .glb of the smallest kind the engine reads. */
function glb(name, pos, nor, col, uv, idx) {
  const P = new Float32Array(pos), B = new Uint8Array(col.length), I = new Uint16Array(idx), T = Uint8Array.from({ length: (uv.length / 2) * 4 }, (_, i) => (i % 4 < 2 ? Math.round(uv[(i >> 2) * 2 + (i % 4)] * 255) : 0)), lin = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
  col.forEach((v, i) => { B[i] = Math.round((i % 4 === 3 ? v : lin(Math.min(1, Math.max(0, v)))) * 255); });
  const Q = new Int8Array((pos.length / 3) * 4); for (let i = 0; i < Q.length; i++) if (i % 4 < 3) Q[i] = Math.round(nor[(i >> 2) * 3 + (i % 4)] * 127);
  const views = [], body = []; let at = 0;
  for (const a of [P, Q, B, T, I]) { const c = Buffer.from(a.buffer, a.byteOffset, a.byteLength), pad = -c.length & 3; views.push({ buffer: 0, byteOffset: at, byteLength: c.length }); body.push(c, Buffer.alloc(pad)); at += c.length + pad; }
  views[1].byteStride = views[3].byteStride = 4;
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], n = P.length / 3; P.forEach((v, i) => { lo[i % 3] = Math.min(lo[i % 3], v); hi[i % 3] = Math.max(hi[i % 3], v); });
  const doc = { asset: { version: '2.0' }, scene: 0, scenes: [{ nodes: [0] }], nodes: [{ name, mesh: 0 }], materials: [{ name: 'ground' }], meshes: [{ name, primitives: [{ attributes: { POSITION: 0, NORMAL: 1, COLOR_0: 2, TEXCOORD_0: 3 }, indices: 4, material: 0 }] }], buffers: [{ byteLength: at }], bufferViews: views,
    accessors: [{ bufferView: 0, componentType: 5126, count: n, type: 'VEC3', min: lo, max: hi }, { bufferView: 1, componentType: 5120, normalized: true, count: n, type: 'VEC3' }, { bufferView: 2, componentType: 5121, normalized: true, count: n, type: 'VEC4' }, { bufferView: 3, componentType: 5121, normalized: true, count: n, type: 'VEC2' }, { bufferView: 4, componentType: 5123, count: I.length, type: 'SCALAR' }] };
  let j = Buffer.from(JSON.stringify(doc)); j = Buffer.concat([j, Buffer.alloc(-j.length & 3, 32)]);
  const head = Buffer.alloc(20), mid = Buffer.alloc(8);
  [0x46546c67, 2, 28 + j.length + at, j.length, 0x4e4f534a].forEach((v, i) => head.writeUInt32LE(v, i * 4)); mid.writeUInt32LE(at, 0); mid.writeUInt32LE(0x004e4942, 4);
  writeFileSync(join(out, name + '.glb'), Buffer.concat([head, j, mid, ...body]));
}
const BLOCK = 100, per = (2 * EDGE) / BLOCK, cells = BLOCK / CELL;
for (let bj = 0; bj < per; bj++) for (let bi = 0; bi < per; bi++) for (const [level, step] of [['a', 1], ['m', 2], ['b', 5]]) {
  const pos = [], nor = [], col = [], uv = [], idx = [], n = cells / step, x0 = -EDGE + (bi + 0.5) * BLOCK, z0 = -EDGE + (bj + 0.5) * BLOCK;
  // The stage turns a file half round and mirrors it, which comes to x with its sign changed.
  const add = (i, j, down, dx = 0, dz = 0) => { const I = bi * cells + i * step, J = bj * cells + j * step, k = (J * N + I) * 3, s = g.slope(I * CELL - EDGE, J * CELL - EDGE, CELL * step), l = Math.hypot(s.x, 1, s.z); pos.push(-(I * CELL - EDGE - x0 + dx), g.corner(I, J) - down, J * CELL - EDGE - z0 + dz); nor.push(s.x / l, 1 / l, -s.z / l); col.push(colors[k], colors[k + 1], colors[k + 2], shares[k + 2]); uv.push(shares[k], shares[k + 1]); return pos.length / 3 - 1; };
  for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) add(i, j, 0);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const p = j * (n + 1) + i, q = p + 1, r = p + n + 1, s = r + 1; idx.push(p, q, s, p, s, r); }
  // A skirt hides the cracks between blocks of different detail. It leans under its own block, so that the skirts of two
  // neighbours never lie in one plane, and it is seen from outside only.
  const rim = (list, dx, dz, turned) => { const low = list.map(([i, j]) => add(i, j, 3, dx, dz)); for (let k = 0; k + 1 < list.length; k++) { const p = list[k][1] * (n + 1) + list[k][0], q = list[k + 1][1] * (n + 1) + list[k + 1][0]; if (turned) idx.push(q, p, low[k + 1], p, low[k], low[k + 1]); else idx.push(p, q, low[k + 1], p, low[k + 1], low[k]); } };
  const row = Array.from({ length: n + 1 }, (_, k) => k); rim(row.map((k) => [k, 0]), 0, 1, true); rim(row.map((k) => [k, n]), 0, -1, false); rim(row.map((k) => [0, k]), 1, 0, false); rim(row.map((k) => [n, k]), -1, 0, true);
  glb(`land${tag}-${bi}${bj}${level}`, pos, nor, col, uv, idx);
}

// ───────── the map: a drawing in inks, north at the top ─────────
const table = Array.from({ length: 256 }, (_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; }), crc = (b) => { let c = 0xffffffff; for (const q of b) c = table[(c ^ q) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
const chunk = (t, d) => { const b = Buffer.concat([Buffer.from(t), d]), o = Buffer.alloc(b.length + 8); o.writeUInt32BE(d.length, 0); b.copy(o, 4); o.writeUInt32BE(crc(b), b.length + 4); return o; };
const png = (name, size, raw) => { const h = Buffer.alloc(13); h.writeUInt32BE(size, 0); h.writeUInt32BE(size, 4); h.set([8, 6, 0, 0, 0], 8); writeFileSync(join(out, name + '.png'), Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', h), chunk('IDAT', deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))])); };

const M = 768, px = Buffer.alloc((M * 4 + 1) * M), byte = (q) => Math.max(0, Math.min(255, Math.round(q * 255)));
const paper = rgb('#efdcb4'), INK = rgb('#6b4a34'), tint = { grass: '#d9d79a', dry: '#e6d69a', wood: '#a9bb7c', path: '#b98a55', rock: '#c0ab94', sand: '#f3e3b8', field: '#dcb877', thorn: '#8d6d74', stone: '#cdbfa6', heath: '#cdb2cc', peat: '#b8a48c', slate: '#c3c4cc', snow: '#e8e2d2', ice: '#b4d3d8', ...(id === 5 ? { grass: '#dcae94', dry: '#e6c39a', wood: '#e9dccb', path: '#a8704e', rock: '#b9998f', stone: '#efe3cb', thorn: '#83566a' } : {}) };
for (let v = 0; v < M; v++) for (let u = 0; u < M; u++) {
  const x = ((u + 0.5) / M) * 2 * EDGE - EDGE, z = EDGE - ((v + 0.5) / M) * 2 * EDGE, y = g.at(x, z), kind = kindAt(g, x, z), s = g.slope(x, z, 1.6);
  let c = mix(rgb(tint[kind]), paper, 0.25).map((q) => q * (1 + Math.max(-0.22, Math.min(0.12, (s.x * L[0] + s.z * L[2]) * 0.2))));
  if (y < 0) c = mix(rgb('#a9c9c4'), rgb('#7fb0b6'), soft(0, -4, y));
  const f = (q) => Math.floor(q / 8), yr = g.at(x + 0.55, z), yu = g.at(x, z + 0.55);
  if (y > 0 && (f(y) !== f(yr) || f(y) !== f(yu))) c = mix(c, INK, 0.28);
  if (y < 0 !== yr < 0 || y < 0 !== yu < 0) c = mix(c, INK, 0.85);
  px.set([...c.map((q) => byte(q * (0.975 + 0.05 * noise(u, v, 3, 60)))), 255], v * (M * 4 + 1) + 1 + u * 4);
}
const spot = (u, v, r, c, a = 1) => { for (let j = Math.max(0, Math.floor(v - r)); j <= Math.min(M - 1, v + r); j++) for (let i = Math.max(0, Math.floor(u - r)); i <= Math.min(M - 1, u + r); i++) { const d = Math.hypot(i + 0.5 - u, j + 0.5 - v); if (d > r) continue; const o = j * (M * 4 + 1) + 1 + i * 4, k = a * soft(r, r - 1.2, d); for (let q = 0; q < 3; q++) px[o + q] = Math.round(px[o + q] * (1 - k) + c[q] * 255 * k); } };
const uv = (p) => [((p.x + EDGE) / (2 * EDGE)) * M, ((EDGE - p.z) / (2 * EDGE)) * M];
for (const p of trees) if (/oak|pine|birch|bent|fir$|m5-tree/.test(p.model)) { const [u, v] = uv(p); spot(u, v, 3.4, rgb('#5f7a4a'), 0.75); spot(u - 0.8, v - 1, 1.8, rgb('#8aa564'), 0.8); }
for (const p of houses) if (/house|station|mill|tower|light|hut|hall$|wall|winder|pump|slab-c|seamark|room|gate|wreck/.test(p.model)) { const [u, v] = uv(p), wall = /wall|slab/.test(p.model); spot(u, v, wall ? 3 : 6, INK); spot(u, v, wall ? 1.6 : 4.4, rgb(p.model === 'briar' ? '#7d4660' : /wall|hall|tower|winder|pump|slab|seamark|room|gate|wreck/.test(p.model) ? '#d8c9ac' : '#d2694a')); }
png('map' + tag, M, px);

// The grain of the ground: short soft strokes, nearly white, the same at both ends so that it can be repeated.
const G = 256, field = new Float32Array(G * G).fill(0.93); let seed = 5; const rnd = () => ((seed = (Math.imul(seed, 1103515245) + 12345) >>> 0) / 4294967296);
for (let i = 0; i < 1500; i++) { const x = rnd() * G, y = rnd() * G, a = 1.2 + rnd() * 0.8, l = 5 + rnd() * 9, t = (rnd() - 0.5) * 0.1; for (let k = 0; k < l; k += 0.5) for (let w = -1; w <= 1; w++) { const u = Math.floor(x + Math.cos(a) * k + w + G) % G, v = Math.floor(y + Math.sin(a) * k + G) % G; field[v * G + u] += t * (1 - Math.abs(k / l - 0.5) * 2) * (w ? 0.2 : 0.4); } }
const gr = Buffer.alloc((G * 4 + 1) * G); for (let v = 0; v < G; v++) for (let u = 0; u < G; u++) { const q = field[v * G + u]; gr.set([byte(q), byte(q), byte(q * 0.985), 255], v * (G * 4 + 1) + 1 + u * 4); }
png('grain', G, gr);
// Water: light in a net of soft bands, the same at all four ends. The shadow below figures: a soft round spot.
const wv = Buffer.alloc((G * 4 + 1) * G), sh = Buffer.alloc((G * 4 + 1) * G), W = (2 * Math.PI) / G;
for (let v = 0; v < G; v++) for (let u = 0; u < G; u++) {
  const x = u * W, y = v * W, a = Math.sin(x * 3 + 1.4 * Math.sin(y * 2) + 0.7 * Math.sin(x * 2 + y * 3)), b = Math.sin(y * 4 + 1.3 * Math.sin(x * 2 + 1) + 0.6 * Math.sin(y * 3 - x * 2)), q = soft(0.72, 1, 1 - Math.abs(a * 0.6 + b * 0.5)), k = 0.86 + 0.14 * q;
  wv.set([byte(k), byte(k), byte(Math.min(1, k + 0.02)), byte(0.86 + 0.14 * q)], v * (G * 4 + 1) + 1 + u * 4);
  const d = Math.hypot(u - G / 2 + 0.5, v - G / 2 + 0.5) / (G / 2); sh.set([26, 30, 44, byte(0.46 * soft(1, 0.25, d))], v * (G * 4 + 1) + 1 + u * 4);
}
png('waves', G, wv); png('shadow', G, sh);
// A bank of fog: broad, low, soft at every edge.
const ms = Buffer.alloc((G * 4 + 1) * G);
for (let v = 0; v < G; v++) for (let u = 0; u < G; u++) { const x = (u - G / 2 + 0.5) / (G / 2), y = (v - G / 2 + 0.5) / (G / 2), wob = (noise(u, v, 52, 9) - 0.5) * 0.5, d = Math.hypot(x, y * 2.7 + wob); ms.set([238, 236, 240, byte(0.62 * soft(0.95, 0.1, d) * (0.75 + 0.5 * noise(u, v, 30, 10)))], v * (G * 4 + 1) + 1 + u * 4); }
png('mist', G, ms);
const count = {}; for (const p of trees) count[p.model] = (count[p.model] ?? 0) + 1;
const share = {}; for (const k of kinds) share[k] = (share[k] ?? 0) + 100 / kinds.length;
console.log(JSON.stringify(count)); console.log(Object.entries(share).map(([k, v]) => `${k} ${v.toFixed(1)}%`).join(', '));
