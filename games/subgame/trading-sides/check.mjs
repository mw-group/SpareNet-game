// Made-up players on all boards: node games/subgame/trading-sides/check.mjs <what> [games] [boards, e.g. 0,1]
// what: fair (both look three steps) · win (good, usual, weak against the eight) · help (weak after 0 to 3 lost games) · gear · deep
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts');
const [what = 'win', runs = '60', only] = process.argv.slice(2), n = +runs, list = only ? only.split(',').map(Number) : [0, 1, 2, 3, 4, 5, 6, 7];
const pc = (v) => Math.round(v * 100);
/** Two players [depth, more often one farther]; helped: 1 the third step, 2 every step looks one farther. */
export function match(q, a, b, first, rnd, o = {}) {
  const g = R.start(q, first, o.gear, o.extra ?? 0); let took = 0, mines = 0;
  while (!R.over(g)) { const p = R.mover(g), w = [a, b][p]; let d = w[0]; if (p === 0 && (o.help >= 2 || (o.help === 1 && g.ply % 6 >= 4))) d++; const m = p === 1 && o.candy && g.ply < 12 && g.ply % 6 >= 4 ? R.gift(g, rnd) : R.answer(g, d, w[1], rnd), e = R.play(g, m); took += e.coins; mines += e.paid.length; }
  return { d: g.coins[0] - g.coins[1], took, mines };
}
const good = [3, 0], usual = [2, 0.4], weak = [1, 0.4];
for (const i of list) {
  const q = R.BOARDS[i], foe = [q.deep, q.more], rnd = R.dice(i * 97 + 5), many = (a, b, o) => { let w = 0, t = 0, s = 0, k = 0, m = 0, f = 0, l = 0; for (let j = 0; j < n; j++) { const r = match(q, a, b, j % 2, rnd, { candy: i === 0, ...o }); if (r.d > 0) w++; else if (!r.d) t++; if (r.d && (r.d > 0) === (j % 2 === 0)) f++; else if (r.d) l++; s += Math.abs(r.d); k += r.took; m += r.mines; } return { win: pc(w / n), tie: pc(t / n), first: pc(f / n), second: pc(l / n), gap: (s / n).toFixed(1), took: (k / n).toFixed(1), mines: (m / n).toFixed(1) }; };
  if (what === 'fair') console.log(i + 1, JSON.stringify(many(good, good, { candy: false })));
  if (what === 'win') console.log(i + 1, 'good', many(good, foe).win, 'usual', many(usual, foe).win, 'weak', many(weak, foe).win);
  if (what === 'help') console.log(i + 1, 'weak after 0-3 lost', [0, 1, 2, 3, 5].map((h) => many(weak, foe, { help: h, extra: h > 2 ? h : 0 }).win).join(' '));
  if (what === 'gear') console.log(i + 1, 'equal players, one brings', ['spade', 'gilt', 'extra'].map((k) => { const r = many([2, 0.5], [2, 0.5], { candy: false, gear: [k, null] }); return `${k} ${r.win}+${r.tie}`; }).join(' · '));
  if (what === 'deep') console.log(i + 1, '2:1', many([2, 0], [1, 0], { candy: false }).win, '3:2', many([3, 0], [2, 0], { candy: false }).win);
}
