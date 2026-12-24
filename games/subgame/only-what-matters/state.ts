// What is kept between visits.
import type { Ctx } from '../../../engine/api/core';
import type { Seen, Sign } from './rules';

export interface Kept { /** Nights passed, in order. */ day: number; coins: number; rooms: number[]; tries: number; /** What the one who got in was hiding; he comes again with another face. */ like: Seen | null; ended: boolean; daily: [number, number]; own: Sign }
const NEW: Kept = { day: 0, coins: 0, rooms: [], tries: 0, like: null, ended: false, daily: [0, 0], own: { kind: 'nand', on: ['tail', 'hat'] } };
export function load(ctx: Ctx): Kept { return JSON.parse(JSON.stringify({ ...NEW, ...ctx.save.get<Partial<Kept>>('inn', {}) })) as Kept; }
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('inn', k);
