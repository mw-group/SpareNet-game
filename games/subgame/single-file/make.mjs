// `node make.mjs`: paints cover.png out of the pictures of art.ts, and writes the list of pictures to be drawn later
// (art-tool/manifests/single-file.json) with the names and sizes art.ts uses.
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
import { deflateSync } from 'node:zlib';
registerHooks({ resolve: (name, at, next) => name.endsWith('/engine/api/paint') ? { url: 'data:text/javascript,export const paint=()=>0', shortCircuit: true } : next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const { PAINTINGS } = await import('./art.ts'), { Sheet } = await import('./brush.ts'), here = new URL('.', import.meta.url), ID = 'single-file';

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

const road = (x) => -128 + x * 0.112;
put('land-foot', 0, -20, { s: 1.12 });
// Ours and theirs in one line, the front large.
[['mist', -566, 1.2], ['herb', -384, 1.4], ['stone', -186, 1.5], ['lamp', 10, 1.7], ['mud', 226, 1.7], ['carrier', 484, 1.9]].forEach(([n, x, s]) => { put(['mist', 'stone', 'mud'].includes(n) ? 'theirs' : 'ours', x, road(x) - 20, { s: s * 1.05 }); put(n, x, road(x) - 20 + 72 * s, { s: s }); });
put('front', 484, 236, { s: 1.7 });
png(new URL('cover.png', here));

// ───────── the list ─────────

const text = {
  carrier: 'A cheerful porter in a persimmon orange tunic with a cream sash, black hair, cream headband, a wooden carrying pole level across both shoulders with a small basket hanging at each end.', lamp: 'A small girl in a warm yellow dress, dark brown hair in two buns tied with orange pompoms, holding a stick with a small glowing paper lantern in front of her, a sage green bundle on her back.', herb: 'A small smiling old woman, grey hair in a big bun with an orange hairpin, plum robe, lilac shawl, holding an ochre medicine gourd, a bundle on her back.', archer: 'A stern small archer in a pointed green hood and green tunic, a strand of blond hair, a wooden bow behind the shoulder, a quiver on the back.', umbrella: 'A polite man in a long blue-grey robe with a yellow sash, half-closed eyes, a sly smile, holding a big red oil-paper umbrella over himself, a brown bundle on his back.', drum: 'A boy with a topknot and a blue jacket, mouth open in a shout, a red drum in front of his belly and two sticks, a yellow bundle on his back.', monkey: 'A cheeky brown monkey standing upright with a red scarf, one arm raised, a long curled tail, a small blue bundle on the back.', wall: 'A very broad calm man with a dark beard and folded arms, wearing a grey vest that looks like a brick wall.',
  stone: 'A grumpy round grey boulder with moss on top and a small unhappy face.', tit: 'A round blue-grey bird with a cream belly, dark tuft and cream cheek, one beady eye, looking to the right.', vine: 'A cross old spirit whose hair and feet are green vines with small leaves, pale green face, moss dress.', mist: 'A pale blue-white ghost child made of mist with a curl on top, small round open mouth.', mud: 'A heavy brown ox half covered in mud, cream horns, angry brows, looking to the right.', fish: 'A round red-brown wooden temple-block creature with fish scales cut into it, a wide slit of a mouth, a stubby ochre handle for a tail, two short legs.', shade: 'A dark violet shadow in a wide straw hat, only two pale eyes to be seen.', snow: 'A calm lady with long ice-blue hair, white robe with snowflakes, a small crown of ice, eyes closed.', snake: 'A teal snake with two heads looking in opposite directions, coiled below, small yellow diamonds on the coil.', echo: 'A turquoise chime stone with an angry shouting face hanging in a wooden frame.', gate: 'A strict pale gatekeeper child in a grey-blue robe and black cap standing between two small red gate doors with golden studs.',
  pine: 'A huge old pine spirit: thick brown trunk with an angry face, roots for feet, flat green cushions of needles for a crown.', badger: 'A very big raccoon dog sitting upright in a straw hat, three eyes (the third in the forehead), big cream belly, a sake flask in the paw.', lord: 'A huge mountain that is a person: grey-blue mountain body with a snow cap for hair, long white beard, bushy white brows, small fir trees on the shoulders, tired kind eyes.',
  map: 'One high mountain seen from the front at dawn, green at the foot, violet stone above, snow on top with a small red shrine gate, one pale zigzag path from the lower left to below the snow, fifteen even stretches, no numbers.', shadow: 'One soft flat oval shadow.', ours: 'One flat warm yellow oval of light on the ground with an orange ring.', theirs: 'One flat blue-grey oval on the ground with a dark blue ring.', place: 'One dashed cream oval ring lying on the ground.', front: 'One tiny glowing paper lantern.',
  bad: 'One empty persimmon speech bubble with a point below.', good: 'One empty green speech bubble with a point below.', none: 'One empty grey speech bubble with a point below.', hp: 'One small empty cream pill-shaped badge.', 'hp-cool': 'One small empty pale blue pill-shaped badge.', twice: 'One small red drum seen from above with two sticks.', tired: 'One round pale lilac badge with a letter-like zigzag that means sleep.', away: 'One bent yellow arrow turning back to the left.', arc: 'One small cream dot.', poof: 'One small cream cloud of dust.', bump: 'One pale yellow eight-pointed star.', coin: 'One round golden coin with a square hole.', pole: 'One plain upright wooden flagpole.', 'pole-gold': 'One upright golden flagpole with a ball on top.',
  lock: 'One small closed grey padlock.', stop: 'One flat round pale yellow stepping stone.', 'stop-shut': 'One flat round grey stepping stone.', 'stop-big': 'One larger flat round orange stepping stone.', pause: 'Two upright dark bars.', undo: 'One dark arrow bent back to the left.', left: 'One dark chevron pointing left.', finger: 'One small hand with the index finger pointing up.', torii: 'One big red shrine gate with a dark curved top beam and a small golden plate.', lantern: 'One big stone lantern, dark inside.', 'lantern-lit': 'Exactly the same stone lantern with a warm flame burning inside.',
  'f-pass': 'One small persimmon flag blowing to the right.', 'f-whole': 'One small green flag blowing to the right.', 'f-others': 'One small blue flag blowing to the right.', 'f-fewer': 'One small copper brown flag blowing to the right.', 'f-none': 'One small colourless grey flag.',
};
const lands = { foot: 'green hills on a bright morning, mint sky turning to cream', mist: 'grey-blue hills with bands of morning mist', high: 'violet mountains with snow caps at sunset, orange sun', night: 'deep blue night with stars and snowy tops' };
for (const n in lands) text['land-' + n] = `A mountain landscape seen from the side, ${lands[n]}: far mountains, near hills, a row of small round and pointed trees, in front ONE narrow bare path running straight across the whole picture and rising gently from the left (244 of 360 below the top... at 63 percent of the height) to the right (at 54 percent of the height), one tenth of a slope, below it plain layered earth. Nobody on the path.`.replace('(244 of 360 below the top... at 63 percent of the height)', '(at 72 percent of the height)');
const big = (n) => n.startsWith('land-') || n === 'map', missing = Object.keys(PAINTINGS).filter((n) => !text[n]);
if (missing.length) { console.log('no words for ' + missing); process.exit(1); }
const people = Object.keys(text).slice(0, 22);
writeFileSync(new URL('../art-tool/manifests/' + ID + '.json', here), JSON.stringify({ game: ID,
  style: 'Flat cartoon sticker: one thick even dark plum outline (#33263a), flat colours with one darker cel shade at the lower right, no texture, big round heads and short legs, palette of cream, warm yellow, persimmon, grey-blue, leaf green and plum. No text, no letters, no logo, no border. Original design, not resembling any existing character or brand.',
  items: [...Object.keys(PAINTINGS).map((n) => ({ name: n, file: `assets/${n}.png`, size: PAINTINGS[n].slice(0, 2).map((v) => Math.round(v * (big(n) ? 1 : 2.4))), prompt: text[n] + (people.includes(n) ? ' Whole figure, standing, turned three quarters to the right, feet on the lower fifth of the picture.' : '') + (big(n) ? '' : ' Only this one thing, nothing behind it.'), transparent: !big(n), ...(n === 'lantern-lit' ? { ref: 'lantern', refUse: 'same' } : big(n) && n !== 'land-foot' && n !== 'map' ? { ref: 'land-foot', refUse: 'same' } : {}) })),
    { name: 'cover', file: 'cover.png', size: [1280, 720], transparent: false, prompt: 'One narrow mountain path rising to the right on a bright morning, and on it people and monsters waiting in one single line: in front a porter with a carrying pole in orange, behind him a grumpy mud ox, a girl in yellow with a lantern, a sulking boulder, an old woman with a gourd, a small mist ghost. Everybody looks a little annoyed at whoever stands behind.' }] }, null, 1) + '\n');
console.log(Object.keys(PAINTINGS).length + ' pictures listed');
