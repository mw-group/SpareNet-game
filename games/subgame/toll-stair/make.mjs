// `node make.mjs`: paints cover.png out of the pictures of art.ts, and writes the list of pictures to be drawn later
// (art-tool/manifests/toll-stair.json) with the names and sizes art.ts uses.
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
import { deflateSync } from 'node:zlib';
registerHooks({ resolve: (name, at, next) => name.endsWith('/engine/api/paint') ? { url: 'data:text/javascript,export const paint=()=>0', shortCircuit: true } : next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const { PAINTINGS } = await import('./art.ts'), { Sheet } = await import('./brush.ts'), here = new URL('.', import.meta.url), ID = 'toll-stair';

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

put('wall-3', -320, 0, { s: 1.0 }); put('wall-0', 330, 0, { s: 1.0 });
// The door in the middle, what is left on both sides: small things on the left, one heavy thing on the right.
put('door', 0, 0, { s: 1.62 }); put('slot', 0, -128, { s: 1.6 });
{ const q = new Sheet(200, 240, 2), a = q.area([[-92, -112], [92, -114], [94, 112], [-91, 113]]); q.lay(a, '#20243a'); q.lay(q.area([[-84, -104], [84, -106], [86, 104], [-83, 105]]), '#ffdf97'); kept.sheet = { w: 200, h: 240, p: q.pixels() }; }
put('sheet', 0, -120, { s: 0.92, a: -4 }); put('hammer', 0, -112, { s: 1.12, a: -4 });
put('foe-you', -450, -60, { s: 1.45 }); put('foe-sill', 450, -70, { s: 1.4 });
[['punch', -270, 250, 12], ['ember', -500, 270, -8], ['arms', 270, 255, -10], ['shade', 500, 265, 9]].forEach(([n, x, y, a]) => { put('sheet', x, y, { s: 0.75, a: a }); put(n, x, y, { s: 0.95, a: a }); });
png(new URL('cover.png', here));

// ───────── the list ─────────

const foes = { sill: 'A stern hooded doorkeeper sitting on a wooden door sill, red cap, broom in the hand.', ring: 'An iron door ring with an angry face on its plate.', stool: 'A knife grinder\'s stool with a grindstone on top, two eyes under the seat, sparks.', crane: 'A proud folded paper crane.', letterbox: 'An angry red tin letterbox on a post with a letter in its mouth, thick tin.', counter: 'A pawnshop counter with tired eyes behind its bars.', slipper: 'One cross slipper standing upright.', pole: 'A clothes-drying pole with a red cloth that has a face and an arm.', boiler: 'An old boiler with a barred red mouth and a chimney.', twin: 'One half of a pair of folding doors with one eye.', clock: 'An alarm clock with two red bells and wide eyes.', umbrella: 'A closed umbrella with a sulking face.', mill: 'A stone hand mill with heavy lids.', abacus: 'A big abacus on feet, two beads are its eyes.', chair: 'An old cane chair with red eyes in the back and a red cushion.', drum: 'A stone drum seat with an angry face.', lamp: 'A night lamp on a stand with a calm white flame that has a face.', hall: 'A tall corridor clock with a face for a dial and a swinging red pendulum.', you: 'A quiet hooded child with a red scarf, plain pale face, one hand held out.' };
const things = { punch: 'A fist pushing to the right.', sweep: 'A wide arc of a sweeping kick.', tap: 'Three dots, each with tiny rays.', hammer: 'A heavy hammer, three red drops of sweat.', arms: 'Two crossed forearms.', gate: 'A small spiked iron gate.', breath: 'Three curls of breath.', borrow: 'A curved arrow turning back from a red ball.', ash: 'A little box with ash flying out.', ember: 'A small steady flame.', hook: 'A barbed hook.', horn: 'A curved horn with sound marks.', shade: 'A tall hat that throws a red shadow.', sleeve: 'A long flowing sleeve.', echo: 'A fist with two echo lines behind.', crack: 'A dark shell with a red crack.', curl: 'A tight spiral.', tea: 'A cup of cold tea.', rain: 'Many short drops of rain.', sulk: 'A red sulking face.' };
const finds = { hit: 'An unwound old alarm clock.', guard: 'A plain old key.', mend: 'A tiny open box with a milk tooth.', less: 'Half a red crayon.', slow: 'An unfinished postcard.' };
const rest = { door: 'A red door seen from the front, two upper and two lower panels, a pair of patient eyes in the middle, a wide letter slot area left empty below the eyes.', slot: 'A warm glowing empty rectangular opening with a dark frame.', mark: 'A round red ink stamp, empty inside.', spot: 'A round pale empty place with a dashed rim.', beat: 'An empty cream speech bubble, point at the lower left.', 'beat-hard': 'The same speech bubble in red.', star: 'A red burst star.', 'g-hit': 'A small red eight-pointed star.', 'g-all': 'Three tiny red stars.', 'g-block': 'A small dark shield.', 'g-heal': 'A small green cross.', 'g-less': 'A dark arrow pointing down.', 'g-burn': 'A tiny flame.', 'g-horn': 'A small red multiplication cross.', shell: 'A small ribbed sea shell.', bell: 'A small golden bell.', step: 'One red stair tread seen from the front.', 'step-none': 'The dashed outline of the same tread.', pause: 'Two upright dark bars.', left: 'A dark chevron pointing left.', arrow: 'A thick red arrow to the right.', finger: 'A small hand with the index finger pointing up.', hall: 'Looking straight down a square stairwell: ten square floors one inside the other, each a different colour from pale yellow through orange, green and blue to dark night with a few stars, small red doors here and there.' };
const walls = ['pale yellow paper with dots', 'orange paper with small lozenges', 'pale green paper with crosses', 'grey-blue paper with waves', 'deep blue paper with diamonds', 'dark violet night without paper, a few tiny stars'];
const text = { ...rest }; for (const k in foes) text['foe-' + k] = foes[k] + ' Whole figure from the front, feet near the lower edge, a thin cream rim all round.'; for (const k in things) text[k] = things[k]; for (const k in finds) text['find-' + k] = finds[k];
walls.forEach((w, i) => { text['wall-' + i] = `A stair landing seen from the front, tall picture: wall with ${w}, a small window at the upper left whose light grows less from floor to floor (this is floor ${i + 1} of 6), stairs coming down on the right, plank floor from 49 to 56 percent of the height, everything below 56 percent one calm flat dark ink panel. Nobody there, no door.`; });
const big = (n) => n === 'hall' || n.startsWith('wall-'), missing = Object.keys(PAINTINGS).filter((n) => !text[n]); if (missing.length) { console.log('no words for ' + missing); process.exit(1); }
writeFileSync(new URL('../art-tool/manifests/' + ID + '.json', here), JSON.stringify({ game: ID,
  style: 'Hand-printed linocut in few flat inks: dark ink blue (#20243a), cream paper (#f3e6c8), brick red (#dc4a2c), plus one tint for the wall. Bold shapes, visible gouge strokes, slightly uneven edges, no gradients, no text, no letters, no logo, no border. Original design.',
  items: [...Object.keys(PAINTINGS).map((n) => ({ name: n, file: `assets/${n}.png`, size: PAINTINGS[n].slice(0, 2).map((v) => Math.round(v * (big(n) ? 1 : 2.4))), prompt: text[n] + (big(n) ? '' : ' Only this one thing, nothing behind it.'), transparent: !big(n), ...(/^wall-[1-5]$/.test(n) ? { ref: 'wall-0', refUse: 'same' } : n === 'beat-hard' ? { ref: 'beat', refUse: 'same' } : n === 'step-none' ? { ref: 'step', refUse: 'same' } : {}) })),
    { name: 'cover', file: 'cover.png', size: [1280, 720], transparent: false, prompt: 'A red door with a pair of patient eyes in the middle of a stair landing, a hand pushes a card with a hammer on it into its warm slot; a hooded child with a red scarf on the left, a stern doorkeeper with a red cap on the right, small cards with a fist, a flame and crossed arms in the air. Linocut in ink blue, cream and brick red.' }] }, null, 1) + '\n');
console.log(Object.keys(PAINTINGS).length + ' pictures listed');
