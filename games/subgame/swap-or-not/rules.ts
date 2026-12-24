// Swap or Not, one day at the dryer: pairs fall into two drawers, equal socks roll up, what is left stays until tomorrow. No pictures here.
import { LOADS } from './loads';

export const DAYS = 14, SEASONS = 3, HIGH = 8, SLIP = 5, JAM = 3, SHELF = 20;
/** Seconds from one pair to the next, at opening and at closing time; the same in every season. */
export const PACE: [number, number][] = [[1.6, 1.35], [1.5, 1.25], [1.45, 1.2], [1.4, 1.15], [1.35, 1.1], [1.4, 1.15], [1.35, 1.1], [1.3, 1.05], [1.25, 1], [1.2, 1], [1.25, 1.05], [1.2, 1], [1.15, 0.95], [1.1, 0.9]];
export type Pair = [number, number];
export interface Morning { left: number[]; right: number[]; shelf: number; tries: number }
export interface Fall { /** Rolled up on the left, on the right. */ roll: [boolean, boolean]; /** What one roll counts now. */ worth: number; run: number; /** A drawer that gave way, or -1. */ broke: number; lost: number[] }

export const pairs = (season: number, day: number): Pair[] => (LOADS[season][day][1].match(/../g) ?? []).map((p) => [+p[0], +p[1]]);
export const order = (season: number, day: number): number => LOADS[season][day][0];
/** From the eighth try on one less for every try, at most ten. */
export const need = (season: number, day: number, tries: number): number => order(season, day) - Math.min(10, Math.max(0, tries - 6));
export const gap = (day: number, i: number, n: number): number => PACE[day][0] + (PACE[day][1] - PACE[day][0]) * i / Math.max(1, n - 1);

export class Day {
  readonly pairs: Pair[]; readonly drawers: [number[], number[]];
  /** Folded today, pairs in a row with a roll, the longest such row, the pair that is on its way, pairs that still go by unused. */
  folded = 0; run = 0; best = 0; at = 0; jam = 0; broken = 0;
  readonly swaps: boolean[] = [];
  constructor(load: Pair[], left: number[] = [], right: number[] = []) { this.pairs = load; this.drawers = [[...left], [...right]]; }
  get over(): boolean { return this.at >= this.pairs.length; }
  /** The pair on its way reaches the drawers. */
  land(swap: boolean): Fall | null {
    const p = this.pairs[this.at++]; this.swaps.push(swap);
    if (this.jam > 0) { this.jam--; return null; }
    const now = swap ? [p[1], p[0]] : p, f: Fall = { roll: [false, false], worth: 1, run: 0, broke: -1, lost: [] };
    for (const s of [0, 1]) { const d = this.drawers[s]; if (d.length && d[d.length - 1] === now[s]) { d.pop(); f.roll[s] = true; } else d.push(now[s]); }
    const n = +f.roll[0] + +f.roll[1]; this.run = n ? this.run + 1 : 0; this.best = Math.max(this.best, this.run); f.run = this.run; f.worth = this.run >= 3 ? 2 : 1; this.folded += n * f.worth;
    for (const s of [0, 1]) if (this.drawers[s].length > HIGH) { f.lost = this.drawers[s].splice(0, SLIP); f.broke = s; this.jam = JAM; this.run = 0; this.broken++; }
    return f;
  }
}
/** Plays a row of choices from the morning on. */
export function replay(load: Pair[], left: number[], right: number[], swaps: boolean[]): Day { const d = new Day(load, left, right); for (const s of swaps) d.land(s); return d; }
/** The one choice that would have brought most if it had been the other one, everything after it as it was. */
export function pity(load: Pair[], left: number[], right: number[], swaps: boolean[]): { at: number; more: number } {
  const had = replay(load, left, right, swaps).folded; let at = -1, more = 0;
  for (let i = 0; i < swaps.length; i++) { if (load[i][0] === load[i][1]) continue; const q = [...swaps]; q[i] = !q[i]; const v = replay(load, left, right, q).folded - had; if (v > more) { more = v; at = i; } }
  return { at: at, more: more };
}
/** What is worth more: fewer socks in the way, a row that goes on. For the hint and the players of check.mjs: looks `deep` pairs ahead. */
export function better(d: Day, deep: number): boolean {
  const value = (q: Day): number => { const [a, b] = q.drawers, h = (l: number[]): number => l.length + (l.length > 5 ? (l.length - 5) * 3 : 0); return q.folded * 2 + Math.min(q.run, 6) * 0.8 - h(a) * 1.1 - h(b) * 1.1 - q.broken * 25; };
  const look = (q: Day, left: number): number => { if (!left || q.over) return value(q); let top = -Infinity; for (const s of q.pairs[q.at][0] === q.pairs[q.at][1] ? [false] : [false, true]) { const c = new Day(q.pairs, q.drawers[0], q.drawers[1]); c.at = q.at; c.folded = q.folded; c.run = q.run; c.best = q.best; c.jam = q.jam; c.broken = q.broken; c.land(s); top = Math.max(top, look(c, left - 1)); } return top; };
  const go = (s: boolean): number => { const c = new Day(d.pairs, d.drawers[0], d.drawers[1]); c.at = d.at; c.folded = d.folded; c.run = d.run; c.best = d.best; c.jam = d.jam; c.broken = d.broken; c.land(s); return look(c, deep - 1); };
  return go(true) > go(false);
}
