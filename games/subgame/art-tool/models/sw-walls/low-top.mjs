// Makes the two notches in the front edge of the low wall's top shallow: their small steep faces took no light and looked like holes.
//   node art-tool/models/sw-walls/low-top.mjs        (once more after building the set again)
// The ends of the piece, where the next one joins, stay as they are.
import { readFileSync, writeFileSync } from 'node:fs';

const NEAR = [[-1.12, 1.078], [-0.99, 1.058], [-0.89, 1.076], [0.92, 1.052], [1.12, 1.076]], FAR = [[-0.99, 1.06]];
for (const [name, tops] of [['sw-low', NEAR], ['sw-low-far', FAR]]) {
  const file = new URL(`./out/${name}.glb`, import.meta.url), b = readFileSync(file), n = b.readUInt32LE(12), g = JSON.parse(b.subarray(20, 20 + n)), base = 28 + n;
  const at = (i) => { const a = g.accessors[i], v = g.bufferViews[a.bufferView]; return { a, o: base + (v.byteOffset ?? 0) + (a.byteOffset ?? 0), step: v.byteStride }; };
  const prim = g.meshes[0].primitives[0], P = at(prim.attributes.POSITION), N = at(prim.attributes.NORMAL), I = at(prim.indices);
  const place = (q, i) => q.o + i * (q.step ?? 12), read = (q, i) => [0, 4, 8].map((k) => b.readFloatLE(place(q, i) + k)); let moved = 0;
  for (let i = 0; i < P.a.count; i++) {
    const [x, y, z] = read(P, i), to = tops.find((t) => Math.abs(t[0] - x) < 0.004);
    if (to && z > 0.2 && y > 0.85) { b.writeFloatLE(to[1], place(P, i) + 4); moved++; }
  }
  const index = (k) => (I.a.componentType === 5123 ? b.readUInt16LE(I.o + 2 * k) : b.readUInt32LE(I.o + 4 * k)), used = new Map();
  for (let t = 0; t < I.a.count; t += 3) {
    const v = [index(t), index(t + 1), index(t + 2)], [p, q, r] = v.map((i) => read(P, i)), e = q.map((c, k) => c - p[k]), f = r.map((c, k) => c - p[k]);
    const m = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]];
    for (const i of v) { const s = used.get(i) ?? [0, 0, 0]; used.set(i, s.map((c, k) => c + m[k])); }
  }
  for (const [i, m] of used) { const l = Math.hypot(...m); m.forEach((c, k) => b.writeFloatLE(c / l, place(N, i) + 4 * k)); }
  writeFileSync(file, b); console.log(name, moved, 'corners moved');
}
