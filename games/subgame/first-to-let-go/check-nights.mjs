// Plays the ten houses with thinking people: node check-nights.mjs [runs]. Prints how often each house is won, the whole way with shopping, golden spoons, and how habits do in a party.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts'), runs = Number(process.argv[2] ?? 200), mean = (a) => a.reduce((p, q) => p + q, 0) / a.length;
/** `me`: [wise, blur], or a number: always lets go that far above the own dread. */
function play(list, bots, gear, me, seed) {
  const y = R.open(list, [null, ...bots], gear, seed); let sec = 0, bid = 0, j = -1;
  while (y.phase !== 'end') { const quick = y.away[0] > 0 ? 3 : 1; if (y.phase === 'count' && j !== y.j) { j = y.j; const v = y.away[0] ? 0 : typeof me === 'number' ? y.cost[0][y.j] + me : R.want(y, 0, me); bid = (v > 15 ? 99 : Math.max(0, Math.ceil(v)) + 0.4) * R.TICK; } R.step(y, 0.025 * quick, [y.phase !== 'count' || y.t < bid]); sec += 0.025; y.events.length = 0; }
  return { score: y.score[0] + R.START, sec, y };
}
const KIND = { good: [0.85, 0.6], plain: [0.5, 1.6], raw: [0.15, 2.6] };
for (const g of [R.NO_GEAR, { apron: 2, book: 1, cart: 1 }]) for (const [name, me] of Object.entries(KIND)) console.log(name.padEnd(6), R.HOUSES.map((h, i) => { const a = Array.from({ length: runs }, (_, s) => play(h.list, h.folk, g, me, s * 7919 + i)); return `${mean(a.map((x) => x.score)).toFixed(0)}/${h.goal} ${Math.round(100 * mean(a.map((x) => +(x.score >= h.goal))))}% g${Math.round(100 * mean(a.map((x) => +(x.score >= h.spoon))))} ${mean(a.map((x) => x.sec)).toFixed(0)}s`; }).join('  '));
for (const [name, me] of Object.entries(KIND)) {
  let tries = 0, min = 0, earned = 0, spent = 0, worst = 0; const per = Array(10).fill(0), N = 60;
  for (let k = 0; k < N; k++) { const g = { ...R.NO_GEAR }; let purse = 0; for (let h = 0; h < 10; h++) { let n = 0; for (;;) { for (const it of R.SHOP) while (it.from <= h && g[it.id] < it.prices.length && purse >= it.prices[g[it.id]]) { purse -= it.prices[g[it.id]]; spent += it.prices[g[it.id]]; g[it.id]++; } const sharp = [me[0], me[1] * 0.8 ** g.book], r = play(R.HOUSES[h].list, R.HOUSES[h].folk, g, sharp, k * 131 + h * 17 + n * 1009); n++; min += (r.sec + 25) / 60; const won = r.score >= R.HOUSES[h].goal, pay = Math.max(3, r.score - R.START) + (won ? R.nightPay(h) : 0); purse += pay; earned += pay; if (won || n > 60) break; } per[h] += n; tries += n; worst = Math.max(worst, n); } }
  console.log(name.padEnd(6), 'whole way', (min / N).toFixed(0), 'min', (tries / N).toFixed(1), 'nights, worst', worst, 'earned', (earned / N).toFixed(0), 'spent', (spent / N).toFixed(0), 'per house', per.map((x) => (x / N).toFixed(1)).join(' '));
}
for (const [name, me] of Object.entries({ 'gone at once': [0, 0.3], 'one above': 1, 'three above': 3, plain: [0.5, 1.6], good: [0.85, 0.3], 'waits too long': [1.6, 0.3], never: [9, 0] })) { const a = Array.from({ length: 1000 }, (_, s) => play(R.PARTY[4], ['zhou', 'min', 'zhou'], R.NO_GEAR, me, s * 31)); console.log(name.padEnd(15), mean(a.map((x) => x.score - R.START)).toFixed(1), 'wins', Math.round(100 * mean(a.map((x) => +(x.y.score[0] >= Math.max(...x.y.score))))) + '%', 'nobody', mean(a.map((x) => x.y.log.filter((l) => l.who < 0).length)).toFixed(2)); }
