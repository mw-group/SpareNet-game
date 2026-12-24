// What is kept between visits.
import type { Ctx } from '../../../engine/api/core';

export interface Kept { /** Nights asleep so far, in order. */ done: number; /** Best patches of each night. */ best: number[]; patches: number; /** Nights tried in vain since the last good one. */ tries: number; ring: boolean; tassel: number; ended: boolean; last: number; place: number; beat: number }
const NEW: Kept = { done: 0, best: [], patches: 0, tries: 0, ring: true, tassel: 1, ended: false, last: 0, place: 0, beat: 50 };
export function load(ctx: Ctx): Kept { return JSON.parse(JSON.stringify({ ...NEW, ...ctx.save.get<Partial<Kept>>('quilt', {}) })) as Kept; }
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('quilt', k);
