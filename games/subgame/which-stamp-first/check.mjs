// Proves the whole book: node --experimental-strip-types check.mjs
// Every sample is stamped by its way and compared with the picture of the prompt's table (pictures.json); all ways to a picture are searched; codes go there and back.
import { readFileSync } from 'node:fs';
import { fits, fromCode, off, picture, SHAPES, toCode, ways } from './rules.ts';
import { LIFTS, ONLY, SAMPLES } from './levels.ts';
const pics = JSON.parse(readFileSync(new URL('pictures.json', import.meta.url), 'utf8')); let bad = 0, seen = new Set(); const only = [];
const wrong = (...a) => { bad++; console.log('WRONG', ...a); };
SAMPLES.forEach((s, n) => {
  const pic = picture(s.hand, s.way), want = [...pics[n]].map((c) => +c - 1);
  if (off(pic, want).length) wrong(n + 1, 'picture');
  for (const p of s.way) if (!fits(s.hand[p.i], p.x, p.y)) wrong(n + 1, 'outside');
  if (new Set(s.way.map((p) => p.i)).size !== s.need || s.hand.length - s.need > 1) wrong(n + 1, 'hand');
  s.hand.forEach((h) => seen.add(h.shape));
  const w = ways(s, 2, 60000); only.push(w.keys.length < 2 && w.whole);
  if (w.keys.length < 1 || (w.keys.length < 2 && !w.whole)) wrong(n + 1, 'ways not settled', w.keys.length);
  if (only[n] !== ONLY[n]) wrong(n + 1, 'levels.ts says another way is', !ONLY[n]);
  const back = fromCode(toCode(s)); if (!back || off(picture(back.hand, back.way), pic).length || back.hand.length !== s.hand.length) wrong(n + 1, 'code');
});
if (seen.size !== SHAPES.length) wrong('shapes seen', seen.size);
let r = 7, bogus = 0; const rnd = (n) => (r = (r * 48271) % 2147483647) % n;
for (let k = 0; k < 20000; k++) if (fromCode(Array.from({ length: 9 }, () => '0123456789ABCDEFGHJKLMNPQRSTUVWXYZ'[rnd(34)]).join(''))) bogus++;
console.log('one way only:', only.map((o, i) => (o ? i + 1 : 0)).filter(Boolean).join(' '), '| paper at least', 24 * 3, 'all corners', LIFTS.reduce((a, b) => a + b), '| random codes taken', bogus / 200 + '%');
console.log(bad ? bad + ' wrong' : '24 samples all right'); if (process.argv[2] === 'only') console.log(JSON.stringify(only));
