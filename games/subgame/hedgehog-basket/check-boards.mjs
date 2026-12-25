// Proves that every board can be solved without a guess and without losing a heart.
// node games/subgame/hedgehog-basket/check-boards.mjs [--ways]
import BOARDS, { limits } from './content/boards.ts';
import { amount, BAD, done, GOOD, HEARTS, pick, pointsOf, read, solve, startOf, turn } from './rules.ts';

let bad = 0;
const ways = BOARDS.map(({ rows, start }, n) => {
  const b = read(rows, start), found = solve(b), s = startOf(b);
  for (const [kind, i] of found?.moves ?? []) (kind === 'pick' ? pick : turn)(b, s, i);
  const ok = !!found && done(b, s) && s.hearts === HEARTS && pointsOf(b, s) === limits[n].score;
  if (!ok) bad++;
  if (!process.argv.includes('--ways')) console.log(`level ${String(n + 1).padStart(2)}  ${b.w}x${b.h}, ${amount(b, GOOD)} good, ${amount(b, BAD)} poisonous  ${ok ? 'proved' : 'NOT PROVED'}, ${found?.rounds} steps of thought, ${found?.hard} hard ones`);
  return found?.moves ?? null;
});
if (process.argv.includes('--ways')) console.log(JSON.stringify(ways));
else console.log(bad ? `${bad} boards are not proved` : `all ${BOARDS.length} boards are proved`);
process.exit(bad ? 1 : 0);
