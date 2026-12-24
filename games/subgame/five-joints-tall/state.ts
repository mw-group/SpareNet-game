// What is kept between two evenings.
import type { Ctx } from '../../../engine/api/core';
import { NO_GEAR, type Gear } from './rules';

export interface Saved {
  /** Waters crossed, from the first one on. */
  done: number; bank: number; gear: Gear; flags: number[]; best: number[];
  /** How often in a row a water was lost, and what the dearest stretch cost last time. */
  fails: number[]; worst: ([number, number] | null)[];
  met: string[]; ended: boolean; night: number; at: number;
}
const NEW: Saved = { done: 0, bank: 0, gear: { ...NO_GEAR }, flags: [], best: [], fails: [], worst: [], met: [], ended: false, night: 0, at: 0 };
export const load = (ctx: Ctx): Saved => ({ ...(JSON.parse(JSON.stringify(NEW)) as Saved), ...(JSON.parse(JSON.stringify(ctx.save.get<Partial<Saved>>('river', {}))) as Partial<Saved>) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('river', s);
