// What is remembered between visits.
import type { Ctx } from '../../../engine/api/core';
import type { Land, Note } from './rules';

export interface Kept {
  stones: number; own: Record<string, number>;
  /** Requests that were met: fewest things used, the ways it was done, whether one direction was enough once. */
  done: Record<string, { least: number; ways: string[]; one: boolean }>;
  /** What stands where, by request, by empty valley, by hour. */
  at: Record<string, string>;
  hours: ({ land: Land } | null)[];
  hum: { day: number; want: Note[]; done: boolean; line: number } | null;
  nameOf: string; tips: string[]; wind: boolean;
}
export const fresh = (): Kept => ({ stones: 0, own: { D: 2 }, done: {}, at: {}, hours: new Array(12).fill(null), hum: null, nameOf: '', tips: [], wind: true });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('valley', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('valley', k);
