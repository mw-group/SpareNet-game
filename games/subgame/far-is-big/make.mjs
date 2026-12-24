// `node make.mjs`: puts cover.png together out of the pictures of art.ts, and writes the list of pictures to be drawn later
// (art-tool/manifests/far-is-big.json) with the names and sizes art.ts uses.
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
import { deflateSync } from 'node:zlib';
registerHooks({ resolve: (name, at, next) => name.endsWith('/engine/api/paint') ? { url: 'data:text/javascript,export const paint=()=>0', shortCircuit: true } : next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const { PAINTINGS } = await import('./art.ts'), { Pix } = await import('./pix.ts'), here = new URL('.', import.meta.url), ID = 'far-is-big';

// ───────── the cover: a shot that left as a grain is a pot when it meets the pumpkin ─────────

const W = 1280, H = 720, cover = new Pix(320, 180);
const put = (name, x, y, k = 1) => { const [w, h, how] = PAINTINGS[name], p = new Pix(w, h); how(p); cover.lay(p, Math.round(x - w * k / 2), Math.round(y - h * k / 2), k); };
put('room-0-0', 160, 90); put('hero-0', 42, 128, 3); put('sling', 86, 126, 2);
for (const [n, x, y, k] of [['shot-0', 108, 120, 1], ['shot-1', 126, 112, 1], ['shot-2', 146, 102, 1.0], ['shot-3', 172, 90, 1]]) put(n, x, y, k); put('gourd-1', 256, 66, 3); put('shot-4', 212, 74, 2);
for (const [x, y, k] of [[232, 128, 2], [252, 140, 1], [214, 142, 1], [196, 126, 1], [270, 150, 2], [178, 146, 1], [292, 136, 1]]) put(k > 1 ? 'corn' : 'corn-2', x, y, k);
const px = cover.pixels(4).data, out = new Float32Array(W * H * 3); for (let i = 0; i < W * H; i++) for (let k = 0; k < 3; k++) out[i * 3 + k] = px[i * 4 + k];
function png(file) {
  const table = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ n >>> 1 : n >>> 1; return n >>> 0; }), crc = (b) => { let c = -1; for (const v of b) c = table[(c ^ v) & 255] ^ c >>> 8; return (c ^ -1) >>> 0; };
  const part = (t, d) => { const b = Buffer.concat([Buffer.from(t), d]), l = Buffer.alloc(4), e = Buffer.alloc(4); l.writeUInt32BE(d.length); e.writeUInt32BE(crc(b)); return Buffer.concat([l, b, e]); };
  const raw = Buffer.alloc(H * (W * 3 + 1)); for (let y = 0; y < H; y++) for (let x = 0; x < W * 3; x++) raw[y * (W * 3 + 1) + 1 + x] = Math.max(0, Math.min(255, Math.round(out[y * W * 3 + x])));
  const head = Buffer.alloc(13); head.writeUInt32BE(W); head.writeUInt32BE(H, 4); head.set([8, 2, 0, 0, 0], 8);
  writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), part('IHDR', head), part('IDAT', deflateSync(raw, { level: 9 })), part('IEND', Buffer.alloc(0))]));
}

png(new URL('cover.png', here));

// ───────── the list ─────────

const beasts = { rice: 'a cross little grain of rice, cream white, on two short legs', bean: 'a glossy tomato-red kidney bean on two legs, frowning', dash: 'an orange corn kernel with long thin legs and a blue headband, running', spud: 'a broad brown potato on short legs, sulky', glass: 'a round hand mirror on legs, silver rim, pale blue glass with a white glint, frowning', oil: 'a drop of violet oil on legs, glossy, dripping', twin: 'a peanut in its shell on legs, two faces above each other', gourd: 'a huge orange pumpkin on two small legs, two teeth, grim' };
const text = { sling: 'A wooden slingshot lying on its side, fork to the right, red band.', 'shot-0': 'One grain of white rice.', 'shot-1': 'One walnut.', 'shot-2': 'A red rubber ball with a cream stripe.', 'shot-3': 'A light blue enamel wash basin seen from above.', 'shot-4': 'An iron cooking pot with two wooden handles seen from above.', corn: 'One popped piece of popcorn.', 'corn-2': 'One smaller piece of popcorn.', heart: 'A red heart with a white glint.', 'heart-0': 'The same heart, empty and dark grey.', grain: 'One plump grain of rice, used as money.', stamp: 'A round red stamp with a cream cross in it.', 'stamp-0': 'An empty dashed circle.', ring: 'A dashed straw-yellow circle on the floor.', shadow: 'A soft flat dark oval.', swirl: 'A small cream puff of air, a spiral.', left: 'A dark arrow head to the left.', bars: 'Two dark upright bars: pause.', finger: 'A white pointing hand with a red cuff.', tick: 'A green tick.', cross: 'A pale grey cross.',
  'tool-big': 'A tiny and a big grain of rice with a yellow arrow between.', 'tool-shoes': 'A red running shoe.', 'tool-bounce': 'A yellow zigzag between two boards, a red ball at its end.', 'tool-fast': 'An orange ball with three blue speed lines.', night: 'Night over fields: deep teal sky with stars, a very large pale yellow moon on the right, dark hills, a wheat field in front. Nothing in the foreground.', house: 'A tall wooden granary cut open from the front: a red roof and four empty floors one above the other, from the bottom teal, wine red, blue, olive.', 'door-open': 'A wooden door, light brown.', 'door-shut': 'The same door, grey, with a bar across.', 'door-stamp': 'The same door painted bright red.', 'ma-0': 'An old woman with grey hair in a bun, violet cardigan, cream apron, a wooden ladle in her hand, unimpressed.', 'ma-1': 'The same old woman, laughing.' };
for (const k in beasts) for (const f of [0, 1, 2]) text[`${k}-${f}`] = `${beasts[k][0].toUpperCase()}${beasts[k].slice(1)}; ${['standing', 'left foot up', 'right foot up'][f]}.`;
for (const f of [0, 1, 2]) for (const b of ['', 'b']) text[`hero-${b}${f}`] = `A boy in a straw hat that is too big, red scarf, blue overalls, ${b ? 'seen from behind' : 'seen from the front'}; ${['standing', 'left foot up', 'right foot up'][f]}. Empty hands.`;
['empty', 'a third full of popcorn', 'two thirds full of popcorn', 'heaped with popcorn'].forEach((v, i) => { text['bowl-' + i] = `A red bowl, ${v}.`; }); ['teal', 'wine red', 'blue', 'olive'].forEach((v, f) => { for (const s of [0, 1]) text[`room-${f}-${s}`] = `The floor of an empty granary room straight from above, ${v} planks, two slanting bars of light from the upper right, a little straw in the corners, a dark wooden wall round it (112 units at the sides, 30 above and below).`; });
for (const [k, v] of [['none', 'a small cream dot'], ['wheat', 'an ear of wheat'], ['paper', 'a strip of pink paper'], ['bubble', 'a soap bubble'], ['wool', 'a small ball of red wool'], ['rail', 'a short piece of railway track'], ['bone', 'a fishbone']]) text['tail-' + k] = `${v[0].toUpperCase()}${v.slice(1)}, very small.`;
for (const n in PAINTINGS) if (n.startsWith('block-')) text[n] = `From above, filling the picture to its edges: ${n.includes('gap') ? 'a long bale of straw' : n.includes('bars') ? 'a stack of boards' : 'full grain sacks'}.`;
const full = (n) => /^(room|night|house|block)/.test(n), missing = Object.keys(PAINTINGS).filter((n) => !text[n]); if (missing.length) { console.log('no words for ' + missing); process.exit(1); }
const like = (n) => { const m = /^(rice|bean|dash|spud|glass|oil|twin|gourd)-[12]$/.exec(n); return m ? m[1] + '-0' : /^hero-./.test(n) && n !== 'hero-0' ? 'hero-0' : /^door-(shut|stamp)$/.test(n) ? 'door-open' : n === 'ma-1' ? 'ma-0' : /^bowl-[123]$/.test(n) ? 'bowl-0' : /^room-/.test(n) && n !== 'room-0-0' ? 'room-0-0' : ''; };
writeFileSync(new URL('../art-tool/manifests/' + ID + '.json', here), JSON.stringify({ game: ID,
  style: 'Pixel art with large square pixels (one pixel is four screen units), flat clear colours, a near-black outline (#0d1a1c) one pixel wide round every figure. An old granary at night: deep teal, straw yellow, tomato red, cream. Funny, a little grumpy, no blood. No text, no letters, no logo, no border. Original design.',
  items: [...Object.keys(PAINTINGS).map((n) => ({ name: n, file: `assets/${n}.png`, size: PAINTINGS[n].slice(0, 2).map((v) => v * 4), prompt: text[n] + (full(n) ? '' : ' Only this one thing, nothing behind it.'), transparent: !full(n), ...(like(n) ? { ref: like(n), refUse: 'same' } : {}) })),
    { name: 'cover', file: 'cover.png', size: [1280, 720], transparent: false, prompt: 'Pixel art in a dark teal granary: on the left a boy with a too large straw hat has shot his slingshot; the shot grows along its way from a grain of rice to a walnut, a ball, a basin and at last a huge iron pot that is about to hit a giant grim pumpkin on two small legs on the right. Popcorn lies about.' }] }, null, 1) + '\n');
console.log(Object.keys(PAINTINGS).length + ' pictures listed');
