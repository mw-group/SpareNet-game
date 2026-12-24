// How long the night shift lasts for the players of check-yards.mjs, with the parts of the last yard. node check-night.mjs [nights]
import { play, R } from './check-yards.mjs';

const GROUNDS = ['belt', 'dark', 'bounce', 'rich', 'towers'], gear = { coil: 3, load: 3, hold: 2, plates: 3, again: 1, earth: 0, chain: 0 };
for (const who of ['good', 'plain', 'hand']) {
  const times = [], chains = [];
  for (let k = 0; k < Number(process.argv[2] ?? 4); k++) {
    const y = R.openNight(gear, k * 77 + 3);
    // Every minute one more change of the ground, as the game offers them.
    for (let m = 1; m <= 20 && !y.over; m++) { play(y, who, m * 60); if (m <= 5) y.ground[GROUNDS[(m + k) % 5]] = true; }
    times.push(y.t); chains.push(y.bestChain);
  }
  console.log(who, 'minutes', times.map((t) => (t / 60).toFixed(1)).join(' '), 'longest chain', chains.join(' '));
}
