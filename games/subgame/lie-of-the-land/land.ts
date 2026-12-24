// Lie of the Land: the ground, the rain, the houses and the orders. Knows nothing of pictures or the engine.

export const N = 6, CELLS = N * N;
/** Heights 0 to 5; EMPTY has no ground yet, WALL never gets any. Neither is a neighbour for anything. */
export const EMPTY = -1, WALL = -2;
export type Board = number[];
/** Up, right, down, left: also the order in which water chooses between neighbours of the same height. */
export const near: number[][] = Array.from({ length: CELLS }, (_, i) => { const x = i % N, y = Math.floor(i / N); return [y > 0 ? i - N : -1, x < N - 1 ? i + 1 : -1, y < N - 1 ? i + N : -1, x > 0 ? i - 1 : -1]; });
const edge = Array.from({ length: CELLS }, (_, i) => near[i].includes(-1));

// ───────── Laying ─────────
/** Lowest and highest ground that may stand here; from > to means nothing fits any more. */
export function fits(b: Board, i: number): [number, number] {
  let from = 0, to = 5;
  for (const j of near[i]) if (j >= 0 && b[j] >= 0) { from = Math.max(from, b[j] - 1); to = Math.min(to, b[j] + 1); }
  return [from, to];
}
export function may(b: Board, i: number, h: number): boolean {
  if (b[i] !== EMPTY) return false;
  for (const j of near[i]) if (j >= 0 && b[j] >= 0 && Math.abs(b[j] - h) > 1) return false;
  return true;
}
export const anywhere = (b: Board, h: number): boolean => b.some((_, i) => may(b, i, h));

/** How many pieces of each height, 0 to 5: forty in all. */
export const DECK = [5, 8, 9, 8, 6, 4];
export function rng(seed: number): () => number { let s = seed >>> 0; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export function shuffled(counts: number[], r: () => number): number[] {
  const l = counts.flatMap((n, h) => Array<number>(n).fill(h));
  for (let i = l.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [l[i], l[j]] = [l[j], l[i]]; }
  return l;
}

// ───────── Rain ─────────
export interface Flow {
  /** Where the water of a cell goes: a cell, OUT over the edge, or STAY in a lake. */
  to: number[];
  /** How much passes, its own drop of rain included. */
  water: number[];
  /** Number of the lake a cell belongs to, or -1. */
  lake: number[];
  /** Cells from the source down. */
  order: number[];
}
export const OUT = -1, STAY = -2, NONE = -3;
export function rain(b: Board): Flow {
  const to = Array<number>(CELLS).fill(NONE), water = Array<number>(CELLS).fill(0), lake = Array<number>(CELLS).fill(-1), far = Array<number>(CELLS).fill(0), seen = Array<boolean>(CELLS).fill(false), flats: number[][] = [];
  for (let s = 0; s < CELLS; s++) {
    if (b[s] < 0 || seen[s]) continue;
    const flat = [s]; seen[s] = true;
    for (let q = 0; q < flat.length; q++) for (const j of near[flat[q]]) if (j >= 0 && !seen[j] && b[j] === b[s]) { seen[j] = true; flat.push(j); }
    flats.push(flat);
    // A cell with lower ground beside it lets the water of the whole flat out; without one, the edge of the map does.
    let front: number[] = [];
    for (const i of flat) { let best = -1; for (const j of near[i]) if (j >= 0 && b[j] >= 0 && b[j] < b[i] && (best < 0 || b[j] < b[best])) best = j; if (best >= 0) { to[i] = best; front.push(i); } }
    if (!front.length) { front = flat.filter((i) => edge[i]); for (const i of front) to[i] = OUT; }
    if (!front.length) { for (const i of flat) to[i] = STAY; continue; }
    for (let q = 0; q < front.length; q++) for (const j of near[front[q]]) if (j >= 0 && b[j] === b[s] && to[j] === NONE) { to[j] = front[q]; far[j] = far[front[q]] + 1; front.push(j); }
    // Of two ways of the same length the first in the order up, right, down, left.
    for (const i of flat) if (far[i]) for (const j of near[i]) if (j >= 0 && b[j] === b[i] && far[j] === far[i] - 1) { to[i] = j; break; }
  }
  const order = b.map((_, i) => i).filter((i) => b[i] >= 0).sort((p, q) => b[q] - b[p] || far[q] - far[p]);
  for (const i of order) { water[i]++; if (to[i] >= 0) water[to[i]] += water[i]; }
  let n = 0;
  for (const f of flats) if (to[f[0]] === STAY && f.reduce((s, i) => s + water[i], 0) - f.length >= 3) { for (const i of f) lake[i] = n; n++; }
  return { to, water, lake, order };
}

export interface Tally { flow: Flow; /** The longest river, from its source. */ river: number[]; lakes: number[][]; springs: number[]; holes: number; /** The map maker's thanks for a river and a lake in one land. */ both: number; total: number }
export const PER = { river: 3, lake: 4, spring: 3, hole: 2 };
export const isRiver = (f: Flow, i: number): boolean => f.water[i] >= 3 && f.lake[i] < 0 && f.to[i] !== STAY;
export function tally(b: Board, o?: Order): Tally {
  const flow = rain(b), long = Array<number>(CELLS).fill(0), lakes: number[][] = [], springs: number[] = [];
  let top = -1, holes = 0;
  for (let q = flow.order.length - 1; q >= 0; q--) { const i = flow.order[q], t = flow.to[i]; if (isRiver(flow, i)) { long[i] = 1 + (t >= 0 ? long[t] : 0); if (top < 0 || long[i] >= long[top]) top = i; } }
  for (let i = 0; i < CELLS; i++) {
    if (b[i] === EMPTY) holes++;
    if (flow.lake[i] >= 0) (lakes[flow.lake[i]] ??= []).push(i);
    if (b[i] >= 4 && near[i].every((j) => j < 0 || b[j] < b[i])) springs.push(i);
  }
  const river: number[] = [];
  for (let i = top; i >= 0 && isRiver(flow, i); i = flow.to[i]) river.push(i);
  const both = o?.both && river.length > 5 && lakes.length ? o.both : 0;
  return { flow, river, lakes, springs, holes, both, total: both + river.length * PER.river + lakes.reduce((s, l) => s + l.length, 0) * (o?.lake ?? PER.lake) + springs.length * PER.spring - holes * PER.hole };
}

// ───────── Houses, placed after the rain ─────────
export type House = 'orchard' | 'wheel' | 'ferry' | 'inn' | 'lookout';
export type Tool = 'tray' | 'shovel';
export const HOUSES: House[] = ['orchard', 'wheel', 'ferry', 'inn', 'lookout'];
export function worth(b: Board, f: Flow, what: House, i: number): number {
  if (b[i] < 0) return 0;
  const l = near[i].filter((j) => j >= 0 && b[j] >= 0);
  switch (what) {
    case 'orchard': return 2 * l.filter((j) => b[j] === b[i]).length;
    case 'wheel': return Math.floor(f.water[i] / 3);
    case 'ferry': return isRiver(f, i) ? 2 * l.filter((j) => b[j] > b[i] && !isRiver(f, j)).length : 0;
    case 'inn': return 2 * new Set(l.map((j) => b[j])).size;
    case 'lookout': { let n = 0; for (let d = 0; d < 4; d++) for (let j = near[i][d]; j >= 0 && b[j] >= 0 && b[j] < b[i]; j = near[j][d]) n++; return n; }
  }
}
/** The best seats for these houses, one a cell. */
export function seats(b: Board, f: Flow, l: House[]): { at: Partial<Record<House, number>>; total: number } {
  const top = l.map((h) => b.map((_, i) => ({ i, v: worth(b, f, h, i) })).filter((c) => c.v > 0).sort((p, q) => q.v - p.v).slice(0, 6));
  let best = { at: {} as Partial<Record<House, number>>, total: -1 };
  const go = (n: number, used: number[], total: number): void => {
    if (n === l.length) { if (total > best.total) best = { at: Object.fromEntries(l.map((h, k) => [h, used[k]]).filter(([, i]) => (i as number) >= 0)), total }; return; }
    for (const c of top[n]) if (!used.includes(c.i)) go(n + 1, [...used, c.i], total + c.v);
    go(n + 1, [...used, -1], total);
  };
  go(0, [], 0); return best;
}

// ───────── Orders ─────────
export type Who = 'tea' | 'goose' | 'fruit' | 'fisher' | 'boat' | 'miller' | 'quarry' | 'inn' | 'lotus' | 'map';
export interface Order { who: Who; goal: number; /** Ground that lies there from the beginning: cell and height. */ start: [number, number][]; /** Pieces that cannot be changed look like rock. */ rock?: boolean; wall?: number[]; deck?: number[]; /** Points a lake cell gives here. */ lake?: number; /** Points for a river of six and a lake together. */ both?: number }
const at = (x: number, y: number): number => y * N + x;
const plain: [number, number][] = [[at(2, 2), 2]];
export const ORDERS: Order[] = [
  { who: 'tea', goal: 12, start: plain }, { who: 'tea', goal: 15, start: plain },
  { who: 'goose', goal: 17, start: [[at(2, 1), 4]] }, { who: 'goose', goal: 19, start: [[at(3, 2), 4]] },
  { who: 'fruit', goal: 21, start: plain }, { who: 'fruit', goal: 23, start: plain },
  { who: 'fisher', goal: 24, start: [[at(2, 1), 2], [at(3, 2), 2], [at(2, 3), 2], [at(1, 2), 2]] }, { who: 'fisher', goal: 25, start: [[at(3, 2), 2], [at(4, 3), 2], [at(3, 4), 2], [at(2, 3), 2]] },
  { who: 'boat', goal: 24, start: [[at(2, 2), 5]], rock: true }, { who: 'boat', goal: 25, start: [[at(3, 3), 5]], rock: true },
  { who: 'miller', goal: 30, start: plain }, { who: 'miller', goal: 31, start: plain },
  { who: 'quarry', goal: 31, start: [[at(0, 2), 5], [at(5, 3), 5]], rock: true, deck: [5, 6, 9, 8, 8, 4] }, { who: 'quarry', goal: 32, start: [[at(0, 1), 5], [at(5, 4), 5]], rock: true, deck: [5, 6, 9, 8, 8, 4] },
  { who: 'inn', goal: 34, start: [[at(2, 1), 3]], wall: [at(1, 3), at(2, 3), at(3, 3), at(4, 3)] }, { who: 'inn', goal: 35, start: [[at(3, 1), 3]], wall: [at(1, 2), at(2, 2), at(3, 2), at(4, 2)] },
  { who: 'lotus', goal: 41, start: [[at(1, 1), 1], [at(4, 4), 1]], deck: [6, 10, 10, 8, 4, 2], lake: 6 }, { who: 'lotus', goal: 42, start: [[at(4, 1), 1], [at(1, 4), 1]], deck: [6, 10, 10, 8, 4, 2], lake: 6 },
  { who: 'map', goal: 43, start: plain, both: 5 }, { who: 'map', goal: 46, start: plain, both: 5 },
];
/** Whoever comes back with a dry land is asked for two points less, five times at most. */
export const asked = (n: number, misses: number): number => ORDERS[n].goal - 2 * Math.min(5, misses);
export const pay = (n: number): number => 20 + 3 * (n + 1);
export const PRICES: Record<House | Tool, number> = { tray: 40, orchard: 80, shovel: 120, wheel: 160, ferry: 210, inn: 260, lookout: 310 };
export const GOODS = Object.keys(PRICES) as (House | Tool)[];
export function begin(o: Order): Board { const b = Array<number>(CELLS).fill(EMPTY); for (const [i, h] of o.start) b[i] = h; for (const i of o.wall ?? []) b[i] = WALL; return b; }

// ───────── Twenty-four ways a land can turn out ─────────
export const STAMPS = ['river6', 'river8', 'river10', 'river12', 'lake', 'lakes', 'wide', 'spring', 'springs', 'three', 'full', 'two', 'middle', 'orchard', 'intoLake', 'oneMouth', 'stairs', 'across', 'meet', 'great', 'straight', 'snake', 'terrace', 'village'] as const;
export type Stamp = (typeof STAMPS)[number];
export function stamps(b: Board, t: Tally, homes: Partial<Record<House, number>>): Stamp[] {
  const { river: r, flow: f, lakes, springs } = t, out: Stamp[] = [], put = (s: Stamp, yes: boolean): void => { if (yes) out.push(s); }, n = r.length;
  const step = r.slice(1).map((c, k) => c - r[k]), end = n ? r[n - 1] : -1, X = (i: number): number => i % N, Y = (i: number): number => Math.floor(i / N);
  put('river6', n >= 6); put('river8', n >= 8); put('river10', n >= 10); put('river12', n >= 12);
  put('lake', lakes.length > 0); put('lakes', lakes.length > 1); put('wide', lakes.some((l) => l.length > 2));
  put('spring', springs.length > 0); put('springs', springs.length > 1); put('three', springs.length > 2);
  put('full', t.holes === 0);
  const mouths = b.map((_, i) => i).filter((i) => f.to[i] === OUT && f.water[i] >= 3), length = (i: number): number => { let m = 0; for (const j of near[i]) if (j >= 0 && f.to[j] === i && isRiver(f, j)) m = Math.max(m, length(j)); return m + 1; };
  put('two', mouths.filter((i) => length(i) >= 4).length > 1);
  put('middle', r.filter((i) => X(i) > 1 && X(i) < 4 && Y(i) > 1 && Y(i) < 4).length > 1 && f.to[end] === OUT);
  put('orchard', homes.orchard !== undefined && near[homes.orchard].filter((j) => j >= 0 && isRiver(f, j)).length > 2);
  put('intoLake', n >= 4 && f.to[end] >= 0 && f.lake[f.to[end]] >= 0);
  put('oneMouth', t.holes < 3 && b.filter((_, i) => f.to[i] === OUT).length === 1);
  let fall = 0, run = 1, best = 1, turns = 0; let falls = 0;
  for (let k = 1; k < n; k++) { fall = b[r[k]] < b[r[k - 1]] ? fall + 1 : 0; falls = Math.max(falls, fall); if (k > 1) { if (step[k - 1] === step[k - 2]) { run++; } else { run = 1; turns++; } best = Math.max(best, run); } }
  put('stairs', falls > 3);
  put('across', (r.some((i) => X(i) === 0) && r.some((i) => X(i) === N - 1)) || (r.some((i) => Y(i) === 0) && r.some((i) => Y(i) === N - 1)));
  put('meet', b.some((_, i) => near[i].filter((j) => j >= 0 && f.to[j] === i && isRiver(f, j)).length > 1));
  put('great', f.water.some((v) => v >= 20)); put('straight', best > 3); put('snake', turns > 4);
  const seen = new Set<number>(); let wide = 0;
  for (let s = 0; s < CELLS; s++) if (b[s] >= 0 && !seen.has(s)) { const l = [s]; seen.add(s); for (let q = 0; q < l.length; q++) for (const j of near[l[q]]) if (j >= 0 && !seen.has(j) && b[j] === b[s]) { seen.add(j); l.push(j); } wide = Math.max(wide, l.length); }
  put('terrace', wide > 6);
  put('village', HOUSES.every((h) => homes[h] !== undefined && worth(b, f, h, homes[h]!) > 3));
  return out;
}
