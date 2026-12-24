// What is kept between two sieges.
import type { Ctx } from '../../../engine/api/core';
import { AIDS, FLAG, TOWNS, type Aid, type Kind } from './rules';

export interface Saved {
  /** Per town: most sacks left (-1 or nothing: not kept yet), the seal (1 to 3), defeats in a row, where the last defeat was worst. */
  best: number[]; seal: number[]; lost: number[]; worst: ([number, Kind] | null)[];
  aids: Aid[]; aid: Aid | null; flags: number; slips: Partial<Record<Kind, number>>;
  met: string[]; ended: boolean; at: number;
  streak: number; longest: number; code: number;
}
const NEW: Saved = { best: [], seal: [], lost: [], worst: [], aids: [], aid: null, flags: 0, slips: {}, met: [], ended: false, at: 0, streak: 0, longest: 0, code: 12407 };
export const load = (ctx: Ctx): Saved => ({ ...(JSON.parse(JSON.stringify(NEW)) as Saved), ...(JSON.parse(JSON.stringify(ctx.save.get<Partial<Saved>>('towns', {}))) as Partial<Saved>) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('towns', s);
export const kept = (s: Saved, i: number): boolean => (s.best[i] ?? -1) > 0;
export const keptCount = (s: Saved): number => TOWNS.filter((_, i) => kept(s, i)).length;
/** Three towns are always open, after the first one. */
export const isOpen = (s: Saved, i: number): boolean => i === 0 || kept(s, i) || (kept(s, 0) && TOWNS.slice(0, i).filter((_, j) => !kept(s, j)).length < 3);
export const wheat = (s: Saved): number => s.best.reduce((a, b) => a + Math.max(0, b || 0), 0) - s.aids.reduce((a, id) => a + AIDS.find((q) => q.id === id)!.price, 0) - s.flags * FLAG;
