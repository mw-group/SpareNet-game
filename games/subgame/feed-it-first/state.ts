// What is kept between two walks.
import type { Ctx } from '../../../engine/api/core';
import type { CharmId, RiceId, Walk } from './rules';

export interface Saved {
  /** Roads walked to the end, from the first one on. */
  done: number; bank: number; kind: RiceId; take: CharmId | null; cups: number; dex: string[]; hungry: number[];
  /** How often in a row a road was lost: that many more rice balls next time, four at most. */
  fails: number[]; met: string[]; run: Walk | null; ended: boolean; at: number;
}
const NEW: Saved = { done: 0, bank: 0, kind: 'plum', take: null, cups: 0, dex: [], hungry: [], fails: [], met: [], run: null, ended: false, at: 0 };
export const load = (ctx: Ctx): Saved => ({ ...(JSON.parse(JSON.stringify(NEW)) as Saved), ...(JSON.parse(JSON.stringify(ctx.save.get<Partial<Saved>>('hill', {}))) as Partial<Saved>) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('hill', s);
export const CUP_PRICE = 10, CUPS = 12;
