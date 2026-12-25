// Takes the painted parts of one set into the game: the picture that every file carries is written once, the files keep only their shapes.
//   node art/parts.mjs <sheet name> <art-tool/models/<set>/out>     ->  assets/parts/*.glb, assets/sheets/<sheet name>.jpg
// Prints name, triangles and size of each; the names go into models.ts.
import { mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const home = join(dirname(fileURLToPath(import.meta.url)), '..'), [sheet, from] = process.argv.slice(2); if (!from) { console.error('usage: node art/parts.mjs <sheet name> <folder>'); process.exit(1); }
for (const d of ['parts', 'sheets']) mkdirSync(join(home, 'assets', d), { recursive: true });
let picture = null;
for (const file of readdirSync(from).filter((f) => f.endsWith('.glb')).sort()) {
  const b = readFileSync(join(from, file)); let at = 12, g = null, bin = null;
  while (at < b.length) { const n = b.readUInt32LE(at), kind = b.readUInt32LE(at + 4), body = b.subarray(at + 8, at + 8 + n); if (kind === 0x4e4f534a) g = JSON.parse(body.toString()); else bin = body; at += 8 + n; }
  const view = (i) => { const v = g.bufferViews[i], o = v.byteOffset ?? 0; return bin.subarray(o, o + v.byteLength); };
  if ((g.images ?? []).length !== 1) throw new Error(`${file}: has ${(g.images ?? []).length} pictures, wanted one`);
  const own = Buffer.from(view(g.images[0].bufferView)), skip = g.images[0].bufferView;
  if (picture && !picture.equals(own)) throw new Error(`${file}: another picture than the files before`); picture = own;
  // Everything but the picture, laid one behind the other again.
  const parts = [], place = new Map(); let size = 0;
  g.bufferViews.forEach((v, i) => { if (i === skip) return; const q = Buffer.from(view(i)), pad = (4 - q.length % 4) % 4; place.set(i, parts.length); parts.push({ v: { ...v, buffer: 0, byteOffset: size }, q: Buffer.concat([q, Buffer.alloc(pad)]) }); size += q.length + pad; });
  g.bufferViews = parts.map((p) => p.v); for (const a of g.accessors) if (a.bufferView !== undefined) a.bufferView = place.get(a.bufferView);
  delete g.images; delete g.textures; delete g.samplers; g.buffers = [{ byteLength: size }];
  for (const m of g.materials ?? []) { delete m.pbrMetallicRoughness?.baseColorTexture; delete m.emissiveTexture; }
  let text = Buffer.from(JSON.stringify(g)); text = Buffer.concat([text, Buffer.alloc((4 - text.length % 4) % 4, 0x20)]);
  const head = Buffer.alloc(20), mid = Buffer.alloc(8); head.write('glTF', 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + text.length + size, 8); head.writeUInt32LE(text.length, 12); head.writeUInt32LE(0x4e4f534a, 16); mid.writeUInt32LE(size, 0); mid.writeUInt32LE(0x004e4942, 4);
  const name = file.replace(/^sw-/, ''), out = Buffer.concat([head, text, mid, ...parts.map((p) => p.q)]); writeFileSync(join(home, 'assets/parts', name), out);
  const tris = g.meshes.reduce((n, m) => n + m.primitives.reduce((k, p) => k + g.accessors[p.indices ?? p.attributes.POSITION].count / 3, 0), 0); console.log(name.slice(0, -4).padEnd(12), String(tris).padStart(5), `${(out.length / 1024).toFixed(1)} KB`);
}
writeFileSync(join(home, 'assets/sheets', sheet + '.jpg'), picture); console.log(`${sheet}.jpg ${picture.length >> 10} KB`);
