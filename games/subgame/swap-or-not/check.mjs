// Proves the three seasons: every day can be done, and how three kinds of players get through.
//   node --experimental-strip-types --no-warnings check.mjs [seasons played]
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, next) => next(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { pairs, need, order, Day, better, SHELF, DAYS } = await import('./rules.ts');
const N = +(process.argv[2] ?? 60); let bad = 0;
let seed = 1; const rnd = () => { seed = (seed + 0x6d2b79f5) >>> 0; let t = Math.imul(seed ^ (seed >>> 15), seed | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
// One small case by hand: two in a row count one each, the third counts two.
const d = new Day([[0, 1], [0, 1], [2, 2], [2, 2]]); const f = [false, false, false, false].map((s) => d.land(s)); if (d.folded !== 4 || f[3].run !== 1) { bad++; console.log('WRONG count', d.folded); }
const e = new Day(Array.from({ length: 13 }, (_v, i) => [i % 2, 2 + i % 2])); for (let i = 0; i < 9; i++) e.land(false); if (e.broken !== 2 || e.jam !== 3 || e.drawers[0].length + e.drawers[1].length !== 8) { bad++; console.log('WRONG slide', e.drawers, e.jam); }
/** The most that can be folded on a day, by keeping the 600 best positions after every pair. */
const most = (season, day, left, right) => { const load = pairs(season, day); let all = [new Day(load, left, right)]; for (let i = 0; i < load.length; i++) { const seen = new Map(); for (const q of all) for (const s of load[i][0] === load[i][1] ? [false] : [false, true]) { const c = new Day(load, q.drawers[0], q.drawers[1]); Object.assign(c, { at: q.at, folded: q.folded, run: q.run, jam: q.jam, broken: q.broken }); c.land(s); const key = c.drawers[0].join('') + '|' + c.drawers[1].join('') + '|' + Math.min(3, c.run) + c.jam, had = seen.get(key); if (!had || had.folded < c.folded) seen.set(key, c); } const v = (q) => q.folded * 2 + Math.min(3, q.run) - (q.drawers[0].length + q.drawers[1].length) * 1.2; all = [...seen.values()].sort((a, b) => v(b) - v(a)).slice(0, 600); } return all.sort((a, b) => b.folded - a.folded)[0]; };
// Gold wants the number of the day from its own folds, without the shelf; that must be possible from empty drawers.
for (let season = 0; season < 3; season++) { const row = []; for (let day = 0; day < DAYS; day++) { const q = most(season, day, [], []); row.push(`${q.folded}/${order(season, day)}`); if (q.folded < order(season, day) || pairs(season, day).length !== [31, 33, 34, 36, 37, 36, 37, 39, 41, 41, 40, 41, 43, 46][day]) { bad++; row.push('WRONG'); } } console.log(['autumn', 'winter', 'spring'][season], 'most from empty drawers:', row.join(' ')); }
if (N) for (let season = 0; season < 3; season++) for (const [name, deep, err] of [['good', 5, 0.03], ['usual', 3, 0.07], ['new', 2, 0.15], ['blind', 0, 0]]) {
  const first = Array(DAYS).fill(0); let opens = 0;
  for (let k = 0; k < N; k++) { let m = { l: [], r: [], shelf: 0 }; for (let day = 0; day < DAYS; day++) for (let t = 0; t < 40; t++) { opens++; const e2 = err * Math.max(0.5, 0.87 ** t), empty = t >= 3, q = new Day(pairs(season, day), empty ? [] : m.l, empty ? [] : m.r); while (!q.over) { let s = deep ? better(q, deep) : rnd() < 0.5; if (deep && rnd() < e2) s = !s; q.land(s); } if (q.folded + m.shelf >= need(season, day, t) || t === 39) { if (!t) first[day]++; m = { l: q.drawers[0], r: q.drawers[1], shelf: Math.min(SHELF, Math.max(0, q.folded + m.shelf - need(season, day, t))) }; break; } } }
  console.log(['autumn', 'winter', 'spring'][season], name.padEnd(6), (opens / N).toFixed(1).padStart(5), 'openings; first try:', first.map((v) => Math.round(v / N * 100)).join(' '));
}
console.log(bad ? bad + ' wrong' : 'all days are right');
