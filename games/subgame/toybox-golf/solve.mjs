// A program that plays Toybox Golf with exactly the shots a player has.
import { play, POWERS, startOf, TURNS } from './rules.ts';

const near = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);

/** How many of the neighbouring shots also go in: 0 to 8. */
export function room(hole, state, turn, power) {
  let n = 0;
  for (const dt of [-1, 0, 1]) for (const dp of [-1, 0, 1]) {
    if (!dt && !dp) continue;
    const p = power + dp;
    if (p >= 1 && p <= POWERS && play(hole, state, (turn + dt + TURNS) % TURNS, p).end === 'cup') n++;
  }
  return n;
}

/** Fewest strokes found, as a list of shots, or null. `need` = neighbours that must go in too. */
export function solve(hole, most, { beam = 14, turnStep = 6, powerStep = 3, need = 2 } = {}) {
  let front = [{ s: startOf(hole), way: [] }];
  const seen = new Set();
  for (let n = 0; n < most; n++) {
    const next = [];
    let best = null;
    for (const f of front) {
      for (let turn = 0; turn < TURNS; turn += turnStep) for (let power = POWERS; power >= 4; power -= powerStep) {
        const o = play(hole, f.s, turn, power);
        if (o.end === 'cup') {
          const r = room(hole, f.s, turn, power);
          if (r >= need && (!best || r > best.room)) best = { room: r, way: f.way.concat([[turn, power]]) };
          continue;
        }
        if (o.end === 'pit') continue;
        const s = o.state;
        const id = [Math.round(s.x / 26), Math.round(s.y / 26), s.coat, s.open, hole.trains ? Math.round((s.clock % hole.trains[0].time) * 4) : 0].join();
        if (seen.has(id)) continue;
        seen.add(id);
        next.push({ s, way: f.way.concat([[turn, power]]) });
      }
    }
    if (best) return best;
    // Keep places that differ: the nearest to the cup, and the rest spread over the box.
    next.sort((a, b) => near([a.s.x, a.s.y], hole.cup) - near([b.s.x, b.s.y], hole.cup));
    const spread = next.filter((_, i) => i % Math.max(1, Math.floor(next.length / beam)) === 0);
    front = next.slice(0, beam >> 1).concat(spread.slice(0, beam));
  }
  return null;
}
