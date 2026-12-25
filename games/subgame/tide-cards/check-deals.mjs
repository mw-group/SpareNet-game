// Proves that every level can be won with three stars, by playing the way that was found, and shows
// how often a careful player wins who does not know the stock.
// node games/subgame/tide-cards/check-deals.mjs [--ways]
import LEVELS, { limits } from './content/levels.ts';
import { bail, canTake, covers, deal, dice, pointsOf, startOf, starsOf, stockLeft, take, turn } from './rules.ts';
import { person, solve } from './solve.mjs';

let bad = 0;
const ways = LEVELS.map(({ layout, seed }, n) => {
  const d = deal(layout, seed), cover = covers(d.layout), found = solve(d, 300);
  let s = startOf(d), ok = !!found;
  for (const w of found?.way ?? []) {
    if (w === 'turn') { ok &&= stockLeft(d, s) > 0; s = turn(d, s); }
    else if (w === 'bail') { ok &&= s.buckets > 0 && s.water > 0; s = bail(s); }
    else { ok &&= canTake(d, s, w, cover); s = take(d, s, w); }
  }
  ok &&= s.left === 0 && starsOf(d, s) === 3 && pointsOf(d, s) <= limits[n].score;
  if (!ok) bad++;
  if (!process.argv.includes('--ways')) {
    const roll = dice(seed + 5);
    let won = 0;
    for (let k = 0; k < 100; k++) if (!person(d, roll).left) won++;
    console.log(`level ${String(n + 1).padStart(2)}  ${d.cards.length} cards  ${ok ? 'proved' : 'NOT PROVED'}, ${stockLeft(d, s)} left in the stock, careful player wins ${won}%`);
  }
  return found?.way ?? null;
});
if (process.argv.includes('--ways')) console.log(JSON.stringify(ways));
else console.log(bad ? `${bad} levels are not proved` : `all ${LEVELS.length} levels are proved`);
process.exit(bad ? 1 : 0);
