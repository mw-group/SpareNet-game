// The twelve nights, prices and pay, and the other rivers that come after the sea.
import { dice, type Gear, type Night } from './river';

export const NIGHTS: Night[] = [
  { n: 3, first: 3, leg: 2, work: 1, side: [1], need: 2 },
  { n: 4, first: 2.6, leg: 1.8, work: 1, side: [2], need: 3 },
  { n: 5, first: 2.1, leg: 1.7, work: 1, side: [2, 3], need: 4 },
  { n: 6, first: 2.5, leg: 2, work: 1.2, side: [2, 4], need: 5 },
  { n: 6, first: 2.6, leg: 1.1, work: 1.25, side: [2, 4], need: 4, gates: [1] },
  { n: 7, first: 3.2, leg: 1.5, work: 1.3, side: [3, 5], need: 5, gates: [2] },
  { n: 8, first: 3.4, leg: 1.17, work: 1.3, side: [2, 5], need: 7, bridge: 4 },
  { n: 9, first: 2.7, leg: 1.05, work: 1.4, side: [2, 5, 7], need: 7, gates: [1, 4] },
  { n: 10, first: 3.4, leg: 1.5, work: 1.4, side: [3, 6, 8], need: 9, fog: true },
  { n: 11, first: 2.8, leg: 1, work: 1.5, side: [2, 5, 8], need: 9, pair: true },
  { n: 12, first: 1.5, leg: 1.06, work: 1.5, side: [3, 6, 9], need: 9, gates: [1, 5], pair: true },
  { n: 13, first: 2.1, leg: 0.83, work: 1.6, side: [2, 5, 8, 10], need: 10, tide: true, pair: true },
];
export type Ware = keyof Gear;
export const PRICE: Record<Ware, number[]> = { riders: [90, 240, 330], horse: [35, 60, 95, 140], dove: [40, 75, 120], bags: [45, 80, 130] };
export const WARES: Ware[] = ['riders', 'horse', 'dove', 'bags'];
export const level = (g: Gear, w: Ware): number => (w === 'riders' ? g.riders - 1 : g[w]);
export const wage = (n: number, won: boolean, before: boolean): number => (won ? Math.round((45 + 13 * n) * (before ? 0.5 : 1)) : 18 + 6 * n);
/** Another river: three nights in a row that grow, each time laid out anew. Its own wage is paid in one sum for each night. */
export const OTHER = { start: 200, pay: 260, nights: 3 };
export function otherNight(seed: number, k: number): Night {
  const r = dice(seed * 13 + k * 101 + 5), n = [7, 9, 11][k] + Math.floor(r() * 2), leg = [1.45, 1.15, 0.95][k] * (0.95 + r() * 0.1), side: number[] = [], gates: number[] = [];
  for (let i = 2; i < n - 1; i++) if (r() < 0.34 && !side.includes(i - 1)) side.push(i);
  if (r() < 0.7) gates.push(1 + Math.floor(r() * 2)); if (n > 8 && r() < 0.6) gates.push(4 + Math.floor(r() * 2));
  const bridge = r() < 0.4 ? Math.ceil((n - 1) / 2) : undefined;
  return { n, leg, first: [3.1, 2.9, 2.5][k], work: 1.2 + k * 0.1, side, need: Math.round(n * 0.72), gates, bridge, fog: k > 0 && r() < 0.3, pair: k > 1 };
}
