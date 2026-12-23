#!/usr/bin/env node
// Finds faces that will flicker: two faces of one model that look the same way, overlap, differ in colour and lie in
// the same plane or nearly so. The depth buffer cannot say which is in front, so they swap when the camera moves.
//   node faces.mjs <model.glb ...> [--json]
// "always": closer than 0.1 mm, seen from any distance. "far": closer than 6 mm, swaps from about 100 m on (near plane 0.1).
// Also counts the loose shells a model is made of: many shells = put together from separate shapes.
import { readFileSync } from 'node:fs';
import { basename } from 'node:path';

const SIZE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
const KIND = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
function open(file) {
  const b = readFileSync(file), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n).toString()), bin = b.subarray(28 + n);
  const read = (i) => {
    const a = j.accessors[i], v = j.bufferViews[a.bufferView], T = KIND[a.componentType], w = SIZE[a.type], step = v.byteStride ?? w * T.BYTES_PER_ELEMENT;
    const out = new Float64Array(a.count * w), data = new DataView(bin.buffer, bin.byteOffset + (v.byteOffset ?? 0) + (a.byteOffset ?? 0));
    const get = { 5120: 'getInt8', 5121: 'getUint8', 5122: 'getInt16', 5123: 'getUint16', 5125: 'getUint32', 5126: 'getFloat32' }[a.componentType];
    const full = a.normalized ? { 5121: 255, 5123: 65535 }[a.componentType] ?? 1 : 1;
    for (let k = 0; k < a.count; k++) for (let c = 0; c < w; c++) out[k * w + c] = data[get](k * step + c * T.BYTES_PER_ELEMENT, true) / full;
    return { v: out, w, n: a.count };
  };
  return { j, read };
}
const mul = (a, b) => { const o = new Array(16).fill(0); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; };
function local(n) {
  if (n.matrix) return n.matrix;
  const [x, y, z, w] = n.rotation ?? [0, 0, 0, 1], [a, b, c] = n.scale ?? [1, 1, 1], t = n.translation ?? [0, 0, 0];
  return [(1 - 2 * (y * y + z * z)) * a, 2 * (x * y + z * w) * a, 2 * (x * z - y * w) * a, 0, 2 * (x * y - z * w) * b, (1 - 2 * (x * x + z * z)) * b, 2 * (y * z + x * w) * b, 0, 2 * (x * z + y * w) * c, 2 * (y * z - x * w) * c, (1 - 2 * (x * x + y * y)) * c, 0, ...t, 1];
}
export function check(file) {
  const { j, read } = open(file), tris = [], shells = { n: 0 };
  const walk = (i, up) => {
    const n = j.nodes[i], m = mul(up, local(n));
    // A skinned mesh stands where its bones put it; at rest that is the mesh as it is.
    if (n.mesh !== undefined) for (const p of j.meshes[n.mesh].primitives) {
      const P = read(p.attributes.POSITION), C = p.attributes.COLOR_0 !== undefined ? read(p.attributes.COLOR_0) : null, I = p.indices !== undefined ? read(p.indices).v : Float64Array.from({ length: P.n }, (_, k) => k), M = n.skin !== undefined ? null : m;
      const at = (k) => { const a = P.v[k * 3], b = P.v[k * 3 + 1], c = P.v[k * 3 + 2]; return M ? [M[0] * a + M[4] * b + M[8] * c + M[12], M[1] * a + M[5] * b + M[9] * c + M[13], M[2] * a + M[6] * b + M[10] * c + M[14]] : [a, b, c]; };
      const V = Array.from({ length: P.n }, (_, k) => at(k)), ids = new Map(), head = [], root = (x) => { while (head[x] !== x) x = head[x] = head[head[x]]; return x; };
      const id = V.map((q) => { const k = q.map((z) => Math.round(z * 1e4)).join(); let g = ids.get(k); if (g === undefined) { ids.set(k, (g = head.length)); head.push(g); } return g; });
      for (let k = 0; k < I.length; k += 3) {
        const [x, y, z] = [I[k], I[k + 1], I[k + 2]], A = V[x], B = V[y], D = V[z];
        head[root(id[x])] = root(id[y]); head[root(id[y])] = root(id[z]);
        const u = [0, 1, 2].map((q) => B[q] - A[q]), v = [0, 1, 2].map((q) => D[q] - A[q]), c = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...c);
        if (l < 2e-6) continue;
        const nn = c.map((q) => q / l), col = C ? [0, 1, 2].map((q) => (C.v[x * C.w + q] + C.v[y * C.w + q] + C.v[z * C.w + q]) / 3) : [1, 1, 1];
        tris.push({ p: [A, B, D], n: nn, d: nn[0] * A[0] + nn[1] * A[1] + nn[2] * A[2], a: l / 2, c: col.map((q) => Math.sqrt(Math.max(0, q))) });
      }
      shells.n += new Set(head.map((_, q) => root(q))).size;
    }
    for (const c of n.children ?? []) walk(c, m);
  };
  for (const r of j.scenes[j.scene ?? 0].nodes) walk(r, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
  const cells = new Map();
  for (const t of tris) { const k = t.n.map((q) => Math.round(q * 40)).join() + '|' + Math.round(t.d * 80); (cells.get(k) ?? cells.set(k, []).get(k)).push(t); }
  const side = (a, b, p) => (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]);
  const inside = (p, T) => { const x = side(T[0], T[1], p), y = side(T[1], T[2], p), z = side(T[2], T[0], p), e = 1e-9; return (x > e && y > e && z > e) || (x < -e && y < -e && z < -e); };
  const out = { file: basename(file), tris: tris.length, shells: shells.n, always: 0, alwaysArea: 0, far: 0, farArea: 0 };
  for (const list of cells.values()) {
    if (list.length < 2 || list.length > 4000) continue;
    const n = list[0].n, big = [0, 1, 2].sort((a, b) => Math.abs(n[b]) - Math.abs(n[a]))[0], [ax, ay] = [0, 1, 2].filter((q) => q !== big);
    for (const t of list) { t.q = t.p.map((r) => [r[ax], r[ay]]); t.m = [(t.q[0][0] + t.q[1][0] + t.q[2][0]) / 3, (t.q[0][1] + t.q[1][1] + t.q[2][1]) / 3]; }
    for (let i = 0; i < list.length; i++) for (let k = i + 1; k < list.length; k++) {
      const a = list[i], b = list[k], gap = Math.abs(a.d - b.d);
      if (gap > 0.006 || a.n[0] * b.n[0] + a.n[1] * b.n[1] + a.n[2] * b.n[2] < 0.9998 || Math.abs(a.c[0] - b.c[0]) + Math.abs(a.c[1] - b.c[1]) + Math.abs(a.c[2] - b.c[2]) < 0.1) continue;
      if (!inside(a.m, b.q) && !inside(b.m, a.q)) continue;
      const kind = gap < 0.0001 ? 'always' : 'far'; out[kind]++; out[kind + 'Area'] += Math.min(a.a, b.a);
    }
  }
  return out;
}
if (process.argv[1]?.endsWith('faces.mjs')) {
  const files = process.argv.slice(2).filter((f) => !f.startsWith('--')), all = [];
  for (const f of files) try { all.push(check(f)); } catch (e) { all.push({ file: basename(f), error: String(e.message ?? e) }); }
  if (process.argv.includes('--json')) console.log(JSON.stringify(all));
  else for (const r of all) console.log(r.error ? `${r.file}: ${r.error}` : `${r.file}: ${r.tris} triangles, ${r.shells} shells, always ${r.always} (${(r.alwaysArea * 1e4).toFixed(0)} cm2), far ${r.far} (${(r.farArea * 1e4).toFixed(0)} cm2)`);
}
