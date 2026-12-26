// Takes `count` triangles from `first` on out of one primitive of a glb:
//   node glb-cut.mjs in.glb out.glb <mesh> <primitive> <first> <count>
import { readFileSync, writeFileSync } from 'node:fs';
const [, , from, to, mesh, q, a, c] = process.argv, b = readFileSync(from), n = b.readUInt32LE(12), g = JSON.parse(b.subarray(20, 20 + n));
const A = g.accessors[g.meshes.find((m) => m.name === mesh).primitives[+q].indices], v = g.bufferViews[A.bufferView], s = A.componentType === 5125 ? 4 : 2, o = 28 + n + (v.byteOffset ?? 0) + (A.byteOffset ?? 0);
b.copyWithin(o + a * 3 * s, o + (+a + +c) * 3 * s, o + A.count * s);
A.count -= c * 3; delete A.min; delete A.max;
if (g.accessors.filter((x) => x.bufferView === A.bufferView).length === 1) v.byteLength = A.count * s;
let j = Buffer.from(JSON.stringify(g)); j = Buffer.concat([j, Buffer.alloc((4 - j.length % 4) % 4, 32)]);
const out = Buffer.concat([b.subarray(0, 20), j, b.subarray(20 + n)]); out.writeUInt32LE(j.length, 12); out.writeUInt32LE(out.length, 8); writeFileSync(to, out);
