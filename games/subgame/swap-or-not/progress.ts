// Swap or Not, what is saved.
import type { Ctx } from '../../../engine/api/core';
import { DAYS, type Morning, SHELF } from './rules';

export interface Progress {
  /** The season that is worked on now. */
  at: number;
  /** For each season the day that comes next; DAYS when the season is over. */
  day: number[];
  /** How the shop stood on the morning of every day that was reached, by 'season-day'; `tries` are those that were not enough. */
  morning: Record<string, Morning>;
  /** Most folded and the longest run of every day that was done. */
  best: Record<string, [number, number]>;
  /** Days on which the folds of the day alone were enough. */
  gold: string[];
  rope: number; ended: boolean[];
}
export const key = (s: number, d: number): string => `${s}-${d}`;
export const load = (ctx: Ctx): Progress => { const p = ctx.save.get<Partial<Progress>>('progress', {}); return { at: p.at ?? 0, day: p.day ?? [0, 0, 0], morning: p.morning ?? {}, best: p.best ?? {}, gold: p.gold ?? [], rope: p.rope ?? 0, ended: p.ended ?? [false, false, false] }; };
export const store = (ctx: Ctx, p: Progress): void => { ctx.save.set('progress', p); };
export const morning = (p: Progress, s: number, d: number): Morning => p.morning[key(s, d)] ?? { left: [], right: [], shelf: 0, tries: 0 };
/** After the third try that was not enough the drawers begin empty. */
export const drawers = (m: Morning): [number[], number[]] => m.tries >= 3 ? [[], []] : [[...m.left], [...m.right]];
export const begun = (p: Progress): boolean => Object.keys(p.best).length > 0 || Object.keys(p.morning).length > 0;
/** The day that comes next, or null when all three seasons are done. */
export const now = (p: Progress): { season: number; day: number } | null => { for (const s of [p.at, 0, 1, 2]) if (p.day[s] < DAYS && (s === 0 || p.ended[0])) return { season: s, day: p.day[s] }; return null; };
/** Books a day that was enough: what is over goes on the shelf, what is left stays in the drawers. */
export function pass(p: Progress, s: number, d: number, folded: number, run: number, order: number, need: number, left: number[], right: number[]): { shelf: number; gold: boolean } {
  const k = key(s, d), m = morning(p, s, d), shelf = Math.min(SHELF, m.shelf + folded - need), b = p.best[k], gold = folded >= order && !p.gold.includes(k);
  p.best[k] = [Math.max(b?.[0] ?? 0, folded), Math.max(b?.[1] ?? 0, run)]; if (gold) p.gold.push(k); p.morning[k] = { ...m, tries: 0 };
  if (p.day[s] === d) { p.at = s; p.day[s] = d + 1; if (d + 1 < DAYS) p.morning[key(s, d + 1)] = { left: left, right: right, shelf: shelf, tries: 0 }; }
  return { shelf: shelf, gold: gold };
}
