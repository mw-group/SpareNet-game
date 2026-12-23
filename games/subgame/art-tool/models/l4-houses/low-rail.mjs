// Lowers the rail round the platform of the mast to a kerb of 0.2 m: the courier glides onto it and steps off it, the game has no rail there.
// Run once after make.py:  node low-rail.mjs   (changes out/m4-mast.glb; picture and coordinates stay as they are)
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
for (const name of ['m4-mast']) {
  const file = join(import.meta.dirname, `out/${name}.glb`), b = readFileSync(file), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n));
  const a = j.accessors[j.meshes[0].primitives[0].attributes.POSITION], v = j.bufferViews[a.bufferView], at = 28 + n + (v.byteOffset ?? 0) + (a.byteOffset ?? 0), step = v.byteStride ?? 12;
  let moved = 0;
  for (let i = 0; i < a.count; i++) {
    const o = at + i * step, x = b.readFloatLE(o), y = b.readFloatLE(o + 4), z = b.readFloatLE(o + 8);
    if (y > 6.25 && y < 7.3 && Math.max(Math.abs(x), Math.abs(z)) > 1.2 && Math.max(Math.abs(x), Math.abs(z)) < 1.6) { b.writeFloatLE(6.2 + (y - 6.2) * 0.2, o + 4); moved++; }
  }
  writeFileSync(file, b); console.log(name, 'corners moved', moved, 'of', a.count);
}
