// What is kept between visits.
import type { Ctx } from '../../../engine/api/core';
import type { Gear } from './rules';

export interface Kept { /** Nights that are over, 0 to 14. */ night: number; tickets: number; gear: Gear; /** Which of the five were looked at. */ seen: number[]; met: number[]; best: number; doors: number; told: string[]; ended: boolean; lit: number }
const NEW: Kept = { night: 0, tickets: 0, gear: [0, 0, 0, 0, 0], seen: [], met: [], best: 0, doors: 0, told: [], ended: false, lit: 0 };
export function load(ctx: Ctx): Kept { return JSON.parse(JSON.stringify({ ...NEW, ...ctx.save.get<Partial<Kept>>('lake', {}) })) as Kept; }
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('lake', k);
