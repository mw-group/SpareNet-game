// The fifteen hills, prices and thanks. SEEDS were chosen by check.mjs: on each of them a program brought everybody down.
import { best, lay, type Gear, type Plan } from './slope';

export const HILLS: Plan[] = [
  { h: 8, w: 6, lo: 6, hi: 9, lost: 1, steps: 28, need: 1 },
  { h: 9, w: 6, lo: 5, hi: 9, lost: 2, steps: 40, need: 2, land: 'track' },
  { h: 9, w: 7, lo: 4, hi: 9, lost: 2, steps: 40, need: 2, land: 'trees', map: ['8798798', '798a879', '9837987', '878978T', '796b898', '9T557T8', '2122122', '6754765'] },
  { h: 10, w: 7, lo: 4, hi: 9, lost: 3, steps: 56, need: 3, land: 'poles' },
  { h: 10, w: 7, lo: 4, hi: 8, lost: 3, steps: 56, need: 3, land: 'sun' },
  { h: 10, w: 8, lo: 3, hi: 8, lost: 3, steps: 56, need: 3, land: 'gully' },
  { h: 11, w: 8, lo: 3, hi: 8, lost: 4, steps: 72, need: 4, land: 'tents' },
  { h: 11, w: 8, lo: 3, hi: 8, lost: 4, steps: 68, need: 4, land: 'fog' },
  { h: 11, w: 8, lo: 3, hi: 7, lost: 4, steps: 68, need: 4 },
  { h: 12, w: 9, lo: 3, hi: 7, lost: 5, steps: 84, need: 4, land: 'ridge' },
  { h: 12, w: 9, lo: 2, hi: 7, lost: 5, steps: 84, need: 4, land: 'ice' },
  { h: 12, w: 9, lo: 2, hi: 7, lost: 5, steps: 82, need: 4, land: 'wind' },
  { h: 13, w: 9, lo: 2, hi: 7, lost: 6, steps: 100, need: 5, land: 'hut' },
  { h: 13, w: 9, lo: 2, hi: 7, lost: 6, steps: 96, need: 5, land: 'echo' },
  { h: 14, w: 9, lo: 2, hi: 7, lost: 6, steps: 116, need: 5, land: 'cabin' },
];
export const SEEDS: number[] = [37, 38, 1, 595, 1040, 930, 1634, 932, 1007, 1008, 1490, 529, 1344, 827, 1272];
/** Who waits on each hill: child, courier, two painters, cable worker, teacher, observer, old man. */
export const FACES = [[0], [1, 7], [2, 3], [4, 1, 7], [5, 0, 7], [1, 3, 4], [2, 3, 0, 7], [6, 5, 1, 0], [4, 2, 7, 3], [1, 5, 0, 6, 4], [2, 3, 4, 0, 7], [6, 5, 1, 0, 7], [6, 5, 7, 4, 1, 0], [3, 5, 0, 4, 6, 0], [7, 3, 0, 6, 5, 4]];
export type Ware = keyof Gear;
export const WARES: Ware[] = ['whistle', 'pole', 'team', 'board'];
export const PRICE: Record<Ware, number[]> = { whistle: [24, 36, 50, 68, 90], pole: [20, 30, 42, 56, 74], team: [90, 150], board: [70, 130] };
export const thanks = (n: number, won: boolean, before: boolean, clean: boolean): number => Math.round((won ? (28 + 9 * n) * (before ? 0.6 : 1) : 12 + 4 * n) * (won && clean ? 1.3 : 1));
/** A day with new snow: a hill nobody has seen, on which a program has just brought everybody down. `one`: a single whistle. */
export function newSnow(seed: number, gear: Gear, one: boolean): { plan: Plan; seed: number; steps: number } {
  const lands: Plan['land'][] = [undefined, 'trees', 'poles', 'gully', 'sun', 'hut']; let last = { plan: HILLS[3], seed: SEEDS[3], steps: 30 };
  for (let k = 0; k < 14; k++) { const s = seed + k * 7919, plan: Plan = { h: 9 + (s % 3), w: 7 + (s % 2), lo: 3, hi: 8, lost: one ? 2 : 3 + (s % 2), steps: one ? 48 : 64, need: one ? 2 : 3 + (s % 2), land: lands[s % 6] }, start = lay(plan, s, gear); if (one) { start.whistles = 1; start.poles = 0; } const b = best(plan, start, 26, s, false); if (b.saved === plan.lost) return { plan, seed: s, steps: b.steps }; last = { plan, seed: s, steps: b.steps }; }
  return { ...last, plan: { ...last.plan, need: Math.max(1, last.plan.lost - 1) } };
}
