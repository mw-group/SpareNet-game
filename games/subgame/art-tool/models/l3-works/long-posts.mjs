// Lengthens the posts of the jetty from 2 to 4.9 m under its foot: where the sea is deep their ends hung over the ground.
// Run once after make.py:  node long-posts.mjs   (changes out/m3-jetty.glb and out/m3-jetty-far.glb; picture and coordinates stay as they are)
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
for (const name of ['m3-jetty', 'm3-jetty-far']) {
  const file = join(import.meta.dirname, `out/${name}.glb`), b = readFileSync(file), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n));
  const a = j.accessors[j.meshes[0].primitives[0].attributes.POSITION], v = j.bufferViews[a.bufferView], at = 28 + n + (v.byteOffset ?? 0) + (a.byteOffset ?? 0), step = v.byteStride ?? 12;
  let moved = 0;
  for (let i = 0; i < a.count; i++) { const o = at + i * step + 4; if (b.readFloatLE(o) < -1.9) { b.writeFloatLE(-4.9, o); moved++; } }
  if (a.min) a.min[1] = -4.9;
  const head = Buffer.from(JSON.stringify(j).padEnd(n)); if (head.length !== n) throw new Error('the head of the file changed its length');
  head.copy(b, 20); writeFileSync(file, b); console.log(name, 'corners moved', moved, 'of', a.count);
}
