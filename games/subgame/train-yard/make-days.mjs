// Chooses the timetables of the 24 levels and writes days.ts. Every level can be finished with three
// stars by a player who has half a second for every tap (solve.mjs finds the taps).
// node games/subgame/train-yard/make-days.mjs
import { writeFileSync } from 'node:fs';
import { planOf, starsOf, UNIT } from './rules.ts';
import { colours, reach, solve } from './solve.mjs';
import { YARDS } from './yards.ts';

const LEVELS = 24;
let seed = 20260707;
const roll = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const mix = (a, b, k) => a + (b - a) * k;
const out = [];
for (let n = 1; n <= LEVELS; n++) {
  const yard = (n - 1) % YARDS.length, p = planOf(YARDS[yard]), can = reach(p), k = (n - 1) / (LEVELS - 1);
  // Seconds for one cell, trains, and cells between two trains.
  const pace = Math.round(mix(0.78, 0.6, k) * 100) / 100, trains = Math.round(mix(4, 14, k)), gap = mix(4.6, 2.9, k), slack = Math.ceil(0.5 / (pace / UNIT));
  const goals = p.tunnels.map((cell) => { const from = Number(Object.keys(p.cells[cell].ways)[0]); return [...new Set(p.cells[cell].ways[from].flatMap((o) => [...can(cell, o)]))]; });
  let best = null;
  for (let t = 0; t < 300 && !(best && t > 60); t++) {
    const coming = [];
    let tick = UNIT * 2;
    for (let i = 0; i < trains; i++) {
      const tunnel = Math.floor(roll() * p.tunnels.length);
      coming.push([tick, tunnel, goals[tunnel][Math.floor(roll() * goals[tunnel].length)]]);
      tick += Math.round(UNIT * gap * mix(0.6, 1.4, roll()));
    }
    if (new Set(coming.map((c) => c[2])).size < p.stations.length || new Set(coming.map((c) => c[1])).size < p.tunnels.length) continue;
    // The goal is four fifths of the most waggons that some good runs bring home.
    let most = -1;
    for (let i = 0; i < 8; i++) { const run = solve(p, coming, 0, roll, { slack: slack, tries: 120 }); if (run) most = Math.max(most, run.brought); else if (!i) break; }
    if (most < 1) continue;
    const goal = Math.max(1, Math.round(most * 0.8)), found = solve(p, coming, goal, roll, { slack: slack, tries: 300 });
    if (!found) continue;
    let stars = 0;
    for (let i = 0; i < 10; i++) stars += starsOf(goal, colours(p, coming, roll));
    // A player who thinks only of the colours should get about two stars early and one star later.
    const off = Math.abs(stars / 10 - mix(2.6, 1.1, k));
    if (!best || off < best.off) best = { off, goal, coming, stars: stars / 10, taps: found.taps.length };
  }
  if (!best) throw new Error(`level ${n}: no timetable found`);
  out.push(`  { yard: ${yard}, pace: ${pace}, goal: ${best.goal}, coming: [${best.coming.map((c) => `[${c.join(', ')}]`).join(', ')}] },`);
  console.log(`level ${n}  yard ${yard + 1}  ${trains} trains  colours only: ${best.stars} stars  taps ${best.taps}  goal ${best.goal}`);
}
writeFileSync(new URL('./days.ts', import.meta.url), `// Toy Train Yard, the 24 levels: yard, seconds a train needs for one cell, and waggons to bring\n// home for a star, and the timetable as [tick, tunnel, station]. Written by make-days.mjs.\nimport type { Coming } from './rules';\n\nexport const DAYS: { yard: number; pace: number; goal: number; coming: Coming[] }[] = [\n${out.join('\n')}\n];\n`);
