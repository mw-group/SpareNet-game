// What is kept between visits.
import type { Ctx } from '../../../engine/api/core';
import { START } from './rules';

export interface Kept { coins: number; spoon: number; /** Guests answered so far, two for each pot. */ done: number; row: number; run: Record<number, number>; stamps: number[]; /** Pot → beans taken, what was said, what it was. */ notes: Record<number, [number, number, number]>; ended: boolean; ask: Record<number, [number, number]> }
const NEW: Kept = { coins: START, spoon: 0, done: 0, row: 0, run: {}, stamps: [], notes: {}, ended: false, ask: {} };
export function load(ctx: Ctx): Kept { return JSON.parse(JSON.stringify({ ...NEW, ...ctx.save.get<Partial<Kept>>('kitchen', {}) })) as Kept; }
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('kitchen', k);
