// node check-odds.mjs : the numbers of the design, and seventy days played 2000 times by five kinds of people
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts');
const pc = (p) => Math.round(p * 100);
console.log('omen: seen / not seen, spring:', R.OMENS.map((_o, i) => `${i}: ${pc(R.chance({ base: 4, omens: [i], seen: [true] }))}/${pc(R.chance({ base: 4, omens: [i], seen: [false] }))}`).join('  '));
const r = R.dice(4), near = (p, r) => Math.max(1, Math.min(9, R.notch(p) + [0, 0, 0, 0, 0, 1, -1, 1, -1, 2][Math.floor(r() * 10)] * 1));
const power = (o) => Math.abs(Math.log(o.rain / o.dry)) + Math.abs(Math.log((10 - o.rain) / (10 - o.dry)));
const kinds = {
  'computes, small slips': (e) => (r() < 0.8 ? R.notch(R.chance(e)) : near(R.chance(e), r)),
  'guesses, a notch or two off': (e) => near(R.chance(e), r),
  'only the clearest omen': (e) => { let k = 0; e.omens.forEach((o, i) => { if (power(R.OMENS[o]) > power(R.OMENS[e.omens[k]])) k = i; }); return R.notch(R.chance(e, R.OMENS, (i) => i === k)); },
  'counts omens': (e) => { const n = e.omens.reduce((s, o, i) => { const up = R.OMENS[o].rain >= R.OMENS[o].dry; return s + (e.seen[i] ? (up ? 1 : -1) : up ? -1 : 1); }, 0) / e.omens.length; return n > 0.4 ? 9 : n < -0.4 ? 1 : 5; },
  'the season only': (e) => e.base,
  'always five': () => 5,
};
for (const [name, say] of Object.entries(kinds)) {
  const weeks = Array(10).fill(0); let nine = 0, wet = 0, dried = 0; const N = 2000;
  for (let g = 0; g < N; g++) for (let w = 0; w < 10; w++) { let c = 0; for (let d = 0; d < 7; d++) { const e = R.evening(w, d, r), s = say(e), h = R.notch(R.chance(e)); weeks[w] += R.beans(s, h, w >= 3); c = R.cloth(c, s, e.rain); if (s === 9) { nine++; wet += e.rain; } } if (c >= 3) dried++; }
  const v = weeks.map((x) => x / N);
  console.log(name.padEnd(30), 'week', v.map((x) => x.toFixed(0)).join(' '), 'year', v.reduce((a, b) => a + b, 0).toFixed(0), 'nine true', nine ? pc(wet / nine) : '-', 'cloth dry', (dried / N).toFixed(1), 'of 10');
}
const used = Array(10).fill(0); for (let i = 0; i < 20000; i++) for (let w = 0; w < 10; w++) used[R.notch(R.chance(R.evening(w, i % 7, r)))]++;
console.log('notches in a year', used.slice(1).map((x) => (x / 20000 * 7).toFixed(1)).join(' '));
let odd = 0; for (let s = 1; s < 400; s++) { const v = R.village(s); if (v.omens.filter((o) => v.table[o].rain === v.table[o].dry).length !== 1) odd++; for (const o of v.omens) { const t = v.table[o]; if (t.rain < 0.5 || t.rain > 9.5 || t.dry < 0.5 || t.dry > 9.5) odd++; } } console.log('villages with a fault', odd);
