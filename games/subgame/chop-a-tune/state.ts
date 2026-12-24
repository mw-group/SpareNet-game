// What is kept between visits.
import type { Ctx } from '../../../engine/api/core';
import type { Veg } from './art';
import type { Tool } from './rules';

/** One dish as it was cut: per row the lengths and the kinds. */
export interface Dish { rows: { lens: number[]; kinds: Veg[] }[]; share: number }
export interface Kept {
  at: number; stars: Record<string, number>; coins: number; tools: Record<Tool, number>;
  bowls: number[]; bowl: number; worst: Record<string, Dish>; chain: number[]; seen: string[]; dishes: number; ended: boolean;
}
const NEW: Kept = { at: 1, stars: {}, coins: 0, tools: { knife: 0, board: 0, long: 0, spoon: 0 }, bowls: [0], bowl: 0, worst: {}, chain: [], seen: [], dishes: 0, ended: false };
export function load(ctx: Ctx): Kept { const s = ctx.save.get<Partial<Kept>>('chop', {}); return { ...NEW, ...s, tools: { ...NEW.tools, ...s.tools }, stars: { ...s.stars }, worst: { ...s.worst }, chain: [...(s.chain ?? [])], seen: [...(s.seen ?? [])], bowls: [...(s.bowls ?? [0])] }; }
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('chop', k);
