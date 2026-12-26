// More wind in the lamplighter's hair, sleeves, hem and sash: a slow wave runs through every chain of loose bones, on top of the motions
// that 07 has made, and nothing else is touched. To be run on every new file of hers, once:
//   node art/flutter.mjs <from.glb> <to.glb>        (soulwork/assets/models/guide.glb and guide-far.glb)
// The wave closes with the loop, and what runs once begins and ends as it did in the pose it leaves and comes back to.
import { readFileSync, writeFileSync } from 'node:fs';

const [from, to] = process.argv.slice(2); if (!to) { console.error('usage: node art/flutter.mjs <from.glb> <to.glb>'); process.exit(1); }
/** Degrees by which each bone of a chain swings to the side and to and fro, from its root to its tip. */
const CHAINS = { hair: [[3, 1.5], [8, 4], [13, 7]], skirt: [[2, 1.5], [6, 6]], sash: [[4, 3], [10, 7], [16, 10]], sleeve: [[4, 3], [9, 6]] };
/** Seconds of a wave to the side and of one to and fro, how much later it reaches the next bone (radians), new keys in a second, and what is left of it once she stands on the ground. */
const SIDE = 3.1, DEEP = 4.6, LATE = 0.95, RATE = 10, STANDS = 0.45;

const file = readFileSync(from), size = file.readUInt32LE(12), g = JSON.parse(file.subarray(20, 20 + size)), bin = file.subarray(28 + size);
if (g.asset.extras?.flutter) { console.error('this file has its wind already'); process.exit(1); }
const read = (i) => { const a = g.accessors[i], v = g.bufferViews[a.bufferView], n = { SCALAR: 1, VEC3: 3, VEC4: 4 }[a.type], at = (v.byteOffset ?? 0) + (a.byteOffset ?? 0); if (a.componentType !== 5126) throw new Error('keys that are no floats'); return Array.from({ length: a.count }, (_, k) => Array.from({ length: n }, (_, c) => bin.readFloatLE(at + (k * n + c) * 4))); };
const mul = ([a, b, c, d], [x, y, z, w]) => [d * x + a * w + b * z - c * y, d * y - a * z + b * w + c * x, d * z + a * y - b * x + c * w, d * w - a * x - b * y - c * z], back = ([x, y, z, w]) => [-x, -y, -z, w];
const about = ([x, y, z], deg) => { const h = deg * Math.PI / 360, s = Math.sin(h); return [x * s, y * s, z * s, Math.cos(h)]; }, turned = (q, v) => mul(mul(q, [...v, 0]), back(q)).slice(0, 3);
const between = (p, q, k) => { let c = p.reduce((n, v, i) => n + v * q[i], 0); const s = c < 0 ? -1 : 1; c = Math.min(1, c * s); const o = Math.acos(c), a = o < 1e-4 ? 1 - k : Math.sin((1 - k) * o) / Math.sin(o), b = o < 1e-4 ? k : Math.sin(k * o) / Math.sin(o), r = p.map((v, i) => v * a + q[i] * s * b), l = Math.hypot(...r); return r.map((v) => v / l); };
const parent = new Map(); g.nodes.forEach((n, i) => (n.children ?? []).forEach((c) => parent.set(c, i)));
const loose = g.nodes.map((n, i) => ({ i, name: n.name ?? '' })).filter(({ name, i }) => g.skins.some((s) => s.joints.includes(i)) && /^(hair|skirt|sash|sleeve)[A-Za-z]*\d$/.test(name)).map((q) => ({ ...q, kind: q.name.match(/^[a-z]+/)[0], deep: Number(q.name.at(-1)) - 1 }));

const extra = []; let length = bin.length; const write = (rows, type) => {
  const flat = rows.flat(), b = Buffer.alloc(flat.length * 4); flat.forEach((v, i) => b.writeFloatLE(v, i * 4)); g.bufferViews.push({ buffer: 0, byteOffset: length, byteLength: b.length }); extra.push(b); length += b.length;
  g.accessors.push({ bufferView: g.bufferViews.length - 1, componentType: 5126, count: rows.length, type, ...(type === 'SCALAR' ? { min: [Math.min(...flat)], max: [Math.max(...flat)] } : {}) }); return g.accessors.length - 1;
};
for (const clip of g.animations) {
  const keys = new Map(clip.channels.filter((c) => c.target.path === 'rotation').map((c) => { const s = clip.samplers[c.sampler]; return [c.target.node, { c, t: read(s.input).flat(), v: read(s.output) }]; })), long = Math.max(...[...keys.values()].map((k) => k.t.at(-1))); if (long < 1) continue;
  const at = (node, t) => { const k = keys.get(node); if (!k) return g.nodes[node].rotation ?? [0, 0, 0, 1]; let i = k.t.findIndex((q) => q > t); if (i < 0) return k.v.at(-1); if (!i) return k.v[0]; return between(k.v[i - 1], k.v[i], (t - k.t[i - 1]) / (k.t[i] - k.t[i - 1])); };
  const n = Math.round(long * RATE), times = Array.from({ length: n + 1 }, (_, i) => i * long / n), input = write(times.map((t) => [t]), 'SCALAR'), much = clip.name.startsWith('ground-') ? STANDS : 1, quick = long < 2 ? 0.25 : 1;
  for (const { i, name, kind, deep } of loose) {
    // How whatever carries it stands at the beginning: the wind blows across the figure, not along the bone.
    let q = [0, 0, 0, 1]; for (let p = parent.get(i); p !== undefined; p = parent.get(p)) q = mul(at(p, 0), q);
    const x = turned(back(q), [1, 0, 0]), z = turned(back(q), [0, 0, 1]), side = /L\d$|A\d$/.test(name) ? 1 : /R\d$|B\d$/.test(name) ? -1 : 0, [wide, far] = CHAINS[kind][Math.min(deep, CHAINS[kind].length - 1)], start = side * 0.8 + (/Back/.test(name) ? 1.7 : /Front/.test(name) ? 2.9 : 0) + { hair: 0, skirt: 1.1, sash: 2.2, sleeve: 0.6 }[kind];
    // Hair and hem rather away from her than into her.
    const lean = kind === 'hair' ? 0.5 : /Front/.test(name) ? -0.6 : /Back/.test(name) ? 0.6 : 0, a = Math.max(1, Math.round(long / SIDE)), b = Math.max(1, Math.round(long / DEEP)), w = 2 * Math.PI / long;
    const rows = times.map((t) => { const s = quick * Math.sin(a * w * t - deep * LATE + start) + (1 - quick) * Math.sin(start - deep * LATE), d = quick * Math.sin(b * w * t - deep * LATE + start * 1.7) + (1 - quick) * Math.sin(start * 1.7 - deep * LATE); return mul(mul(about(z, much * wide * s), about(x, much * far * (d + lean))), at(i, t)); });
    const sampler = clip.samplers.push({ input, output: write(rows, 'VEC4'), interpolation: 'LINEAR' }) - 1, k = keys.get(i); if (k) k.c.sampler = sampler; else clip.channels.push({ sampler, target: { node: i, path: 'rotation' } });
  }
}
g.asset.extras = { ...g.asset.extras, flutter: 1 }; g.buffers[0].byteLength = length;
let text = Buffer.from(JSON.stringify(g)); text = Buffer.concat([text, Buffer.alloc((4 - text.length % 4) % 4, 0x20)]); const body = Buffer.concat([bin.subarray(0, bin.length), ...extra]), head = Buffer.alloc(20), mid = Buffer.alloc(8);
head.write('glTF', 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + text.length + body.length, 8); head.writeUInt32LE(text.length, 12); head.writeUInt32LE(0x4e4f534a, 16); mid.writeUInt32LE(body.length, 0); mid.writeUInt32LE(0x004e4942, 4); writeFileSync(to, Buffer.concat([head, text, mid, body]));
console.log(`${loose.length} bones, ${g.animations.length} clips, ${(file.length / 1024) | 0} -> ${((28 + text.length + body.length) / 1024) | 0} KB`);
