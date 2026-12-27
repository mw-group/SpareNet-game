// Takes parts out of a model file, with the pictures and numbers nothing else in it needs; bones and motions stay as they are, byte for byte.
//   node art/without.mjs <from.glb> <to.glb> <part>...       e.g. robe-head robe-body: their see-through copies (art/faint.mjs) go with them
import { readFileSync, writeFileSync } from 'node:fs';

const [from, to, ...parts] = process.argv.slice(2), f = readFileSync(from), n = f.readUInt32LE(12), g = JSON.parse(f.subarray(20, 20 + n)), data = f.subarray(28 + n);
const out = new Set(g.nodes.flatMap((q, i) => (q.mesh !== undefined && parts.includes(q.name.replace(/~\d$/, '')) ? [i] : []))), had = g.asset.extras?.faint;
if (!out.size) throw new Error('none of these parts is in ' + from);
/** The old numbers of what stays, and a way from an old number to the new one. */
const keep = (list, stays) => { const old = list.flatMap((_, i) => (stays(i) ? [i] : [])), at = new Map(old.map((v, i) => [v, i])); return { list: old.map((i) => list[i]), at: (i) => { if (!at.has(i)) throw new Error('still needed'); return at.get(i); }, below: (k) => old.filter((i) => i < k).length }; };
const used = (list) => { const s = new Set(list.filter((v) => v !== undefined)); return (i) => s.has(i); };
for (const q of g.nodes) if (q.children?.some((c) => out.has(c))) { q.children = q.children.filter((c) => !out.has(c)); if (!q.children.length) delete q.children; }
for (const s of g.scenes) s.nodes = s.nodes.filter((c) => !out.has(c));
const nodes = keep(g.nodes, (i) => !out.has(i)), meshes = keep(g.meshes, used(nodes.list.map((q) => q.mesh)));
const prims = meshes.list.flatMap((m) => m.primitives), materials = keep(g.materials, used(prims.map((p) => p.material)));
const tex = (m) => { const l = []; JSON.stringify(m, (k, v) => { if (/Texture$/.test(k) && v) l.push(v); return v; }); return l; };
const textures = keep(g.textures ?? [], used(materials.list.flatMap(tex).map((t) => t.index))), images = keep(g.images ?? [], used(textures.list.map((t) => t.source)));
const anims = g.animations ?? [], accessors = keep(g.accessors, used([...prims.flatMap((p) => [p.indices, ...Object.values(p.attributes)]), ...(g.skins ?? []).map((s) => s.inverseBindMatrices), ...anims.flatMap((a) => a.samplers.flatMap((s) => [s.input, s.output]))]));
const views = keep(g.bufferViews, used([...accessors.list.map((a) => a.bufferView), ...images.list.map((q) => q.bufferView)]));
// A material's numbers of pictures: each material is one object of its own, changed once.
for (const m of materials.list) for (const box of [m, m.pbrMetallicRoughness ?? {}]) for (const k of Object.keys(box)) if (/Texture$/.test(k)) box[k] = { ...box[k], index: textures.at(box[k].index) };
textures.list = textures.list.map((t) => ({ ...t, source: images.at(t.source) })); images.list = images.list.map((q) => ({ ...q, bufferView: views.at(q.bufferView) })); accessors.list = accessors.list.map((a) => ({ ...a, bufferView: views.at(a.bufferView) }));
for (const m of meshes.list) m.primitives = m.primitives.map((p) => ({ ...p, material: materials.at(p.material), indices: accessors.at(p.indices), attributes: Object.fromEntries(Object.entries(p.attributes).map(([k, v]) => [k, accessors.at(v)])) }));
for (const q of nodes.list) { if (q.mesh !== undefined) q.mesh = meshes.at(q.mesh); if (q.children) q.children = q.children.map(nodes.at); }
for (const s of g.scenes) s.nodes = s.nodes.map(nodes.at);
for (const s of g.skins ?? []) { s.joints = s.joints.map(nodes.at); if (s.skeleton !== undefined) s.skeleton = nodes.at(s.skeleton); s.inverseBindMatrices = accessors.at(s.inverseBindMatrices); }
for (const a of anims) { for (const s of a.samplers) { s.input = accessors.at(s.input); s.output = accessors.at(s.output); } for (const c of a.channels) c.target.node = nodes.at(c.target.node); }
if (had) g.asset.extras.faint = { nodes: nodes.below(had.nodes), meshes: meshes.below(had.meshes), materials: materials.below(had.materials) };
const chunks = []; let size = 0; views.list = views.list.map((v) => { const b = data.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength), pad = (4 - (size % 4)) % 4; chunks.push(Buffer.alloc(pad), b); size += pad; const at = size; size += b.length; return { ...v, byteOffset: at }; });
chunks.push(Buffer.alloc((4 - (size % 4)) % 4)); const body = Buffer.concat(chunks);
Object.assign(g, { nodes: nodes.list, meshes: meshes.list, materials: materials.list, textures: textures.list, images: images.list, accessors: accessors.list, bufferViews: views.list, buffers: [{ ...g.buffers[0], byteLength: body.length }] });
let text = Buffer.from(JSON.stringify(g)); text = Buffer.concat([text, Buffer.alloc((4 - (text.length % 4)) % 4, 0x20)]);
const head = Buffer.alloc(20), mid = Buffer.alloc(8); head.writeUInt32LE(0x46546c67, 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + text.length + body.length, 8); head.writeUInt32LE(text.length, 12); head.writeUInt32LE(0x4e4f534a, 16); mid.writeUInt32LE(body.length, 0); mid.writeUInt32LE(0x004e4942, 4);
writeFileSync(to, Buffer.concat([head, text, mid, body])); console.log(`${to}: ${f.length} -> ${28 + text.length + body.length}, parts ${g.nodes.filter((q) => q.mesh !== undefined).map((q) => q.name).join(' ')}`);
