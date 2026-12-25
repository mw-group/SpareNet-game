// Joins files that share one skeleton into one: the first keeps its meshes, of the others only the clips are taken, bone by bone by name.
//   node art/join.mjs assets/models/hero.glb <body.glb> [<moves.glb> ...]
// A clip that comes twice is taken from the later file. The files must have the same bones in the same resting pose; that is checked.
import { readFileSync, writeFileSync } from 'node:fs';

const read = (file) => {
  const b = readFileSync(file); let at = 12, json = null, bin = Buffer.alloc(0);
  while (at < b.length) { const n = b.readUInt32LE(at), kind = b.readUInt32LE(at + 4), body = b.subarray(at + 8, at + 8 + n); if (kind === 0x4e4f534a) json = JSON.parse(body.toString()); else if (kind === 0x004e4942) bin = body; at += 8 + n; }
  return { file, json, bin };
};
const [out, first, ...rest] = process.argv.slice(2); if (!first) { console.error('usage: node art/join.mjs <out.glb> <body.glb> [<moves.glb> ...]'); process.exit(1); }
const base = read(first), g = base.json, chunks = [Buffer.from(base.bin)]; let size = base.bin.length;
const nodes = new Map(g.nodes.map((n, i) => [n.name, i])); g.animations ??= [];
const add = (buffer) => { const pad = (4 - size % 4) % 4; if (pad) { chunks.push(Buffer.alloc(pad)); size += pad; } const at = size; chunks.push(Buffer.from(buffer)); size += buffer.length; return at; };
const near = (a, b, d) => { a ??= d; b ??= d; const same = a.every((v, i) => Math.abs(v - b[i]) < 2e-3); return same || (d.length === 4 && a.every((v, i) => Math.abs(v + b[i]) < 2e-3)); };
let faults = 0;
for (const file of rest) {
  const { json, bin } = read(file), seen = new Map();
  for (const n of json.nodes) {
    const o = g.nodes[nodes.get(n.name)]; if (!o || n.mesh !== undefined) continue;
    if (!near(n.translation, o.translation, [0, 0, 0]) || !near(n.rotation, o.rotation, [0, 0, 0, 1]) || !near(n.scale, o.scale, [1, 1, 1])) { faults++; console.error(`${file}: ${n.name} rests differently`); }
  }
  const accessor = (i) => {
    if (seen.has(i)) return seen.get(i);
    const a = { ...json.accessors[i] }, v = json.bufferViews[a.bufferView], from = v.byteOffset ?? 0;
    g.bufferViews.push({ buffer: 0, byteOffset: add(bin.subarray(from, from + v.byteLength)), byteLength: v.byteLength, ...(v.byteStride ? { byteStride: v.byteStride } : {}) });
    a.bufferView = g.bufferViews.length - 1; g.accessors.push(a); seen.set(i, g.accessors.length - 1); return g.accessors.length - 1;
  };
  for (const c of json.animations ?? []) {
    const lost = new Set(), channels = c.channels.filter((q) => { const name = json.nodes[q.target.node].name; if (nodes.has(name)) return true; lost.add(name); return false; });
    if (lost.size) { faults++; console.error(`${file}: ${c.name} moves bones the body does not have: ${[...lost].join(', ')}`); }
    const clip = { name: c.name, samplers: c.samplers.map((s) => ({ ...s, input: accessor(s.input), output: accessor(s.output) })), channels: channels.map((q) => ({ sampler: q.sampler, target: { ...q.target, node: nodes.get(json.nodes[q.target.node].name) } })) };
    const old = g.animations.findIndex((q) => q.name === c.name); if (old >= 0) g.animations[old] = clip; else g.animations.push(clip);
  }
}
{ const pad = (4 - size % 4) % 4; if (pad) { chunks.push(Buffer.alloc(pad)); size += pad; } }
g.buffers[0].byteLength = size; let text = Buffer.from(JSON.stringify(g)); text = Buffer.concat([text, Buffer.alloc((4 - text.length % 4) % 4, 0x20)]);
const head = Buffer.alloc(20), mid = Buffer.alloc(8); head.write('glTF', 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + text.length + size, 8); head.writeUInt32LE(text.length, 12); head.writeUInt32LE(0x4e4f534a, 16); mid.writeUInt32LE(size, 0); mid.writeUInt32LE(0x004e4942, 4);
writeFileSync(out, Buffer.concat([head, text, mid, ...chunks]));
console.log(`${out}: ${(28 + text.length + size) >> 10} KB, clips ${g.animations.map((a) => a.name).join(' ')}${faults ? `, ${faults} FAULTS` : ''}`);
process.exitCode = faults ? 1 : 0;
