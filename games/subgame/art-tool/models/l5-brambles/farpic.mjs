// farpic.mjs <new far.glb> <accepted file of the set> <out.glb>: gives the new far file the picture bytes of the accepted set.
import { readFileSync, writeFileSync } from 'node:fs';
const [src, set, out] = process.argv.slice(2);
const read = (f) => { const b = readFileSync(f), n = b.readUInt32LE(12); return { j: JSON.parse(b.subarray(20, 20 + n)), body: b.subarray(28 + n) }; };
const at = (g, k) => { const v = g.j.bufferViews[k]; return g.body.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength); };
const a = read(src), s = read(set), pic = at(s, s.j.images[0].bufferView), which = a.j.images[0].bufferView;
const parts = []; let len = 0;
const all = a.j.bufferViews.map((_, k) => (k === which ? pic : at(a, k)));
all.forEach((p, k) => { a.j.bufferViews[k].byteOffset = len; a.j.bufferViews[k].byteLength = p.length; const pad = Buffer.alloc((4 - (p.length % 4)) % 4); parts.push(p, pad); len += p.length + pad.length; });
a.j.buffers[0].byteLength = len;
let text = Buffer.from(JSON.stringify(a.j)); text = Buffer.concat([text, Buffer.alloc((4 - (text.length % 4)) % 4, 32)]);
const head = Buffer.alloc(20); head.write('glTF', 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + text.length + len, 8); head.writeUInt32LE(text.length, 12); head.write('JSON', 16);
const h2 = Buffer.alloc(8); h2.writeUInt32LE(len, 0); h2.write('BIN\0', 4, 'latin1');
writeFileSync(out, Buffer.concat([head, text, h2, ...parts]));
