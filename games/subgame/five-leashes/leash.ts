// Walked by Five Dogs: the rules. No pictures in here. Five leashes run from one hand to five places; the tangle is a list
// of crossings, the oldest first.
import { WALKS } from './walks';

export { WALKS };
/** One crossing: between places `i` and `i + 1`; `s` is 1 when the leash that came from the left lies on top, else -1. */
export interface Cross { i: number; s: 1 | -1; /** Which dog made it, and in which event: only for telling. */ by?: number; n?: number }
export const DOGS = 5, FULL = 8, SITS = 2, TEASE = 2, LEAVE = 4;
/** Whistles saved up at most. */
export const POCKET = 3;

/** The dogs from left to right, as the crossings leave them. */
export function order(w: readonly Cross[]): number[] { const o = [0, 1, 2, 3, 4]; for (const c of w) [o[c.i], o[c.i + 1]] = [o[c.i + 1], o[c.i]]; return o; }
/** The crossing that a new one at `i` with `s` takes away, or -1. The leash that is on top has to stay on top. */
export function match(w: readonly Cross[], i: number, s: number): number { for (let k = w.length - 1; k >= 0; k--) { const d = Math.abs(w[k].i - i); if (d === 0) return w[k].s === -s ? k : -1; if (d === 1) return -1; } return -1; }
/** Adds a crossing; two that undo each other both vanish. */
export function add(w: Cross[], c: Cross): boolean { const k = match(w, c.i, c.s); if (k >= 0) { w.splice(k, 1); return true; } w.push(c); return false; }
/** Can crossing `k` be undone from the front, or does a later one lie on it? */
export function free(w: readonly Cross[], k: number): boolean { for (let j = k + 1; j < w.length; j++) if (Math.abs(w[j].i - w[k].i) < 2) return false; return true; }
/** The free ones, the newest first. */
export const loose = (w: readonly Cross[]): number[] => w.map((_, k) => k).filter((k) => free(w, k)).reverse();
/** How high every crossing sits when the tangle is pulled tight towards the hand: 0 is next to the hand. */
export function floors(w: readonly Cross[]): number[] { const top = [0, 0, 0, 0, 0]; return w.map((c) => { const f = Math.max(top[c.i], top[c.i + 1]); top[c.i] = top[c.i + 1] = f + 1; return f; }); }

/** The crossings a dog has to pass on the way from place `from` to place `to`. */
export function path(from: number, to: number): number[] { const l: number[] = []; if (to > from) for (let i = from; i < to; i++) l.push(i); else for (let i = from - 1; i >= to; i--) l.push(i); return l; }
/** Going right the runner is the left leash, going left the right one. */
export const sign = (from: number, to: number, over: boolean): 1 | -1 => ((to > from) === over ? 1 : -1);
/** A dog runs; `over[k]` says how it passes its k-th neighbour. Returns how many crossings came undone. */
export function run(w: Cross[], dog: number, to: number, over: readonly boolean[], n = 0): number { const from = order(w).indexOf(dog); let u = 0; path(from, to).forEach((i, k) => { if (add(w, { i, s: sign(from, to, over[k]), by: dog, n })) u++; }); return u; }
/** Where a dog really goes when it wants to place `to` and may already be there. */
export const aim = (w: readonly Cross[], dog: number, to: number): number => { const at = order(w).indexOf(dog); return at !== to ? to : to < 2 ? to + 1 : to - 1; };

export interface Event { dog: number; to: number }
export interface Road { gap: number; leave: number; events: Event[] }
export const roads: Road[] = WALKS.map((r) => ({ gap: r.gap, leave: r.leave, events: [...r.events.matchAll(/(\d)(\d)/g)].map((m) => ({ dog: +m[1], to: +m[2] })) }));

/** What the dogs do for a friend. 0 Mantou, 1 Tiaotiao, 2 Old General, 3 Shuangxi, 4 Dafu. */
export const MEALS = [3, 4, 5, 6, 7];

/** One walk. */
export class Walk {
  readonly road: Road; readonly friends: ReadonlySet<number>; w: Cross[] = []; at = 0; sits = 0; whistles: number; most = 0; undone = 0; used = new Set<number>(); spared = false;
  constructor(road: Road, friends: Iterable<number> = []) { this.road = road; this.friends = new Set(friends); this.whistles = 0; }
  get event(): Event | null { const e = this.road.events[this.at]; return e ? { dog: e.dog, to: aim(this.w, e.dog, e.to) } : null; }
  /** The dog goes. Afterwards there is time for a few whistles. */
  go(over: readonly boolean[]): number { const e = this.event!, u = run(this.w, e.dog, e.to, over, this.at + 1); this.at++; this.undone += u; this.most = Math.max(this.most, u); this.whistles = Math.min(POCKET, this.whistles + this.road.gap); return u; }
  get knotted(): boolean { return this.w.length >= FULL; }
  /** Everybody sits down. Returns the crossings that were combed out, or null when it was once too often. */
  sit(): Cross[] | null { if (this.friends.has(2) && !this.spared) this.spared = true; else this.sits++; if (this.sits > SITS) return null; return this.w.splice(this.friends.has(4) ? 0 : Math.max(0, this.w.length - LEAVE)); }
  /** One whistle: two neighbours change back. */
  undo(k: number): boolean { if (this.whistles < 1 || !free(this.w, k)) return false; this.whistles--; this.w.splice(k, 1); return true; }
  can(dog: number): boolean { return this.friends.has(dog) && !this.used.has(dog) && (dog === 0 || dog === 1 ? this.w.length > 0 : dog === 3); }
  /** Mantou sits down: the two outermost come undone. Shuangxi slows everybody: three whistles. */
  help(dog: number, k = -1): void { this.used.add(dog); if (dog === 0) this.w.splice(Math.max(0, this.w.length - 2)); if (dog === 1 && k >= 0) this.w.splice(k, 1); if (dog === 3) this.whistles = POCKET; }
  get over(): boolean { return this.at >= this.road.events.length; }
  get ok(): boolean { return this.over && this.sits <= SITS && this.w.length <= this.road.leave; }
}

export function dice(seed: number): () => number { let a = (seed ^ 0x9e3779b9) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), a | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// ───────── Whose knot is this? Forty tangles without dogs in a hurry ─────────
export interface Knot { w: Cross[]; runs: number }
export const KNOTS = 40;
const text = (w: readonly Cross[]): string => { const f = floors(w); return w.map((c, k) => f[k] * 8 + c.i + (c.s > 0 ? 100 : 200)).sort((a, b) => a - b).join(','); };
/** Is there a way to undo the tangle in `n` runs? Every run is one dog, all over or all under. */
export function solve(w: readonly Cross[], n: number): { dog: number; to: number; over: boolean }[] | null {
  if (!w.length) return []; if (!n || w.length > n * 4) return null; const seen = new Map<string, number>();
  const go = (v: Cross[], left: number): { dog: number; to: number; over: boolean }[] | null => { if (!v.length) return []; if (!left || v.length > left * 4) return null; const key = text(v); if ((seen.get(key) ?? 0) >= left) return null; seen.set(key, left); const o = order(v); const tries: { v: Cross[]; dog: number; to: number; over: boolean }[] = []; for (let d = 0; d < DOGS; d++) for (let to = 0; to < DOGS; to++) if (o[to] !== d) for (const over of [true, false]) { const c = v.slice(); run(c, d, to, [over, over, over, over]); tries.push({ v: c, dog: d, to, over }); } tries.sort((a, b) => a.v.length - b.v.length); for (const t of tries) { if (t.v.length > v.length + 1) break; const r = go(t.v, left - 1); if (r) return [{ dog: t.dog, to: t.to, over: t.over }, ...r]; } return null; };
  return go(w.slice(), n);
}
/** Tangle number `n`: tied by running backwards, so it can always be undone. */
export function knot(n: number): Knot {
  const runs = [1, 1, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 5, 5, 5, 5][n] ?? 3, d = dice(n * 977 + 5);
  for (;;) { const w: Cross[] = []; let last = -1; for (let k = 0; k < runs; k++) { let dog = last; while (dog === last) dog = Math.floor(d() * 5); last = dog; const at = order(w).indexOf(dog); let to = at; while (to === at) to = Math.floor(d() * 5); const over = d() < 0.5; run(w, dog, to, [over, over, over, over], k + 1); } if (w.length < runs + 1 + (runs > 2 ? 1 : 0) || w.length > 9 || Math.max(...floors(w)) > 7) continue; if (runs < 5 && runs > 1 && solve(w, runs - 1)) continue; return { w, runs }; }
}
/** The park without an end: somebody always wants something, a little faster every ten times. */
export function stroll(seed: number): Road { const d = dice(seed), events: Event[] = []; let last = -1; for (let i = 0; i < 400; i++) { let dog = last; while (dog === last) dog = Math.floor(d() * 5); last = dog; events.push({ dog, to: Math.floor(d() * 5) }); } return { gap: 1.7, leave: 99, events }; }
