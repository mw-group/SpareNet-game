// `node make.mjs`: paints cover.png out of the pictures of art.ts, and writes the list of pictures to be drawn later
// (art-tool/manifests/knew-it.json) with the names and sizes art.ts uses.
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
import { deflateSync } from 'node:zlib';
registerHooks({ resolve: (name, at, next) => name.endsWith('/engine/api/paint') ? { url: 'data:text/javascript,export const paint=()=>0', shortCircuit: true } : next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const { PAINTINGS } = await import('./art.ts'), { Sheet } = await import('./brush.ts'), here = new URL('.', import.meta.url), ID = 'knew-it';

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

put('room', 0, -330, { s: 1.8 });
for (const [n, x] of [['f5-glad', -480], ['f3-sour', -262], ['f9-calm', 262], ['f13-glad', 480]]) put(n, x, 128, { s: 1.05 });
put('f0-glad', 0, 156, { s: 1.35 });
// The table edge hides where the people end.
for (let y = 406; y < H; y++) for (let x = 0; x < W; x++) { const o = (y * W + x) * 3, l = y < 412; out[o] = l ? 31 : 255; out[o + 1] = l ? 47 : 93; out[o + 2] = l ? 143 : 82; }
for (let i = -3; i <= 3; i++) for (let j = 0; j < 2; j++) put((i + j) % 2 ? 'cell-b' : 'cell', i * 150, -132 - j * 150, { s: 1.5 });
put('boom', 0, -132, { s: 1.5 }); put('they', 0, -132, { s: 1.35 }); put('you', -150, -132, { s: 1.35 }); put('you', -300, -282, { s: 1.35 }); put('you', 150, -282, { s: 1.35 }); put('they', 300, -132, { s: 1.35 }); put('they', -450, -132, { s: 1.35 }); put('mine', 170, -60, { s: 1.5, a: -14 }); put('finger', -84, -262, { s: 1.35 });
png(new URL('cover.png', here));

// ───────── the list ─────────

const people = ['a round-faced boy with a blue bowl cut, yellow shirt', 'an old man, bald, big nose, a thin pointed pale blue beard, coral shirt', 'a young apprentice with a small coral topknot, blue shirt with yellow dots', 'a woman with a blue hair bun and round coral glasses, coral shirt', 'a slim tailor with side-parted blue hair and a curled moustache, pale blue shirt', 'a ferryman with a wide yellow straw hat and a full pale beard', 'a girl with two coral pigtails, yellow shirt with blue dots', 'a long-faced old storyteller with blue hair and a pointed beard, blue robe', 'a broad young man with spiky blue hair, coral shirt', 'a night watchman with a blue peaked cap and a moustache', 'a stout cook with a high white hat and a white coat', 'a puppeteer with very long blue hair and stern brows, coral shirt with blue dots', 'the same twin girl with pigtails in a coral shirt with blue dots', 'a conjurer with a blue top hat, coral hair and a curled moustache', 'the lady of the house with wavy blue hair in a low bun, yellow earrings, blue dress with coral dots'];
const passing = (f) => ['a stranger with a ' + (f.w > 64 ? 'broad' : 'narrow') + ' face', ['bowl cut', 'hair bun', 'pigtails', 'bald with side hair', 'wavy hair and low bun', 'long straight hair', 'side parting', 'curls', 'spikes', 'topknot'][f.hair] + ' in ' + ({ '#2a48c8': 'cobalt', '#ff5d52': 'coral', '#ffd12e': 'yellow', '#c5d0f4': 'pale blue' })[f.tint], f.hat ? ['a straw hat', 'a peaked cap', 'a cook hat', 'a top hat', 'a dotted headscarf'][f.hat - 1] : '', f.beard ? ['a pointed beard', 'a full beard', 'a curled moustache'][f.beard - 1] : '', f.glass ? 'round glasses' : '', f.ring ? 'earrings' : ''].filter(Boolean).join(', ');
const text = { room: 'A tea house room, tall picture: the upper 31 percent is a yellow wall with a fine coral dot screen and five small paper notes on the left, below it a plain coral table top seen from above, hardly any wood grain. Nobody there.', hall: 'The same room with a pale blue wall and a window with a coral sun on the left.', page: 'A sheet of squared school paper, a yellow band across the top, coral halftone dots at the bottom.', cloth: 'A cobalt tablecloth with small white and yellow dots, filling the whole tall picture.', you: 'A round biscuit with three holes, yellow with coral dots, blue outline.', they: 'A square cobalt biscuit with round corners and four white holes.', cell: 'A white square of a game board, thin blue pen outline.', 'cell-b': 'The same square with a fine blue dot screen.', gone: 'A square rubbed out: only blue halftone dots.', pick: 'A thick coral square ring with round corners, empty inside.', slip: 'A small yellow slip of paper face down, one corner folded.', mine: 'The same slip face up in pink with a coral tick.', cross: 'A coral pen cross.', boom: 'A yellow twelve-pointed burst with a coral dot screen in the middle.', more: 'Three small paper slips, yellow and pink.', rubber: 'A coral and pale blue rubber with crumbs.', ask: 'A yellow speech bubble with a question mark.', bun: 'A white steamed tea cake with a coral spot.', book: 'A cobalt ring notebook with a yellow label.', left: 'A blue arrowhead to the left.', bars: 'Two upright blue strokes, a pause sign.', lock: 'A pale blue padlock.', tick: 'A coral tick.', dot: 'A blue dot.', 'pip-you': 'An empty round token, white with blue outline.', 'pip-they': 'An empty square token, white with blue outline.', finger: 'A white hand with one finger up, coral cuff.', pencil: 'A yellow pencil, point down.', 'set-0': 'A round cobalt vase with coral and yellow flowers.', 'set-1': 'A small table lamp with a coral shade and yellow dotted light.', 'set-2': 'A yellow biscuit tin with coral dots and a blue lid.', 'set-3': 'A small coral clay cat, lying, a tea ornament.' };
const { faceOf } = await import('./art.ts'); for (const n of Object.keys(PAINTINGS)) { const m = /^f([0-9]+)-([a-z]+)$/.exec(n); if (m) text[n] = m[2] === 'calm' ? `Head and shoulders of ${+m[1] < 100 ? people[+m[1]] : passing(faceOf(+m[1]))}, from the front, friendly and unreadable.` : m[2] === 'glad' ? 'The same person laughing with delight, eyes shut.' : 'The same person caught out, eyes squeezed shut, one drop of sweat.'; }
const big = (n) => /^(room|hall|page|cloth)$/.test(n), missing = Object.keys(PAINTINGS).filter((n) => !text[n]); if (missing.length) { console.log('no words for ' + missing); process.exit(1); }
const like = (n) => /^f[0-9]+-(glad|sour)$/.test(n) ? n.replace(/-.*/, '-calm') : /^f[0-9]/.test(n) && n !== 'f0-calm' ? 'f0-calm' : n === 'cell-b' ? 'cell' : n === 'mine' ? 'slip' : n === 'hall' ? 'room' : '';
writeFileSync(new URL('../art-tool/manifests/' + ID + '.json', here), JSON.stringify({ game: ID,
  style: 'A cheap two-drum print (risograph): three inks only, cobalt (#2a48c8), coral (#ff5d52) and yellow (#ffd12e) on cool white paper (#f3f6f2), pale tints made of round halftone dots, colours a little beside the dark blue pen outline (#1f2f8f), slightly uneven hand-drawn lines. No gradients, no soft shadows, no text, no letters, no logo, no border. Original design.',
  items: [...Object.keys(PAINTINGS).map((n) => ({ name: n, file: `assets/${n}.png`, size: PAINTINGS[n].slice(0, 2).map((v) => Math.round(v * (big(n) ? 1 : 2.4))), prompt: text[n] + (big(n) ? '' : ' Only this one thing, nothing behind it.'), transparent: !big(n), ...(like(n) ? { ref: like(n), refUse: 'same' } : {}) })),
    { name: 'cover', file: 'cover.png', size: [1280, 720], transparent: false, prompt: 'Print in cobalt, coral and yellow: five tea house people behind a coral table, the boy in the middle laughs out loud with delight; on the white board in front of him a round biscuit has just turned into a square blue one inside a yellow burst, a pink slip of paper with a tick beside it.' }] }, null, 1) + '\n');
console.log(Object.keys(PAINTINGS).length + ' pictures listed');
