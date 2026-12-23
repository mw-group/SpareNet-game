// Puts the models that Codex made into the house: node make-house.mjs
// Reads ../art-tool/models/np-*/out/*.glb and writes into assets/:
//   house.glb   everything of a set that stands in one room as one mesh, called "<room>|<set>", and every thing that can
//               be in different states once for each state, called "<spot>|<state>"; scene.ts shows what is right now.
//               The whole hotel is one file with three pictures, and a room costs one draw for each set.
//   doors.glb   what swings: a room door, a leaf of the dining room door, the gate of the lift.
//   things.glb  what is small or lies in the hand.
//   ../house.ts the list of all these parts.
//   g-*.glb     the figures with their motions; some guests are the same figure in other colours.
// The file has x to the left and z forward, seen like the stage: stage (x, y, z) is file (-x, y, z).
// Uses the picture library that comes with the Cocos CLI, like bramblepost/make-models.mjs.
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createRequire, registerHooks } from 'node:module';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
registerHooks({ resolve: (name, from, next) => next(/^\.\/(plan|spots)$/.test(name) ? name + '.ts' : name, from) });
const { PROPS, WAYS } = await import('./plan.ts');
const { SPOTS } = await import('./spots.ts');

const here = dirname(fileURLToPath(import.meta.url)), assets = join(here, 'assets');
const sharp = createRequire(join(resolve(process.env.COCOS_CLI ?? join(here, '../../../.tools/cocos-cli')), 'package.json'))('sharp');
const SETS = ['np-lobby', 'np-room', 'np-dining', 'np-things'], TILE = 1024, QUALITY = 82;
/** How the parts of the models move: how much longer the lid of the piano has to be when it lies over the keys, metres that draw the bolt, the wardrobe door that opens to the other side. */
const LID = 1.3, BOLT = 0.34, OTHER_WAY = 'left';
const FIGURES = [
  ['g-haas', 'np-gentleman'], ['g-osk', 'np-gentleman', [0.95, 0.75, 0.55]], ['g-weil', 'np-gentleman', [0.55, 0.82, 0.76]],
  ['g-adela', 'np-lady'], ['g-lund', 'np-lady', [0.72, 0.95, 1.2]], ['g-ines', 'np-lady', [1.1, 0.62, 0.42]],
  ['g-timo', 'np-boy'], ['g-matthias', 'np-porter'],
];

// ───────── Reading ─────────
const WIDTH = { 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4 }, PARTS = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
function open(path) {
  const b = readFileSync(path), n = b.readUInt32LE(12), json = JSON.parse(b.subarray(20, 20 + n).toString()), bin = Buffer.from(b.subarray(28 + n));
  const read = (i) => {
    const a = json.accessors[i], v = json.bufferViews[a.bufferView], k = PARTS[a.type], w = WIDTH[a.componentType], stride = v.byteStride || k * w, at = (v.byteOffset ?? 0) + (a.byteOffset ?? 0), out = new Array(a.count * k);
    for (let r = 0; r < a.count; r++) for (let c = 0; c < k; c++) { const p = at + r * stride + c * w; out[r * k + c] = a.componentType === 5126 ? bin.readFloatLE(p) : a.componentType === 5125 ? bin.readUInt32LE(p) : a.componentType === 5123 ? bin.readUInt16LE(p) / (a.normalized ? 65535 : 1) : bin.readUInt8(p) / (a.normalized ? 255 : 1); }
    return out;
  };
  return { json, bin, read, images: (json.images ?? []).map((im) => { const v = json.bufferViews[im.bufferView]; return bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength); }) };
}
// A placement: turn (glTF order), then move. `turn` is a quaternion.
const quat = (axis, deg) => { const a = (deg * Math.PI) / 360, s = Math.sin(a); return [axis === 'x' ? s : 0, axis === 'y' ? s : 0, axis === 'z' ? s : 0, Math.cos(a)]; };
const spin = ([x, y, z], [qx, qy, qz, qw]) => { const tx = 2 * (qy * z - qz * y), ty = 2 * (qz * x - qx * z), tz = 2 * (qx * y - qy * x); return [x + qw * tx + qy * tz - qz * ty, y + qw * ty + qz * tx - qx * tz, z + qw * tz + qx * ty - qy * tx]; };
const put = (p, m) => { const q = spin([p[0] * m.s, p[1] * m.s, p[2] * m.s], m.r); return [q[0] + m.t[0], q[1] + m.t[1], q[2] + m.t[2]]; };
const same = { t: [0, 0, 0], r: [0, 0, 0, 1], s: 1 };
/** A thing of the stage: where it stands and how far it is turned to the right. */
const stand = (x, y, z, ry = 0, s = 1) => ({ t: [-x, y, z], r: quat('y', -ry), s });

/** Every model of the sets: its parts with the places they hang at. */
const models = {}, pictures = {};
for (const set of SETS) {
  const from = [join(here, '../art-tool/models', set, 'out'), join(here, '../art-tool/build/codex-model', set, 'out')].find(existsSync);
  if (!from) { console.log('no set', set); continue; }
  for (const file of readdirSync(from).filter((f) => f.endsWith('.glb'))) {
    const f = open(join(from, file)), name = file.slice(0, -4), parts = [];
    pictures[set] ??= f.images[0];
    const walk = (i, up) => {
      const n = f.json.nodes[i], at = { t: put(n.translation ?? [0, 0, 0], up), r: n.rotation ? mul(up.r, n.rotation) : up.r, s: up.s * (n.scale?.[0] ?? 1) };
      if (n.mesh !== undefined) parts.push({ name: n.name, at, prims: f.json.meshes[n.mesh].primitives.map((p) => ({ pos: f.read(p.attributes.POSITION), uv: f.read(p.attributes.TEXCOORD_0), idx: f.read(p.indices) })) });
      for (const c of n.children ?? []) walk(c, at);
    };
    for (const r of f.json.scenes[0].nodes) walk(r, same);
    models[name] = { set, parts };
  }
}
function mul([ax, ay, az, aw], [bx, by, bz, bw]) { return [aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz]; }
/** The corners of some parts of a model, in the model's own space; `own` turns a part about its hinge first. */
function corners(name, wanted, own) {
  const m = models[name];
  if (!m) return null;
  const out = { set: m.set, pos: [], uv: [], idx: [] };
  for (const p of m.parts) {
    if (!wanted(p.name)) continue;
    const turn = own?.(p.name) ?? same;
    for (const g of p.prims) {
      const base = out.pos.length;
      for (let i = 0; i < g.pos.length; i += 3) out.pos.push(put(put([g.pos[i], g.pos[i + 1], g.pos[i + 2]], turn), p.at));
      for (let i = 0; i < g.uv.length; i += 2) out.uv.push([g.uv[i], g.uv[i + 1]]);
      for (const i of g.idx) out.idx.push(base + i);
    }
  }
  return out.pos.length ? out : null;
}

// ───────── Writing ─────────
/** The glass of the shut windows was painted too bright for this night: its place in the picture of the rooms is darkened. */
async function night(set) {
  if (set !== 'np-room') return pictures[set];
  const pane = models['np-window'].parts.find((p) => p.name === 'pane').prims[0].uv, { data, info } = await sharp(pictures[set]).removeAlpha().raw().toBuffer({ resolveWithObject: true });
  const at = (k, size) => { const v = pane.filter((_, i) => i % 2 === k).map((q) => q * size); return [Math.floor(Math.min(...v)) - 1, Math.ceil(Math.max(...v)) + 1]; }, [x0, x1] = at(0, info.width), [y0, y1] = at(1, info.height);
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) [0.24, 0.29, 0.42].forEach((k, c) => { const i = (y * info.width + x) * 3 + c; data[i] = Math.round(data[i] * k); });
  return sharp(data, { raw: { width: info.width, height: info.height, channels: 3 } }).png().toBuffer();
}
class File {
  constructor() { this.nodes = []; this.meshes = []; this.materials = []; this.images = []; this.accessors = []; this.views = []; this.chunks = []; this.at = 0; this.known = new Map(); this.triangles = 0; }
  bytes(b) { this.views.push({ buffer: 0, byteOffset: this.at, byteLength: b.length }); this.chunks.push(b); this.at += b.length; const pad = -this.at & 3; if (pad) { this.chunks.push(Buffer.alloc(pad)); this.at += pad; } return this.views.length - 1; }
  material(set, shine) {
    const key = set + (shine ? '_shine' : ''), i = this.materials.findIndex((m) => m.name === key);
    if (i >= 0) return i;
    let im = this.images.findIndex((p) => p.name === set);
    if (im < 0) im = this.images.push({ name: set }) - 1;
    return this.materials.push({ name: key, pbrMetallicRoughness: { baseColorTexture: { index: im }, metallicFactor: 0 }, extensions: { KHR_materials_unlit: {} } }) - 1;
  }
  mesh(name, c, shine = false) {
    const n = c.pos.length, pos = Buffer.alloc(n * 12), uv = Buffer.alloc(n * 4), wide = n > 65535, idx = Buffer.alloc(c.idx.length * (wide ? 4 : 2)), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    c.pos.forEach((p, i) => p.forEach((v, k) => { pos.writeFloatLE(v, i * 12 + k * 4); lo[k] = Math.min(lo[k], v); hi[k] = Math.max(hi[k], v); }));
    c.uv.forEach((p, i) => p.forEach((v, k) => uv.writeUInt16LE(Math.round(Math.max(0, Math.min(1, v)) * 65535), i * 4 + k * 2)));
    c.idx.forEach((v, i) => (wide ? idx.writeUInt32LE(v, i * 4) : idx.writeUInt16LE(v, i * 2)));
    const a = this.accessors.length;
    this.accessors.push({ bufferView: this.bytes(pos), componentType: 5126, count: n, type: 'VEC3', min: lo, max: hi }, { bufferView: this.bytes(uv), componentType: 5123, normalized: true, count: n, type: 'VEC2' }, { bufferView: this.bytes(idx), componentType: wide ? 5125 : 5123, count: c.idx.length, type: 'SCALAR' });
    this.meshes.push({ name, primitives: [{ attributes: { POSITION: a, TEXCOORD_0: a + 1 }, indices: a + 2, material: this.material(c.set, shine) }] });
    return this.meshes.length - 1;
  }
  /** Some parts of a model as a mesh of its own; the same again costs nothing. */
  part(key, model, wanted, own, shine) {
    if (!this.known.has(key)) { const c = corners(model, wanted, own); this.known.set(key, c ? this.mesh(key, c, shine) : -1); }
    return this.known.get(key);
  }
  node(name, mesh, at = same) { if (mesh < 0) { missing.add(name); return; } this.nodes.push({ name, mesh, translation: at.t, rotation: at.r, scale: [at.s, at.s, at.s] }); this.triangles += this.accessors[this.meshes[mesh].primitives[0].indices].count / 3; }
  async save(name, size = TILE, extra = {}) {
    for (const p of this.images) { p.mimeType = 'image/jpeg'; p.bufferView = this.bytes(await sharp(await night(p.name)).removeAlpha().resize(size, size, { kernel: 'lanczos3' }).jpeg({ quality: QUALITY, mozjpeg: true }).toBuffer()); }
    write(name, { asset: { version: '2.0', generator: 'make-house' }, scene: 0, scenes: [{ nodes: this.nodes.map((_, i) => i) }], nodes: this.nodes, meshes: this.meshes, materials: this.materials, extensionsUsed: ['KHR_materials_unlit'], textures: this.images.map((_, i) => ({ source: i })), images: this.images, accessors: this.accessors, bufferViews: this.views, buffers: [{ byteLength: this.at }], ...extra }, this.chunks, this.at, Math.round(this.triangles));
  }
}
function write(name, json, chunks, length, triangles) {
  let text = Buffer.from(JSON.stringify(json)); if (text.length & 3) text = Buffer.concat([text, Buffer.alloc(-text.length & 3, 32)]);
  const head = Buffer.alloc(20), mid = Buffer.alloc(8);
  head.write('glTF', 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + text.length + length, 8); head.writeUInt32LE(text.length, 12); head.write('JSON', 16); mid.writeUInt32LE(length, 0); mid.write('BIN\0', 4);
  const out = Buffer.concat([head, text, mid, ...chunks]);
  writeFileSync(join(assets, name + '.glb'), out);
  console.log(`${name}.glb`.padEnd(18), `${triangles} triangles, ${json.nodes.length} nodes, ${(out.length / 1024).toFixed(0)} KB`);
}

// ───────── The house ─────────
const missing = new Set(), house = new File(), heaps = new Map();
const all = () => true, not = (...n) => (p) => !n.includes(p), only = (...n) => (p) => n.includes(p);
/** Something that never changes joins the heap of its room. */
function still(room, model, wanted, at, own) {
  const c = corners(model, wanted, own);
  if (!c) { missing.add(model); return; }
  const key = room + '|' + c.set, heap = heaps.get(key) ?? { set: c.set, pos: [], uv: [], idx: [] }, base = heap.pos.length;
  for (const p of c.pos) heap.pos.push(put(p, at));
  heap.uv.push(...c.uv); for (const i of c.idx) heap.idx.push(base + i);
  heaps.set(key, heap);
}
for (const p of PROPS) still(p.room, p.what, p.what === 'np-entrance' ? not('bolt') : all, stand(p.x, p.y, p.z, p.ry));
for (const w of WAYS) {
  if (w.kind === 'door') still(w.id, 'np-frame', all, stand(w.x + 0.5, 0, w.z));
  if (w.kind === 'gate') still(w.a, 'np-lift', all, stand(w.x + 1, 0, w.z + 1.02, 180));
}
/** One look of a spot. */
const look = (s, state, key, model, wanted, at, own, shine) => house.node(`${s.id}|${state}`, house.part(key, model, wanted, own, shine), at);
const lit = (s, model, at) => { still(s.room, model, not('shade'), at); for (const on of ['on', 'off']) look(s, on, model + on, model, only('shade'), at, undefined, on === 'on'); };
for (const s of SPOTS) {
  const at = (y = 0, p = s) => stand(p.x, y, p.z, p.ry), each = (model) => { for (const how of [s.right, ...s.wrong]) look(s, how, model, model, all, at(0, s.off[how] ?? s)); };
  if (s.kind === 'bed') { look(s, 'made', 'np-bed', 'np-bed', all, at()); look(s, 'used', 'np-bed-used', 'np-bed-used', all, at()); }
  else if (s.kind === 'nightlamp') lit(s, 'np-nightlamp', at(/^\d$/.test(s.room) ? 0.6 : 0.8));
  else if (s.kind === 'lamp') lit(s, 'np-lamp', at());
  else if (s.kind === 'sconce') lit(s, 'np-sconce', at(s.y));
  else if (s.kind === 'wardrobe') { still(s.room, 'np-wardrobe', not('left', 'right'), at()); for (const [how, deg] of [['shut', 0], ['open', 105]]) look(s, how, 'wardrobe' + how, 'np-wardrobe', only('left', 'right'), at(), (p) => ({ ...same, r: quat('y', p === OTHER_WAY ? -deg : deg) })); }
  else if (s.kind === 'window') {
    const at = stand(s.x, 0.35, s.z), xs = (models['np-window']?.parts.find((p) => p.name === 'pane')?.prims[0].pos ?? []).filter((_, i) => i % 3 === 0), edge = Math.min(...xs), r = quat('y', -72), c = spin([edge, 0, 0], r);
    still(s.room, 'np-window', not('pane'), at);
    look(s, 'shut', 'pane', 'np-window', only('pane'), at);
    // The whole pane swings into the room round its edge.
    look(s, 'open', 'pane-open', 'np-window', only('pane'), at, () => ({ t: [edge - c[0], 0, -c[2]], r, s: 1 }));
  }
  else if (s.kind === 'mirror') each('np-mirror');
  else if (s.kind === 'seat') each('np-seat');
  else if (s.kind === 'chair') each('np-chair');
  else if (s.kind === 'trunk') each('np-trunk');
  else if (s.kind === 'clock') still(s.room, 'np-clock', not('hour', 'minute'), at());
  else if (s.kind === 'radio') still(s.room, 'np-radio', all, at(0.8));
  else if (s.kind === 'piano') { still(s.room, 'np-piano', not('lid'), at()); look(s, 'open', 'lid', 'np-piano', only('lid'), at()); const c = corners('np-piano', only('lid')), [, y, z] = models['np-piano'].parts.find((p) => p.name === 'lid').at.t; if (c) { c.pos = c.pos.map((p) => [p[0], y + 0.012 - (p[2] - z), z + (p[1] - y) * LID]); house.node(`${s.id}|shut`, house.mesh('lid-shut', c), at()); } }
  else if (s.kind === 'candle') still(s.room, 'np-candle', all, at(0.76));
  else if (s.kind === 'bolt') for (const [how, by] of [['shut', 0], ['open', BOLT]]) look(s, how, 'bolt', 'np-entrance', only('bolt'), stand(13 + by, 0, 0.1));
  else if (s.kind === 'laid') look(s, 'here', 'np-setting', 'np-setting', all, stand(s.x, 0.76, s.z, s.ry));
  else if (s.kind === 'blank') { look(s, 'here', 'np-frame', 'np-frame', all, stand(s.x, 0, 10)); look(s, 'here', 'np-door', 'np-door', all, stand(s.x + 0.48, 0, 9.885)); }
  else if (s.kind === 'phone') { still(s.room, 'np-phone', all, stand(s.x, 1.12, s.z, s.ry)); }
  else if (s.kind === 'name') still(s.room, 'np-book', all, stand(s.x, 1.12, s.z, s.ry));
  else if (s.kind === 'bell') still(s.room, 'np-bell', all, stand(s.x, 1.12, s.z, s.ry));
}
for (const [key, heap] of heaps) house.node(key, house.mesh(key, heap));
await house.save('house');

const doors = new File();
for (const [name, model] of [['door', 'np-door'], ['leaf', 'np-door2'], ['gate', 'np-gate']]) doors.node(name, doors.part(name, model, all));
await doors.save('doors');
const things = new File();
for (const name of Object.keys(models).filter((n) => models[n].set === 'np-things')) {
  const c = corners(name, all);
  // The forearm hangs down from the wrist and goes on until it leaves the picture.
  if (name === 'np-hand') {
    const middle = (l) => [0, 1, 2].map((k) => l.reduce((n, p) => n + p[k], 0) / l.length), unit = (v) => { const n = Math.hypot(...v); return v.map((q) => q / n); };
    const end = c.pos.filter((p) => p[2] < -0.2), cuff = c.pos.filter((p) => p[2] >= -0.2 && p[2] < -0.08), e = middle(end), w = middle(cuff), was = unit(e.map((v, k) => v - w[k])), now = unit([-0.36, -0.86, -0.34]);
    /** A turn from the old direction towards the new one, by a part of the way. */
    const turn = (share) => { const axis = unit([was[1] * now[2] - was[2] * now[1], was[2] * now[0] - was[0] * now[2], was[0] * now[1] - was[1] * now[0]]), a = (Math.acos(was[0] * now[0] + was[1] * now[1] + was[2] * now[2]) * share) / 2; return [...axis.map((v) => v * Math.sin(a)), Math.cos(a)]; };
    const move = (list, from, to, share, wide) => { const r = turn(share); for (const p of list) { const q = spin(p.map((v, k) => (v - from[k]) * wide), r); q.forEach((v, k) => { p[k] = to[k] + v; }); } };
    move(end, e, w.map((v, k) => v + now[k] * 0.6), 1, 1.15); move(cuff, w, w, 0.5, 1);
  }
  things.node(name.slice(3), things.mesh(name, c));
}
await things.save('things');

// ───────── Guests ─────────
/** Where the coat lies in the picture of a figure: from u, v to u, v. */
const COAT = { 'np-gentleman': [[0, 0, 0.598, 0.89]], 'np-lady': [[0, 0, 1, 0.41], [0.49, 0.41, 1, 0.54]] };
/** The coat in another colour: its cloth keeps light and shade, and what is brown or white on it stays. */
async function dyed(picture, from, dye) {
  const coat = COAT[from], rose = from === 'np-lady';
  const { data, info } = await sharp(picture).removeAlpha().raw().toBuffer({ resolveWithObject: true }), clip = (v) => Math.max(0, Math.min(1, v));
  for (const [u0, v0, u1, v1] of coat) for (let y = Math.floor(v0 * info.height); y < v1 * info.height; y++) for (let x = Math.floor(u0 * info.width); x < u1 * info.width; x++) {
    const i = (y * info.width + x) * 3, [r, g, b] = [data[i], data[i + 1], data[i + 2]], most = Math.max(r, g, b), cloth = rose ? clip(((r - g) / most - 0.05) * 12) : clip((r < b + 6 ? 1 : 0.35 - (r - b) / most) * 5) * clip((225 - most) / 25), l = r * 0.3 + g * 0.59 + b * 0.11;
    dye.forEach((k, c) => { data[i + c] = Math.round(data[i + c] * (1 - cloth) + l * k * cloth); });
  }
  return sharp(data, { raw: { width: info.width, height: info.height, channels: 3 } }).png().toBuffer();
}
/** file, figure, and the dye of the coat. */
for (const [name, from, dye] of FIGURES) {
  const path = [join(here, '../art-tool/models', from, 'out', from + '.glb'), join(here, '../art-tool/build/codex-model', from, 'out', from + '.glb')].find(existsSync);
  if (!path) missing.add(from);
  const f = open(path ?? join(here, '../art-tool/build/codex-model/np-gentleman/out/np-gentleman.glb')) /* TEMPORARY */, chunks = [], views = [];
  let at = 0;
  for (const [i, v] of f.json.bufferViews.entries()) {
    const im = f.json.images.find((q) => q.bufferView === i);
    let b = f.bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength);
    if (im) { im.mimeType = 'image/jpeg'; b = await sharp(dye && COAT[from] ? await dyed(b, from, dye) : b).removeAlpha().resize(768, 768).jpeg({ quality: QUALITY, mozjpeg: true }).toBuffer(); }
    chunks.push(b); views.push({ ...v, byteOffset: at, byteLength: b.length }); at += b.length;
    const pad = -at & 3; if (pad) { chunks.push(Buffer.alloc(pad)); at += pad; }
  }
  f.json.bufferViews = views; f.json.buffers = [{ byteLength: at }];
  write(name, f.json, chunks, at, f.json.meshes.reduce((n, m) => n + m.primitives.reduce((k, p) => k + f.json.accessors[p.indices].count / 3, 0), 0));
}
/** What the game has to know of the files. */
const dial = models['np-clock']?.parts.find((p) => p.name === 'minute')?.at.t ?? [0, 1.8, 0.17];
writeFileSync(join(here, 'house.ts'), `// Written by make-house.mjs: the parts of assets/house.glb, doors.glb and things.glb, and where the hands of the clock sit.
export const PARTS: string[] = ${JSON.stringify(house.nodes.map((n) => n.name).filter((n, i, l) => l.indexOf(n) === i))};
export const POINTS: { doors: string[]; things: string[]; dial: number[] } = ${JSON.stringify({ doors: doors.nodes.map((n) => n.name), things: things.nodes.map((n) => n.name), dial })};
`);
if (missing.size) console.log('missing:', [...missing].join(' '));
