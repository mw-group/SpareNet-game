// Proves every town: walks the stored answer and lets the solver confirm that no shorter one exists.
// Run: node check-levels.mjs
import { Town, solve } from './rules.ts';
import { marks, starsFor } from './levels.ts';
import LEVELS from './content/towns.ts';
import { study } from './make-levels.mjs';

let bad = 0;
LEVELS.forEach((level, i) => {
  const ways = [...level.answer].map(Number), s = study(level, ways), least = solve(level, 6e6), t = new Town(level);
  const doors = t.doors.map((d) => d.kind).sort().join(''), parcels = t.things.filter((q) => q.kind !== 'o').map((q) => q.kind).sort().join('');
  const cells = level.map.replace(/ /g, '');
  const ok = Array.isArray(least) && least.length === ways.length && doors === parcels && cells.length === t.surface.at.length && [...cells].filter((c) => c === '@').length === 1 && starsFor(ways.length, ways.length) === 3;
  if (!ok) bad++;
  console.log(`${ok ? 'ok ' : 'BAD'} ${String(i + 1).padStart(2)} ${level.size.join('x')} fewest ${ways.length} (solver ${Array.isArray(least) ? least.length : least}) stars ${marks(ways.length).join('/')} pushes ${s.pushes} sides ${s.sides.size} edges ${s.cross} bridges ${s.sink} gates ${s.gate} slides ${s.slide}`);
});
console.log(bad ? `${bad} towns are wrong` : 'all towns can be solved, no shorter answer exists');
process.exitCode = bad ? 1 : 0;
