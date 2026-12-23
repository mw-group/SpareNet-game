// Lifts the worn places in the top course of the hall to 5.0 m, so that no sky shows between hall.glb and hall-roof.glb.
// Run once after make.py:  node level-top.mjs   (changes out/hall.glb; picture and coordinates stay as they are)
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
const file = join(import.meta.dirname, 'out/hall.glb'), b = readFileSync(file), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n));
const a = j.accessors[j.meshes[0].primitives[0].attributes.POSITION], v = j.bufferViews[a.bufferView], at = 28 + n + (v.byteOffset ?? 0) + (a.byteOffset ?? 0), step = v.byteStride ?? 12;
/** Corners as they are, and how far up they go: the upper edge, and the one below it that keeps the stones from stretching. */
const LIFT = [[-5.07, 4.85, 4.58, 5], [-5.09, 4.94, 1.87, 5], [5.07, 4.85, 4.58, 5], [5.09, 4.93, 2.16, 5], [5.10, 4.85, 4.74, 5], [-1.81, 4.92, 5.59, 5], [0, 4.85, 5.60, 5], [1.64, 4.91, 5.59, 5],
  [-5.09, 4.68, 4.58, 4.83], [-5.15, 4.79, 1.87, 4.85], [5.09, 4.68, 4.58, 4.83], [5.14, 4.78, 2.16, 4.85], [5.18, 4.68, 4.74, 4.83], [-1.81, 4.76, 5.64, 4.84], [0, 4.68, 5.68, 4.83], [1.64, 4.76, 5.65, 4.85]];
const hit = LIFT.map(() => 0);
for (let i = 0; i < a.count; i++) { const o = at + i * step, p = [0, 4, 8].map((k) => b.readFloatLE(o + k)), k = LIFT.findIndex((q) => q.slice(0, 3).every((w, c) => Math.abs(w - p[c]) < 0.008)); if (k >= 0) { hit[k]++; b.writeFloatLE(LIFT[k][3], o + 4); } }
// The whole outer edge goes 3 cm up into the roof slab: a joint where two edges only touch lets a thin line of sky through.
let edge = 0; for (let i = 0; i < a.count; i++) { const o = at + i * step, [x, y, z] = [0, 4, 8].map((k) => b.readFloatLE(o + k)); if (y > 4.985 && y < 5.02 && (Math.abs(x) > 5.05 || Math.abs(z) > 5.56)) { edge++; b.writeFloatLE(5.03, o + 4); } }
console.log('edge', edge, 'corners moved', hit.join(' ')); writeFileSync(file, b);
