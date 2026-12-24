// The rules without pictures: pots of two kinds, spoons, how a pot can mislead, what a spoon costs.
// Kind 0 is the left one (heavy, or sticky, or posted early), kind 1 the right one. Chance is real chance.

export type Trick = 'sink' | 'stick' | 'time' | 'both';
export interface PotRule { /** How far the larger kind is above one half, in points; also how close an answer has to be. */ gap: number; max: number; pay: number; cost: number; size: number; trick?: Trick; /** How close the second guest wants it; the gap when missing. */ tol?: number }
const p = (gap: number, max: number, pay: number, cost: number, size: number, trick?: Trick): PotRule => ({ gap, max, pay, cost, size, trick });
/** Beans, sweets, peas, rice, sinking pot, buttons, rain barrel, syrup, seed store, pond, post sack, the town's pot. */
export const POTS: PotRule[] = [p(30, 3, 20, 1, 260), p(22, 4, 20, 1, 300), p(18, 5, 30, 1, 420), p(15, 5, 30, 1, 700), p(15, 5, 40, 2, 480, 'sink'), p(12, 7, 40, 2, 600), p(11, 8, 50, 2, 900), p(10, 7, 50, 2, 700, 'stick'), p(9, 8, 60, 3, 2400), p(0, 6, 60, 3, 200), p(7.5, 8, 70, 3, 1200, 'time'), p(7, 9, 80, 4, 3000, 'both')];
export const POND = 9, MARKED = 60, NET = 30, BORDER = 200;
export const SPOONS: { size: number; price: number }[] = [{ size: 8, price: 0 }, { size: 12, price: 40 }, { size: 16, price: 110 }, { size: 22, price: 230 }, { size: 30, price: 380 }, { size: 40, price: 560 }];
export const START = 20;

/** A pot as it stands on the stove: its true share of kind 0, and what is still wrong with it. */
export interface Pot { no: number; share: number; fish: number; total: number; sunk: boolean; stuck: boolean; hours: number[] }
export function cook(no: number, ask: 0 | 1, next: () => number): Pot {
  const r = POTS[no]; let share = next() < 0.5 ? 0.5 + r.gap / 100 : 0.5 - r.gap / 100, fish = 0;
  if (ask === 1) share = 0.22 + Math.round(next() * 56) / 100;
  if (no === POND) { fish = ask === 0 ? (next() < 0.5 ? 120 + Math.floor(next() * 31) : 268 + Math.floor(next() * 33)) : 120 + Math.floor(next() * 181); share = MARKED / fish; }
  const h = [-0.2, 0.03, 0.17]; for (let i = 2; i > 0; i--) { const j = Math.floor(next() * (i + 1)); [h[i], h[j]] = [h[j], h[i]]; }
  return { no, share, fish, total: no === POND ? fish : r.size, sunk: r.trick === 'sink' || r.trick === 'both', stuck: r.trick === 'stick' || r.trick === 'both', hours: r.trick === 'time' ? h : [] };
}
/** Chance of kind 0 where the spoon is: depth 0 to 1, place -1 to 1 across, window 0 to 2. */
export function chance(pot: Pot, depth: number, x: number, hour = 1): number {
  let c = pot.share; if (pot.sunk) c += 0.5 * (depth - 0.5); if (pot.stuck) c += Math.abs(x) > 0.72 ? 0.3 : -0.15; if (pot.hours.length) c += pot.hours[hour];
  return Math.max(0.02, Math.min(0.98, c));
}
export function scoop(pot: Pot, n: number, depth: number, x: number, hour: number, next: () => number): number[] { const c = chance(pot, depth, x, hour), l: number[] = []; for (let i = 0; i < n; i++) l.push(next() < c ? 0 : 1); return l; }
/** Half the width of the pink bar, in points. Ninety-five times out of a hundred the truth is inside. */
export const half = (n: number): number => (n ? Math.min(50, 100 / Math.sqrt(n)) : 50);
export const tolOf = (no: number): number => POTS[no].tol ?? POTS[no].gap;

/** Is the answer right? `ask` 0: kind (pond: 0 less than 200, 1 more). `ask` 1: points (pond: number of fish). */
export function right(pot: Pot, ask: 0 | 1, answer: number): boolean {
  if (pot.no === POND) return ask === 0 ? (pot.fish > BORDER ? 1 : 0) === answer : Math.abs(answer - pot.fish) <= 0.3 * pot.fish;
  return ask === 0 ? (pot.share > 0.5 ? 0 : 1) === answer : Math.abs(answer - pot.share * 100) <= tolOf(pot.no);
}
/** One in how many honest samples of this size points to the wrong kind (or is too far off). */
export function unlucky(pot: Pot, ask: 0 | 1, n: number): number {
  const q = pot.share, tol = tolOf(pot.no) / 100; let sum = 0, log = n * Math.log(1 - q); const step = Math.log(q / (1 - q));
  for (let k = 0; k <= n; k++) { const s = k / n; let bad: boolean; if (pot.no === POND) { const f = k ? (MARKED * n) / k : 999; bad = ask === 0 ? f > BORDER !== pot.fish > BORDER : Math.abs(f - pot.fish) > 0.3 * pot.fish; } else bad = ask === 0 ? (s - 0.5) * (q - 0.5) <= 0 : Math.abs(s - q) > tol; if (bad) sum += Math.exp(log); log += Math.log((n - k) / (k + 1)) + step; }
  return sum;
}
/** Money for a right answer. `row`: guests answered at the first try before this one. */
export const pay = (no: number, tries: number, row: number): number => (tries > 0 ? Math.round(POTS[no].pay / 4) : Math.round(POTS[no].pay * (1 + Math.min(5, row) * 0.2)));
/** The stamp of a pot: three right answers in a row with at most half of its spoons. */
export const few = (no: number): number => Math.ceil(POTS[no].max / 2);
