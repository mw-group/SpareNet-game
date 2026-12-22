// Two programs that play Tide Solitaire: one that knows the stock and looks for the best way,
// and one that plays like a careful person, who sees the beach but not the stock.
import { bail, canTake, covers, free, startOf, stockLeft, stuck, take, turn } from './rules.ts';

/** Every step a player can take: [kind, place, state after]. */
export function steps(d, s, cover) {
  const out = [];
  for (let i = 0; i < d.cards.length; i++) if (canTake(d, s, i, cover)) out.push(['take', i, take(d, s, i)]);
  if (s.buckets > 0 && s.water > 0) out.push(['bail', -1, bail(s)]);
  if (stockLeft(d, s) > 0) out.push(['turn', -1, turn(d, s)]);
  return out;
}

/** The way that clears the beach with the most cards left in the stock, as far as the beam sees, or null. */
export function solve(d, width = 1500) {
  const cover = covers(d.layout);
  let front = [{ s: startOf(d), way: null }];
  let best = null;
  const seen = new Set();
  const worth = (f) => f.s.left * 3 + f.s.next * 2.2 + f.s.water * 0.4 - f.s.buckets * 1.5 - Math.min(4, f.s.chain) * 0.2;
  while (front.length) {
    const next = [];
    for (const f of front) for (const [kind, i, s] of steps(d, f.s, cover)) {
      const way = { kind, i, up: f.way };
      if (!s.left) { if (!best || stockLeft(d, s) > stockLeft(d, best.s)) best = { s, way }; continue; }
      if (best && stockLeft(d, s) <= stockLeft(d, best.s)) continue;
      const id = s.taken.map((t) => (t ? 1 : 0)).join('') + [s.open, s.next, s.water, s.buckets, s.chain % 5].join();
      if (seen.has(id)) continue;
      seen.add(id);
      next.push({ s, way });
    }
    next.sort((a, b) => worth(a) - worth(b));
    front = next.slice(0, width);
  }
  if (!best) return null;
  const way = [];
  for (let w = best.way; w; w = w.up) way.push(w.kind === 'take' ? w.i : w.kind);
  return { left: stockLeft(d, best.s), points: best.s.points, way: way.reverse() };
}

/** Plays one deal the way a careful person does, looking `deep` cards ahead. Returns the last state. */
export function person(d, roll, deep = 4, slip = 0.12) {
  const cover = covers(d.layout);
  let s = startOf(d);
  const value = (t) => -t.left * 4 - t.water * 0.7 + t.buckets * 1.2 + d.cards.filter((c, i) => free(t, i, cover) && d.layout.places[i].row >= t.water).length * 0.8;
  const ahead = (t, n) => {
    let v = t.left ? value(t) : 1000;
    if (n && t.left) for (const [kind, , u] of steps(d, t, cover)) if (kind !== 'turn') v = Math.max(v, ahead(u, n - 1));
    return v;
  };
  while (s.left && !stuck(d, s, cover)) {
    const can = steps(d, s, cover).filter(([k]) => k !== 'turn');
    const stay = value(s) + 1;
    const rated = can.map(([, , t]) => ({ t, v: ahead(t, deep - 1) + (roll() < slip ? roll() * 8 : 0) })).sort((a, b) => b.v - a.v);
    if (rated.length && (rated[0].v > stay || !stockLeft(d, s))) s = rated[0].t;
    else if (stockLeft(d, s)) s = turn(d, s);
    else break;
  }
  return s;
}
