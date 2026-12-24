// One More in the Air: the rules. One hand, seven heights, one thing a beat. No pictures here.

/** Seconds a beat, beats a show, rows in the air, drops that end a show. */
export const BEAT = 0.55, BEATS = 81, ROWS = 7, DROPS = 3, MOST = 6;
export type Kind = 0 | 1 | 2 | 3 | 4 | 5 | 6;
export const NAMES = ['apple', 'pan', 'umbrella', 'clock', 'fish', 'pillow', 'melon'] as const;
/** How high each thing may be thrown, and what it is worth in the air. */
export const REACH: readonly (readonly number[])[] = [[1, 2, 3, 4, 5, 6, 7], [1, 2, 3, 4], [4, 5, 6, 7], [2, 3, 4, 5], [1, 3, 5, 7], [3, 4, 5, 6], [2, 3, 4]];
export const VALUE = [1, 2.3, 1.2, 2, 1.3, 1.9, 2.8] as const;

export interface Place {
  /** Things that lie ready, in the order the hand takes them. */
  bag: Kind[];
  /** Chance of a wave of the hat in a beat, in the middle of the show. */
  wave: number;
  /** People who stay behind to hold this place, before the next one can be played. */
  need: number;
  /** The score that counts as ten tenths. */
  full: number;
}
const p = (bag: Kind[], wave: number, need: number, full: number): Place => ({ bag, wave, need, full });
export const PLACES: Place[] = [
  p([0, 0, 0], 0, 9, 680), p([0, 0, 0, 0], 0, 10, 1190), p([0, 0, 0, 0, 0], 0.03, 11, 1800), p([0, 0, 1, 0, 0], 0.03, 12, 2130), p([0, 0, 2, 0, 0], 0.06, 12, 1830),
  p([0, 0, 1, 2, 0, 0], 0.05, 13, 2140), p([0, 0, 3, 0, 0, 0], 0.07, 14, 2030), p([0, 4, 0, 4, 0, 0], 0.09, 14, 2370), p([0, 0, 3, 2, 0, 0], 0.09, 14, 2260), p([0, 0, 5, 0, 0, 0], 0.12, 15, 1320),
  p([0, 0, 5, 4, 0, 0], 0.12, 15, 1720), p([0, 0, 6, 0, 0], 0.12, 15, 1730), p([0, 0, 6, 2, 0, 0], 0.13, 15, 1750), p([0, 0, 1, 4, 0, 0], 0.12, 0, 1820),
];

/** A row of numbers from 0 to 1 that is always the same for the same start. */
export const dice = (seed: number): (() => number) => { let a = (seed * 2654435761) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };

/** The beats in which the hand waves the hat: the same in every show at a place, none at the start, never four in a row. */
export function waves(place: number, chance = PLACES[place]?.wave ?? 0): boolean[] {
  const d = dice(place * 31 + 7), w: boolean[] = Array(BEATS).fill(false), order: [number, number][] = []; for (let t = 9; t < BEATS - 1; t++) order.push([Math.pow(d(), 1 / (0.4 + (1.2 * t) / BEATS)), t]);
  order.sort((a, b) => b[0] - a[0]); let left = Math.round(chance * (BEATS - 10)); const run = (t: number): number => { let a = t, b = t; while (w[a - 1]) a--; while (w[b + 1]) b++; return b - a + 1; };
  for (const [, t] of order) { if (!left) break; w[t] = true; if (run(t) > 3) w[t] = false; else left--; }
  return w;
}

/** One show. Row 0 is the hand; what lies in row h comes down in h beats. */
export class Show {
  t = -1; hand: Kind | -1 = -1; readonly air: (Kind | -1)[] = Array(ROWS + 1).fill(-1); readonly ground: Kind[]; readonly hats: boolean[];
  drops = 0; score = 0; most = 0; best = 0; thrown = 0;
  constructor(bag: readonly Kind[], hats: boolean[]) { this.ground = [...bag]; this.hats = hats; }
  get up(): number { let n = 0; for (let h = 1; h <= ROWS; h++) if (this.air[h] >= 0) n++; return n; }
  get wave(): boolean { return this.hats[this.t] ?? false; }
  get over(): boolean { return this.drops >= DROPS || this.t >= BEATS; }
  /** The next beat: everything comes down one row. */
  next(): void { this.t++; for (let h = 0; h < ROWS; h++) this.air[h] = this.air[h + 1]; this.air[ROWS] = -1; this.hand = this.air[0]; this.air[0] = -1; }
  hat(h: number): boolean { return this.hats[this.t + h] ?? false; }
  /** Takes a thing from the ground into the empty hand. */
  pick(k: Kind | -1 = this.ground[0] ?? -1): boolean { if (this.hand >= 0 || this.wave || k < 0) return false; const i = this.ground.indexOf(k as Kind); if (i < 0) return false; this.ground.splice(i, 1); this.hand = k; return true; }
  can(h: number, k: Kind | -1 = this.hand): boolean { return k >= 0 && REACH[k].includes(h) && this.air[h] < 0 && !this.hat(h); }
  /** Throws what is in the hand; false when it falls. */
  toss(h: number): boolean {
    const k = this.hand; if (k < 0) return false; const ok = this.can(h); this.hand = -1;
    if (!ok) { this.drops++; this.ground.push(k as Kind); return false; }
    this.air[h] = k; this.thrown++; let sum = 0; for (let i = 1; i <= ROWS; i++) if (this.air[i] >= 0) sum += VALUE[this.air[i] as Kind]; const n = this.up, got = sum * n; this.score += got; if (got > this.best) this.best = got; if (n > this.most) this.most = n; return true;
  }
}
export const tenths = (place: number, score: number): number => Math.min(10, Math.floor((score / PLACES[place].full) * 10 + 1e-9));
/** How many people stay after a show, and how many more the regulars bring from the fourth show at one place on. */
export const stay = (ten: number): number => ten + 2;
export const regulars = (shows: number): number => Math.max(0, Math.min(5, shows - 3));

// ───────── People of different skill, for the check and for the numbers above ─────────
export interface Player { slip: number; far: number; see: number }
export const PEOPLE: Record<string, Player> = { weak: { slip: 0.045, far: 0, see: 5 }, usual: { slip: 0.025, far: 2, see: 7 }, good: { slip: 0.008, far: 5, see: 7 } };
/** Whether everything that lands in the next `far` beats still finds a row, when `air` is seen from the hand. */
function fits(s: Show, air: (Kind | -1)[], from: number, far: number): boolean {
  let h = from; while (h <= far && air[h] < 0) h++; if (h > far) return true; const k = air[h] as Kind;
  for (const r of REACH[k]) { const to = h + r; if (to < air.length && air[to] < 0 && !s.hat(to)) { air[to] = k; const ok = fits(s, air, h + 1, far); air[to] = -1; if (ok) return true; } } return false;
}
export function decide(s: Show, p: Player, want: number): number {
  const can = REACH[s.hand as Kind].filter((h) => s.can(h) || (h > p.see && s.hat(h) && s.air[h] < 0)); if (!can.length) return s.hand >= 0 ? REACH[s.hand as Kind][0] : 0; if (!p.far) return can[can.length - 1];
  const n = Math.max(want, 1); let best = can[0], top = -1e9;
  for (const h of can) { const a: (Kind | -1)[] = [...s.air, ...Array(ROWS + 1).fill(-1)]; a[h] = s.hand; let v = -Math.abs(h - n) * 0.5 + (h >= n ? 0.2 : 0); if (!fits(s, a, 1, p.far)) v -= 20; if (v > top) { top = v; best = h; } } return best;
}
/** One whole show; `want` things at most in the air. */
export function perform(place: number, p: Player, want: number, d: () => number): Show {
  const s = new Show(PLACES[place].bag, waves(place));
  while (true) { s.next(); if (s.over) return s; if (s.wave) continue; if (s.hand < 0) { if (s.up >= want || !s.ground.length || s.up + 0 >= want) continue; s.pick(); } if (s.hand < 0) continue; let h = decide(s, p, want); if (d() < p.slip * (1 + 0.25 * Math.max(0, s.up - 3))) h = Math.max(1, Math.min(ROWS, h + (d() < 0.5 ? -1 : 1))); s.toss(h); }
}
