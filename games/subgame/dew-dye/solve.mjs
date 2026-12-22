// A program that plays Dew & Dye. It gets exactly what the player gets: the field and the fixed
// order of shots, with the choice between the shot in hand and the next one.
import { bugs, fly, group, LEAN, land, near, rowOf } from './rules.ts';

const seen = new Map();
/** Places a shot can reach, each with an angle that has room for error on both sides. */
export function reach(field) {
  const known = seen.get(field);
  if (known) return known;
  const wide = new Map();
  let run = [], last = -2;
  const close = () => {
    if (last >= 0 && run.length >= 2 && run.length > (wide.get(last)?.n ?? 0)) wide.set(last, { n: run.length, angle: run[run.length >> 1] });
  };
  for (let a = -LEAN + 2; a <= LEAN - 2; a += 0.75) {
    const cell = fly(field, a).cell;
    if (cell !== last) { close(); run = []; last = cell; }
    run.push(a);
  }
  close();
  const out = [...wide].map(([cell, v]) => ({ cell, angle: v.angle }));
  if (seen.size > 60000) seen.clear();
  seen.set(field, out);
  return out;
}

/** Smaller is better: sleeping ladybugs, what lies around them, and drops not yet in pairs. */
export function weigh(field) {
  let w = 0;
  for (let c = 0; c < field.length; c++) {
    const k = field[c];
    if (k === '.') continue;
    w += 1;
    if (k === 'l') {
      w += 60;
      // A pair beside a ladybug is nearly a way out.
      let best = 0;
      for (const n of near(c)) if (field[n] !== '.' && field[n] !== 's' && field[n] !== 'l') best = Math.max(best, Math.min(3, group(field, n).length));
      w -= best * 4;
    }
    if (rowOf(c) > 8) w += 2;
  }
  return w;
}

/** Best way found with `beam` positions kept per shot, or null. */
export function solve(field, queue, shots, beam = 40) {
  let front = [{ field, a: queue[0], b: queue[1], way: [] }];
  for (let n = 0; n < shots; n++) {
    const next = new Map();
    for (const s of front) {
      for (const swap of s.a === s.b ? [false] : [false, true]) {
        const shot = swap ? s.b : s.a, kept = swap ? s.a : s.b;
        for (const to of reach(s.field)) {
          const o = land(s.field, to.cell, shot);
          const way = s.way.concat([{ angle: to.angle, swap, cell: to.cell, popped: o.popped.length }]);
          if (!bugs(o.field)) return way;
          const id = o.field + kept;
          if (!next.has(id)) next.set(id, { field: o.field, a: kept, b: queue[n + 2] ?? 'r', way, w: weigh(o.field) });
        }
      }
    }
    front = [...next.values()].sort((p, q) => p.w - q.w).slice(0, beam);
  }
  return null;
}

/** An ordinary player: looks one shot ahead, and misses the best shot now and then. */
export function stroll(field, queue, shots, rnd, slip = 0.25) {
  let a = queue[0], b = queue[1];
  for (let n = 0; n < shots; n++) {
    const all = [];
    for (const swap of [false, true]) for (const to of reach(field)) {
      const o = land(field, to.cell, swap ? b : a);
      all.push({ field: o.field, swap, w: weigh(o.field) + rnd() });
    }
    all.sort((p, q) => p.w - q.w);
    const pick = all[rnd() < slip ? Math.floor(rnd() * Math.min(12, all.length)) : 0];
    field = pick.field;
    if (!bugs(field)) return shots - n - 1;
    if (pick.swap) b = a;
    a = b;
    b = queue[n + 2] ?? 'r';
  }
  return -1;
}
