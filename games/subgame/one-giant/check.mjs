// node check.mjs : plays the valley many times by program: the rice never changes in sum, no year is longer than it may be,
// and people with a poor, a middling and a good eye come through.
import { register } from 'node:module';
register('data:text/javascript,export async function resolve(s,c,n){return s.startsWith(".")&&!/\\.\\w+$/.test(s)?n(s+".ts",c):n(s,c)}', import.meta.url);
const R = await import('./rules.ts'), { PARTS, BOWLS, PAGES, mineAt, prize, comfort, year } = await import('./lands.ts');
const rnd = R.dice(7), worth = PARTS.map((p) => new R.Worth(p)); let bad = 0;
/** Somebody whose bids lie off the right number by 1 - eye. */
export function game(p, w, rice, eye, r, his = p.rice) {
  let s = R.begin(p, rice, his), past = [], days = 0; const T = rice + his;
  while (R.over(s) === null) {
    const price = w.price(s), b = R.theirs(p, w, s, p.elder, past, r); let m = Math.floor(price * (1 + (1 - eye) * (r() * 2 - 1)) + r()); m = Math.max(0, Math.min(m, s.rice[0], Math.max(1, s.rice[1] + (s.tie === 0 ? 0 : 1))));
    const d = R.day(p, s, m, b, (who, q) => w.best(q, who === 0, who === 1 && p.elder.habit === 8 ? 4 : -1)); past.push({ mine: m, his: b, price, led: d.led }); s = d.state; days++;
    if (s.rice[0] + s.rice[1] !== T || s.rice[0] < 0 || s.rice[1] < 0) bad++; if (days > p.days) { bad++; break; }
  }
  return { done: !R.sum(s.mine) || !R.sum(s.his), win: R.over(s) >= 0.5, days, left: s.rice[0] };
}
const N = 200, table = PARTS.map((p, i) => { const row = { part: i + 1, even: +worth[i].of(R.begin(p, 1, 1)).toFixed(2) }; for (const [name, eye] of [['poor', 0.25], ['mid', 0.5], ['good', 0.8]]) { let n = 0, d = 0, f = 0; for (let k = 0; k < N; k++) { const g = game(p, worth[i], mineAt(Math.min(8, Math.floor(i * 0.72))), eye, rnd); n += g.win; d += g.days; f += g.done; } row[name] = Math.round((n / N) * 100) + '%'; row.built = Math.round((f / N) * 100) + '%'; row.days = Math.round(d / N) + '/' + p.days; } return row; });
console.table(table);
for (const [name, eye] of [['poor', 0.25], ['mid', 0.5], ['good', 0.75]]) { let all = 0, most = 0; const each = Array(12).fill(0); for (let k = 0; k < 60; k++) { let bowls = 0, pages = 0, grain = 0; for (let i = 0; i < 12; i++) for (let t = 1; ; t++) { all++; each[i]++; most = Math.max(most, t); const e = Math.max(eye, [0.33, 0.47, 0.6, 0.71, 0.73, 0.75][pages]), g = game(PARTS[i], worth[i], mineAt(bowls), e, rnd); grain += g.win ? prize(i, false) : comfort(i); for (;;) { const a = BOWLS[bowls] ?? 1e9, b = PAGES[pages] ?? 1e9; if (Math.min(a, b) > grain) break; if (a <= b) { grain -= a; bowls++; } else { grain -= b; pages++; } } if (g.win) break; if (t > 60) { bad++; break; } } } console.log(name, 'rounds for the whole valley', (all / 60).toFixed(1), 'most tries for one part', most, 'per part', each.map((n) => (n / 60).toFixed(1)).join(' ')); }
let t0 = Date.now(), won = 0; for (let k = 0; k < 40; k++) { const p = year(1000 + k, 0), w = new R.Worth(p); won += game(p, w, 32, 0.6, rnd).win; } console.log('new years: won', won, 'of 40, ms each', (Date.now() - t0) / 40);
console.log(bad ? `FAULTS ${bad}` : 'the sum of the rice and the number of days always held'); process.exit(bad ? 1 : 0);
