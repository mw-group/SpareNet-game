// What is kept between visits.
import type { Ctx } from '../../../engine/api/core';
import { BENCH, BENCHES, BUYS, DAYS, FRESH, pour, USES, without, type Move } from './rules';

export interface Kept {
  /** The day that comes next in the story, 0 to 29; 30 when all are done. */ day: number; /** The most coins of every day; -1 not played yet. */ best: number[]; full: boolean[];
  /** The day under way: which, and every pour so far. */ now: { day: number; moves: Move[]; back: number } | null; shown: string[]; ended: boolean; thanks: number[];
}
const fresh = (): Kept => ({ day: 0, best: DAYS.map(() => -1), full: DAYS.map(() => false), now: null, shown: [], ended: false, thanks: USES.map(() => 0) });
export const started = (ctx: Ctx): boolean => !!ctx.save.get<Partial<Kept> | null>('all', null);
export const kept = (ctx: Ctx): Kept => ({ ...fresh(), ...(ctx.save.get<Partial<Kept> | null>('all', null) ?? {}) });
export const keep = (ctx: Ctx, k: Kept): void => ctx.save.set('all', k);

/** The buckets, the doors still waiting and the coins after some pours. */
export function after(day: number, moves: Move[]): { t: number[]; left: number[]; pay: number } { const d = DAYS[day]; let t = Array<number>(d.buckets).fill(FRESH), left = d.slips.slice(), pay = 0; for (const m of moves) { const n = pour(t, m, d.loss); if (!n) break; t = n; left = without(left, m.slip); pay += USES[m.slip].pay; } return { t: t, left: left, pay: pay }; }
export const worth = (day: number): number => DAYS[day].slips.reduce((a, s) => a + USES[s].pay, 0);
export const earned = (k: Kept): number => k.best.reduce((a, v) => a + Math.max(0, v), 0);
/** Bought once its evening is over. */
export const has = (k: Kept, id: string): boolean => k.day >= BUYS.find((b) => b.id === id)!.day;
export const spent = (k: Kept): number => BUYS.filter((b) => k.day >= b.day).reduce((a, b) => a + b.cost, 0);
/** What is left in the box; below nothing the mayor has advanced it. */
export const purse = (k: Kept): number => earned(k) - spent(k);
export const benches = (k: Kept): number => (k.day < 30 ? 0 : Math.max(0, Math.min(BENCHES, Math.floor(purse(k) / BENCH))));
/** 0 early autumn to 5 thaw. */
export const weather = (day: number): number => Math.min(5, Math.floor(day / 5));
/** Ends the day: the best result stays, the story goes on when it was the newest day. Returns what the town buys tonight. */
export function close(k: Kept): { pay: number; left: number[]; bought: string | null; newest: boolean; first: boolean } {
  const n = k.now!, a = after(n.day, n.moves), newest = n.day === k.day, first = !a.left.length && !k.full[n.day]; k.best[n.day] = Math.max(k.best[n.day], a.pay); if (!a.left.length) k.full[n.day] = true; if (newest) k.day++; k.now = null;
  return { pay: a.pay, left: a.left, bought: newest ? BUYS.find((b) => b.day === n.day + 1)?.id ?? null : null, newest: newest, first: first };
}
/** The tune of the thirty chimes, in half tones. */
export const TUNE = [0, 4, 7, 4, 9, 7, 4, 2, 0, 2, 4, 7, 9, 12, 9, 7, 4, 7, 9, 7, 4, 2, 4, 0, -3, 0, 2, 4, 2, 0];
