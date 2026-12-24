// `node make.mjs`: paints cover.png out of the pictures of art.ts, and writes the list of pictures to be drawn later
// (art-tool/manifests/all-asleep.json) with the names and sizes art.ts uses.
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
import { deflateSync } from 'node:zlib';
registerHooks({ resolve: (name, at, next) => name.endsWith('/engine/api/paint') ? { url: 'data:text/javascript,export const paint=()=>0', shortCircuit: true } : next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const { PAINTINGS } = await import('./art.ts'), { Sheet } = await import('./brush.ts'), here = new URL('.', import.meta.url), ID = 'all-asleep';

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

put('wood-0', 0, -778, { s: 1.78 });
for (const [n, x, y, z] of [['deer', -400, 6, 1.75], ['bear', 400, 10, 2.0], ['sheep-sleep', -150, -40, 1.7], ['hog-sleep', 160, -50, 1.65], ['tanuki', -470, -190, 1.9], ['owl-sleep', 470, -200, 1.8], ['hare-yawn', 0, -10, 1.9]]) put(n, x, y, { s: z });
put('moss-0', 0, -236, { s: 1.9 }); put('puff', 0, -78, { s: 0.8 }); for (const [x, y] of [[-110, 40], [210, 30]]) put('yawn', x, y, { s: 1.2 });
png(new URL('cover.png', here));

// ───────── the list ─────────

const beasts = { hare: 'a cream hare with long ears', tanuki: 'a round brown raccoon dog with dark eye patches and a striped tail', deer: 'a small rust-red deer with thin antlers and pale spots', owl: 'a violet owl with big round eye discs and an amber beak', hog: 'a hedgehog, face like cream paper, a fan of violet spikes behind it', sheep: 'a sheep, a cloud of white wool with a dark violet face', bear: 'a large brown bear with a pale snout' };
const poses = { '': 'sitting, wide awake, large eyes, seen from the front, warm paper colours', '-yawn': 'sitting, eyes shut, yawning widely, colours slightly bluish', '-sleep': 'asleep, curled up and lying low (never higher than half the picture), eyes shut, all its colours turned to moonlit blue' };
const charms = { herb: 'a bunch of three green leaves', soft: 'a stick with a soft pink ball of wool', long: 'a long green bamboo pipe', strong: 'a round flask with violet brew', shoes: 'a pair of soft rose felt shoes', spare: 'three small darts side by side', song: 'two joined music notes in moon yellow' };
const text = { reed: 'A small green cricket with a rose scarf, arms at its sides, one eyebrow up.', fire: 'A clay fire bowl with one calm flame.', flame: 'A soft round amber glow that fades to nothing.', dart: 'A tiny dart, point up: a green ball of herbs in front, a cream shaft, two rose feathers.', cake: 'A round biscuit with three raisins.', 'cake-0': 'The empty outline of the same biscuit, pale blue.', flute: 'A short reed whistle with three holes.', sweet: 'A sugar sweet in the shape of a crescent moon.', stamp: 'A round moon-yellow seal with a blue crescent and a star.', 'stamp-0': 'An empty dashed circle, pale blue.', moon: 'A full moon with three faint spots and a soft halo.', badge: 'A plain moon-yellow paper disc.', 'badge-low': 'A plain amber paper disc.', cell: 'A plain white square with round corners.', ring: 'A thin glowing moon-yellow circle.', bead: 'A small moon-yellow dot.', puff: 'A small pale green puff of breath.', yawn: 'Three white round clouds growing to the upper right.', crack: 'Six short amber strokes round an empty middle.', left: 'A dark chevron to the left.', bars: 'Two dark upright bars.', lock: 'A pale blue padlock.', 'aim-0': 'A dark arrow straight up.', 'aim-1': 'A dark arrow to the upper right.', 'aim-2': 'A dark arrow to the upper left.', finger: 'A cream hand, index finger up, rose cuff.', bed: 'From above: a child with dark hair asleep on a large cream pillow, only the head.', quilt: 'The upper part of a green quilt with small stars and a cream hem.', dawn: 'Sunrise behind violet fir trees, a wide empty violet hill below.', room: 'A small room at dawn: violet wall, a wide window with a wooden sill, fir trees and morning light outside, a wooden bed frame below, empty.' };
['straight up', 'to the upper right', 'to the upper left'].forEach((v, i) => { text['moss-' + i] = `A child with a wide green mushroom-like hat, red coat and a basket with two mushrooms on the back, seen from behind, holds a bamboo pipe ${v}.`; }); for (const i of [1, 2]) text['walk-' + i] = `The same child from behind on tiptoe, ${i === 1 ? 'left' : 'right'} foot up, no pipe.`;
for (const k in beasts) for (const p in poses) text[k + p] = `${beasts[k][0].toUpperCase()}${beasts[k].slice(1)}, ${poses[p]}.`; for (const k in charms) text['charm-' + k] = `${charms[k][0].toUpperCase()}${charms[k].slice(1)}.`; for (let i = 0; i < 14; i++) text['pillow-' + i] = `A flat pillow seen from the side, ${['rose with pale dots', 'orange with green stripes', 'green with a cream leaf', 'red with a yellow star', 'ochre with brown stripes', 'green with cream dots', 'pale yellow with a violet star', 'light blue with dark ovals', 'lilac with dark dots', 'lime with a leaf', 'light blue with cream ovals', 'dark violet with a yellow star', 'red with cream stripes', 'pale yellow with orange dots'][i]}.`;
const woods = ['a slope with orange and rose mushrooms, blue-green floor', 'autumn leaves in heaps, blue floor', 'ferns, green-blue floor', 'a low wooden fence and tufts of wool, light violet-blue floor', 'thorny rose brambles, violet floor', 'big boughs hanging in from both sides, deep blue floor', 'mossy boulders, steel-blue floor', 'a little house with lit windows and a red roof at the upper left, lilac floor'];
for (let i = 0; i < 16; i++) text['wood-' + i] = `A clearing in a fir wood at night, tall picture: sky with a full moon and dark firs in the top sixth, below it one large empty rounded clearing (from 16 to 66 percent of the height, nearly full width), a dark empty hill in the lowest third. Rims: ${woods[i % 8]}.${i > 7 ? ' Colder: frost patches and a few snowflakes.' : ''} Nobody there.`;
const big = (n) => /^(wood|dawn|room)/.test(n), missing = Object.keys(PAINTINGS).filter((n) => !text[n]); if (missing.length) { console.log('no words for ' + missing); process.exit(1); }
const like = (n) => /^wood-[1-9]/.test(n) ? 'wood-0' : /-(yawn|sleep)$/.test(n) ? n.replace(/-\w+$/, '') : /^(moss-[12]|walk-)/.test(n) ? 'moss-0' : /^pillow-\d+$/.test(n) && n !== 'pillow-0' ? 'pillow-0' : n === 'cake-0' ? 'cake' : '';
writeFileSync(new URL('../art-tool/manifests/' + ID + '.json', here), JSON.stringify({ game: ID,
  style: 'A light box of cut paper: every thing is a few smooth sheets of matt coloured paper lying on each other, each with a soft shadow below and a thin light upper edge. Moonlit night in indigo (#11163a, #2f4289), moon yellow (#ffe9a8), cream, amber, rose, moss green. Round, calm, friendly. No outlines, no text, no letters, no logo, no border. Original design.',
  items: [...Object.keys(PAINTINGS).map((n) => ({ name: n, file: `assets/${n}.png`, size: PAINTINGS[n].slice(0, 2).map((v) => Math.round(v * (big(n) || n === 'quilt' ? 1 : 2.4))), prompt: text[n] + (big(n) ? '' : ' Only this one thing, nothing behind it.'), transparent: !big(n), ...(like(n) ? { ref: like(n), refUse: 'same' } : {}) })),
    { name: 'cover', file: 'cover.png', size: [1280, 720], transparent: false, prompt: 'Cut-paper light box, night wood with a full moon: a child in a mushroom hat, seen from behind, blows a bamboo pipe; round the clearing a deer, a bear and a raccoon dog wide awake, a sheep, an owl and a hedgehog already asleep in moonlit blue, a hare in the middle just yawning.' }] }, null, 1) + '\n');
console.log(Object.keys(PAINTINGS).length + ' pictures listed');
