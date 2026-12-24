// `node make.mjs`: paints cover.png out of the pictures of art.ts, and writes the list of pictures to be drawn later
// (art-tool/manifests/aim-below.json) with the names and sizes art.ts uses.
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
import { deflateSync } from 'node:zlib';
registerHooks({ resolve: (name, at, next) => name.endsWith('/engine/api/paint') ? { url: 'data:text/javascript,export const paint=()=>0', shortCircuit: true } : next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const { PAINTINGS } = await import('./art.ts'), { box, Sheet } = await import('./brush.ts'), here = new URL('.', import.meta.url), ID = 'aim-below';

// ───────── the cover ─────────

const W = 1280, H = 720, out = new Float32Array(W * H * 3), kept = {};
const painted = (name) => kept[name] ??= (() => { const [w, h, k, how] = PAINTINGS[name], s = new Sheet(w, h, k); how(s); return { w: w, h: h, p: s.pixels() }; })();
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

put('lake-clear', 0, 0);
for (const [x, y] of [[-406, 176], [-246, 176], [288, 176]]) put('window', x, y, { s: 1.1 });
for (const [x, y, s, n, lit] of [[330, -150, 2.6, 0, 1], [120, -250, 1.7, 2, 1], [520, -40, 1.6, 4, 0], [-470, -230, 1.8, 1, 0]]) { put('post', x, y - 150 * s, { s: s, alpha: 0.6 }); if (lit) { put('glow', x, y, { s: s * 0.95, alpha: 0.75 }); put('clear', x, y, { s: s, alpha: 0.9 }); } put((lit ? 'lit-' : 'lamp-') + n, x, y, { s: s }); }
// Where the lamp seemed to be.
put('lamp-0', 330, 40, { s: 2.6, alpha: 0.28 });
const S = 2.1, bx = -210, by = 178;
put('girl', bx - 27 * S, by + 15 * S, { s: S }); put('boat', bx, by, { s: S }); put('arm', bx + 4 * S, by + 5 * S, { s: S, a: -20 });
// The pole: straight, but broken where it enters.
{ const s = new Sheet(420, 20, 2); s.fill(box(0, 0, 400, 9, 4), '#a9805a', { rim: 0.4 }); s.pencil(box(0, 0, 400, 9, 4), '#39414f', 1.6, { closed: true, alpha: 0.8 }); kept.long = { w: 420, h: 20, p: s.pixels() }; put('long', bx + 236, 11, { s: 0.95, a: -30.7 }); }
put('flame', bx + 70 + 332, 110 - 198, { s: 1.5, a: 237 });
png(new URL('cover.png', here));

// ───────── the list ─────────

const lamps = ['a square lantern with a little hipped roof', 'a round onion-shaped lantern', 'a tall lantern of coloured glass panes', 'a pear-shaped lantern with wire rings', 'a barrel-shaped lantern', 'a small lantern like a bell', 'a six-sided lantern with a pointed cap'];
const waters = { clear: 'grey-green clear water in the early spring dusk, violet hills, peach sky', sugar: 'amber water like warm sugar syrup, peach sky', moon: 'silver-blue water at night with a full moon in a deep blue sky', hollow: 'pale pink water that grows plum-coloured below, violet dusk' };
const flags = { fish: 'a fish', pod: 'a pea pod', moon: 'a crescent moon', glove: 'a mitten', boat: 'a folded paper boat', pot: 'a teapot' };
const text = {
  boat: 'An old wooden rowing boat seen exactly from the side, bow to the right, an old man with a flat blue cap, white moustache and dark blue jacket sitting at the back holding one long oar; the front half of the boat is empty.',
  girl: 'A thirteen-year-old girl standing, seen from the side, looking to the right, long black plait, coral red coat, cream scarf, stubborn small smile, WITHOUT her right arm, cut off cleanly below the coat.',
  arm: 'One stretched arm in a coral red sleeve with a small closed hand, lying level, shoulder at the left, hand at the right.',
  tip: 'The burnt-out blunt wooden end of a pole with a cord wound round it, pointing down.', flame: 'A small torch flame wound round the end of a pole, pointing upward, soft and warm.',
  glow: 'A soft round warm yellow glow, watercolour bleeding outward, fading to nothing.', halo: 'A small soft pale yellow glow, fading to nothing.', clear: 'A soft pale yellow disc of clear lit water with very soft edges.',
  post: 'One thin dark upright iron post, dissolving toward the bottom.', window: 'One small window of a cottage, lit from inside, warm yellow, wooden cross bars.', neighbour: 'Head and shoulders of a friendly neighbour with brown hair looking straight out.',
  glint: 'One thin level streak of light on water, cream, pointed at both ends.', fish: 'The dark soft shadow of one fish swimming to the right, seen from the side.', bubble: 'One small air bubble.', arrow: 'One simple cream chevron pointing right.', cross: 'One small coral red cross drawn with a crayon.', mark: 'One small cream plus sign drawn with a crayon.',
  medal: 'One round scalloped golden badge with a small burning match lying slantwise in the middle.', blank: 'The empty pencil outline of a round badge, grey, not coloured in.', drop: 'One drop of golden lamp oil.', polebit: 'One short upright wooden stick with a small orange flame at the top.',
  lead: 'A lead weight hanging on a fishing line.', spare: 'Three wooden torches tied together in a bundle.', bigflame: 'One big round torch flame.', pause: 'Two upright dark bars, a pause sign.', again: 'One round arrow turning clockwise.', back: 'One dark chevron pointing left.', drain: 'A basin with a little water and an arrow pointing down into it.', lock: 'One small closed padlock.',
  board: 'One wide wooden sign board on two posts, empty, nothing written on it.', map: 'A hand-drawn map on old paper: one river running in three long bends from the upper left to the lower middle, little trees, soft meadows, the right third calm and empty; no names.',
};
for (let i = 0; i < 7; i++) { text['lamp-' + i] = `Unlit, ${lamps[i]}, dark blue-grey iron, seen under water, straight from the front, hanging ring at the top.`; text['lit-' + i] = `Exactly the same lantern, but burning: ${lamps[i]}, warm golden light in the glass, brown iron.`; }
for (const w in waters) { text['lake-' + w] = `A lake cut open seen exactly from the side: the upper third is sky, low hills, bare birches and seven small cottages with dark windows on the far shore; the water line runs perfectly level at 230 of 720 from the top as one clear thin pale line; below it ${waters[w]}, getting darker downward, calm and empty, at the very bottom mud with pebbles and a few water plants. No people, no boat, no lamps.`; text['spot-' + w] = `One small lake seen from above on a map, a rounded pebble shape, ${waters[w].split(',')[0].replace(/ in the.*| at night.*/, '')}.`; }
for (const f in flags) text['flag-' + f] = `One small cloth flag blowing to the right, on it one simple cream sign: ${flags[f]}.`;
const big = (n) => n.startsWith('lake-') || n === 'map', missing = Object.keys(PAINTINGS).filter((n) => !text[n]);
if (missing.length) { console.log('no words for ' + missing); process.exit(1); }
writeFileSync(new URL('../art-tool/manifests/' + ID + '.json', here), JSON.stringify({ game: ID,
  style: 'Picture-book illustration, loose dark blue-grey pencil outline and transparent watercolour on rough paper, visible paper grain, early spring dusk, palette of grey-green, dusty violet, peach, warm lamp yellow, coral red and wood brown. No text, no letters, no logo, no border. Original design, not resembling any existing character or brand.',
  items: [...Object.keys(PAINTINGS).map((n) => ({ name: n, file: `assets/${n}.png`, size: PAINTINGS[n].slice(0, 2).map((v) => Math.round(v * (big(n) ? 1 : 2))), prompt: text[n] + (big(n) ? '' : ' Only this one thing, nothing behind it.'), transparent: !big(n), ...(n.startsWith('lit-') ? { ref: n.replace('lit', 'lamp'), refUse: 'same' } : n.startsWith('lake-') && n !== 'lake-clear' ? { ref: 'lake-clear', refUse: 'same' } : {}) })),
    { name: 'cover', file: 'cover.png', size: [1280, 720], transparent: false, prompt: 'A lake cut open seen from the side at dusk: an old man with a flat cap rows a wooden boat, a girl in a coral red coat stands at the bow and has just thrown a long pole with a burning tip steeply down into the water; deep below one big old lantern burns and lights the water around it golden, a little above it the pale ghost of the same lantern where it only seems to be; small cottages with lit windows on the far shore.' }] }, null, 1) + '\n');
console.log(Object.keys(PAINTINGS).length + ' pictures listed');
