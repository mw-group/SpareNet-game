// Lets several ways of keeping the box run through thousands of villages, to see that fee, places and neighbours decide and not luck alone.
// node games/subgame/everyone-chips-in/check-chips.mjs [games]
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { stripTypeScriptTypes } from 'node:module';
const here = path.dirname(fileURLToPath(import.meta.url)), GAMES = +(process.argv[2] ?? 2000);
const R = await import('data:text/javascript,' + encodeURIComponent(stripTypeScriptTypes(fs.readFileSync(path.join(here, 'rules.ts'), 'utf8'), { mode: 'transform' })));
const { begin, season, next, build, offers, shares, seasonOf, yearOf, coverCost, group, four, THINGS, FULL } = R;

const SEASON = [8, 10, 12, 10], cut = (v) => Math.max(7, Math.min(13, v));
const FEES = {
  both: (t) => { const p = t.box / shares(t), s = seasonOf(t); return cut((p < 14 ? 11 : p < 26 ? 10 : p < 34 ? 9 : 8) + (s === 0 ? -2 : s === 2 ? 2 : 0)); },
  season: (t) => SEASON[seasonOf(t)], box: (t) => { const p = t.box / shares(t); return p < 14 ? 11 : p < 30 ? 10 : 8; },
  'first 12 then 8': (t) => (yearOf(t) < 3 ? 12 : 8), 'first 8 then 12': (t) => (yearOf(t) < 3 ? 8 : 12), wild: (t, r) => 7 + Math.floor(r() * 7),
};
for (let f = 7; f < 13; f++) FEES['always ' + f] = () => f;
const TAKE = {
  spread: (t) => { let k = -1, v = 1e9; t.door.forEach((h, i) => { const n = group(t, h.zone).reduce((s, z) => s + shares(t, z), 0) + h.shares, all = shares(t) + h.shares, c = n / all; if (c < v && (c < 0.58 || n <= 10)) { v = c; k = i; } }); return k; },
  any: (t) => (t.door.length ? 0 : -1), most: (t) => t.door.reduce((b, h, i) => (b < 0 || h.shares > t.door[b].shares ? i : b), -1), river: (t) => t.door.findIndex((h) => h.zone === 0), none: () => -1,
};
const COVER = { cloudy: (t) => t.says.map((v) => v > 0), shoes: (t) => t.says.map((v) => v > 1), mostly: (t, r) => t.says.map((v) => (v > 1 ? r() < 0.8 : v > 0 ? r() < 0.4 : false)), always: () => [true, true, true], never: () => [false, false, false] };
const WALLS = { crowded: (t) => (a, b) => shares(t, b) - shares(t, a), order: () => (a, b) => a - b };
function game(k, village, seed) {
  const t = begin(village, seed * 7919 + 17); let a = seed * 104729 + 3; const r = () => { a = (a * 48271) % 2147483647; return a / 2147483647; }; let need = 0, paid = 0;
  for (;;) {
    t.fee = FEES[k.fee](t, r); t.took = TAKE[k.take](t); t.cover = COVER[k.cover](t, r); const x = season(t); need += x.need; paid += Math.min(x.need, x.had);
    if (seasonOf(t) === 3) for (;;) { const o = offers(t), walls = o.filter((i) => i < 3).sort(WALLS[k.walls ?? 'crowded'](t)), i = walls.length ? walls[0] : o[0]; if (i === undefined || t.box - THINGS[i].cost < k.keep * shares(t) || !build(t, i)) break; }
    if (!next(t)) break;
  }
  return { broken: t.broken.length, share: need ? paid / need : 1, houses: t.houses.length, four: four(t), clean: !t.broken.length, price: t.leftPrice, all: !t.broken.length && four(t) && t.houses.length >= 22 };
}
const run = (k, village = 0) => { const s = { broken: 0, share: 0, houses: 0, four: 0, clean: 0, price: 0, all: 0 }; for (let i = 1; i <= GAMES; i++) { const g = game(k, village, i); for (const q in s) s[q] += +g[q]; } for (const q in s) s[q] /= GAMES; return s; };
const pc = (v) => Math.round(v * 100) + '%', show = (n, s) => console.log(n.padEnd(34), 'broken', s.broken.toFixed(1), ' paid', pc(s.share).padStart(4), ' houses', s.houses.toFixed(1).padStart(4), ' four', pc(s.four).padStart(4), ' clean', pc(s.clean).padStart(4), ' over price', s.price.toFixed(1).padStart(4), ' all three', pc(s.all).padStart(4));
const good = { fee: 'both', take: 'spread', cover: 'shoes', keep: 14 }, usual = { fee: 'always 10', take: 'any', cover: 'mostly', keep: 16, walls: 'order' }, stiff = { fee: 'always 10', take: 'any', cover: 'shoes', keep: 10, walls: 'order' };
const W = { good, 'good, takes anybody': { ...good, take: 'any' }, usual, 'stiff rule': stiff, 'stiff, crowded wall first': { ...stiff, walls: 'crowded' }, beginner: { fee: 'wild', take: 'most', cover: 'mostly', keep: 8, walls: 'order' }, 'river only': { ...good, take: 'river' }, 'always covers': { ...good, cover: 'always' }, 'never covers': { ...good, cover: 'never' }, 'takes nobody': { ...good, take: 'none' } }, out = {};
for (const n in W) show(n, out[n] = run(W[n]));
console.log(); for (const f in FEES) if (f !== 'wild') show('fee ' + f, out['fee ' + f] = run({ ...good, fee: f }));
console.log(); [1, 2].forEach((v) => { show('village ' + (v + 1) + ' good', out['good' + v] = run(good, v)); show('village ' + (v + 1) + ' usual', out['usual' + v] = run(usual, v)); show('village ' + (v + 1) + ' stiff', run(stiff, v)); });
const best = Math.max(...[7, 8, 9, 10, 11, 12].map((f) => out['fee always ' + f].all)); let wrong = 0; const say = (ok, x) => { if (!ok) wrong++; console.log(ok ? 'ok   ' : 'WRONG', x); };
say(out.good.clean > 0.55, 'who watches places, sky, box and season mostly keeps every promise'); say(out['good'].all > best * 1.35, 'no fixed fee comes near: best ' + pc(best) + ' against ' + pc(out.good.all));
say(out['river only'].clean < out.good.clean * 0.4, 'only river people is a bad idea'); say(out['never covers'].clean < out.good.clean * 0.4, 'never asking the neighbours is one too'); say(out['always covers'].all < out.good.all * 0.7, 'always asking costs the houses to be built'); say(out.usual.all < out.good.all * 0.6, 'the usual way reaches all three goals much less often');
say(out['fee always 12'].houses < 13, 'a high fee leaves a small village'); say(out.good1.clean > 0.25 && out.good2.clean > 0.25, 'the other two villages can be done');
console.log('wrong', wrong); process.exit(wrong ? 1 : 0);
