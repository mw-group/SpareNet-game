// The twelve trips and who comes down the mountain.
import type { Kind, Plan } from './lane';
import { NIGHTS } from './nights';

export interface Trip { len: number; every: number; mix: Partial<Record<Kind, number>>; fog?: boolean; sky: 0 | 1 | 2 }
export const timeOf = (trip: number): number => NIGHTS[trip].time;
export const TRIPS: Trip[] = [
  { len: 400, every: 45, mix: { car: 1 }, sky: 0 }, { len: 500, every: 40, mix: { car: 1 }, sky: 0 }, { len: 500, every: 42, mix: { car: 0.6, bus: 0.4 }, sky: 0 },
  { len: 650, every: 42, mix: { car: 0.45, bus: 0.35, timber: 0.2 }, sky: 1 }, { len: 650, every: 36, mix: { car: 0.6, bus: 0.4 }, sky: 2 }, { len: 800, every: 44, mix: { car: 0.5, bus: 0.3, sheep: 0.1, bike: 0.1 }, sky: 0 },
  { len: 800, every: 44, mix: { car: 0.45, bus: 0.35, timber: 0.2 }, fog: true, sky: 1 }, { len: 950, every: 38, mix: { bus: 0.5, bike: 0.3, car: 0.2 }, sky: 0 }, { len: 950, every: 40, mix: { car: 0.45, bus: 0.35, timber: 0.2 }, sky: 1 },
  { len: 1100, every: 34, mix: { car: 0.6, bus: 0.4 }, sky: 2 }, { len: 1250, every: 36, mix: { car: 0.3, bus: 0.35, timber: 0.35 }, sky: 1 }, { len: 1400, every: 38, mix: { car: 0.45, bus: 0.35, timber: 0.2 }, sky: 1 },
];
/** The same number always gives the same row of lights. */
export function dice(seed: number): () => number { let s = (seed * 2654435761) >>> 0; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export function traffic(trip: Pick<Trip, 'every' | 'mix'>, seed: number): Plan[] {
  const r = dice(seed), out: Plan[] = [], kinds = Object.entries(trip.mix) as [Kind, number][]; let t = -190, sheep = 0;
  while (t < 500) { t += trip.every * (0.35 + r() * 1.3) * 0.5 * 2; let q = r(), kind = kinds[0][0]; for (const [k, p] of kinds) { if (q < p) { kind = k; break; } q -= p; } if (kind === 'sheep' && sheep++ > 0) kind = 'car'; out.push({ at: t, kind }); }
  // Whoever has sheep on the road meets them once, neither at once nor never.
  if (trip.mix.sheep) { const list = out.filter((p) => p.kind !== 'sheep'); list.push({ at: -170 - r() * 60, kind: 'sheep' }); return list.sort((a, b) => a.at - b.at); } return out;
}
/** Three tries with the same lights, then others. */
export const seedOf = (trip: number, tries: number): number => { const s = NIGHTS[trip].seeds; return s[Math.floor(Math.max(0, tries - 1) / 3) % s.length]; };
export const DIG = 8, MOST = 20;
export const OLD_TRIP: Trip = { len: 1000, every: 34, mix: { car: 0.6, bus: 0.4 }, sky: 2 }, OLD_TIME = 225;
