// Cuts the hero's file into the one he begins with (his body, the sword's motions and all that is done with any weapon) and one for the motions
// of every other kind of weapon. Nothing in the file itself changes; run it again whenever art/hero.glb has changed:
//   node art/hero-split.mjs art/hero.glb assets/models
//   node art/hero-split.mjs <hero.glb> <folder>      writes hero-now.glb, hero-great.glb, hero-axe.glb, hero-maul.glb, hero-pole.glb, hero-more.glb
// Which weapon has the motions of which kind is written in figure.ts (KIN); a motion of a weapon that has no kind goes into hero-more.
import { readFileSync, writeFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { join } from 'node:path';

const [from, to] = process.argv.slice(2); if (!to) { console.error('usage: node art/hero-split.mjs <hero.glb> <folder>'); process.exit(1); }
const b = readFileSync(from), n = b.readUInt32LE(12), json = JSON.parse(b.subarray(20, 20 + n)), bin = b.subarray(28 + n);
const code = readFileSync(new URL('../figure.ts', import.meta.url), 'utf8'), KIN = Object.fromEntries([...code.match(/const KIN[^{]*\{([^}]*)\}/)[1].matchAll(/'?([\w-]+)'?: '(\w+)'/g)].map((m) => [m[1], m[2]]));
const KINDS = [...new Set(Object.values(KIN))], ALONE = ['shears', 'casting-spike', 'rust-knife'], RARE = /^(lifts|wash|sit-table|slab-.*)$/;
const kindOf = (name) => { for (const k of KINDS) if (name.startsWith(k + '-')) return k; const own = Object.keys(KIN).filter((w) => name.startsWith(w + '-')).sort((p, q) => q.length - p.length)[0]; return own ? KIN[own] : RARE.test(name) || ALONE.some((w) => name.startsWith(w + '-')) ? 'more' : 'now'; };

function write(kind, clips, body, also) {
  const g = { asset: json.asset, scene: json.scene, scenes: json.scenes, nodes: body ? json.nodes : json.nodes.map(({ mesh, skin, ...q }) => q), buffers: [{ byteLength: 0 }], bufferViews: [], accessors: [], animations: [] }, chunks = [], views = new Map(), seen = new Map(); let size = 0;
  const put = (buffer) => { const pad = (4 - size % 4) % 4; if (pad) { chunks.push(Buffer.alloc(pad)); size += pad; } chunks.push(Buffer.from(buffer)); size += buffer.length; return size - buffer.length; };
  const view = (i) => { if (views.has(i)) return views.get(i); const v = json.bufferViews[i], at = v.byteOffset ?? 0; g.bufferViews.push({ ...v, buffer: 0, byteOffset: put(bin.subarray(at, at + v.byteLength)) }); views.set(i, g.bufferViews.length - 1); return g.bufferViews.length - 1; };
  // All motions lie in one long piece of the file: of that only what belongs to these is taken.
  const WIDE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }, BYTES = { 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4 };
  const accessor = (i) => {
    if (seen.has(i)) return seen.get(i); const { byteOffset = 0, ...a } = json.accessors[i], v = json.bufferViews[a.bufferView];
    if (v.byteStride) { a.bufferView = view(a.bufferView); a.byteOffset = byteOffset; } else { const at = (v.byteOffset ?? 0) + byteOffset, long = a.count * WIDE[a.type] * BYTES[a.componentType]; g.bufferViews.push({ buffer: 0, byteOffset: put(bin.subarray(at, at + long)), byteLength: long, ...(v.target ? { target: v.target } : {}) }); a.bufferView = g.bufferViews.length - 1; }
    g.accessors.push(a); seen.set(i, g.accessors.length - 1); return g.accessors.length - 1;
  };
  if (body) {
    for (const k of ['extensionsUsed', 'extensionsRequired', 'materials', 'textures', 'samplers']) if (json[k]) g[k] = json[k];
    g.images = json.images.map((q) => ({ ...q, bufferView: view(q.bufferView) })); g.skins = json.skins.map((q) => ({ ...q, inverseBindMatrices: accessor(q.inverseBindMatrices) }));
    g.meshes = json.meshes.map((m) => ({ ...m, primitives: m.primitives.map((p) => ({ ...p, indices: accessor(p.indices), attributes: Object.fromEntries(Object.entries(p.attributes).map(([k, i]) => [k, accessor(i)])) })) }));
  }
  for (const a of clips) g.animations.push({ ...a, samplers: a.samplers.map((s) => ({ ...s, input: accessor(s.input), output: accessor(s.output) })) });
  // The engine only moves bones that some motion of the body's own file moves: those the other files need besides stand still in the first one here.
  if (body) for (const i of also) {
    const q = json.nodes[i], one = (values, type) => { const f = Buffer.from(new Float32Array(values).buffer); g.bufferViews.push({ buffer: 0, byteOffset: put(f), byteLength: f.length }); g.accessors.push({ bufferView: g.bufferViews.length - 1, componentType: 5126, count: 1, type, ...(type === 'SCALAR' ? { min: [0], max: [0] } : {}) }); return g.accessors.length - 1; };
    const a = g.animations[0]; a.samplers.push({ input: one([0], 'SCALAR'), output: one(q.rotation ?? [0, 0, 0, 1], 'VEC4'), interpolation: 'LINEAR' }); a.channels = [...a.channels, { sampler: a.samplers.length - 1, target: { node: i, path: 'rotation' } }];
  }
  if (size % 4) { const pad = 4 - size % 4; chunks.push(Buffer.alloc(pad)); size += pad; }
  g.buffers[0].byteLength = size; let text = Buffer.from(JSON.stringify(g)); text = Buffer.concat([text, Buffer.alloc((4 - text.length % 4) % 4, 0x20)]);
  const head = Buffer.alloc(20), mid = Buffer.alloc(8); head.write('glTF', 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + text.length + size, 8); head.writeUInt32LE(text.length, 12); head.writeUInt32LE(0x4e4f534a, 16); mid.writeUInt32LE(size, 0); mid.writeUInt32LE(0x004e4942, 4);
  const out = Buffer.concat([head, text, mid, ...chunks]); writeFileSync(join(to, `hero-${kind}.glb`), out); console.log(`hero-${kind}.glb`.padEnd(16), `${clips.length} motions`.padEnd(14), `${out.length >> 10} KB`.padEnd(9), `${gzipSync(out, { level: 9 }).length >> 10} KB packed`);
}
const sets = new Map(); for (const a of json.animations) { const k = kindOf(a.name); sets.set(k, [...(sets.get(k) ?? []), a]); }
console.log(`all in one: ${json.animations.length} motions, ${b.length >> 10} KB, ${gzipSync(b, { level: 9 }).length >> 10} KB packed`);
const moves = (clips) => new Set(clips.flatMap((a) => a.channels.map((c) => c.target.node))), base = moves(sets.get('now')), also = [...moves(json.animations)].filter((i) => !base.has(i));
for (const [k, clips] of sets) write(k, clips, k === 'now', also);
console.log('hero-more:', sets.get('more').map((a) => a.name).join(' '));
