// Every town has a way to lose nothing, and three made-up mayors keep each town again and again.
// `node check.mjs [towns, like 1,2,3] [games]`; `node check.mjs nameless [how many]` tries towns without a name.
import { registerHooks } from 'node:module';
registerHooks({ resolve(s, c, next) { return next(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c); } });
const { TOWNS, SACKS, solve, goals, guard, short, stir, sum, dice, nameless } = await import('./rules.ts');

/** Weighs some uses of the day, then some of the night, as a person would; keeps the best. */
function keep(town, r, days, nights) {
  const g = guard(town); let wall = town.wall, lost = 0;
  for (const troops of town.nights) {
    const night = (seen, n) => { const at = goals(seen, troops); let best = seen, v = sum(short(seen, g, at, troops)); for (let k = 0; k < n && v; k++) { const w = stir(seen, town.night, r), q = sum(short(w, g, at, troops)); if (q < v) { v = q; best = w; } } return [best, v]; };
    let seen = wall, v = night(wall, nights)[1]; for (let k = 0; k < days && v; k++) { const w = stir(wall, town.day, r), q = night(w, nights)[1]; if (q < v) { v = q; seen = w; } }
    const [after, q] = night(seen, nights * 2); wall = after; lost += q;
  }
  return lost;
}
if (process.argv[2] === 'nameless') {
  const n = +(process.argv[3] ?? 30), t0 = Date.now(); let slow = 0;
  for (let i = 0; i < n; i++) { const code = Math.floor((i / n) * 100000) + 37, t = Date.now(), town = nameless(code); slow = Math.max(slow, Date.now() - t); if (solve(town, 24, 200, 5).lost) console.log(code, 'no way found'); }
  console.log(`${n} towns, ${Math.round((Date.now() - t0) / n)} ms each, slowest ${slow}`);
} else {
  const which = process.argv[2] && process.argv[2] !== 'all' ? process.argv[2].split(',').map((v) => +v - 1) : TOWNS.map((_, i) => i), N = +(process.argv[3] ?? 40);
  for (const i of which) {
    const town = TOWNS[i], g = guard(town), r = dice(i * 91 + 3), idle = town.nights.reduce((a, q) => a + sum(short(town.wall, g, goals(town.wall, q), q)), 0);
    let least = 99; for (let k = 0; k < 6 && least; k++) least = Math.min(least, solve(town, 30, 260, k + 1).lost);
    const out = [[60, 10], [20, 5], [5, 2]].map(([a, b]) => { const l = Array.from({ length: N }, () => keep(town, r, a, b)); return `${(sum(l) / N).toFixed(1)} (${Math.round((l.filter((v) => v < SACKS).length / N) * 100)}%)`; });
    console.log(`${String(i + 1).padStart(2)}  bricks ${sum(town.wall)}  least ${least}  nothing done ${idle}  good ${out[0]}  usual ${out[1]}  weak ${out[2]}`);
  }
}
