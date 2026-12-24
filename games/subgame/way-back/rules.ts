// The rules of the road: one day, one meal. Nothing here draws. check.mjs proves the ten roads with this file, the
// play walks with it, and the light on the ground is worked out with it too.

/** What lies at a day's end: the camp, a cave (food keeps), a ledge (crows take one every seventh day), open road, the house. */
export type Place = 'c' | 'h' | 'l' | 'r' | 'e';
export type Good = 'whistle' | 'box' | 'tent' | 'bag';
export interface Road {
  /** One letter per day's end, from the camp to the house. */
  way: string; cap: number; size: number; wind: number[];
  /** Food of somebody else that already lies there, what must lie there at the end, and what he puts or takes on which day. */
  start?: number[]; goal?: number[]; comes?: [day: number, at: number, n: number][];
}
export interface Trip {
  /** Days gone by. The morning shown is that of day + 1. */
  day: number; at: number; pack: number;
  /** The thing: 0 in the camp, 1 on the back, 2 delivered. */
  item: 0 | 1 | 2; lies: number[]; fetched: number;
  /** What the other one missed and must be given back. */
  owed: number[];
}
export const FULL = 8, SMALL = 2, WEEK = 7;

export class Rules {
  readonly o: Road; readonly good: Good | null; readonly box: number; readonly last: number;
  constructor(o: Road, good: Good | null = null, box = 0) { this.o = o; this.good = good; this.box = good === 'box' ? box : 0; this.last = o.way.length - 1; }
  get size(): number { return this.o.cap + (this.good === 'bag' ? 1 : 0); }
  /** How much can lie at a place; 0 where nothing can. */
  room(at: number): number { const p = this.o.way[at]; if (at === 0 || p === 'e') return 0; if (this.box === at || p === 'h' || p === 'l') return FULL; return this.good === 'tent' ? SMALL : 0; }
  crows(at: number): boolean { return this.o.way[at] === 'l' && this.box !== at; }
  windy(day: number): boolean { return this.o.wind.includes(day); }
  /** The most food the bag holds now. */
  most(t: Trip): number { return this.size - (t.item === 1 ? this.o.size : 0); }
  begin(): Trip {
    const lies = Array.from(this.o.way, (_, i) => this.o.start?.[i] ?? 0); if (this.box) lies[this.box] = Math.min(FULL, lies[this.box] + 1);
    const t: Trip = { day: 0, at: 0, pack: this.size, item: 0, lies: lies, fetched: 0, owed: lies.map(() => 0) }; this.visit(t); return t;
  }
  /** The other one comes in the morning. */
  private visit(t: Trip): void { for (const [d, at, n] of this.o.comes ?? []) if (d === t.day + 1) { if (n > 0) t.lies[at] = Math.min(FULL, t.lies[at] + n); else { const got = Math.min(t.lies[at], -n); t.lies[at] -= got; t.owed[at] += -n - got; } } }
  private night(t: Trip): void { t.day++; if (t.day % WEEK === 0) for (let i = 1; i < this.last; i++) if (this.crows(i) && t.lies[i] > 0) t.lies[i]--; this.visit(t); }

  /** Moves n pieces from the bag to the ground (or back, below zero). Says how many really moved. */
  put(t: Trip, n: number): number {
    if (t.at === 0) { const to = Math.max(0, Math.min(this.most(t), t.pack - n)), d = t.pack - to; t.pack = to; return d; }
    const d = n > 0 ? Math.min(n, t.pack, this.room(t.at) - t.lies[t.at]) : -Math.min(-n, t.lies[t.at], this.most(t) - t.pack); t.pack -= d; t.lies[t.at] += d; return d;
  }
  /** Takes the thing on the back, or puts it down; only in the camp. */
  load(t: Trip, on = t.item !== 1): boolean { if (t.at !== 0 || t.item === 2) return false; t.item = on ? 1 : 0; t.pack = Math.min(t.pack, this.most(t)); return true; }
  /** Whether today costs a meal when one goes `by`. */
  eats(t: Trip, by: number): boolean { return !(by === 0 && this.good === 'tent' && this.windy(t.day + 1)); }
  why(t: Trip, by: number): '' | 'edge' | 'wind' | 'hungry' {
    if (t.at + by < 0 || t.at + by > this.last) return 'edge'; if (by && this.windy(t.day + 1)) return 'wind'; return this.eats(t, by) && t.pack < 1 ? 'hungry' : '';
  }
  /** One day: on, back, or stay. */
  go(t: Trip, by: -1 | 0 | 1): boolean {
    if (this.why(t, by)) return false; if (this.eats(t, by)) t.pack--; t.at += by;
    if (t.at === this.last && t.item === 1) t.item = 2; this.night(t); return true;
  }
  /** Nothing in the bag and nothing on the ground: somebody has to come. */
  stuck(t: Trip): boolean { return t.at > 0 && t.pack === 0 && t.lies[t.at] === 0 && this.why(t, 0) === 'hungry'; }
  fetch(t: Trip): number {
    const days = t.at + (this.good === 'whistle' ? 0 : 3); let eat = t.at;
    for (let i = this.last; i > 0 && eat; i--) { const n = Math.min(eat, t.lies[i]); t.lies[i] -= n; eat -= n; }
    for (let i = 0; i < days; i++) this.night(t); t.at = 0; t.fetched++; return days;
  }
  /** What must lie at a place when one is through after `day` days: the goal, or what the other one still comes for. */
  need(at: number, day: number): number { let sum = 0, low = 0; for (const [d, c, n] of this.o.comes ?? []) if (c === at && d > day + 1) { sum += n; low = Math.min(low, sum); } return Math.max(this.o.goal?.[at] ?? 0, -low); }
  short(t: Trip, at: number): number { return Math.max(0, this.need(at, t.day) + t.owed[at] - t.lies[at]); }
  tidy(t: Trip): boolean { return t.lies.every((_, i) => this.short(t, i) === 0); }
  done(t: Trip): boolean { return t.at === 0 && t.item === 2 && this.tidy(t); }

  // ───────── the light on the ground, and walking several days at once ─────────

  /** For every place: 2 one gets there and home again, 1 only there, 0 not even there. Counts what lies on the way, wind and crows. */
  light(t: Trip): (0 | 1 | 2)[] {
    const out = Array.from({ length: this.last + 1 }, () => 0 as 0 | 1 | 2); out[t.at] = this.homeward(t) ? 2 : 1;
    for (let x = t.at + 1; x <= this.last; x++) { const v = this.outward(t, x); if (!v) break; out[x] = v.home ? 2 : 1; }
    for (let x = t.at - 1, p = copy(t); x >= 0; x--) { this.put(p, -99); if (!this.step(p, -1)) break; out[x] = out[t.at]; }
    return out;
  }
  /** A day further, sitting out the wind. */
  private step(t: Trip, by: -1 | 1): boolean { while (this.windy(t.day + 1)) if (!this.go(t, 0)) return false; return this.go(t, by); }
  /** Whether one gets home when one takes all one can on the way. */
  private homeward(t: Trip): boolean { const q = copy(t); while (q.at > 0) { this.put(q, -99); if (!this.step(q, -1)) return false; } return true; }
  /** A straight way out to x: how much is put down at each place on it (nothing where one stands), as little moved as possible. */
  outward(t: Trip, x: number): { home: boolean; puts: number[] } | null {
    let some: number[] | null = null; const seen = new Set<string>();
    const walk = (p: Trip, puts: number[]): number[] | null => {
      if (p.at === x) { some ??= puts; return this.homeward(p) ? puts : null; }
      const key = p.at + ':' + p.pack + ':' + p.lies.join(); if (seen.has(key)) return null; seen.add(key);
      const here = puts.length > 0 && this.room(p.at) > 0, least = here ? -Math.min(p.lies[p.at], this.most(p) - p.pack) : 0, most = here ? Math.min(p.pack, this.room(p.at) - p.lies[p.at]) : 0;
      for (let i = 0; i <= Math.max(-least, most); i++) for (const n of i ? [-i, i] : [0]) { if (n < least || n > most) continue; const q = copy(p); this.put(q, n); if (this.step(q, 1)) { const got = walk(q, [...puts, n]); if (got) return got; } }
      return null;
    };
    const best = walk(copy(t), []); return best ? { home: true, puts: best } : some ? { home: false, puts: some } : null;
  }
  /** What to pick up here before a day towards home: as little as is enough for the whole way, or all there is. */
  pick(t: Trip): number { const most = Math.min(t.lies[t.at], this.most(t) - t.pack); if (!this.room(t.at)) return 0; for (let n = 0; n <= most; n++) { const q = copy(t); this.put(q, -n); if (this.step(q, -1) && this.homeward(q)) return n; } return most; }
}
export const copy = (t: Trip): Trip => ({ ...t, lies: t.lies.slice(), owed: t.owed.slice() });
