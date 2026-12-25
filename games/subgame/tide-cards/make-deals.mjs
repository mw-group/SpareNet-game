// Chooses the deals of all levels and writes them into content/levels.ts. A careful player who sees the beach but not
// the stock wins about as often as `goal` says, from 85% at level 1 to 35% at the last level, and a
// player who knew the stock could win with five cards to spare.
// node games/subgame/tide-cards/make-deals.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import { layouts as LAYOUTS } from './content/levels.ts';
import { canTake, covers, deal, dice, startOf, THREE } from './rules.ts';
import { person, solve } from './solve.mjs';

const LEVELS = 40;
const wins = (d, seed, n) => { const roll = dice(seed + 77); let w = 0; for (let k = 0; k < n; k++) if (!person(d, roll).left) w++; return w / n; };
const out = [];
for (let n = 1; n <= LEVELS; n++) {
  const at = (n - 1) % LAYOUTS.length, goal = 0.85 - (0.5 * (n - 1)) / (LEVELS - 1);
  const list = [];
  for (let k = 1; k <= 3000; k++) {
    const seed = n * 10000 + k, d = deal(LAYOUTS[at], seed), first = wins(d, seed, 8);
    if (Math.abs(first - goal) > 0.3) continue;
    // The first levels start with a card that can be taken.
    if (n <= 5 && !d.cards.some((_, i) => canTake(d, startOf(d), i, covers(d.layout)))) continue;
    list.push([Math.abs(wins(d, seed, 40) - goal), seed]);
  }
  list.sort((a, b) => a[0] - b[0]);
  const found = list.find(([, seed]) => (solve(deal(LAYOUTS[at], seed), 300)?.left ?? -1) >= THREE);
  if (!found) throw new Error(`level ${n}: no deal found among ${list.length}`);
  out.push([at, found[1]]);
  console.log(`level ${n}  layout ${at + 1}  seed ${found[1]}  goal ${Math.round(goal * 100)}%, off by ${Math.round(found[0] * 100)}`);
}
const file = new URL('./content/levels.ts', import.meta.url);
writeFileSync(file, readFileSync(file, 'utf8').replace(/(const deals: .*= \[\n)[^]*?(\n\];)/, (_, head, foot) => head + out.map((d) => `  [${d.join(', ')}],`).join('\n') + foot));
