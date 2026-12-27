// A net of triangles over open ground: points are put into a coarse net one by one, and every new edge is turned until no triangle is a splinter that need not be one.
// Its border stays as it was. What comes out is both what the feet stand on and what one sees (map/areas/mud.mjs).
import { writeFileSync } from 'node:fs';

const side = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
/** Whether d lies in the circle round a, b, c, which run counter-clockwise. */
const inCircle = (a, b, c, d) => {
  const [ax, ay, bx, by, cx, cy] = [a[0] - d[0], a[1] - d[1], b[0] - d[0], b[1] - d[1], c[0] - d[0], c[1] - d[1]];
  return (ax * ax + ay * ay) * (bx * cy - cx * by) - (bx * bx + by * by) * (ax * cy - cx * ay) + (cx * cx + cy * cy) * (ax * by - bx * ay) > 1e-9;
};
/** `coarse`: triangles as three numbers of points each. `more`: the points to put in, each no nearer than `least` to one that is there. */
export function refine(points, coarse, more, least = 0.12) {
  const pts = [...points], tris = coarse.map((t) => (side(...t.map((i) => pts[i])) > 0 ? [...t] : [t[0], t[2], t[1]])), edges = new Map(), key = (a, b) => a * 65536 + b;
  const join = (n) => { const t = tris[n]; for (let k = 0; k < 3; k++) edges.set(key(t[k], t[(k + 1) % 3]), n); };
  tris.forEach((_, n) => join(n));
  const cells = new Map(), cell = (x, z) => `${Math.floor(x)},${Math.floor(z)}`, near = (p) => { for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (const q of cells.get(cell(p[0] + i, p[1] + j)) ?? []) if (Math.hypot(q[0] - p[0], q[1] - p[1]) < least) return true; return false; }, note = (p) => { const k = cell(...p); if (!cells.has(k)) cells.set(k, []); cells.get(k).push(p); };
  pts.forEach(note);
  const turn = (a, b, p) => {
    // The edge a, b seen from the new point p: what lies beyond it?
    const m = edges.get(key(b, a)); if (m === undefined) return; const o = tris[m].find((i) => i !== a && i !== b), n = edges.get(key(a, b));
    if (!inCircle(pts[a], pts[b], pts[p], pts[o])) return;
    edges.delete(key(a, b)); edges.delete(key(b, a)); tris[n] = [p, a, o]; tris[m] = [p, o, b]; join(n); join(m); turn(a, o, p); turn(o, b, p);
  };
  let last = 0;
  for (const p of more) {
    if (near(p)) continue;
    const holds = (t) => [0, 1, 2].every((k) => side(pts[t[k]], pts[t[(k + 1) % 3]], p) > 1e-7);
    // Mostly the next point lies close to the one before.
    let n = holds(tris[last]) ? last : tris.findIndex(holds); if (n < 0) { p[0] += 1.7e-3; p[1] += 1.1e-3; n = tris.findIndex(holds); if (n < 0) continue; }
    const [a, b, c] = tris[n], i = pts.push(p) - 1; note(p); tris[n] = [a, b, i]; const u = tris.push([b, c, i]) - 1, v = tris.push([c, a, i]) - 1; for (const q of [n, u, v]) join(q); last = v; turn(a, b, i); turn(b, c, i); turn(c, a, i);
  }
  return { points: pts, tris };
}

/** Writes a part: `rows` are [x, y, z, nx, ny, nz, u, v], x already turned over as the engine turns it back. The corners of each triangle in `faces` are put so that it looks upwards, unless they are to stay `asis`. */
export function writePart(file, rows, faces, asis = false) {
  const f32 = (l) => Buffer.from(new Float32Array(l).buffer), index = Buffer.from(new Uint16Array(faces.flatMap(([a, b, c]) => { const [p, q, r] = [a, b, c].map((i) => rows[i]); return asis || (r[0] - p[0]) * (q[2] - p[2]) - (r[2] - p[2]) * (q[0] - p[0]) > 0 ? [a, b, c] : [a, c, b]; })).buffer);
  if (rows.length > 65535) throw new Error(file + ': too many points');
  const parts = [f32(rows.flatMap((r) => r.slice(0, 3))), f32(rows.flatMap((r) => r.slice(3, 6))), f32(rows.flatMap((r) => r.slice(6, 8))), Buffer.concat([index, Buffer.alloc(-index.length & 3)])]; let at = 0;
  const views = parts.map((p, i) => { const v = { buffer: 0, byteOffset: at, byteLength: i < 3 ? p.length : index.length }; at += p.length; return v; }), of = (k, m) => [0, 1, 2].map((i) => Math.fround(rows.reduce((n, r) => m(n, r[i]), rows[0][i])));
  const doc = { asset: { version: '2.0' }, scene: 0, scenes: [{ nodes: [0] }], nodes: [{ mesh: 0, name: 'land' }], meshes: [{ name: 'land', primitives: [{ attributes: { POSITION: 0, NORMAL: 1, TEXCOORD_0: 2 }, indices: 3, material: 0 }] }], buffers: [{ byteLength: at }], extensionsUsed: ['KHR_materials_unlit'],
    materials: [{ name: 'set', extensions: { KHR_materials_unlit: {} }, pbrMetallicRoughness: { metallicFactor: 0, roughnessFactor: 1 } }], bufferViews: views,
    accessors: [['VEC3', 5126, rows.length], ['VEC3', 5126, rows.length], ['VEC2', 5126, rows.length], ['SCALAR', 5123, faces.length * 3]].map(([type, componentType, count], i) => ({ bufferView: i, componentType, count, type, ...(!i && { min: of(0, Math.min), max: of(0, Math.max) }) })) };
  let j = Buffer.from(JSON.stringify(doc)); j = Buffer.concat([j, Buffer.alloc(-j.length & 3, 32)]); const u32 = (...l) => Buffer.from(new Uint32Array(l).buffer);
  writeFileSync(file, Buffer.concat([Buffer.from('glTF'), u32(2, 28 + j.length + at, j.length), Buffer.from('JSON'), j, u32(at), Buffer.from('BIN\0'), ...parts]));
}
