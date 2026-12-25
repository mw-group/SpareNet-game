// Proves that every level can be won with exactly the shots and the order the player gets, by
// finding a way and playing it again from the start, and shows how an ordinary player does.
// node games/subgame/dew-dye/check-levels.mjs [games per level] [--ways]
import { bugs, EXTRA, fieldOf, fly, land, loose, PER_BUG, PER_SHOT, pointsOf } from './rules.ts';
import { solve, stroll } from './solve.mjs';
import LEVELS, { limits } from './content/levels.ts';

const games = +(process.argv[2] ?? 200) || 200;
const ways = [];
let bad = 0;
LEVELS.forEach((level, i) => {
  const start = fieldOf(level);
  const way = solve(start, level.queue, level.shots, 60);
  let field = start, a = level.queue[0], b = level.queue[1], ok = !!way && way.length <= level.shots, score = 0;
  (way ?? []).forEach((step, n) => {
    if (step.swap) [a, b] = [b, a];
    const cell = fly(field, step.angle).cell;
    ok &&= cell === step.cell;
    const o = land(field, cell, a);
    score += pointsOf(o) + (bugs(field) - bugs(o.field)) * PER_BUG;
    field = o.field;
    a = b;
    b = level.queue[n + 2];
  });
  ok &&= bugs(field) === 0 && loose(start).length === 0 && level.queue.length === level.shots + EXTRA + 1;
  // What the platform believes at most must leave room for this way.
  score += (level.shots - (way?.length ?? 0)) * PER_SHOT;
  ok &&= score <= limits[i].score && limits[i].rank >= limits[i].score;
  if (!ok) bad++;
  let won = 0, left = 0;
  for (let g = 0; g < games; g++) { const l = stroll(start, level.queue, level.shots, Math.random); if (l >= 0) { won++; left += l; } }
  ways.push(way);
  if (!process.argv.includes('--ways')) console.log(`level ${String(i + 1).padStart(2)}  ${ok ? 'solvable' : 'NOT PROVED'} in ${way?.length ?? '-'} of ${level.shots}   ladybugs ${bugs(start)}   ordinary player ${Math.round((won / games) * 100)}%, left ${(left / Math.max(1, won)).toFixed(1)}   points ${score} of at most ${limits[i].score}, ${limits[i].seconds} s`);
});
if (process.argv.includes('--ways')) console.log(JSON.stringify(ways));
else console.log(bad ? `${bad} levels are not proved` : `all ${LEVELS.length} levels are solvable`);
process.exit(bad ? 1 : 0);
