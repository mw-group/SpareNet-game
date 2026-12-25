// Puts the finished models of the sets in models.json into assets/, made small:
//   node make-models.mjs [--look <folder>]
// Things that stand in the blocks of a land (houses, trees, stones) share one picture per land, sheet<land>.jpg: their
// textures are laid side by side on it, the picture coordinates in the files are moved to match, and the files carry no
// picture of their own. So a whole block stays one draw. Everything that moves by itself (people, foes, a chest) keeps
// its own texture inside the file, as a JPEG.
// The upper left 16 x 16 pixels of a sheet are white: parts with corner colours only take their picture from there.
//
// models.json: { "size": 2048, "sets": [ { "from": folder from games/subgame, "sheet": size of its place on the sheet,
//   "lands": [1, ...] or none for all, "far": size for the far models' textures, "files": { "<name in assets>": "<file there>" } },
//   "part": true takes only the piece of the texture that the files of the set use, for one thing out of a larger set
//   { "from": …, "own": size of the texture inside the file, "files": … } ] }
// Uses the picture library that comes with the Cocos CLI (COCOS_CLI or .tools/cocos-cli), nothing else.
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url)), games = join(here, '..'), assets = join(here, 'assets');
const sharp = createRequire(join(resolve(process.env.COCOS_CLI ?? join(here, '../../../.tools/cocos-cli')), 'package.json'))('sharp');
const plan = JSON.parse(readFileSync(join(here, 'models.json'), 'utf8')), SIZE = plan.size, WHITE = 16;
const look = process.argv.includes('--look') ? process.argv[process.argv.indexOf('--look') + 1] : null;
const stop = (why) => { console.error('make-models: ' + why); process.exit(1); };

function open(path) {
  if (!existsSync(path)) stop('no file ' + path);
  const b = readFileSync(path), n = b.readUInt32LE(12), json = JSON.parse(b.subarray(20, 20 + n).toString());
  const bin = Buffer.from(b.subarray(28 + n));
  const images = (json.images ?? []).map((i) => { const v = json.bufferViews[i.bufferView]; return bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength); });
  return { path, json, bin, images };
}
/** The picture a material shows, or -1. */
const imageOf = (json, m) => { const t = json.materials?.[m]?.pbrMetallicRoughness?.baseColorTexture; return t ? json.textures[t.index].source : -1; };

/** Writes a file again with other pictures (none = all taken out); everything nobody points at any more is left out. */
function save(name, { json, bin }, pictures) {
  const j = structuredClone(json);
  if (pictures) j.images.forEach((im, i) => { im.mimeType = 'image/jpeg'; im.data = pictures[i]; delete im.bufferView; });
  else {
    delete j.images; delete j.textures; delete j.samplers;
    for (const m of j.materials ?? []) if (m.pbrMetallicRoughness) delete m.pbrMetallicRoughness.baseColorTexture;
  }
  // Only the colour is ever shown: other texture slots, tangents and second coordinates would be dead weight.
  for (const m of j.materials ?? []) { delete m.normalTexture; delete m.occlusionTexture; delete m.emissiveTexture; if (m.pbrMetallicRoughness) delete m.pbrMetallicRoughness.metallicRoughnessTexture; }
  const wanted = new Set();
  for (const mesh of j.meshes ?? []) for (const p of mesh.primitives) {
    const textured = imageOf(json, p.material) >= 0;
    for (const a of Object.keys(p.attributes)) if (/^(TANGENT|TEXCOORD_[1-9])$/.test(a) || (a === 'TEXCOORD_0' && !textured)) delete p.attributes[a];
    for (const a of Object.values(p.attributes)) wanted.add(a);
    if (p.indices !== undefined) wanted.add(p.indices);
  }
  for (const s of j.skins ?? []) if (s.inverseBindMatrices !== undefined) wanted.add(s.inverseBindMatrices);
  for (const a of j.animations ?? []) for (const s of a.samplers) { wanted.add(s.input); wanted.add(s.output); }
  const accessors = [], views = [], chunks = [], newA = new Map(), newV = new Map();
  let at = 0;
  const put = (bytes, v) => { chunks.push(bytes); views.push({ ...v, buffer: 0, byteOffset: at, byteLength: bytes.length }); at += bytes.length; const pad = -at & 3; if (pad) { chunks.push(Buffer.alloc(pad)); at += pad; } return views.length - 1; };
  j.accessors.forEach((a, i) => {
    if (!wanted.has(i)) return;
    if (!newV.has(a.bufferView)) { const v = j.bufferViews[a.bufferView], o = v.byteOffset ?? 0; newV.set(a.bufferView, put(bin.subarray(o, o + v.byteLength), v)); }
    newA.set(i, accessors.push({ ...a, bufferView: newV.get(a.bufferView) }) - 1);
  });
  const to = (i) => newA.get(i);
  for (const mesh of j.meshes ?? []) for (const p of mesh.primitives) { for (const a of Object.keys(p.attributes)) p.attributes[a] = to(p.attributes[a]); if (p.indices !== undefined) p.indices = to(p.indices); }
  for (const s of j.skins ?? []) if (s.inverseBindMatrices !== undefined) s.inverseBindMatrices = to(s.inverseBindMatrices);
  for (const a of j.animations ?? []) for (const s of a.samplers) { s.input = to(s.input); s.output = to(s.output); }
  for (const im of j.images ?? []) { im.bufferView = put(im.data, {}); delete im.data; }
  j.accessors = accessors; j.bufferViews = views; j.buffers = [{ byteLength: at }];
  let text = Buffer.from(JSON.stringify(j)); if (text.length & 3) text = Buffer.concat([text, Buffer.alloc(-text.length & 3, 32)]);
  const head = Buffer.alloc(20), mid = Buffer.alloc(8);
  head.write('glTF', 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + text.length + at, 8); head.writeUInt32LE(text.length, 12); head.write('JSON', 16);
  mid.writeUInt32LE(at, 0); mid.write('BIN\0', 4);
  const out = Buffer.concat([head, text, mid, ...chunks]);
  writeFileSync(join(assets, name + '.glb'), out);
  return out.length;
}
const count = (json) => (json.meshes ?? []).reduce((n, m) => n + m.primitives.reduce((k, p) => k + json.accessors[p.indices ?? p.attributes.POSITION].count / 3, 0), 0);
const tell = (name, f, bytes) => console.log(`  ${name.padEnd(18)} ${String(count(f.json)).padStart(6)} triangles ${(bytes / 1024).toFixed(0).padStart(5)} KB`);
const jpeg = (img, quality) => img.jpeg({ quality, mozjpeg: true }).toBuffer();

// Figures and single things: the texture stays in the file.
for (const set of plan.sets.filter((s) => s.own)) {
  console.log(set.from);
  for (const [name, file] of Object.entries(set.files)) {
    const f = open(join(games, set.from, file + '.glb')); if (set.part) await part(f);
    const pictures = await Promise.all(f.images.map((b) => jpeg(sharp(b).removeAlpha().resize(set.own, set.own, { kernel: 'lanczos3' }), set.quality ?? 84)));
    tell(name, f, save(name, f, pictures));
  }
}

// Things of the blocks: a place on the sheet for every texture. Sets of all lands come first and so have the same place everywhere.
const places = new Map(), files = [];
/** Cuts the square out of the texture that the file uses, and moves its picture coordinates to match. */
async function part(f) {
  const seen = new Map();
  for (const mesh of f.json.meshes) for (const p of mesh.primitives) if (imageOf(f.json, p.material) >= 0) {
    const a = f.json.accessors[p.attributes.TEXCOORD_0], v = f.json.bufferViews[a.bufferView];
    for (let n = 0; n < a.count; n++) seen.set((v.byteOffset ?? 0) + (a.byteOffset ?? 0) + n * (v.byteStride ?? 8), 0);
  }
  const at = [...seen.keys()], us = at.map((o) => f.bin.readFloatLE(o)), vs = at.map((o) => f.bin.readFloatLE(o + 4)), { width } = await sharp(f.images[0]).metadata();
  const u = Math.min(...us), v = Math.min(...vs), rim = 4, side = Math.min(width, Math.ceil(Math.max(Math.max(...us) - u, Math.max(...vs) - v) * width) + 2 * rim);
  const left = Math.max(0, Math.min(width - side, Math.floor(u * width) - rim)), top = Math.max(0, Math.min(width - side, Math.floor(v * width) - rim));
  f.images = [await sharp(f.images[0]).extract({ left, top, width: side, height: side }).png().toBuffer()];
  at.forEach((o, i) => { f.bin.writeFloatLE((us[i] * width - left) / side, o); f.bin.writeFloatLE((vs[i] * width - top) / side, o + 4); });
}
for (const set of plan.sets.filter((s) => s.sheet)) for (const [name, file] of Object.entries(set.files)) {
  const f = open(join(games, set.from, file + '.glb')), far = /(^|-)far-/.test(name);
  f.name = name; if (set.part) await part(f);
  f.keys = f.images.map((bytes) => {
    const key = createHash('sha1').update(bytes).digest('hex');
    const p = places.get(key) ?? { bytes, lands: set.lands ?? null, size: far ? set.far ?? 256 : set.sheet, from: set.from };
    if (String(p.lands) !== String(set.lands ?? null)) stop(`${set.from}: a texture shared by sets of different lands`);
    if (!far) p.size = Math.max(p.size, set.sheet);
    places.set(key, p); return key;
  });
  files.push(f);
}
const all = [...places.values()].sort((a, b) => (a.lands ? 1 : 0) - (b.lands ? 1 : 0) || b.size - a.size), lands = [...new Set(all.flatMap((p) => p.lands ?? [1, 2, 3, 4, 5]))].sort();
// Every texture is a square whose size is a power of two, on a grid of its own size.
const taken = {};
for (const p of all) {
  const on = p.lands ?? lands;
  let found = null;
  // Quarter by quarter, so that small ones fill one corner and leave whole quarters for the large.
  const side = SIZE / p.size, bits = (k) => { let v = 0; for (let b = 0; b < 8; b++) v |= ((k >> (2 * b)) & 1) << b; return v; };
  for (let k = 0; k < side * side && !found; k++) { const x = bits(k) * p.size, y = bits(k >> 1) * p.size; if (on.every((l) => (taken[l] ??= []).every((q) => x >= q.x + q.size || q.x >= x + p.size || y >= q.y + q.size || q.y >= y + p.size))) found = { x, y }; }
  if (!found) stop(`no room left on the sheet for ${p.from} (${p.size})`);
  Object.assign(p, found);
  // The white corner belongs to nobody.
  p.edge = p.x === 0 && p.y === 0 ? WHITE : 0;
  for (const l of on) taken[l].push(p);
}
for (const land of lands) {
  const on = all.filter((p) => !p.lands || p.lands.includes(land));
  const layers = await Promise.all(on.map(async (p) => ({ input: await sharp(p.bytes).removeAlpha().resize(p.size - p.edge, p.size - p.edge, { kernel: 'lanczos3' }).png().toBuffer(), left: p.x + p.edge, top: p.y + p.edge })));
  const img = sharp({ create: { width: SIZE, height: SIZE, channels: 3, background: '#ffffff' } }).composite(layers);
  const out = await jpeg(sharp(await img.png().toBuffer()), plan.quality ?? 82);
  writeFileSync(join(assets, `sheet${land}.jpg`), out);
  console.log(`sheet${land}.jpg ${(out.length / 1024).toFixed(0)} KB, ${on.length} textures, ${Math.round((100 * on.reduce((n, p) => n + p.size ** 2, 0)) / SIZE ** 2)} % full`);
  if (look) writeFileSync(join(look, `sheet${land}.jpg`), out);
}
for (const f of files) {
  const done = new Set();
  for (const mesh of f.json.meshes) for (const prim of mesh.primitives) {
    const i = imageOf(f.json, prim.material);
    if (i < 0) continue;
    const p = places.get(f.keys[i]), a = f.json.accessors[prim.attributes.TEXCOORD_0], v = f.json.bufferViews[a.bufferView], k = (p.size - p.edge) / SIZE;
    if (a.componentType !== 5126) stop(`${f.name}: picture coordinates are not plain numbers`);
    if (done.has(prim.attributes.TEXCOORD_0)) continue;
    done.add(prim.attributes.TEXCOORD_0);
    for (let n = 0; n < a.count; n++) for (const [c, o] of [[0, p.x], [1, p.y]]) {
      const at = (v.byteOffset ?? 0) + (a.byteOffset ?? 0) + n * (v.byteStride ?? 8) + c * 4, was = f.bin.readFloatLE(at);
      if (was < -0.001 || was > 1.001) stop(`${f.name}: a picture coordinate outside the texture (${was})`);
      f.bin.writeFloatLE((o + p.edge) / SIZE + was * k, at);
    }
  }
  tell(f.name, f, save(f.name, f, null));
}
