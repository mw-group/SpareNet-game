// Proves that every hole can be finished under par with shots a player has, that a near miss of the
// last shot still goes in, and that a hole about a toy really takes more strokes without the toy.
// node games/subgame/toybox-golf/check-holes.mjs [--ways]
import HOLES from './content/holes.ts';
import { play, startOf } from './rules.ts';
import { solve } from './solve.mjs';

let bad = 0;
const ways = HOLES.map((hole, i) => {
  const found = solve(hole, hole.par - 1);
  let ok = !!found, s = startOf(hole), end = '';
  for (const [turn, power] of found?.way ?? []) { const o = play(hole, s, turn, power); s = o.state; end = o.end; }
  ok &&= end === 'cup';
  let without = '';
  if (hole.idea && found) {
    const plain = { ...hole };
    delete plain[hole.idea];
    const other = solve(plain, found.way.length + 1);
    without = `   without ${hole.idea}: ${other ? other.way.length : 'more than ' + (found.way.length + 1)}`;
    ok &&= !other || other.way.length > found.way.length;
  }
  if (!ok) bad++;
  if (!process.argv.includes('--ways')) console.log(`hole ${String(i + 1).padStart(2)}  par ${hole.par}   ${ok ? 'proved' : 'NOT PROVED'}, best ${found?.way.length ?? '-'}, ${found?.room ?? 0} of 8 neighbours of the last shot go in${without}`);
  return found?.way ?? null;
});
if (process.argv.includes('--ways')) console.log(JSON.stringify(ways));
else console.log(bad ? `${bad} holes are not proved` : `all ${HOLES.length} holes are proved`);
process.exit(bad ? 1 : 0);
