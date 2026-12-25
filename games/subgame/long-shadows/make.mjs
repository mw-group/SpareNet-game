// `node make.mjs`: paints cover.png out of the pictures of art.ts, and writes the list of pictures to be drawn later
// (art-tool/manifests/long-shadows.json) with the names and sizes art.ts uses.
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
import { deflateSync } from 'node:zlib';
registerHooks({ resolve: (name, at, next) => name.endsWith('/engine/api/paint') ? { url: 'data:text/javascript,export const paint=()=>0', shortCircuit: true } : next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const { PAINTINGS } = await import('./art.ts'), { Sheet } = await import('./brush.ts'), here = new URL('.', import.meta.url), ID = 'long-shadows';

// ───────── the cover ─────────

const W = 1280, H = 720, out = new Float32Array(W * H * 3), kept = {};
const painted = (name) => kept[name] ??= (() => { const [w, h, k, how] = PAINTINGS[name], s = new Sheet(w, h, k); { const g = how(s); if (g) while (!g.next().done); } return { w: w, h: h, p: s.pixels() }; })();
/** Lays a picture on the cover: middle, scale, turned anticlockwise, how solid. */
function put(name, x, y, { s = 1, sy = s, a = 0, alpha = 1 } = {}) {
  const { w, h, p } = painted(name), r = a * Math.PI / 180, c = Math.cos(r), d = Math.sin(r), far = Math.hypot(w * Math.abs(s), h * sy) / 2 + 2;
  for (let py = Math.max(0, Math.floor(H / 2 - y - far)); py < Math.min(H, H / 2 - y + far); py++) for (let px = Math.max(0, Math.floor(W / 2 + x - far)); px < Math.min(W, W / 2 + x + far); px++) {
    const u = px + 0.5 - W / 2 - x, v = H / 2 - py - 0.5 - y, q = ((u * c + v * d) / s / w + 0.5) * p.width - 0.5, t = (0.5 - (-u * d + v * c) / sy / h) * p.height - 0.5, i = Math.floor(q), j = Math.floor(t);
    if (i < -1 || j < -1 || i >= p.width || j >= p.height) continue;
    let R = 0, G = 0, B = 0, A = 0;
    for (const [m, n, g] of [[i, j, (1 - q + i) * (1 - t + j)], [i + 1, j, (q - i) * (1 - t + j)], [i, j + 1, (1 - q + i) * (t - j)], [i + 1, j + 1, (q - i) * (t - j)]]) { if (m < 0 || n < 0 || m >= p.width || n >= p.height) continue; const o = (n * p.width + m) * 4, f = p.data[o + 3] / 255 * g; R += p.data[o] * f; G += p.data[o + 1] * f; B += p.data[o + 2] * f; A += f; }
    const o = (py * W + px) * 3; out[o] = out[o] * (1 - A * alpha) + R * alpha; out[o + 1] = out[o + 1] * (1 - A * alpha) + G * alpha; out[o + 2] = out[o + 2] * (1 - A * alpha) + B * alpha;
  }
}
function png(file) {
  const table = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ n >>> 1 : n >>> 1; return n >>> 0; }), crc = (b) => { let c = -1; for (const v of b) c = table[(c ^ v) & 255] ^ c >>> 8; return (c ^ -1) >>> 0; };
  const part = (t, d) => { const b = Buffer.concat([Buffer.from(t), d]), l = Buffer.alloc(4), e = Buffer.alloc(4); l.writeUInt32BE(d.length); e.writeUInt32BE(crc(b)); return Buffer.concat([l, b, e]); };
  const raw = Buffer.alloc(H * (W * 3 + 1)); for (let y = 0; y < H; y++) for (let x = 0; x < W * 3; x++) raw[y * (W * 3 + 1) + 1 + x] = Math.max(0, Math.min(255, Math.round(out[y * W * 3 + x])));
  const head = Buffer.alloc(13); head.writeUInt32BE(W); head.writeUInt32BE(H, 4); head.set([8, 2, 0, 0, 0], 8);
  writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), part('IHDR', head), part('IDAT', deflateSync(raw, { level: 9 })), part('IEND', Buffer.alloc(0))]));
}

put('city', 0, 0, { s: 0.98 });
const dark = (x, y, w, h, tone, a) => { for (let py = Math.round(H / 2 - y - h / 2); py < H / 2 - y + h / 2; py++) for (let px = Math.round(W / 2 + x - w / 2); px < W / 2 + x + w / 2; px++) if (px >= 0 && px < W && py >= 0 && py < H) { const o = (py * W + px) * 3; for (let c = 0; c < 3; c++) out[o + c] = out[o + c] * (1 - a) + tone[c] * a; } };
const folk = [['chun', 130, -110, 1.15], ['yan', -40, -140, 1.35], ['mo', 330, -120, 1.25], ['geng', 520, -110, 1.15]];
for (const [, x, y, sc] of folk) dark(x - 215, y - 110 * sc, 430, 44, [36, 49, 122], 0.85); for (const [n, x, y, sc] of folk) put('s-' + n, x, y, { s: sc });
put('f-dial', -470, -60, { s: 1.75 }); put('f-brolly', -270, 40, { s: 0.8 }); put('f-pole', -600, 80, { s: 0.9 });
png(new URL('cover.png', here));

// ───────── the list ─────────

const text = {"tree": "A round tree seen a little from above.", "tree2": "A fir-like pointed tree seen a little from above.", "stand": "A lantern on three legs, lit.", "sun": "A plain sun disc.", "moon": "A plain moon disc with a few spots.", "bell": "A small bronze bell.", "eye": "An open eye.", "undo": "An arrow turning back.", "bars": "Two upright bars, pause.", "left": "A simple arrow to the left.", "coin": "A copper coin with a square hole.", "lock": "A small padlock.", "tick": "A tick.", "finger": "A pointing hand, cream white.", "sealA": "A round wine red seal with three small people.", "sealB": "A round ink blue seal with a bell.", "sealO": "An empty round place for a seal, dim.", "stripes": "A square of slanting crimson stripes with nothing between them.", "hat": "A tall pointed straw hat.", "pad": "Two red shoulder pads.", "clogs": "A pair of wooden clogs from above.", "coat": "A padded green coat.", "cape": "A straw rain cape.", "dunes": "Two rows of dunes as flat see-through violet shapes, upper part empty.", "city": "A desert city at sunset, landscape format: a huge pale sun low in the middle right with rings of orange around it, flat red and wine houses with tiled roofs, dark violet dune along the lower third. Nobody there.", "dialface": "A big round sundial seen from above, sand and amber, dark rim, one slim pointer.", "s-yan": "Full figure, standing, from the front: a young ink-maker in an ink blue robe, top knot with an amber hairpin, a stick of ink in the hand. Large head, simple friendly face.", "s-chun": "Full figure, standing, from the front: a flower seller in coral red with a basket of flowers on the head. Large head, simple friendly face.", "s-geng": "Full figure, standing, from the front: an old night watchman in green with a straw hat, a white beard and a lantern on a pole. Large head, simple friendly face.", "s-mo": "Full figure, standing, from the front: a very broad miller in cream white with a red-brown belt, beard and hair. Large head, simple friendly face.", "s-keeper": "Full figure, standing, from the front: the keeper of the sundial, an old man in violet with a long white beard, a small sundial on his cap. Large head, simple friendly face.", "f-tile": "A walking shadow, all in dark violet, only two lit amber eyes: a low roof with four roof tiles and a short body.", "f-pole": "A walking shadow, all in dark violet, only two lit amber eyes: a very thin bamboo pole with two leaves.", "f-door": "A walking shadow, all in dark violet, only two lit amber eyes: a wide old door board on two short feet, the knob glowing.", "f-lamp": "A walking shadow, all in dark violet, only two lit amber eyes: a running lantern on two running legs.", "f-tower": "A walking shadow, all in dark violet, only two lit amber eyes: a stone pagoda of three storeys.", "f-brolly": "A walking shadow, all in dark violet, only two lit amber eyes: an umbrella with one big eye, one leg and a tongue.", "f-dial": "A walking shadow, all in dark violet, only two lit amber eyes: a tall figure whose head is a big sundial with glowing hours."};
const full = (n) => n === 'city', keep = (n) => n === 'dunes', like = (n) => /^s-(?!yan)/.test(n) ? ['s-yan', 'part'] : /^f-(?!tile)/.test(n) ? ['f-tile', 'part'] : n === 'sealB' || n === 'sealO' ? ['sealA', 'part'] : n === 'tree2' ? ['tree', 'part'] : null, missing = Object.keys(PAINTINGS).filter((n) => !text[n]); if (missing.length) { console.log('no words for ' + missing); process.exit(1); }
writeFileSync(new URL('../art-tool/manifests/' + ID + '.json', here), JSON.stringify({ game: ID, style: "Big flat shapes of a desert evening, no outline and no line anywhere, no texture: orange #e36a37, amber #f2a94b, sand #fbdca6, wine #83284a, violet #4a2350, ink blue #24317a, a little teal. Each shape at most two tones, the half away from the light a little darker. Shadows are the strongest shapes. Warm, calm, a little funny. No letters, no logo, no border. Original design.",
  items: [...Object.keys(PAINTINGS).map((n) => { const r = like(n); return { name: n, file: `assets/${n}.png`, size: PAINTINGS[n].slice(0, 2).map((v) => full(n) || keep(n) ? v : v * 2), prompt: text[n] + (full(n) ? '' : ' Only this one thing, nothing behind it.'), transparent: !full(n), ...(r ? { ref: r[0], refUse: r[1] } : {}) }; }),
    { name: 'cover', file: 'cover.png', size: [1280, 720], transparent: false, prompt: "Flat shapes, no lines: a desert city at sunset with a huge pale sun. In front, side by side, a young ink-maker in blue, a flower seller in coral, a very broad miller in cream and an old watchman with a straw hat. Their long ink blue shadows all run to the left across the violet ground, towards a tall dark figure with a glowing sundial for a head." }] }, null, 1) + '\n');
console.log(Object.keys(PAINTINGS).length + ' pictures listed');
