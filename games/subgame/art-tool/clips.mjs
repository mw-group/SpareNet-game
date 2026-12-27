// Puts the motions of several .glb files into one figure that has the same bones:
//   node games/subgame/art-tool/clips.mjs [--loose 2] <figure.glb> <out.glb> <motions.glb ...>
// --loose 2 lets a track lie twice as far from its keys (0.16 degrees, 0.6 mm): fewer keys, a smaller file. Measure the feet afterwards.
// Motions of the figure itself stay unless a later file has one of the same name. Keys that say nothing new are left out.
// Refuses to work when a bone is missing or stands in another place at rest: the motion would look wrong.
import { readFileSync, writeFileSync } from 'node:fs';

const args = process.argv.slice(2), at = args.indexOf('--loose'), LOOSE = at < 0 ? 1 : Number(args.splice(at, 2)[1]), [figure, out, ...more] = args;
if (!more.length) { console.error('Usage: node clips.mjs <figure.glb> <out.glb> <motions.glb ...>'); process.exit(2); }

const WIDE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
function open(path) {
  const b = readFileSync(path), n = b.readUInt32LE(12);
  return { path, json: JSON.parse(b.toString('utf8', 20, 20 + n)), bin: b.subarray(28 + n, 28 + n + b.readUInt32LE(20 + n)) };
}
function floats(f, i) {
  const a = f.json.accessors[i], v = f.json.bufferViews[a.bufferView], w = WIDE[a.type];
  if (a.componentType !== 5126 || (v.byteStride && v.byteStride !== w * 4)) throw new Error(f.path + ': motion data in another form');
  const at = (v.byteOffset ?? 0) + (a.byteOffset ?? 0);
  return Float32Array.from({ length: a.count * w }, (_, k) => f.bin.readFloatLE(at + k * 4));
}
const REST = { translation: [0, 0, 0], rotation: [0, 0, 0, 1], scale: [1, 1, 1] };
const rest = (node, path) => node[path] ?? REST[path];

/** Longest stretches between keys that a straight line follows closely enough (0.08 degrees, 0.3 mm). */
function thin(times, values, w, path) {
  const v = values.slice();
  if (w === 4) for (let i = 1; i < times.length; i++) { let d = 0; for (let k = 0; k < 4; k++) d += v[i * 4 + k] * v[i * 4 - 4 + k]; if (d < 0) for (let k = 0; k < 4; k++) v[i * 4 + k] *= -1; }
  const near = LOOSE * (path === 'rotation' ? 0.0007 : path === 'scale' ? 0.001 : 0.0003), keep = [0];
  const fits = (a, b) => {
    for (let i = a + 1; i < b; i++) { const q = (times[i] - times[a]) / (times[b] - times[a]); for (let k = 0; k < w; k++) if (Math.abs(v[a * w + k] + (v[b * w + k] - v[a * w + k]) * q - v[i * w + k]) > near) return false; }
    return true;
  };
  for (let a = 0; a < times.length - 1; ) { let b = a + 1; while (b + 1 < times.length && fits(a, b + 1)) b++; keep.push(b); a = b; }
  return { times: keep.map((i) => times[i]), values: keep.flatMap((i) => [...v.subarray(i * w, i * w + w)]) };
}

const base = open(figure), bones = new Map(base.json.skins.flatMap((s) => s.joints).map((i) => [base.json.nodes[i].name, i])), clips = new Map();
for (const f of [base, open(more[0]), ...more.slice(1).map(open)]) for (const a of f.json.animations ?? []) {
  clips.set(a.name, a.channels.map((c) => {
    const from = f.json.nodes[c.target.node], node = bones.get(from.name), path = c.target.path, s = a.samplers[c.sampler];
    if (node === undefined) throw new Error(`${f.path}: ${figure} has no bone ${from.name}`);
    const p = rest(from, 'translation'), q = rest(base.json.nodes[node], 'translation'), r = rest(from, 'rotation'), t = rest(base.json.nodes[node], 'rotation');
    if (Math.hypot(...p.map((x, k) => x - q[k])) > 0.002 || Math.abs(r.reduce((n, x, k) => n + x * t[k], 0)) < 0.99999) throw new Error(`${f.path}: bone ${from.name} rests in another place`);
    if (s.interpolation && s.interpolation !== 'LINEAR') throw new Error(`${f.path}: ${a.name} is not linear`);
    return { node, path, rest: rest(base.json.nodes[node], path), ...thin(floats(f, s.input), floats(f, s.output), path === 'rotation' ? 4 : 3, path) };
  // A bone that stays at rest needs no track, except the first, which carries the length.
  }).filter((c, i) => !i || c.values.some((x, k) => Math.abs(x - c.rest[k % c.rest.length]) > 0.0002)));
}

// The figure without its motions, then the motions behind it.
const old = new Set((base.json.animations ?? []).flatMap((a) => a.samplers.flatMap((s) => [s.input, s.output])));
const { json } = base, chunks = [], views = [], accessors = [], moved = new Map(), viewOf = new Map();
let size = 0;
const put = (bytes, view) => { while (size % 4) { chunks.push(Buffer.alloc(1)); size++; } views.push({ ...view, buffer: 0, byteOffset: size, byteLength: bytes.length }); chunks.push(bytes); size += bytes.length; return views.length - 1; };
const copy = (i) => { if (!viewOf.has(i)) { const v = json.bufferViews[i], at = v.byteOffset ?? 0; viewOf.set(i, put(base.bin.subarray(at, at + v.byteLength), v)); } return viewOf.get(i); };
json.accessors.forEach((a, i) => { if (!old.has(i)) { moved.set(i, accessors.length); accessors.push({ ...a, bufferView: copy(a.bufferView) }); } });
for (const image of json.images ?? []) if (image.bufferView !== undefined) image.bufferView = copy(image.bufferView);
for (const mesh of json.meshes) for (const p of mesh.primitives) { p.indices = moved.get(p.indices); for (const k in p.attributes) p.attributes[k] = moved.get(p.attributes[k]); }
for (const s of json.skins ?? []) if (s.inverseBindMatrices !== undefined) s.inverseBindMatrices = moved.get(s.inverseBindMatrices);

// Straight lines between keys are what a file means when it says nothing, and eight digits are all a number has: the text gets a tenth shorter.
const short = (x) => +Math.fround(x).toPrecision(8), known = new Map(), all = [];
const track = (list, type) => {
  const bytes = Buffer.from(new Float32Array(list).buffer), key = type + bytes.toString('base64');
  if (!known.has(key)) { known.set(key, accessors.length); all.push(bytes); accessors.push({ bufferView: -1, byteOffset: all.slice(0, -1).reduce((n, b) => n + b.length, 0), componentType: 5126, count: list.length / WIDE[type], type, ...(type === 'SCALAR' ? { min: [short(list[0])], max: [short(list.at(-1))] } : {}) }); }
  return known.get(key);
};
json.animations = [...clips].map(([name, list]) => ({ name, samplers: list.map((c) => ({ input: track(c.times, 'SCALAR'), output: track(c.values, c.path === 'rotation' ? 'VEC4' : 'VEC3') })), channels: list.map((c, i) => ({ sampler: i, target: { node: c.node, path: c.path } })) }));
const view = put(Buffer.concat(all), {});
for (const a of accessors) if (a.bufferView === -1) a.bufferView = view;
while (size % 4) { chunks.push(Buffer.alloc(1)); size++; }
Object.assign(json, { accessors, bufferViews: views, buffers: [{ byteLength: size }] });

const pad = (b, fill) => Buffer.concat([b, Buffer.alloc((4 - (b.length % 4)) % 4, fill)]), text = pad(Buffer.from(JSON.stringify(json)), 32), bin = Buffer.concat(chunks);
const head = Buffer.alloc(12), one = Buffer.alloc(8), two = Buffer.alloc(8);
head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + text.length + bin.length, 8);
one.writeUInt32LE(text.length, 0); one.write('JSON', 4); two.writeUInt32LE(bin.length, 0); two.write('BIN\0', 4);
writeFileSync(out, Buffer.concat([head, one, text, two, bin]));
console.log(`${out}: ${clips.size} motions, ${Math.round((28 + text.length + bin.length) / 1024)} KB`);
