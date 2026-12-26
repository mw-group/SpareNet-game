// Puts the clothes of one .glb file into a figure with the same bones, each piece a mesh of its own that the game shows or hides:
//   node games/subgame/art-tool/dress.mjs <figure.glb> <out.glb> <clothes.glb ...>
// Refuses to work when the bones differ in name, place or bind matrix: the cloth would sit wrong.
import { readFileSync, writeFileSync } from 'node:fs';

const [figure, out, ...more] = process.argv.slice(2);
if (!more.length) { console.error('Usage: node dress.mjs <figure.glb> <out.glb> <clothes.glb ...>'); process.exit(2); }
const open = (path) => { const b = readFileSync(path), n = b.readUInt32LE(12); return { path, json: JSON.parse(b.toString('utf8', 20, 20 + n)), bin: b.subarray(28 + n, 28 + n + b.readUInt32LE(20 + n)) }; };
const BYTES = { 5121: 1, 5123: 2, 5126: 4 };
const binds = (f, skin) => { const a = f.json.accessors[skin.inverseBindMatrices], v = f.json.bufferViews[a.bufferView], at = (v.byteOffset ?? 0) + (a.byteOffset ?? 0); return skin.joints.map((_, i) => Array.from({ length: 16 }, (_, k) => f.bin.readFloatLE(at + i * 64 + k * 4))); };

const base = open(figure), { json } = base, chunks = [base.bin], skin = json.skins[0], skinned = json.nodes.findIndex((n) => n.mesh !== undefined && n.skin === 0);
let size = base.bin.length;
const names = skin.joints.map((i) => json.nodes[i].name), mine = binds(base, skin);
const parent = json.nodes.find((n) => n.children?.includes(skinned)), list = parent ? parent.children : json.scenes[json.scene ?? 0].nodes;
const put = (bytes) => { while (size % 4) { chunks.push(Buffer.alloc(1)); size++; } json.bufferViews.push({ buffer: 0, byteOffset: size, byteLength: bytes.length }); chunks.push(bytes); size += bytes.length; return json.bufferViews.length - 1; };

for (const f of more.map(open)) {
  const g = f.json, theirs = g.skins[0], bind = binds(f, theirs), turn = theirs.joints.map((i) => names.indexOf(g.nodes[i].name));
  turn.forEach((to, i) => { if (to < 0 || bind[i].some((x, k) => Math.abs(x - mine[to][k]) > 0.002)) throw new Error(`${f.path}: bone ${g.nodes[theirs.joints[i]].name} is not the same as in ${figure}`); });
  const views = new Map(), copy = (i) => { if (!views.has(i)) { const v = g.bufferViews[i], at = v.byteOffset ?? 0; views.set(i, put(f.bin.subarray(at, at + v.byteLength))); const n = json.bufferViews.at(-1); if (v.byteStride) n.byteStride = v.byteStride; if (v.target) n.target = v.target; } return views.get(i); };
  const images = (g.images ?? []).map((x) => json.images.push({ ...x, bufferView: copy(x.bufferView) }) - 1);
  const samplers = (g.samplers ?? []).map((x) => (json.samplers ??= []).push(x) - 1);
  const textures = (g.textures ?? []).map((x) => json.textures.push({ ...x, source: images[x.source], ...(x.sampler === undefined ? {} : { sampler: samplers[x.sampler] }) }) - 1);
  const materials = (g.materials ?? []).map((m) => { const c = structuredClone(m), t = c.pbrMetallicRoughness?.baseColorTexture; if (t) t.index = textures[t.index]; return json.materials.push(c) - 1; });
  const accessor = (i, joints) => {
    const a = { ...g.accessors[i] };
    if (joints && turn.some((to, k) => to !== k)) { // the bones stand in another order in the list
      const v = g.bufferViews[a.bufferView], w = BYTES[a.componentType], step = v.byteStride ?? w * 4, at = (v.byteOffset ?? 0) + (a.byteOffset ?? 0), b = Buffer.alloc(a.count * 4 * w);
      for (let n = 0; n < a.count; n++) for (let k = 0; k < 4; k++) { const p = at + n * step + k * w, q = (n * 4 + k) * w; if (w === 1) b[q] = turn[f.bin[p]]; else b.writeUInt16LE(turn[f.bin.readUInt16LE(p)], q); }
      a.bufferView = put(b); delete a.byteOffset;
    } else a.bufferView = copy(a.bufferView);
    return json.accessors.push(a) - 1;
  };
  for (const n of g.nodes) if (n.mesh !== undefined) {
    const mesh = g.meshes[n.mesh];
    if (json.meshes.some((m) => m.name === mesh.name)) throw new Error(`${figure} has a mesh ${mesh.name} already`);
    const primitives = mesh.primitives.map((p) => ({ ...p, attributes: Object.fromEntries(Object.entries(p.attributes).map(([k, i]) => [k, accessor(i, k.startsWith('JOINTS'))])), indices: accessor(p.indices), material: materials[p.material] }));
    json.meshes.push({ name: mesh.name, primitives });
    list.push(json.nodes.push({ name: mesh.name, mesh: json.meshes.length - 1, skin: 0 }) - 1);
  }
}
// LINEAR is what a file means when it says nothing.
for (const a of json.animations ?? []) for (const s of a.samplers) if (s.interpolation === 'LINEAR') delete s.interpolation;
while (size % 4) { chunks.push(Buffer.alloc(1)); size++; }
json.buffers = [{ byteLength: size }];
let text = Buffer.from(JSON.stringify(json)); text = Buffer.concat([text, Buffer.alloc((4 - (text.length % 4)) % 4, 32)]);
const bin = Buffer.concat(chunks), head = Buffer.alloc(12), one = Buffer.alloc(8), two = Buffer.alloc(8);
head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + text.length + bin.length, 8);
one.writeUInt32LE(text.length, 0); one.write('JSON', 4); two.writeUInt32LE(bin.length, 0); two.write('BIN\0', 4);
writeFileSync(out, Buffer.concat([head, one, text, two, bin]));
console.log(`${out}: ${json.meshes.map((m) => m.name).join(' ')}, ${Math.round((28 + text.length + bin.length) / 1024)} KB`);
