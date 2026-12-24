// `node make.mjs`: paints cover.png out of the pictures of art.ts, and writes the list of pictures to be drawn later
// (art-tool/manifests/hearsay-atlas.json) with the names and sizes art.ts uses.
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
import { deflateSync } from 'node:zlib';
registerHooks({ resolve: (name, at, next) => name.endsWith('/engine/api/paint') ? { url: 'data:text/javascript,export const paint=()=>0', shortCircuit: true } : next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const { PAINTINGS } = await import('./art.ts'), { Sheet } = await import('./brush.ts'), here = new URL('.', import.meta.url), ID = 'hearsay-atlas';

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

put('cloth-0', -300, 0, { s: 1 }); put('cloth-0', 300, 0, { s: 1 });
put('title', -250, -10, { s: 1.02 });
// Marks on the isle and beside it, and the people who all say something else.
[['mill', -372, 92, -6], ['light', -180, 118, 5], ['well', -130, -30, -4], ['tea', -350, -62, 6]].forEach(([n, x, y, a]) => put('mark-' + n, x, y, { s: 1.05, a: a })); put('walker', -238, -150, { s: 1.5 });
[['boatman', 470, 210, 1.9, -6], ['tea', 250, 120, 1.5, 5], ['school', 500, -30, 1.55, 7], ['master', 300, -110, 1.6, -5], ['shepherd', 510, -250, 1.5, 4], ['post', 230, -280, 1.35, -4]].forEach(([n, x, y, s, a]) => put('who-' + n, x, y, { s: s, a: a })); put('doubt', 356, 292, { s: 1.5 }); put('mark-bridge', 100, 262, { s: 1.1, a: 12 });
png(new URL('cover.png', here));

// ───────── the list ─────────

const marks = { pier: 'a wooden pier on posts over blue water, cream patch', ferry: 'a small red sailing ferry, light blue patch', mill: 'a cream windmill with violet sails, yellow patch', orchard: 'one round green fruit tree with coral fruit, light green patch', well: 'a stone well with a violet roof and a golden bucket, salmon patch', kiln: 'a grey dome-shaped charcoal kiln with a glowing mouth and two puffs of smoke, lilac patch', bridge: 'an old round arched stone bridge over water, peach patch', light: 'a red and white lighthouse with yellow rays, cream patch', bell: 'a violet bell tower gate with a bronze bell, golden patch', inn: 'a small white inn with a blue roof and a red lantern, mint patch', tea: 'a white cup of tea with coral steam, pink patch', statue: 'a mossy stone figure with closed eyes, pale blue patch' };
const who = { boatman: 'an old ferryman, white beard, blue cap, mouth open', tea: 'a friendly tea seller, brown bun with a coral pin', shepherd: 'a shepherd with curly cream woolly hair, bushy brows', post: 'a postwoman with a coral cap and black bob', mender: 'a bridge mender, dark beard, yellow cap, a measuring stick behind the ear', school: 'a schoolboy with black hair and a small yellow cap, mouth open', keeper: 'a lighthouse keeper with round golden glasses, grey beard, green knitted cap', watch: 'a sleepy night watchman in a wide straw hat, one eye closed', master: 'a very old map maker, long white hair and beard, violet headband, kind smile' };
const things = { shoes: 'a pair of coral shoes with very thick cream soles', snack: 'an open brown paper bag with three steamed buns', glass: 'a violet and golden spyglass', boat: 'a tiny brown rowing boat with a yellow oar', pocket: 'a blue sewn-on pocket with a coral button', dyes: 'three small bowls with coral, mint and violet dye' };
const ground = { p: ['a meadow', 'five pale tufts of grass'], h: ['three orange hills', 'the outline of three hills'], w: ['three round trees', 'the outline of three round trees'], s: ['rows of waves', 'four pale wavy lines'] };
const rest = { title: 'A wooden embroidery hoop; in it a round green island with a river, orange hills and round trees in a blue sea, all in satin stitch, and one line of red running stitches that crosses the island.', bay: 'A wide embroidered sea bay seen from above: four coasts in the four corners (green, orange, teal, violet) and one round island with a small red house in the middle, a few tiny sailing boats.', knot: 'A small tied grey-blue cloth bundle with a question mark sewn on.', none: 'One small cream cross stitch.', walker: 'A small felt person in a coral coat and a yellow straw hat, seen from the front.', thread: 'One single coral stitch.', glint: 'A golden rounded square outline.', aim: 'A rounded square made of golden stitches.', coast: 'One straight row of tight cream back stitches from edge to edge.', edge: 'One straight row of tiny faint grey-blue stitches.', torn: 'A dark red round badge with a snapped thread.', right: 'A green round badge with a tick.', proven: 'A red round badge with a cross.', doubt: 'A yellow round badge with a question mark.', sure: 'A yellow round badge with a star.', spool: 'A wooden spool of coral thread.', bead: 'A shiny yellow bead.', 'bead-off': 'A thin empty ring.', 'seal-quick': 'A golden round felt badge with a sun.', 'seal-guess': 'A violet round felt badge with an open eye.', 'seal-whole': 'A mint round felt badge with a tick.', 'seal-none': 'A dashed empty circle.', hoop: 'An empty wooden embroidery hoop with dark blue cloth in it.', 'hoop-shut': 'The pale stitched outline of a hoop.', scrap: 'A square blue felt scrap with a running stitch along the rim.', pause: 'Two upright dark bars.', left: 'A dark chevron pointing left.', right2: 'A dark chevron pointing right.', needle: 'A long sewing needle, point to the left.', finger: 'A small cream felt hand with the index finger pointing up.' };
const text = { ...rest }; for (const k in marks) text['mark-' + k] = `A rounded square felt patch with ${marks[k]}, cut out of felt and sewn on.`; for (const k in who) text['who-' + k] = `Only the head of ${who[k]}, made of felt.`; for (const k in things) text['thing-' + k] = things[k][0].toUpperCase() + things[k].slice(1) + ', made of felt.';
for (const k in ground) { text[`land-${k}-1`] = `A square piece of map seen from above, filled from edge to edge with satin stitch: ${ground[k][0]}. Must continue on all sides.`; text[`land-${k}-0`] = `The same square, not filled: only ${ground[k][1]} in thin muted thread, nothing behind.`; }
for (let m = 0; m < 16; m++) { const to = ['north', 'east', 'south', 'west'].filter((_, i) => m & 1 << i).join(', ') || 'no side (a small pond)'; text[`river-${m}-1`] = `A square piece of map from above in satin stitch: meadow with a blue river, half as wide as the square, that leaves it in the middle of: ${to}.`; text[`river-${m}-0`] = `The same river as a dark blue band with pale stitches, no meadow, nothing behind.`; }
['dark blue', 'plum', 'pine green', 'dark grey violet'].forEach((c, i) => { text['cloth-' + i] = `Plain ${c} linen cloth filling the whole picture, fine weave, a little darker towards the corners, nothing on it.`; });
const big = (n) => /^(cloth|bay)/.test(n), solid = (n) => big(n) || /^(land|river).*-1$/.test(n), missing = Object.keys(PAINTINGS).filter((n) => !text[n]); if (missing.length) { console.log('no words for ' + missing); process.exit(1); }
writeFileSync(new URL('../art-tool/manifests/' + ID + '.json', here), JSON.stringify({ game: ID,
  style: 'Needlework photographed from straight above: bright cotton threads in satin and running stitch and soft wool felt with a small shadow, on dark blue linen. Colours coral, golden yellow, mint, sky blue, violet, cream. No text, no letters except question marks where named, no logo, no border. Original design.',
  items: [...Object.keys(PAINTINGS).map((n) => ({ name: n, file: `assets/${n}.png`, size: PAINTINGS[n].slice(0, 2).map((v) => Math.round(v * (big(n) || n === 'title' ? 1.4 : 2.4))), prompt: text[n] + (solid(n) ? '' : ' Only this one thing, nothing behind it.'), transparent: !solid(n), ...(/^cloth-[1-3]$/.test(n) ? { ref: 'cloth-0', refUse: 'same' } : /^river-(?!5-1)/.test(n) ? { ref: 'river-5-1', refUse: 'style' } : {}) })),
    { name: 'cover', file: 'cover.png', size: [1280, 720], transparent: false, prompt: 'On dark blue linen: on the left a big embroidery hoop with a stitched island, felt patches (mill, lighthouse, well, tea cup) and a small felt traveller on it; on the right six felt heads of islanders, all looking sure of themselves, one with a yellow question mark.' }] }, null, 1) + '\n');
console.log(Object.keys(PAINTINGS).length + ' pictures listed');
