// What is kept between two days.
import type { Ctx } from '../../../engine/api/core';
import type { Thing, Ware } from './rules';

export interface Saved {
  /** Per village: most bottles, the cap (0 none, 1 done, 2 silver, 3 gold), and the road that brought them. */
  best: number[]; cap: number[]; roads: (Thing | null)[][];
  stamps: number; wares: Ware[]; met: string[]; ended: boolean; at: number; days: number;
  endLap: number; endMilk: number;
}
/** A day broken off: saved at the start of every lap. */
export interface Halt { v: number; seed: number; lap: number; cells: (Thing | null)[]; stride: number; buttons: number; milk: number; extra: number; best: number; topLap: number; got: number[]; shoes: number[]; offers: Thing[] | null; rolls: number }
const NEW: Saved = { best: [], cap: [], roads: [], stamps: 0, wares: [], met: [], ended: false, at: 0, days: 0, endLap: 0, endMilk: 0 };
export const load = (ctx: Ctx): Saved => ({ ...(JSON.parse(JSON.stringify(NEW)) as Saved), ...(JSON.parse(JSON.stringify(ctx.save.get<Partial<Saved>>('villages', {}))) as Partial<Saved>) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('villages', s);
export const halted = (ctx: Ctx): Halt | null => ctx.save.get<Halt | null>('day', null);
export const halt = (ctx: Ctx, h: Halt | null): void => ctx.save.set('day', h);
export const isOpen = (s: Saved, i: number): boolean => i === 0 || (s.cap[i - 1] ?? 0) > 0;
/** The number of today, the same for everybody. */
export const today = (): number => { const d = new Date(); return d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate(); };
