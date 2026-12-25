// The square as numbers: who wears what, who marches, what it is worth. Nothing here knows about the screen.
// Cells run row by row from the back of the square; the last row stands in front. Parts: 0 hat, 1 scarf, 2 shoes, five kinds each.

/** what: 0 anybody, 1 asleep, 2 the hat does not come off, 3 goes with everybody, 4 the player's own figure. */
export interface Person { wear: [number, number, number]; what: number; id: number }
export interface Night {
  cols: number; rows: number;
  /** The kinds that come tonight, for each part. */
  kinds: [number[], number[], number[]];
  moves: number; sleep: number; stuck: number; wild: number; orders: number; goal: number; full: number;
}
const N = (cols: number, rows: number, hats: number[], scarves: number[], shoes: number[], moves: number, sleep: number, stuck: number, wild: number, orders: number, goal: number, full: number): Night =>
  ({ cols: cols, rows: rows, kinds: [hats, scarves, shoes], moves: moves, sleep: sleep / 100, stuck: stuck / 100, wild: wild / 100, orders: orders, goal: goal, full: full });
export const NIGHTS: Night[] = [
  N(6, 5, [0, 1, 2], [0, 1, 2], [0, 1, 2], 8, 0, 0, 0, 0, 320, 520),
  N(6, 5, [0, 1, 2, 4], [0, 3, 2], [0, 1, 3], 9, 0, 0, 0, 0, 260, 530),
  N(6, 5, [0, 3, 2, 4], [1, 3, 4], [2, 1, 3], 11, 0, 0, 0, 1, 330, 680),
  N(7, 6, [0, 1, 3, 4], [0, 1, 2], [0, 2, 4], 12, 0, 0, 0, 1, 490, 760),
  N(7, 6, [1, 2, 3, 4], [0, 2, 3], [1, 3, 4], 13, 8, 0, 0, 1, 550, 860),
  N(7, 6, [0, 1, 2, 3], [1, 2, 4], [0, 2, 3], 15, 8, 0, 0, 2, 740, 1090),
  N(7, 6, [0, 1, 2, 4], [0, 3, 4], [1, 2, 4], 16, 8, 10, 0, 2, 820, 1180),
  N(7, 6, [0, 2, 3, 4], [0, 1, 3], [0, 1, 4], 17, 8, 10, 4, 2, 970, 1340),
  N(7, 6, [0, 1, 3, 4], [0, 1, 2, 3], [0, 2, 3], 20, 8, 10, 4, 2, 950, 1390),
  N(7, 6, [1, 2, 3, 4], [0, 1, 3, 4], [1, 3, 4], 22, 8, 10, 5, 3, 1200, 1660),
  N(7, 6, [0, 1, 2, 3], [0, 2, 3, 4], [0, 1, 2], 24, 12, 12, 5, 3, 1300, 1800),
  N(7, 7, [0, 1, 2, 4], [0, 1, 3], [0, 2, 4], 26, 10, 10, 5, 3, 1800, 2200),
];
/** After the twelve nights: an endless Sunday, and forty borrowings with yourself on the square. */
export const SUNDAY: Night = N(7, 6, [0, 1, 2, 3], [0, 1, 3], [0, 1, 2], 0, 0, 0, 3, 0, 0, 0);
export const MYSELF: Night = N(7, 6, [0, 1, 2, 4], [0, 1, 2], [0, 1, 2], 40, 5, 5, 3, 0, 0, 0);

export type Dice = () => number;
export const dice = (seed: number): Dice => { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };

export interface Team { cells: number[]; same: number[]; points: number; mine: boolean }
export interface Order { part: number; kind: number; done: boolean }
export interface Square { night: Night; people: Person[]; orders: Order[]; score: number; left: number; next: number; roll: Dice }

const PAIRS = [[0, 1], [0, 2], [1, 2]];

export function newcomer(q: Square): Person {
  const { night, roll } = q, pick = (l: number[]): number => l[Math.floor(roll() * l.length)], v = roll();
  const what = v < night.sleep ? 1 : v < night.sleep + night.stuck ? 2 : v < night.sleep + night.stuck + night.wild ? 3 : 0;
  return { wear: [pick(night.kinds[0]), pick(night.kinds[1]), pick(night.kinds[2])], what: what, id: q.next++ };
}
/** A fresh square on which nobody marches yet and at least three borrowings lead to a team. */
export function open(night: Night, orderPoints: number, seed: number, me?: [number, number, number]): Square {
  const q: Square = { night: night, people: [], orders: [], score: 0, left: night.moves, next: 1, roll: dice(seed) };
  void orderPoints;
  for (let go = 0; go < 500; go++) {
    q.people = Array.from({ length: night.cols * night.rows }, () => newcomer(q));
    if (me) q.people[Math.floor(night.cols * (Math.floor(night.rows / 2) + 0.5))] = { wear: me.slice() as [number, number, number], what: 4, id: q.next++ };
    if (!teams(q).length && lends(q).length >= 3) break;
  }
  const parts = [0, 1, 2].sort(() => q.roll() - 0.5);
  for (let i = 0; i < night.orders; i++) { const p = parts[i % 3], l = night.kinds[p]; q.orders.push({ part: p, kind: l[Math.floor(q.roll() * l.length)], done: false }); }
  return q;
}

/** What two people have alike when they stand in one team: whoever goes with everybody has all alike. */
const fits = (a: Person, w: (number | null)[], pair: number[]): boolean => a.what === 3 || pair.every((p) => w[p] === null || a.wear[p] === w[p]);

/** All teams that can march now, the best first, none sharing a person with a better one. */
export function teams(q: { night: Night; people: Person[] }): Team[] {
  const { cols, rows } = q.night, found: Team[] = [];
  const line = (cells: number[]): void => {
    for (const pair of PAIRS) for (let i = 0; i + 2 < cells.length; i++) {
      const w: (number | null)[] = [null, null, null], run: number[] = [];
      for (let k = i; k < cells.length; k++) {
        const a = q.people[cells[k]];
        if (!a || !fits(a, w, pair)) break;
        if (a.what !== 3) for (const p of pair) w[p] = a.wear[p];
        run.push(cells[k]);
      }
      if (run.length < 3) continue;
      const known = run.map((c) => q.people[c]).filter((a) => a.what !== 3);
      if (!known.length) continue;
      const third = 3 - pair[0] - pair[1], all = known.every((a) => a.wear[third] === known[0].wear[third]), n = run.length;
      found.push({ cells: run, same: all ? [0, 1, 2] : pair.slice(), points: 10 * n + 10 * (n - 3) + (all ? 30 : 0), mine: known.some((a) => a.what === 4) });
    }
  };
  for (let y = 0; y < rows; y++) line(Array.from({ length: cols }, (_v, x) => y * cols + x));
  for (let x = 0; x < cols; x++) line(Array.from({ length: rows }, (_v, y) => y * cols + x));
  found.sort((a, b) => b.points - a.points);
  const taken = new Set<number>(), out: Team[] = [];
  for (const t of found) if (t.cells.every((c) => !taken.has(c))) { out.push(t); t.cells.forEach((c) => taken.add(c)); }
  return out;
}

/** Why part `p` cannot go from a to b: 0 it can, 1 somebody sleeps, 2 a hat is stuck, 3 both have the same, 4 not neighbours. */
export function refuses(q: Square, a: number, b: number, p: number): number {
  const c = q.night.cols, near = (Math.abs(a - b) === 1 && Math.floor(a / c) === Math.floor(b / c)) || Math.abs(a - b) === c, x = q.people[a], y = q.people[b];
  if (!near || !x || !y) return 4;
  if (x.what === 1 || y.what === 1) return 1;
  if (p === 0 && (x.what === 2 || y.what === 2)) return 2;
  return x.wear[p] === y.wear[p] ? 3 : 0;
}
export function swap(q: Square, a: number, b: number, p: number): void { const x = q.people[a].wear, y = q.people[b].wear, h = x[p]; x[p] = y[p]; y[p] = h; }

export interface Lend { a: number; b: number; part: number; worth: number; teams: number }
/** Every borrowing that makes somebody march, with what it is worth at once. */
export function lends(q: Square): Lend[] {
  const { cols } = q.night, out: Lend[] = [];
  for (let a = 0; a < q.people.length; a++) for (const b of [a + 1, a + cols]) for (let p = 0; p < 3; p++) {
    if (b >= q.people.length || refuses(q, a, b, p)) continue;
    swap(q, a, b, p);
    const t = teams(q);
    if (t.length) out.push({ a: a, b: b, part: p, worth: t.reduce((n, x) => n + x.points + orderOf(q, x).length * 50, 0) + (t.length > 1 ? 60 : 0), teams: t.length });
    swap(q, a, b, p);
  }
  return out;
}
/** Lines of the programme this team would cross out. */
export const orderOf = (q: Square, t: Team): Order[] => { const w = q.people[t.cells.find((c) => q.people[c].what !== 3) as number].wear; return q.orders.filter((o) => !o.done && t.same.includes(o.part) && w[o.part] === o.kind); };

export interface Step { teams: Team[]; points: number[]; twice: boolean; orders: Order[]; woke: number[]; /** For each cell where its new person stood before; negative: that many rows behind the square. */ from: number[]; gone: Person[][] }
/** One wave: whoever can march leaves, the others move up, newcomers fill the back. `wave` counts from 0. */
export function march(q: Square, wave: number, orderPoints: number): Step | null {
  const list = teams(q);
  if (!list.length) return null;
  const { cols, rows } = q.night, gone = new Set<number>(), done: Order[] = [], points: number[] = [], out: Person[][] = [];
  for (const t of list) {
    let p = t.points + wave * 10;
    for (const o of orderOf(q, t)) { o.done = true; done.push(o); p += orderPoints; }
    points.push(p); q.score += p;
    out.push(t.cells.map((c) => q.people[c]));
    t.cells.forEach((c) => gone.add(c));
  }
  const twice = wave === 0 && list.length > 1;
  if (twice) q.score += 60;
  const woke: number[] = [];
  q.people.forEach((a, c) => { if (a.what === 1 && !gone.has(c) && [c % cols ? c - 1 : -1, c % cols < cols - 1 ? c + 1 : -1, c - cols, c + cols].some((k) => gone.has(k))) { a.what = 0; woke.push(a.id); } });
  const from = new Array<number>(cols * rows).fill(0), now = q.people.slice();
  const me = [...gone].map((c) => now[c]).find((a) => a.what === 4);
  for (let x = 0; x < cols; x++) {
    let y = rows - 1, behind = 0;
    for (let r = rows - 1; r >= 0; r--) { const c = r * cols + x; if (!gone.has(c)) { q.people[y * cols + x] = now[c]; from[y * cols + x] = c; y--; } }
    for (; y >= 0; y--) { behind++; q.people[y * cols + x] = newcomer(q); from[y * cols + x] = -behind; }
  }
  // The player's own figure walks round the square and joins again at the back.
  if (me) { const free = from.map((f, c) => (f < 0 ? c : -1)).filter((c) => c >= 0), c = free[Math.floor(q.roll() * free.length)]; q.people[c] = { ...me, id: me.id }; }
  return { teams: list, points: points, twice: twice, orders: done, woke: woke, from: from, gone: out };
}
/** Nobody can help anybody: the front row goes home and a new one comes. Costs nothing. */
export function frontHome(q: Square): Person[] {
  const { cols } = q.night, me = q.people.slice(-cols).find((a) => a.what === 4), out = q.people.splice(-cols), fresh = Array.from({ length: cols }, () => newcomer(q));
  if (me) fresh[Math.floor(q.roll() * cols)] = me;
  q.people.unshift(...fresh);
  return out;
}
/** The three things of a team as one number of the family photo, 0 to 124. */
export const album = (w: number[]): number => w[0] * 25 + w[1] * 5 + w[2];
export const orderWorth = (night: number): number => 40 + 10 * night;
export const candy = (score: number, night: number, passed: boolean): number => Math.floor(score / 50) + (passed ? 4 + night : 0);
/** One more borrowing at the end, for candy: dearer each time. */
export const FAVOUR = [6, 10, 14];
