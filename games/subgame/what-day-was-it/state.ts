// What is kept between visits.
import type { Ctx } from '../../../engine/api/core';
import type { Ask, Day } from './rules';

export interface Kept {
  /** Lessons passed. */ done: number; blue: boolean[]; /** Best average seconds of each lesson. */ best: number[];
  /** Per month: seconds, how often, missed. */ months: [number, number, number][]; papers: number;
  /** Bought: cover colour (-1 none), months, own days. */ cover: number; pics: number[]; own: Day[];
  /** Guests served. */ served: number[]; /** Last day with the three old questions. */ day: number; /** The year the pages were turned for. */ year: number;
  /** Asked real people, right. */ out: [number, number]; sunday: boolean; exam: { list: Ask[]; right: number } | null; ended: boolean; visits: number; told: string[];
}
const NEW: Kept = { done: 0, blue: Array(12).fill(false) as boolean[], best: Array(12).fill(0) as number[], months: Array.from({ length: 12 }, () => [0, 0, 0] as [number, number, number]), papers: 0, cover: -1, pics: [], own: [], served: [], day: 0, year: 0, out: [0, 0], sunday: false, exam: null, ended: false, visits: 0, told: [] };
export function load(ctx: Ctx): Kept { return JSON.parse(JSON.stringify({ ...NEW, ...ctx.save.get<Partial<Kept>>('table', {}) })) as Kept; }
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('table', k);
/** How slow each month is; a miss counts like fifteen seconds. */
export const slowness = (k: Kept): number[] => k.months.map(([s, n, x]) => (n ? (s + x * 15) / n : 8));
