// A house in section: rooms on a grid, which of their walls can take a door, and the way through them. Pure data, no picture.

/** A room is RW wide and RH high (a slab of 0.4 included); lengths are in steps, the heroine is 1.3 tall and runs 5 a second. */
export const RW = 7, RH = 4.5, TOP = 4.1;
export const L = 0, R = 1, U = 2, D = 3;
export type Side = 0 | 1 | 2 | 3;
export const back = (s: Side): Side => (s === 0 ? 1 : s === 1 ? 0 : s === 2 ? 3 : 2);
export const bit = (s: Side): number => 1 << s;

/**
 * One room, as plain data. `b` bits of sides that take no door (1 left, 2 right, 4 ceiling, 8 floor), `m` those of them that are mirrors, `f` false walls that fall over,
 * `c` x of something to climb (0 none), `h` x of the collectors' hatch, `t` what stands in it, `w` water 0..1.
 */
export interface Plan { b: number; m?: number; f?: number; c?: number; h: number; t?: 'spring' | 'cold' | 'hot' | 'steam' | 'wind' | 'hole' | 'horse' | 'guard' | 'doll' | 'bare'; w?: number }
export type Goal = 'cat' | 'bell' | 'valve' | 'hotvalve' | 'tub' | 'key' | 'lamp' | 'old' | 'gear' | 'friend' | 'exit' | 'door' | 'chair';
export type Kind = 'man' | 'fat' | 'ladder' | 'whistle' | 'small' | 'mason' | 'lord';
export interface Level {
  cols: number; rows: number; rooms: (Plan | null)[]; start: number; goals: [Goal, number, number][]; quiet: [number, number] | null; par: number; time: number;
  men: Kind[]; turn?: { rings: number[][]; every: number }; dark?: number; thief?: number[]; rush?: boolean; puts?: number;
}
export const at = (l: { cols: number }, c: number, r: number): number => r * l.cols + c;
/** The place beside `p`, or -1. Row 0 is the lowest. */
export function beside(l: { cols: number; rows: number }, p: number, s: Side): number {
  const c = p % l.cols, r = Math.floor(p / l.cols);
  return s === 0 ? (c > 0 ? p - 1 : -1) : s === 1 ? (c < l.cols - 1 ? p + 1 : -1) : s === 2 ? (r < l.rows - 1 ? p + l.cols : -1) : r > 0 ? p - l.cols : -1;
}
/** Can a door go from place `p` through side `s`? (without reach: the ceiling also needs something to climb) */
export function opens(l: { cols: number; rows: number }, rooms: (Plan | null)[], p: number, s: Side): boolean {
  const q = beside(l, p, s), a = rooms[p], b = q < 0 ? null : rooms[q]; return !!a && !!b && !(a.b & bit(s)) && !(b.b & bit(back(s)));
}
export const climbs = (a: Plan): boolean => !!a.c || a.t === 'horse' || (a.w ?? 0) > 0.45;
export function ways(l: { cols: number; rows: number }, rooms: (Plan | null)[], p: number): [Side, number][] {
  const out: [Side, number][] = [], a = rooms[p]; if (!a) return out;
  for (const s of [0, 1, 2, 3] as Side[]) { const q = beside(l, p, s); if (q < 0 || !rooms[q]) continue; if (opens(l, rooms, p, s) && (s !== 2 || climbs(a))) out.push([s, q]); else if (s < 2 && ((a.f ?? 0) & bit(s) || (rooms[q]!.f ?? 0) & bit(back(s)))) out.push([s, q]); else if (s === 3 && a.t === 'hole') out.push([s, q]); }
  return out;
}
/** Steps from `p` to every place, -1 where one never gets. */
export function far(l: { cols: number; rows: number }, rooms: (Plan | null)[], p: number): number[] { const d = rooms.map(() => -1), q = [p]; d[p] = 0; for (let i = 0; i < q.length; i++) for (const [, n] of ways(l, rooms, q[i])) if (d[n] < 0) { d[n] = d[q[i]] + 1; q.push(n); } return d; }
/** The rooms after a ring has moved on by one: what was in ring[i] is then in ring[i + 1]. */
export function turned<T>(rooms: T[], rings: number[][]): T[] { const n = [...rooms]; for (const r of rings) r.forEach((p, i) => { n[r[(i + 1) % r.length]] = rooms[p]; }); return n; }
/** The next side to take from `p` to `goal`, or null. With turning rooms this looks only at how they stand now. */
export function route(l: { cols: number; rows: number }, rooms: (Plan | null)[], p: number, goal: number, bad?: (p: number, s: Side) => number): [Side, number] | null {
  const cost = rooms.map(() => 1e9), from: ([Side, number, number] | null)[] = rooms.map(() => null), open = new Set([p]); cost[p] = 0;
  while (open.size) { let b = -1; for (const o of open) if (b < 0 || cost[o] < cost[b]) b = o; open.delete(b); if (b === goal) break; for (const [s, n] of ways(l, rooms, b)) { const c = cost[b] + 1 + (s === 2 ? 0.3 : 0) + (bad ? bad(b, s) : 0); if (c < cost[n]) { cost[n] = c; from[n] = [s, n, b]; open.add(n); } } }
  let q = goal; if (cost[goal] > 1e8 || p === goal) return null; for (;;) { const f = from[q]!; if (f[2] === p) return [f[0], f[1]]; q = f[2]; }
}
export const income = (i: number): number => 12 + 2 * i;
export type Fit = 'pulley' | 'pad' | 'spring' | 'handle' | 'oil' | 'flap' | 'tin' | 'bolt' | 'bell' | 'double';
export const FITS: { id: Fit; cost: number }[] = [{ id: 'pulley', cost: 40 }, { id: 'pad', cost: 60 }, { id: 'spring', cost: 90 }, { id: 'handle', cost: 120 }, { id: 'oil', cost: 160 }, { id: 'flap', cost: 200 }, { id: 'tin', cost: 250 }, { id: 'bolt', cost: 300 }, { id: 'bell', cost: 360 }, { id: 'double', cost: 420 }];
