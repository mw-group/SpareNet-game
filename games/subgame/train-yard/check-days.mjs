// Proves that every level can be finished with three stars, by playing the taps that were found.
// node games/subgame/train-yard/check-days.mjs [--ways]
import LEVELS, { limits } from './content/levels.ts';
import { flip, over, planOf, pointsOf, startOf, starsOf, step, UNIT } from './rules.ts';
import { colours, solve } from './solve.mjs';

let bad = 0;
const ways = LEVELS.map(({ yard, pace, goal, coming }, n) => {
  let seed = 77 + n;
  const roll = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const p = planOf(yard), found = solve(p, coming, goal, roll, { slack: Math.ceil(0.5 / (pace / UNIT)), tries: 3000 });
  // Play the taps in the middle of their time.
  const s = startOf(p), taps = (found?.taps ?? []).map(([a, b, kind, i]) => [kind === 'turn' ? Math.floor((a + b) / 2) : a, kind, i]);
  let ok = !!found;
  while (ok && !over(coming, s) && s.tick < 30000) {
    for (const [, kind, i] of taps.filter((t) => t[0] === s.tick)) { if (kind === 'turn') ok &&= flip(p, s, i); else s.red[i] = kind === 'red'; }
    step(p, coming, s);
  }
  ok &&= starsOf(goal, s) === 3 && pointsOf(s) <= limits[n].score && (s.tick * pace) / UNIT >= limits[n].seconds;
  if (!ok) bad++;
  let stars = 0, lost = 0;
  for (let i = 0; i < 40; i++) { const e = starsOf(goal, colours(p, coming, roll)); stars += e; if (!e) lost++; }
  if (!process.argv.includes('--ways')) console.log(`level ${String(n + 1).padStart(2)}  ${coming.length} trains, ${goal} waggons  ${ok ? 'proved' : 'NOT PROVED'} with ${taps.length} taps in ${Math.round((s.tick * pace) / UNIT)} s; watching only the colours gives ${(stars / 40).toFixed(1)} stars and loses ${Math.round(lost / 0.4)}%`);
  return found?.taps ?? null;
});
if (process.argv.includes('--ways')) console.log(JSON.stringify(ways));
else console.log(bad ? `${bad} levels are not proved` : `all ${LEVELS.length} levels are proved`);
process.exit(bad ? 1 : 0);
